import unittest
from generate_shader_profiles import variants
from generate_nanite_lumen_profiles import variants as previous_variants

SOURCE = (b"[Fixes]\r\nGpuPoolKeepMB=384\r\nNaniteInitialRootPages=3072\r\n"
          b"FoliageDetailTrim=0\r\nPsoCompileThreadPool=-1 ; startup\r\n"
          b"TaskWaitDeadlockGuard=1\r\nPsoPrecompileFast=1\r\nPsoPrecompileFastBudgetMs=4\r\n"
          b"PsoPrecompileColdQueue=1000\r\nPsoPrecompileFastInGameMenus=0\r\n"
          b"ShaderScreenAfterDriverChange=1\r\n[General]\r\nLogFile=1\r\n")


class ShaderProfilesTests(unittest.TestCase):
    def test_isolation(self):
        files = variants(SOURCE)
        self.assertEqual(len(files), 12)
        previous = previous_variants(SOURCE)
        for memory in (0, 1):
            base = previous[f"memory-{memory}-baseline"]
            for label, value in (("auto", -1), ("4", 4), ("6", 6)):
                for adaptive in (0, 1):
                    data = files[f"memory-{memory}-pso-{label}-adaptive-{adaptive}"]
                    expected = base.replace(b"PsoCompileThreadPool=-1", f"PsoCompileThreadPool={value}".encode())
                    flag = f"AdaptivePsoMenuBudget={adaptive}\r\n".encode()
                    self.assertEqual(data.count(flag), 1)
                    self.assertEqual(data.replace(flag, b""), expected)

    def test_reject_modified(self):
        for data in (SOURCE.replace(b"PsoCompileThreadPool=-1", b"PsoCompileThreadPool=6"),
                     SOURCE.replace(b"TaskWaitDeadlockGuard=1", b"TaskWaitDeadlockGuard=0"),
                     SOURCE.replace(b"PsoPrecompileColdQueue=1000", b"PsoPrecompileColdQueue=0"),
                     SOURCE+b"AdaptivePsoMenuBudget=1\r\n",
                     SOURCE+b"PsoCompileThreadPool=-1\r\n"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                variants(data)


if __name__ == "__main__":
    unittest.main()
