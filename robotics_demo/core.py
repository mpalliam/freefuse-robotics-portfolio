"""Public-safe illustrative interface and camera-relative projection mechanics.

All coordinates and camera values are invented for this demo. Nothing here
commands a robot, estimates depth, or implements a grasp policy or SLAM.
"""
from dataclasses import dataclass
import math


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    try:
        converted = float(value)
    except (OverflowError, ValueError):
        raise ValueError(f"{name} must be a finite number") from None
    if not math.isfinite(converted):
        raise ValueError(f"{name} must be a finite number")
    return converted


def vector(value, length, name):
    if not isinstance(value, (list, tuple)) or len(value) != length:
        raise ValueError(f"{name} must have {length} numeric elements")
    return tuple(number(v, name) for v in value)


@dataclass(frozen=True)
class Camera:
    fx: float = 400.0
    fy: float = 400.0
    cx: float = 320.0
    cy: float = 240.0
    width: int = 640
    height: int = 480

    def project(self, pixel, depth):
        """Ideal pinhole camera projection to camera-frame XYZ (metres)."""
        u, v = vector(pixel, 2, "pixel")
        z = number(depth, "depth_m")
        fx, fy = number(self.fx, "fx"), number(self.fy, "fy")
        cx, cy = number(self.cx, "cx"), number(self.cy, "cy")
        if fx <= 0 or fy <= 0:
            raise ValueError("focal length must be positive")
        if not (0 <= u < self.width and 0 <= v < self.height):
            raise ValueError("pixel is outside synthetic image")
        if not 0.1 <= z <= 5.0:
            raise ValueError("depth outside demo range [0.1, 5.0] m")
        return ((u - cx) * z / fx, (v - cy) * z / fy, z)


@dataclass(frozen=True)
class Detection:
    track_id: str
    label: str
    confidence: float
    pixel: tuple
    depth_m: float

    @classmethod
    def parse(cls, data):
        if not isinstance(data, dict):
            raise ValueError("detection must be an object")
        expected = {"track_id", "label", "confidence", "pixel", "depth_m"}
        if set(data) != expected:
            raise ValueError("detection fields must be track_id, label, confidence, pixel, depth_m")
        for key in ("track_id", "label"):
            if not isinstance(data[key], str) or not data[key].strip() or len(data[key]) > 64:
                raise ValueError(f"{key} must be a nonempty string of at most 64 characters")
        confidence = number(data["confidence"], "confidence")
        if not 0 <= confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
        return cls(data["track_id"], data["label"], confidence,
                   vector(data["pixel"], 2, "pixel"), number(data["depth_m"], "depth_m"))


def adapt(data, camera=Camera()):
    """Validate one detection and construct a mock target; never act on it."""
    d = Detection.parse(data)
    if d.confidence < 0.60:
        raise ValueError("confidence below demo threshold")
    xyz = camera.project(d.pixel, d.depth_m)
    # Arbitrary demonstration translation only, not calibrated camera-to-base extrinsics.
    offset = (0.10, 0.0, 0.20)
    target = [round(v + o, 6) for v, o in zip(xyz, offset)]
    return {
        "track_id": d.track_id, "label": d.label, "confidence": d.confidence,
        "camera_xyz_m": [round(x, 6) for x in xyz],
        "mock_target_xyz_m": target,
        "frame": "synthetic_camera", "target_frame": "illustrative_offset_only",
        "execution_allowed": False,
    }


def mock_response(request, outcome="accepted"):
    """Pure mock policy handshake. 'accepted' is not a grasp success."""
    if outcome not in {"accepted", "unavailable"}:
        raise ValueError("outcome must be accepted or unavailable")
    target = adapt(request)
    if outcome == "unavailable":
        return {"status": "unavailable", "execution_allowed": False,
                "reason": "simulated policy unavailable"}
    return {"status": "accepted_for_demo", "execution_allowed": False, "target": target}


class CameraRelativeMap:
    """Track observations in a stationary-camera example, not global SLAM."""
    def __init__(self, alpha=0.4, minimum_hits=3):
        self.alpha = number(alpha, "alpha")
        if not 0 < self.alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        if not isinstance(minimum_hits, int) or isinstance(minimum_hits, bool) or minimum_hits < 1:
            raise ValueError("minimum_hits must be a positive integer")
        self.minimum_hits = minimum_hits
        self.tracks = {}
        self.rejected = []

    def update(self, frame_id, detections):
        if not isinstance(frame_id, int) or isinstance(frame_id, bool) or frame_id < 0:
            raise ValueError("frame_id must be a nonnegative integer")
        # A repeated track within a frame cannot inflate its observation count.
        seen = set()
        for raw in detections:
            try:
                item = adapt(raw)
                key = item["track_id"]
                if key in seen:
                    raise ValueError("duplicate track in frame")
                seen.add(key)
                prev = self.tracks.get(key)
                if prev and frame_id <= prev["last_frame"]:
                    raise ValueError("frame must be newer than prior observation")
                observation = item["camera_xyz_m"]
                xyz = observation if prev is None else [
                    self.alpha * new + (1 - self.alpha) * old
                    for new, old in zip(observation, prev["xyz_m"])
                ]
                self.tracks[key] = {"track_id": key, "label": item["label"],
                                    "xyz_m": xyz, "hits": 1 + (prev["hits"] if prev else 0),
                                    "last_frame": frame_id}
            except ValueError as e:
                self.rejected.append({"frame_id": frame_id,
                                      "track_id": raw.get("track_id") if isinstance(raw, dict) else None,
                                      "reason": str(e)})

    def visible(self):
        return [{**row, "xyz_m": [round(v, 4) for v in row["xyz_m"]]}
                for key, row in sorted(self.tracks.items())
                if row["hits"] >= self.minimum_hits]
