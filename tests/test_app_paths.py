import os
import tempfile
import unittest
from unittest.mock import patch

from utils.app_paths import get_default_output_directory


class ApplicationPathsTests(unittest.TestCase):
    def test_linux_output_path_uses_xdg_state_home(self):
        with tempfile.TemporaryDirectory() as state_directory:
            with patch("utils.app_paths.platform.system", return_value="Linux"):
                with patch.dict(
                    os.environ,
                    {"XDG_STATE_HOME": state_directory},
                    clear=False,
                ):
                    output_directory = get_default_output_directory()

        self.assertEqual(
            str(output_directory),
            os.path.join(state_directory, "find-dupes"),
        )

    def test_macos_output_path_uses_library_logs(self):
        with patch("utils.app_paths.platform.system", return_value="Darwin"):
            with patch("utils.app_paths.Path.home", return_value=__import__("pathlib").Path("/Users/test")):
                output_directory = get_default_output_directory()

        self.assertEqual(
            str(output_directory),
            "/Users/test/Library/Logs/find-dupes",
        )

    def test_windows_output_path_uses_local_appdata(self):
        with patch("utils.app_paths.platform.system", return_value="Windows"):
            with patch.dict(
                os.environ,
                {"LOCALAPPDATA": r"C:\Users\test\AppData\Local"},
                clear=False,
            ):
                output_directory = get_default_output_directory()

        self.assertIn("find-dupes", str(output_directory))


if __name__ == "__main__":
    unittest.main()
