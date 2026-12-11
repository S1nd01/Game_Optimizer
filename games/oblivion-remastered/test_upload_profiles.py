import unittest
from generate_upload_profiles import variants


class UploadProfilesTests(unittest.TestCase):
    def test_factorial_profiles_and_preservation(self):
        source = b"[Fixes]\r\nUploadMemoryKeep=1\r\nGpuPoolKeepMB=384\r\nUploadPagePreGrow=1\r\n[General]\r\nLogFile=1\r\n"
        files = variants(source)
        self.assertEqual(len(files), 4)
        for pool in (0, 1):
            for upload in (0, 1):
                data = files[f"pool-{pool}-upload-{upload}"]
                a = f"AdaptiveGpuPool={pool}\r\n".encode()
                b = f"AdaptiveUploadMemory={upload}\r\n".encode()
                self.assertEqual(data.count(a), 1)
                self.assertEqual(data.count(b), 1)
                self.assertEqual(data.replace(a, b"").replace(b, b""), source)
        self.assertEqual(files["pool-0-upload-1"].replace(b"AdaptiveUploadMemory=1", b"AdaptiveUploadMemory=0"), files["pool-0-upload-0"])
        self.assertEqual(files["pool-1-upload-0"].replace(b"AdaptiveGpuPool=1", b"AdaptiveGpuPool=0"), files["pool-0-upload-0"])

    def test_reject_existing_key(self):
        with self.assertRaises(ValueError):
            variants(b"[Fixes]\nGpuPoolKeepMB=384\n adaptiveuploadmemory = 0\n")

    def test_reject_missing_pool(self):
        with self.assertRaises(ValueError):
            variants(b"[Fixes]\nUploadMemoryKeep=1\n")


if __name__ == "__main__":
    unittest.main()
