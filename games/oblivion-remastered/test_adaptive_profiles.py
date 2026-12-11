import unittest
from generate_adaptive_profiles import variants


class AdaptiveProfilesTests(unittest.TestCase):
    def test_only_flag_differs(self):
        source = b"[Fixes]\r\nGpuPoolKeepMB=384\r\nOther=1\r\n[General]\r\nLogFile=1\r\n"
        output = variants(source)
        self.assertEqual(output["baseline-384"].replace(b"AdaptiveGpuPool=0\r\n", b""), source)
        self.assertEqual(output["adaptive-384"].replace(b"AdaptiveGpuPool=1", b"AdaptiveGpuPool=0"), output["baseline-384"])

    def test_missing_trailing_newline(self):
        self.assertEqual(variants(b"[Fixes]\nGpuPoolKeepMB=384")["adaptive-384"], b"[Fixes]\nGpuPoolKeepMB=384\nAdaptiveGpuPool=1\n")

    def test_existing_key_rejected(self):
        with self.assertRaises(ValueError):
            variants(b"[Fixes]\nGpuPoolKeepMB=384\nAdaptiveGpuPool=0\n")

    def test_ambiguous_anchor_rejected(self):
        with self.assertRaises(ValueError):
            variants(b"[Fixes]\nGpuPoolKeepMB=384\n[Other]\nGpuPoolKeepMB=384\n")


if __name__ == "__main__":
    unittest.main()
