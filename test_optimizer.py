import unittest
from optimizer import evaluate, plan

class OptimizerTests(unittest.TestCase):
    def test_sixty(self):
        result = evaluate([16.0] * 4000, 60)
        self.assertTrue(result["provisional_pass"])
        self.assertEqual(result["average_fps"], 62.5)

    def test_stutter(self):
        result = evaluate([16.0] * 3960 + [100.0] * 40, 30)
        self.assertGreater(result["average_fps"], 30)
        self.assertFalse(result["provisional_pass"])
        self.assertEqual(result["one_percent_low_fps"], 10)

    def test_short_capture(self):
        self.assertFalse(evaluate([16.0] * 100, 60)["provisional_pass"])

    def test_invalid_frame(self):
        with self.assertRaises(ValueError):
            evaluate([16.0] * 100 + [float("nan")], 30)

    def test_unknown_game_read_only(self):
        result = plan("unknown", {}, 60)
        self.assertEqual(result["status"], "unsupported_read_only")
        self.assertFalse(result["writes_game_files"])

    def test_memory_priorities(self):
        info = {"ram_bytes": 16 * 1024**3, "nvidia": [{"vram_mib": 4096}]}
        result = plan("oblivion-remastered", info, 60)
        self.assertTrue(any("VRAM" in x for x in result["priorities"]))
        self.assertTrue(any("paging" in x for x in result["priorities"]))
        self.assertIsNone(result["fps_prediction"])

if __name__ == "__main__":
    unittest.main()
