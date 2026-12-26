import tempfile
import unittest
from pathlib import Path

from utils.hash_helpers import calculate_sha256


class CalculateSha256Tests(unittest.TestCase):
    def test_calculates_sha256_in_chunks(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "media.bin"
            file_path.write_bytes(b"media content" * 1000)
            file_size = file_path.stat().st_size

            import hashlib

            image_hash = calculate_sha256(
                str(file_path),
                expected_size=file_size,
            )

        self.assertEqual(
            image_hash,
            hashlib.sha256(b"media content" * 1000).hexdigest(),
        )

    def test_rejects_changed_file_size(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "media.bin"
            file_path.write_bytes(b"original")

            with self.assertRaisesRegex(OSError, "changed size"):
                calculate_sha256(str(file_path), expected_size=1)


if __name__ == "__main__":
    unittest.main()
