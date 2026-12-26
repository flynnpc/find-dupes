import hashlib
import os
from dataclasses import dataclass, field

from constants import MEDIA_FILE_TYPES


@dataclass(frozen=True)
class HashingError:
    file_path: str
    reason: str


@dataclass
class MediaHashResult:
    media_hashes: dict[str, list[str]] = field(default_factory=dict)
    errors: list[HashingError] = field(default_factory=list)


def get_media_hashes(
    file_paths: list[str],
    existing_media_hashes: dict[str, list[str]] | None = None,
) -> MediaHashResult:
    """
    Traverse a list of file paths and build a dictionary of image file hashes and their corresponding paths.

    Args:
    file_paths list[str]: List of file paths to build media hashes.
    existing_media_hashes: Optional existing hash groups to extend.

    Returns:
    A MediaHashResult containing hash groups and file I/O errors.
    """

    media_hashes = (
        existing_media_hashes if existing_media_hashes is not None else {}
    )
    result = MediaHashResult(media_hashes=media_hashes)
    paths_by_size: dict[int, list[str]] = {}

    for file_path in file_paths:
        if not file_path.lower().endswith(MEDIA_FILE_TYPES):
            continue

        try:
            file_size = os.path.getsize(file_path)
        except OSError as error:
            result.errors.append(HashingError(file_path, str(error)))
            continue

        paths_by_size.setdefault(file_size, []).append(file_path)

    for file_size, matching_size_paths in paths_by_size.items():
        if len(matching_size_paths) < 2:
            continue

        for file_path in matching_size_paths:
            try:
                with open(file_path, "rb") as file:
                    opened_file_size = os.fstat(file.fileno()).st_size
                    if opened_file_size != file_size:
                        result.errors.append(
                            HashingError(
                                file_path,
                                "file changed size while hashes were being collected",
                            )
                        )
                        continue

                    hasher = hashlib.sha256()
                    while chunk := file.read(1024 * 1024):
                        hasher.update(chunk)
            except OSError as error:
                result.errors.append(HashingError(file_path, str(error)))
                continue

            image_hash = hasher.hexdigest()

            if image_hash in result.media_hashes:
                result.media_hashes[image_hash].append(file_path)
            else:
                result.media_hashes[image_hash] = [file_path]

    return result
