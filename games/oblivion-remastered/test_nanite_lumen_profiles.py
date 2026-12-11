import unittest
from generate_nanite_lumen_profiles import variants, set_key

SOURCE = (b"[Fixes]\r\nGpuPoolKeepMB=384\r\nNaniteInitialRootPages=3072 ; root\r\n"
          b"FoliageDetailTrim=0\r\nLumenGroupsPrior=2600000\r\n[General]\r\nLogFile=1\r\n")


class NaniteLumenTests(unittest.TestCase):
    def test_isolation(self):
        files = variants(SOURCE)
        self.assertEqual(len(files), 10)
        for memory in (0, 1):
            prefix = f"memory-{memory}-"
            base = files[prefix+"baseline"]
            self.assertEqual(files[prefix+"nanite-stock"], base.replace(b"NaniteInitialRootPages=3072", b"NaniteInitialRootPages=0"))
            self.assertEqual(files[prefix+"nanite-4096"], base.replace(b"NaniteInitialRootPages=3072", b"NaniteInitialRootPages=4096"))
            self.assertEqual(files[prefix+"foliage-trim"], base.replace(b"FoliageDetailTrim=0", b"FoliageDetailTrim=1"))
            self.assertEqual(files[prefix+"lumen-ram-2048"], base.replace(b"LumenPriorRamReserveMB=0", b"LumenPriorRamReserveMB=2048"))
            for key, value in (("AdaptiveGpuPool", memory), ("AdaptiveUploadMemory", memory),
                               ("AdaptiveVtStreaming", 0), ("ResidencyLocalReserveMB", 0),
                               ("LumenPriorRamReserveMB", 0)):
                flag = f"{key}={value}\r\n".encode("ascii")
                self.assertEqual(base.count(flag), 1)
                base = base.replace(flag, b"")
            self.assertEqual(base, SOURCE)

    def test_reject_modified(self):
        for data in (SOURCE.replace(b"3072", b"4096"), SOURCE+b"LumenPriorRamReserveMB=0\r\n",
                     SOURCE+b"FoliageDetailTrim=0\r\n"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                variants(data)

    def test_preserve_comments(self):
        self.assertEqual(set_key(b"  Key = 4 ; note\r\n", b"Key", 4, 8), b"  Key = 8 ; note\r\n")


if __name__ == "__main__":
    unittest.main()
