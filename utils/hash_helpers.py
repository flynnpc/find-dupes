import hashlib
import os

from constants import MEDIA_FILE_TYPES
from utils.error_handling import path_is_not_file


def get_media_hashes(
    file_paths: list[str], media_hashes: dict[str, list[str]] | None = None
) -> dict[str, list[str]]:
    """
    Traverse a list of file paths and build a dictionary of image file hashes and their corresponding paths.

    Args:
    file_paths list[str]: List of file paths to build media hashes.
    image_hashes (dict[str, list[str]]): A dictionary to store file hashes and their corresponding paths.

    Returns:
    dict: Updated dictionary of file hashes and their corresponding paths.
    """

    if media_hashes is None:
        media_hashes = {}

    for file_path in file_paths:
        if os.path.isfile(file_path) and file_path.lower().endswith(MEDIA_FILE_TYPES):
            with open(file_path, "rb") as file:
                hasher = hashlib.md5()

                while chunk := file.read(1024 * 1024):  # 1 MiB chunks
                    hasher.update(chunk)

            image_hash = hasher.hexdigest()

            if image_hash in media_hashes:
                media_hashes[image_hash].append(file_path)
            else:
                media_hashes[image_hash] = [file_path]
        else:
            path_is_not_file(file_path)
    return media_hashes
