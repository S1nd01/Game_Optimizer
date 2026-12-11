import unittest

from generate_profiles import with_pool_limit


class PoolProfileTests(unittest.TestCase):
    def test_baseline_is_byte_identical(self):
        source = b"[Fixes]\r\nGpuPoolKeepMB=384\r\nOther=1\r\n"
        self.assertEqual(with_pool_limit(source, 384), source)

    def test_changes_only_active_key_and_preserves_crlf(self):
        source = (b"[Fixes]\r\n; GpuPoolKeepMB=384\r\n"
                  b"  GpuPoolKeepMB = 384 ; comment\r\n"
                  b"[Other]\r\nGpuPoolKeepMB=384\r\n")
        expected = source.replace(b" = 384 ;", b" = 128 ;")
        self.assertEqual(with_pool_limit(source, 128), expected)

    def test_lf(self):
        self.assertEqual(with_pool_limit(b"[Fixes]\nGpuPoolKeepMB=384", 256),
                         b"[Fixes]\nGpuPoolKeepMB=256")

    def test_missing_duplicate_or_changed_default_fails(self):
        for source in (b"[Fixes]\n", b"[Fixes]\nGpuPoolKeepMB=256\n",
                       b"[Fixes]\nGpuPoolKeepMB=384\nGpuPoolKeepMB=384\n"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                with_pool_limit(source, 128)

    def test_invalid_limit_fails(self):
        with self.assertRaises(ValueError):
            with_pool_limit(b"[Fixes]\nGpuPoolKeepMB=384\n", 0)


if __name__ == "__main__":
    unittest.main()
