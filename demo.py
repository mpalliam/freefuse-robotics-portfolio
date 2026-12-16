"""Run an offline synthetic perception-to-policy interface demonstration."""
import argparse
import importlib
import json
from pathlib import Path

from robotics_demo.core import CameraRelativeMap, mock_response
from robotics_demo.fixtures import sample_frames


def run():
    frames = sample_frames()
    mapper = CameraRelativeMap()
    for i, frame in enumerate(frames):
        mapper.update(i, frame)
    target = frames[0][0]
    return {
        "mode": "synthetic_mock_only", "execution_allowed": False,
        "frames": len(frames), "observations": sum(map(len, frames)),
        "accepted_preview": mock_response(target),
        "unavailable_preview": mock_response(target, "unavailable"),
        "stable_tracks": mapper.visible(), "rejected": mapper.rejected,
        "tentative_tracks": sorted(set(mapper.tracks) - {x["track_id"] for x in mapper.visible()}),
        "note": "Camera-relative projected points; no calibrated robot transform, live CV, SLAM or grasp execution.",
    }


def dry_run():
    return {name: bool(importlib.import_module(name)) for name in
            ("robotics_demo.core", "robotics_demo.fixtures", "robotics_demo.service")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print JSON result")
    parser.add_argument("--dry-run", action="store_true", help="Import-check the demo modules")
    parser.add_argument("--serve", action="store_true", help="Start the optional loopback mock HTTP service")
    parser.add_argument("--port", type=int, default=8765, help="Local service port")
    args = parser.parse_args()
    if args.dry_run:
        print(json.dumps({"module_checks": dry_run()}, indent=2))
    elif args.serve:
        from robotics_demo.service import serve
        serve(args.port)
    else:
        result = run()
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            print("PERCEPTION → MOCK POLICY | Synthetic data only\n")
            print(f"{result['frames']} frames · {result['observations']} observations")
            print(f"Policy preview: {result['accepted_preview']['status']}")
            print(f"Failure path: {result['unavailable_preview']['status']}")
            for row in result["stable_tracks"]:
                print(f"  Stable track {row['track_id']} ({row['label']}): {row['xyz_m']} m, {row['hits']} hits")
            for row in result["rejected"]:
                print(f"  Rejected {row['track_id']}: {row['reason']}")
            print("Tentative (not displayed):", ", ".join(result["tentative_tracks"]))
            print("\n" + result["note"])


if __name__ == "__main__":
    main()
