import subprocess
import tempfile
import unittest
from unittest.mock import patch

from utils.organizer_helpers import rename_and_move_media_files


class OrganizerHelpersTests(unittest.TestCase):
    def test_missing_source_directory_is_reported(self):
        with patch("utils.organizer_helpers.exiftool_organize_error"):
            result = rename_and_move_media_files(
                "/missing/source", "/missing/target"
            )

        self.assertFalse(result.success)
        self.assertIn("Source directory", result.message)

    def test_missing_target_directory_is_reported(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with patch("utils.organizer_helpers.exiftool_organize_error"):
                result = rename_and_move_media_files(
                    source_directory, "/missing/target"
                )

        self.assertFalse(result.success)
        self.assertIn("Target directory", result.message)

    def test_missing_exiftool_is_reported(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                with patch("utils.organizer_helpers.shutil.which", return_value=None):
                    with patch("utils.organizer_helpers.exiftool_organize_error"):
                        result = rename_and_move_media_files(
                            source_directory, target_directory
                        )

        self.assertFalse(result.success)
        self.assertIn("not found", result.message)

    def test_nonzero_exiftool_returncode_is_reported(self):
        completed_process = subprocess.CompletedProcess(
            args=["exiftool"],
            returncode=1,
            stdout="",
            stderr="partial metadata failure",
        )
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                with patch(
                    "utils.organizer_helpers.shutil.which",
                    return_value="/usr/bin/exiftool",
                ):
                    with patch(
                        "utils.organizer_helpers.subprocess.run",
                        return_value=completed_process,
                    ):
                        with patch("utils.organizer_helpers.exiftool_organize_error"):
                            result = rename_and_move_media_files(
                                source_directory, target_directory
                            )

        self.assertFalse(result.success)
        self.assertEqual(result.returncode, 1)
        self.assertIn("partial metadata failure", result.message)

    def test_exiftool_start_failure_is_reported(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                with patch(
                    "utils.organizer_helpers.shutil.which",
                    return_value="/usr/bin/exiftool",
                ):
                    with patch(
                        "utils.organizer_helpers.subprocess.run",
                        side_effect=OSError("cannot execute"),
                    ):
                        with patch("utils.organizer_helpers.exiftool_organize_error"):
                            result = rename_and_move_media_files(
                                source_directory, target_directory
                            )

        self.assertFalse(result.success)
        self.assertIn("Could not start ExifTool", result.message)

    def test_successful_exiftool_run(self):
        completed_process = subprocess.CompletedProcess(
            args=["exiftool"],
            returncode=0,
            stdout="organized",
            stderr="",
        )
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                with patch(
                    "utils.organizer_helpers.shutil.which",
                    return_value="/usr/bin/exiftool",
                ):
                    with patch(
                        "utils.organizer_helpers.subprocess.run",
                        return_value=completed_process,
                    ) as run_exiftool:
                        with patch("utils.organizer_helpers.exiftool_organize_error"):
                            result = rename_and_move_media_files(
                                source_directory, target_directory, test=True
                            )

        self.assertTrue(result.success)
        self.assertEqual(result.returncode, 0)
        command = run_exiftool.call_args.args[0]
        self.assertIn("-testname<quicktime:createdate", command)
        self.assertIn("-testname<exif:datetimeoriginal", command)

    def test_exiftool_error_text_with_zero_returncode_is_reported(self):
        completed_process = subprocess.CompletedProcess(
            args=["exiftool"],
            returncode=0,
            stdout="",
            stderr="Error: File not found",
        )
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                with patch(
                    "utils.organizer_helpers.shutil.which",
                    return_value="/usr/bin/exiftool",
                ):
                    with patch(
                        "utils.organizer_helpers.subprocess.run",
                        return_value=completed_process,
                    ):
                        with patch("utils.organizer_helpers.exiftool_organize_error"):
                            result = rename_and_move_media_files(
                                source_directory, target_directory
                            )

        self.assertFalse(result.success)


if __name__ == "__main__":
    unittest.main()
