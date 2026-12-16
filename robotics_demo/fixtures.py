"""Invented objects and observations, unrelated to sponsor datasets."""
def detection(track_id, label, pixel, depth, confidence=0.9):
    return {"track_id": track_id, "label": label, "confidence": confidence,
            "pixel": pixel, "depth_m": depth}


def sample_frames():
    return [
        [
            detection("A", "blue block", [240, 252], 1.50),
            detection("B", "amber cylinder", [440, 245], 2.10),
            detection("C", "one-frame artifact", [320, 230], 1.00),
        ],
        [
            detection("A", "blue block", [244, 254], 1.52),
            detection("B", "amber cylinder", [435, 246], 2.15),
            detection("D", "invalid depth", [300, 200], 0.0),
        ],
        [
            detection("A", "blue block", [238, 250], 1.49),
            detection("B", "amber cylinder", [442, 244], 2.08),
            detection("E", "low-confidence artifact", [360, 240], 1.4, 0.30),
        ],
        [
            detection("A", "blue block", [242, 253], 1.51),
            detection("B", "amber cylinder", [438, 245], 2.12),
        ],
    ]
