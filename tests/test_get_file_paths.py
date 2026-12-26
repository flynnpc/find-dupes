import tempfile
import unittest
from pathlib import Path

from utils.get_file_paths_in_directories import get_file_paths_in_directories


class GetFilePathsTests(unittest.TestCase):
    def test_supported_files_are_found_recursively(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media_path = root / "photo.JPG"
            text_path = root / "notes.txt"
            nested_directory = root / "nested"
            nested_directory.mkdir()
            nested_media_path = nested_directory / "video.mp4"

            media_path.touch()
            text_path.touch()
            nested_media_path.touch()

            found_paths = get_file_paths_in_directories(directory)

        self.assertCountEqual(
            found_paths,
            [str(media_path), str(nested_media_path)],
        )

    def test_directory_symlinks_are_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real_directory = root / "real"
            real_directory.mkdir()
            media_path = real_directory / "photo.jpg"
            media_path.touch()
            symlink_directory = root / "linked"

            try:
                symlink_directory.symlink_to(real_directory, target_is_directory=True)
            except OSError:
                self.skipTest("Directory symlinks are not available")

            found_paths = get_file_paths_in_directories(directory)

        self.assertEqual(len(found_paths), 1)
        self.assertTrue(
            Path(found_paths[0]).name == "photo.jpg"
        )


if __name__ == "__main__":
    unittest.main()
