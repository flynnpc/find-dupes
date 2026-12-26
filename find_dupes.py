#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys

from utils.get_file_paths_in_directories import get_file_paths_in_directories
from utils.hash_helpers import get_media_hashes
from utils.organizer_helpers import rename_and_move_media_files
from utils.pruning import prune_media_paths
from utils.error_handling import check_inputs


def main():
    # directory_to_check = input(
    #     "Enter the directory path/s to check for duplicates. Separate by a comma: "
    # ).split(",")

    # files_to_process = get_file_paths_in_directories(directory_to_check)

    # media_hashes = build_media_hashes(files_to_process)

    # Accepted arguments for tools ['find_dupes', 'prune_media', 'organize']
    tool_name = sys.argv[1]

    # Path of directory to check
    directory_to_check = sys.argv[2]

    if not check_inputs(sys.argv[1:]):
        return

    if tool_name == "find_dupes" or tool_name == "prune_media":
        files_to_process = get_file_paths_in_directories(directory_to_check)
        media_hashes = get_media_hashes(files_to_process)

    if tool_name == "find_dupes":
        # media_hashes = build_media_hashes(directory_to_check)
        with open("image_hashes.txt", "w") as hash_text:
            for hash in media_hashes:
                if len(media_hashes[hash]) > 1:
                    hash_text.write(f"{hash}:\n")
                    for image_path in media_hashes[hash]:
                        hash_text.write(f"  {image_path}\n")
                    hash_text.write("\n")

    if tool_name == "prune_media":
        # media_hashes = build_media_hashes(directory_to_check)
        print("Feature not yet available")
        # pruned_paths = prune_media_paths(media_hashes)
        # if not pruned_paths:
        #     return

    if tool_name == "organize":
        target_directory = input("Enter the target directory path: ")
        test_input = input(
            "Create printout of changes before actually moving files? True/False "
        )
        test = test_input == "True"

        rename_and_move_media_files(directory_to_check, target_directory, test)


if __name__ == "__main__":
    main()
