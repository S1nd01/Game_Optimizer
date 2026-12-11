import unittest
from generate_frame_budget_profiles import variants
from generate_shader_profiles import variants as previous_variants
from test_shader_profiles import SOURCE as SHADER_SOURCE

SOURCE = SHADER_SOURCE.replace(b"[General]", b"StreamInHeavySkipMs=17 ; threshold\r\nStreamInBudget=1\r\nStreamRegisterGranularity=1\r\nNpcCreationPacing=1\r\n[General]")


class FrameBudgetProfilesTests(unittest.TestCase):
    def test_isolation(self):
        files = variants(SOURCE)
        self.assertEqual(len(files), 8)
        previous = previous_variants(SOURCE)
        for memory in (0, 1):
            base = previous[f"memory-{memory}-pso-auto-adaptive-0"]
            for threshold in (17, 28):
                for target in (0, 30):
                    data = files[f"memory-{memory}-skip-{threshold}-target-{target}"]
                    expected = base.replace(b"StreamInHeavySkipMs=17", f"StreamInHeavySkipMs={threshold}".encode())
                    flag = f"FrameBudgetTargetFPS={target}\r\n".encode()
                    self.assertEqual(data.count(flag), 1)
                    self.assertEqual(data.replace(flag, b""), expected)

    def test_reject_modified(self):
        for data in (SOURCE.replace(b"StreamInHeavySkipMs=17", b"StreamInHeavySkipMs=28"),
                     SOURCE.replace(b"StreamInBudget=1", b"StreamInBudget=0"),
                     SOURCE.replace(b"NpcCreationPacing=1", b"NpcCreationPacing=0"),
                     SOURCE+b"FrameBudgetTargetFPS=30\r\n",
                     SOURCE+b"StreamInHeavySkipMs=17\r\n"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                variants(data)


if __name__ == "__main__":
    unittest.main()
