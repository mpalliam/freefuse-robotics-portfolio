import json
import math
import unittest

from demo import dry_run, run
from robotics_demo.core import Camera, CameraRelativeMap, Detection, adapt, mock_response
from robotics_demo.fixtures import detection, sample_frames
from robotics_demo.service import dispatch


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.sample = sample_frames()[0][0]

    def test_projection_center(self):
        self.assertEqual(Camera().project([320, 240], 2), (0.0, 0.0, 2.0))

    def test_projection_offset(self):
        xyz = adapt(self.sample)
        self.assertEqual(xyz["camera_xyz_m"], [-0.3, 0.045, 1.5])
        self.assertEqual(xyz["mock_target_xyz_m"], [-0.2, 0.045, 1.7])
        self.assertFalse(xyz["execution_allowed"])

    def test_preserves_fields(self):
        out = adapt(self.sample)
        self.assertEqual(out["label"], self.sample["label"])
        self.assertEqual(out["track_id"], self.sample["track_id"])
        self.assertEqual(out["confidence"], self.sample["confidence"])

    def test_invalid_confidence(self):
        for bad in (-0.1, 1.1, False, math.nan, math.inf, 10**1000, "0.8"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Detection.parse({**self.sample, "confidence": bad})

    def test_invalid_shape(self):
        for raw in ([], {}, {**self.sample, "pixel": [3]}, {**self.sample, "extra": 1}):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                Detection.parse(raw)

    def test_invalid_depth(self):
        for bad in (0.0, -1, 5.1, math.nan, math.inf):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                adapt({**self.sample, "depth_m": bad})

    def test_bounds_and_focal_length(self):
        with self.assertRaises(ValueError):
            Camera().project([640, 0], 1)
        with self.assertRaises(ValueError):
            Camera(fx=0).project([0, 0], 1)

    def test_mock_paths_never_authorize_execution(self):
        for outcome in ("accepted", "unavailable"):
            result = mock_response(self.sample, outcome)
            self.assertFalse(result["execution_allowed"])
        with self.assertRaises(ValueError):
            mock_response(self.sample, "actuate")

    def test_smoothing(self):
        m = CameraRelativeMap(alpha=0.5, minimum_hits=2)
        m.update(0, [detection("X", "object", [320, 240], 1)])
        self.assertEqual(m.visible(), [])
        m.update(1, [detection("X", "object", [400, 240], 1)])
        self.assertAlmostEqual(m.visible()[0]["xyz_m"][0], 0.1)
        self.assertEqual(m.visible()[0]["hits"], 2)

    def test_duplicate_frame_cannot_inflate_hits(self):
        m = CameraRelativeMap(minimum_hits=2)
        m.update(0, [self.sample, self.sample])
        m.update(0, [self.sample])
        self.assertEqual(m.visible(), [])
        self.assertEqual(len(m.rejected), 2)

    def test_fixture_results(self):
        r = run()
        self.assertEqual(r["frames"], 4)
        self.assertEqual(r["observations"], 11)
        self.assertEqual([x["track_id"] for x in r["stable_tracks"]], ["A", "B"])
        self.assertEqual(r["tentative_tracks"], ["C"])
        self.assertEqual([x["track_id"] for x in r["rejected"]], ["D", "E"])
        self.assertFalse(r["execution_allowed"])

    def test_health(self):
        status, doc = dispatch("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(doc["mode"], "mock_only")

    def test_http_valid_and_fault(self):
        for outcome, expected in (("accepted", 200), ("unavailable", 503)):
            status, result = dispatch("POST", "/preview",
                                      json.dumps({"detection": self.sample, "outcome": outcome}))
            self.assertEqual(status, expected)
            self.assertFalse(result["execution_allowed"])

    def test_http_invalid(self):
        for raw in (b"not json", b"{}", b"[]", b'{"detection":{}}'):
            code, doc = dispatch("POST", "/preview", raw)
            self.assertEqual(code, 422)
            self.assertFalse(doc["execution_allowed"])
        self.assertEqual(dispatch("GET", "/preview")[0], 405)
        self.assertEqual(dispatch("GET", "/unknown")[0], 404)

    def test_dry_run(self):
        self.assertTrue(all(dry_run().values()))


if __name__ == "__main__":
    unittest.main()
