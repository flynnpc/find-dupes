import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from utils.argument_parser import parse_args


class ArgumentParserTests(unittest.TestCase):
    def test_organize_requires_a_mode(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                argv = [
                    "find_dupes.py",
                    "organize",
                    source_directory,
                    "--target-directory",
                    target_directory,
                ]
                with patch("sys.argv", argv):
                    with self.assertRaises(SystemExit) as raised:
                        parse_args()

        self.assertEqual(raised.exception.code, 2)

    def test_test_and_move_are_mutually_exclusive(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                argv = [
                    "find_dupes.py",
                    "organize",
                    source_directory,
                    "--target-directory",
                    target_directory,
                    "--test",
                    "--move",
                ]
                with patch("sys.argv", argv):
                    with self.assertRaises(SystemExit) as raised:
                        parse_args()

        self.assertEqual(raised.exception.code, 2)

    def test_equal_directory_paths_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            argv = [
                "find_dupes.py",
                "organize",
                directory,
                "--target-directory",
                directory,
                "--test",
            ]
            with patch("sys.argv", argv):
                with self.assertRaises(SystemExit) as raised:
                    parse_args()

        self.assertEqual(raised.exception.code, 2)

    def test_valid_move_mode_parses(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as target_directory:
                argv = [
                    "find_dupes.py",
                    "organize",
                    source_directory,
                    "--target-directory",
                    target_directory,
                    "--move",
                ]
                with patch("sys.argv", argv):
                    args = parse_args()

        self.assertFalse(args.test)
        self.assertTrue(args.move)

    def test_prune_requires_test_or_trash(self):
        with tempfile.TemporaryDirectory() as source_directory:
            argv = [
                "find_dupes.py",
                "prune_media",
                source_directory,
            ]
            with patch("sys.argv", argv):
                with self.assertRaises(SystemExit) as raised:
                    parse_args()

        self.assertEqual(raised.exception.code, 2)

    def test_valid_prune_trash_mode_parses(self):
        with tempfile.TemporaryDirectory() as source_directory:
            argv = [
                "find_dupes.py",
                "prune_media",
                source_directory,
                "--trash",
            ]
            with patch("sys.argv", argv):
                args = parse_args()

        self.assertFalse(args.test)
        self.assertTrue(args.trash)

    def test_output_directory_is_created_and_parsed(self):
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as parent_directory:
                output_directory = Path(parent_directory) / "reports"
                argv = [
                    "find_dupes.py",
                    "find_dupes",
                    source_directory,
                    "--output",
                    str(output_directory),
                ]
                with patch("sys.argv", argv):
                    args = parse_args()

                self.assertTrue(output_directory.is_dir())
                self.assertEqual(args.output, output_directory.resolve())


if __name__ == "__main__":
    unittest.main()
