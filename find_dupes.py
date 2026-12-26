#!/usr/bin/env python3
# -*- coding: utf-8 -*-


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
        media_hashes = get_media_hashes(files_to_process)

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
        rename_and_move_media_files(
            directory_to_check,
            args.target_directory,
            args.test,
        )


if __name__ == "__main__":
    main()
