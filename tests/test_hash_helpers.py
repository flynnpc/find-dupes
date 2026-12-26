import tempfile
import unittest
from pathlib import Path

from utils.hash_helpers import get_media_hashes


class HashHelpersTests(unittest.TestCase):
    def test_duplicate_files_share_a_sha256_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.jpg"
            second_path = Path(directory) / "second.jpg"
            first_path.write_bytes(b"same media")
            second_path.write_bytes(b"same media")

            result = get_media_hashes([str(first_path), str(second_path)])

            duplicate_paths = next(iter(result.media_hashes.values()))
            self.assertCountEqual(duplicate_paths, [str(first_path), str(second_path)])
            self.assertEqual(result.errors, [])

    def test_unique_file_sizes_are_not_hashed(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "unique.jpg"
            file_path.write_bytes(b"unique")

            result = get_media_hashes([str(file_path)])

            self.assertEqual(result.media_hashes, {})
            self.assertEqual(result.errors, [])

    def test_missing_file_is_reported(self):
        missing_path = "/definitely/not/a/media/file.jpg"

        result = get_media_hashes([missing_path])

        self.assertEqual(result.media_hashes, {})
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(result.errors[0].file_path, missing_path)


if __name__ == "__main__":
    unittest.main()
