#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys

from utils.argument_parser import parse_args
from utils.get_file_paths_in_directories import get_file_paths_in_directories
from utils.hash_helpers import get_media_hashes
from utils.organizer_helpers import rename_and_move_media_files


def main():
    args = parse_args()

    tool_name = args.tool
    directory_to_check = args.directory

    if tool_name == "find_dupes" or tool_name == "prune_media":
        files_to_process = get_file_paths_in_directories(directory_to_check)
        hash_result = get_media_hashes(files_to_process)
        media_hashes = hash_result.media_hashes

        for hashing_error in hash_result.errors:
            print(
                f"Could not hash {hashing_error.file_path}: {hashing_error.reason}",
                file=sys.stderr,
            )

    if tool_name == "find_dupes":
        with open("image_hashes.txt", "w") as hash_text:
            for hash in media_hashes:
                if len(media_hashes[hash]) > 1:
                    hash_text.write(f"{hash}:\n")
                    for image_path in media_hashes[hash]:
                        hash_text.write(f"  {image_path}\n")
                    hash_text.write("\n")

    if tool_name == "prune_media":
        print("Feature not yet available")
        # pruned_paths = prune_media_paths(media_hashes)
        # if not pruned_paths:
        #     return

    if tool_name == "organize":
        organize_result = rename_and_move_media_files(
            directory_to_check,
            args.target_directory,
            args.test,
        )
        if organize_result.stderr:
            print(organize_result.stderr, file=sys.stderr)
        if not organize_result.success:
            print(organize_result.message, file=sys.stderr)
            raise SystemExit(1)


if __name__ == "__main__":
    main()
