"""Check how RogueDetect events map onto both FrameAlign inputs."""
import unittest

from align_events import align_events


def details(start, length):
    return (f"frame:0   pts:123   pts_time:1.2\n"
            f"lavfi.roguedetect.start={start}\n"
            f"lavfi.roguedetect.length={length}\n"
            "lavfi.roguedetect.return=4\n")


class EventTest(unittest.TestCase):
    def setUp(self):
        self.report = dict(format="framealign/1", left_count=5, right_count=5, matched_count=4,
                           pairs=[[0, 0, 0], [2, 1, 3], [3, 3, 4], [4, 4, 1]],
                           left_gaps=[[1, "ambiguous"]], right_gaps=[[2, "possible_mix"]],
                           possible_mixtures=[[1, 2, 1, "midpoint"]])

    def test_right_two_frame_event_is_one_record(self):
        result = align_events(details(1, 2), self.report, "right")
        self.assertEqual(result, {"side": "right", "events": [
            dict(start=1, length=2, frames=[
                dict(left=2, right=1, distance=3, gap=None),
                dict(left=None, right=2, distance=None, gap="possible_mix")])]})

    def test_left_original_indices(self):
        text = details(1, 1) + details(2, 1).replace("frame:0", "frame:1")
        first, second = align_events(text, self.report, "left")["events"]
        self.assertEqual(first["frames"], [dict(left=1, right=None, distance=None, gap="ambiguous")])
        self.assertEqual(second["frames"], [dict(left=2, right=1, distance=3, gap=None)])

    def test_unresolved_report(self):
        self.report.update(pairs=[], matched_count=0, left_gaps=[[i, "flat"] for i in range(5)],
                           right_gaps=[[i, "flat"] for i in range(5)])
        frames = align_events(details(2, 2), self.report, "left")["events"][0]["frames"]
        self.assertEqual([f["right"] for f in frames], [None, None])

    def test_no_detections(self):
        self.assertEqual(align_events("", self.report, "right")["events"], [])

    def test_malformed_or_truncated_record(self):
        for text in ("frame:0\nlavfi.roguedetect.length=1\n", details(-1, 1), details(1, 3),
                     details(4, 2), details(2, 1) + "lavfi.roguedetect.start=3\n",
                     "frame:0\nlavfi.roguedetect.start=2\nframe:1\nlavfi.roguedetect.length=1"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                align_events(text, self.report, "left")

    def test_conflicting_or_incomplete_map(self):
        for changes in (dict(format="framealign/2"), dict(right_gaps=[]), dict(matched_count=3),
                        dict(left_gaps=[[0, "flat"]]), dict(left_gaps=[[5, "flat"]]),
                        dict(right_count=True), dict(pairs=[[0, 0, 0], [2, 0, 1], [3, 3, 4], [4, 4, 1]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                align_events(details(1, 1), self.report | changes, "right")


if __name__ == "__main__":
    unittest.main()
