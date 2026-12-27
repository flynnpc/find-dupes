import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from utils.pruning import PruningError, PruningResult, prune_media_paths


class PruningTests(unittest.TestCase):
    def test_cached_hash_is_reused_without_rehashing(self):
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.jpg"
            second_path = Path(directory) / "second.jpg"
            content = b"identical media"
            first_path.write_bytes(content)
            second_path.write_bytes(content)

            import hashlib

            media_hash = hashlib.sha256(content).hexdigest()
            with patch(
                "utils.pruning.calculate_sha256",
            ) as calculate_sha256_mock:
                result = prune_media_paths(
                    {media_hash: [str(first_path), str(second_path)]},
                    dry_run=True,
                    file_content_hashes={
                        str(first_path): media_hash,
                        str(second_path): media_hash,
                    },
                    file_sizes={
                        str(first_path): len(content),
                        str(second_path): len(content),
                    },
                )

        calculate_sha256_mock.assert_not_called()
        self.assertEqual(result.kept_paths, [str(first_path)])
        self.assertEqual(result.proposed_paths, [str(second_path)])

    def test_pruning_results_are_logged(self):
        with tempfile.TemporaryDirectory() as output_directory:
            args = SimpleNamespace(
                tool="prune_media",
                directory="/media",
                output=Path(output_directory),
                test=True,
                target_directory=None,
                move=False,
                trash=False,
            )
            hash_result = SimpleNamespace(
                media_hashes={"hash": ["keep.jpg", "duplicate.jpg"]},
                errors=[],
                file_content_hashes={
                    "keep.jpg": "hash",
                    "duplicate.jpg": "hash",
                },
                file_sizes={
                    "keep.jpg": 10,
                    "duplicate.jpg": 10,
                },
            )
            pruning_result = PruningResult(
                kept_paths=["keep.jpg"],
                proposed_paths=["duplicate.jpg"],
                errors=[
                    PruningError("failed.jpg", "file changed after detection")
                ],
            )

            with patch("find_dupes.parse_args", return_value=args):
                with patch(
                    "find_dupes.get_default_output_directory",
                    return_value=Path(output_directory),
                ):
                    with patch(
                        "find_dupes.configure_logging",
                        return_value=Path(output_directory) / "find-dupes.log",
                    ):
                        with patch(
                            "find_dupes.get_file_paths_in_directories",
                            return_value=["keep.jpg", "duplicate.jpg"],
                        ):
                            with patch(
                                "find_dupes.get_media_hashes",
                                return_value=hash_result,
                            ):
                                with patch(
                                    "find_dupes.prune_media_paths",
                                    return_value=pruning_result,
                                ):
                                    with patch("find_dupes.LOGGER") as logger:
                                        with self.assertRaises(SystemExit) as raised:
                                            from find_dupes import main

                                            main()

        self.assertEqual(raised.exception.code, 1)
        logger.info.assert_any_call(
            "Keeping duplicate-file original: %s",
            "keep.jpg",
        )
        logger.info.assert_any_call(
            "Would trash duplicate file: %s",
            "duplicate.jpg",
        )
        logger.error.assert_called_once_with(
            "%s",
            "Could not prune failed.jpg: file changed after detection",
        )

    def test_dry_run_keeps_first_and_proposes_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.jpg"
            second_path = Path(directory) / "second.jpg"
            content = b"identical media"
            first_path.write_bytes(content)
            second_path.write_bytes(content)

            import hashlib

            media_hash = hashlib.sha256(content).hexdigest()
            result = prune_media_paths(
                {media_hash: [str(first_path), str(second_path)]},
                dry_run=True,
            )

        self.assertEqual(result.kept_paths, [str(first_path)])
        self.assertEqual(result.proposed_paths, [str(second_path)])
        self.assertEqual(result.trashed_paths, [])

    def test_trash_uses_send2trash_and_keeps_first(self):
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.jpg"
            second_path = Path(directory) / "second.jpg"
            content = b"identical media"
            first_path.write_bytes(content)
            second_path.write_bytes(content)

            import hashlib

            media_hash = hashlib.sha256(content).hexdigest()
            def fake_send2trash(path):
                Path(path).unlink()

            with patch(
                "utils.pruning.send2trash",
                side_effect=fake_send2trash,
            ):
                result = prune_media_paths(
                    {media_hash: [str(first_path), str(second_path)]}
                )

            self.assertTrue(first_path.exists())
            self.assertFalse(second_path.exists())
            self.assertEqual(result.kept_paths, [str(first_path)])
            self.assertEqual(result.trashed_paths, [str(second_path)])
            self.assertEqual(result.errors, [])

    def test_changed_duplicate_is_not_trashed(self):
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.jpg"
            second_path = Path(directory) / "second.jpg"
            first_path.write_bytes(b"same")
            second_path.write_bytes(b"changed")

            import hashlib

            media_hash = hashlib.sha256(b"same").hexdigest()
            with patch("utils.pruning.send2trash") as send2trash_mock:
                result = prune_media_paths(
                    {media_hash: [str(first_path), str(second_path)]}
                )

            send2trash_mock.assert_not_called()
            self.assertTrue(second_path.exists())
            self.assertEqual(len(result.errors), 1)


if __name__ == "__main__":
    unittest.main()
