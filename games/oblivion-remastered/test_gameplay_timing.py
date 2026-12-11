import unittest
from analyze_gameplay_timing import summarize


def rows(a, b):
    return [{"action": "walk", "pair": str(i), "reference_seconds": str(x),
             "candidate_seconds": str(y)} for i, (x, y) in enumerate(zip(a, b))]


class TimingTests(unittest.TestCase):
    def test_equal(self):
        self.assertEqual(summarize(rows([10, 10, 10], [10, 10, 10]))["walk"]["relative_pace_median"], 1)

    def test_slower(self):
        result = summarize(rows([10, 10, 10], [12.5, 12.5, 12.5]))["walk"]
        self.assertEqual(result["relative_pace_median"], .8)
        self.assertAlmostEqual(result["median_deviation_percent"], -20)

    def test_reject(self):
        for data in ([], rows([10], [10]), rows([10, 10, 10], [0, 10, 10]),
                     rows([10, 10, 10], [float("nan"), 10, 10])):
            with self.subTest(data=data), self.assertRaises(ValueError):
                summarize(data)
        data = rows([10, 10, 10], [10, 10, 10])
        with self.assertRaises(ValueError):
            summarize(data + data)


if __name__ == "__main__":
    unittest.main()
