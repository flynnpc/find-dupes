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
    file_content_hashes: dict[str, str] = field(default_factory=dict)
    file_sizes: dict[str, int] = field(default_factory=dict)
    errors: list[HashingError] = field(default_factory=list)


def calculate_sha256(file_path: str, expected_size: int | None = None) -> str:
    """Hash a file in 1 MiB chunks and optionally verify its size."""
    with open(file_path, "rb") as file:
        if expected_size is not None:
            opened_file_size = os.fstat(file.fileno()).st_size
            if opened_file_size != expected_size:
                raise OSError("file changed size while hashes were being collected")

        hasher = hashlib.sha256()
        while chunk := file.read(1024 * 1024):
            hasher.update(chunk)

    return hasher.hexdigest()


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
                image_hash = calculate_sha256(file_path, expected_size=file_size)
            except OSError as error:
                result.errors.append(HashingError(file_path, str(error)))
                continue

            if image_hash in result.media_hashes:
                result.media_hashes[image_hash].append(file_path)
            else:
                result.media_hashes[image_hash] = [file_path]
            result.file_content_hashes[file_path] = image_hash
            result.file_sizes[file_path] = file_size

    return result
