import os
import sys

from constants import MEDIA_FILE_TYPES


def get_file_paths_in_directories(directory: str) -> list[str]:
    file_paths_to_process: list[str] = []
    visited_directories: set[str] = set()

    def report_walk_error(error: OSError) -> None:
        print(
            f"Could not traverse directory: {error}",
            file=sys.stderr,
        )

    for root, directory_names, files in os.walk(
        directory,
        topdown=True,
        onerror=report_walk_error,
        followlinks=False,
    ):
        resolved_root = os.path.realpath(root)
        if resolved_root in visited_directories:
            directory_names.clear()
            continue
        visited_directories.add(resolved_root)

        directory_names[:] = [
            directory_name
            for directory_name in directory_names
            if not os.path.islink(os.path.join(root, directory_name))
            and os.path.realpath(os.path.join(root, directory_name))
            not in visited_directories
        ]

        file_paths_to_process.extend(
            os.path.join(root, file_name)
            for file_name in files
            if not os.path.islink(os.path.join(root, file_name))
            and file_name.lower().endswith(MEDIA_FILE_TYPES)
        )

    return file_paths_to_process
