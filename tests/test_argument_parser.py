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


if __name__ == "__main__":
    unittest.main()
