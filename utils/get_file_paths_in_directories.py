import os

from utils.error_handling import path_is_not_file


def get_file_paths_in_directories(directory: str) -> list[str]:
    file_paths_to_process = []

    directory_paths = {}
    for root, _, files in os.walk(directory):
        directory_paths[root] = files

    for directory_root in directory_paths:
        paths = directory_paths[directory_root]
        file_paths = [os.path.join(directory_root, path) for path in paths]
        file_paths_to_process.extend(file_paths)

    return file_paths_to_process
