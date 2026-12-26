import os
from dataclasses import dataclass, field

from send2trash import send2trash
from utils.error_handling import LOGGER
from utils.hash_helpers import calculate_sha256


@dataclass(frozen=True)
class PruningError:
    file_path: str
    reason: str


@dataclass
class PruningResult:
    kept_paths: list[str] = field(default_factory=list)
    trashed_paths: list[str] = field(default_factory=list)
    proposed_paths: list[str] = field(default_factory=list)
    errors: list[PruningError] = field(default_factory=list)


def prune_media_paths(
    media_hashes: dict[str, list[str]], dry_run: bool = False
) -> PruningResult:
    """Keep the first duplicate and trash or preview the remaining copies."""

    result = PruningResult()

    for media_hash, duplicate_paths in media_hashes.items():
        if len(duplicate_paths) < 2:
            continue

        kept_path = duplicate_paths[0]
        if os.path.islink(kept_path) or not os.path.isfile(kept_path):
            result.errors.append(
                PruningError(kept_path, "kept file is missing or is a symbolic link")
            )
            continue

        try:
            kept_hash = calculate_sha256(kept_path)
        except OSError as error:
            result.errors.append(PruningError(kept_path, str(error)))
            continue

        if kept_hash != media_hash:
            result.errors.append(
                PruningError(
                    kept_path,
                    "file changed after duplicate detection",
                )
            )
            continue

        result.kept_paths.append(kept_path)

        for duplicate_path in duplicate_paths[1:]:
            if os.path.islink(duplicate_path) or not os.path.isfile(duplicate_path):
                result.errors.append(
                    PruningError(
                        duplicate_path,
                        "duplicate is missing or is a symbolic link",
                    )
                )
                continue

            try:
                duplicate_hash = calculate_sha256(duplicate_path)
            except OSError as error:
                result.errors.append(PruningError(duplicate_path, str(error)))
                continue

            if duplicate_hash != media_hash:
                result.errors.append(
                    PruningError(
                        duplicate_path,
                        "file changed after duplicate detection",
                    )
                )
                continue

            if dry_run:
                result.proposed_paths.append(duplicate_path)
                continue

            try:
                send2trash(duplicate_path)
            except OSError as error:
                result.errors.append(PruningError(duplicate_path, str(error)))
                LOGGER.error("Could not trash %s: %s", duplicate_path, error)
                continue

            if os.path.exists(duplicate_path):
                result.errors.append(
                    PruningError(
                        duplicate_path,
                        "send2trash completed but the file still exists",
                    )
                )
                continue

            result.trashed_paths.append(duplicate_path)

    return result
