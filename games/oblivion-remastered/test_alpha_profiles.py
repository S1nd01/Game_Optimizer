import unittest
from generate_alpha_profiles import variants, replace_fix
from test_frame_budget_profiles import SOURCE as FRAME_SOURCE

SOURCE = FRAME_SOURCE.replace(b"[General]", b"PhysicsSubstepCap=1\r\nVtStreamingUploads=0\r\nResidencyFreshNew=1\r\nUploadMemoryKeep=1\r\nUploadPagePreGrow=1\r\n[General]")


class AlphaProfilesTests(unittest.TestCase):
    def test_isolation(self):
        p = variants(SOURCE)
        self.assertEqual(len(p), 4)
        baseline = p["alpha-00-baseline"]
        self.assertEqual(p["alpha-01-memory"], baseline.replace(b"AdaptiveGpuPool=0", b"AdaptiveGpuPool=1").replace(b"AdaptiveUploadMemory=0", b"AdaptiveUploadMemory=1"))
        self.assertEqual(p["alpha-02-physics-stock"], baseline.replace(b"PhysicsSubstepCap=1", b"PhysicsSubstepCap=0"))
        lab = p["alpha-01-memory"]
        for key, old, new in (("AdaptiveVtStreaming", 0, 1), ("ResidencyLocalReserveMB", 0, 256),
                              ("LumenPriorRamReserveMB", 0, 2048), ("PsoCompileThreadPool", -1, 6),
                              ("AdaptivePsoMenuBudget", 0, 1), ("FrameBudgetTargetFPS", 0, 30),
                              ("StreamInHeavySkipMs", 17, 28), ("FoliageDetailTrim", 0, 1)):
            lab = lab.replace(f"{key}={old}".encode(), f"{key}={new}".encode())
        self.assertEqual(p["alpha-03-integrated-lab"], lab)
        self.assertIn(b"PhysicsSubstepCap=1", lab)

    def test_reject_invalid(self):
        for data in (SOURCE.replace(b"PhysicsSubstepCap=1", b"PhysicsSubstepCap=0"),
                     SOURCE.replace(b"VtStreamingUploads=0", b"VtStreamingUploads=8"),
                     SOURCE+b"PhysicsSubstepCap=1\r\n"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                variants(data)

    def test_section_and_comments(self):
        self.assertEqual(replace_fix(b"[Fixes]\r\n Key = 1 ; note\r\n", "Key", 1, 0),
                         b"[Fixes]\r\n Key = 0 ; note\r\n")
        with self.assertRaises(ValueError):
            replace_fix(b"[General]\nKey=1\n", "Key", 1, 0)


if __name__ == "__main__":
    unittest.main()
