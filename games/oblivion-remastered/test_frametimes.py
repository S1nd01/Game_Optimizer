import io
import unittest
from analyze_frametimes import read_intervals, summarize


class FrameTests(unittest.TestCase):
    def test_constant(self):
        m = summarize([25] * 1000)
        self.assertEqual(m["mean_fps"], 40)
        self.assertEqual(m["1pct_low_fps"], 40)
        self.assertEqual(m["p99_ms"], 25)
        self.assertEqual(m["over_100ms_per_min"], 0)

    def test_tail(self):
        m = summarize([25] * 99 + [125])
        self.assertEqual(m["1pct_low_fps"], 8)
        self.assertEqual(m["p99_ms"], 25)
        self.assertEqual(m["p99.9_ms"], 125)
        self.assertGreater(m["over_100ms_per_min"], 0)

    def test_csv(self):
        s = io.StringIO("ProcessID,SwapChainAddress,MsBetweenPresents\n1,A,0\n1,A,25\n1,A,30\n")
        self.assertEqual(read_intervals(s, "MsBetweenPresents"), [25, 30])

    def test_multiple_swapchains(self):
        s = io.StringIO("ProcessID,SwapChainAddress,MsBetweenPresents\n1,A,25\n1,B,30\n")
        with self.assertRaises(ValueError):
            read_intervals(s, "MsBetweenPresents")

    def test_invalid(self):
        for values in ([], [0], [-1], [float("nan")], [float("inf")]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                summarize(values)


if __name__ == "__main__":
    unittest.main()
