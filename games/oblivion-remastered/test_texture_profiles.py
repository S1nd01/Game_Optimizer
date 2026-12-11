import unittest
from generate_texture_profiles import variants


class TextureProfilesTests(unittest.TestCase):
    def test_isolated_switches(self):
        source = b"[Fixes]\r\nGpuPoolKeepMB=384\r\nVtStreamingUploads=0\r\n[General]\r\nLogFile=1\r\n"
        files = variants(source)
        self.assertEqual(len(files), 8)
        for memory in (0, 1):
            for vt in (0, 1):
                for reserve in (0, 256):
                    data = files[f"memory-{memory}-vt-{vt}-reserve-{reserve}"]
                    for key, value in (("AdaptiveGpuPool", memory), ("AdaptiveUploadMemory", memory),
                                       ("AdaptiveVtStreaming", vt), ("ResidencyLocalReserveMB", reserve)):
                        line = f"{key}={value}\r\n".encode()
                        self.assertEqual(data.count(line), 1)
                        data = data.replace(line, b"")
                    self.assertEqual(data, source)

    def test_reject_duplicate(self):
        for key in ("AdaptiveVtStreaming", "ResidencyLocalReserveMB"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                variants(f"[Fixes]\nGpuPoolKeepMB=384\n{key}=0\n".encode())


if __name__ == "__main__":
    unittest.main()
