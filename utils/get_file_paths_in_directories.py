import os

from utils.error_handling import path_is_not_file

def get_file_paths_in_directories(directories: list[str]) -> list[str]:
    file_paths_to_process = []

    directory_paths = {}
    for dir in directories:
        for root, _, files in os.walk(dir):
            directory_paths[root] = files

    for directory_root in directory_paths:
        paths = directory_paths[directory_root]
        file_paths = [os.path.join(directory_root, path) for path in paths]
        file_paths_to_process = [*file_paths_to_process, *file_paths]
        
    return file_paths_to_process
