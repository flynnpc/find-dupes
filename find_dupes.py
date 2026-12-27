#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys

from utils.argument_parser import parse_args
from utils.app_paths import get_default_output_directory
from utils.error_handling import LOGGER, configure_logging
from utils.get_file_paths_in_directories import get_file_paths_in_directories
from utils.hash_helpers import get_media_hashes
from utils.organizer_helpers import rename_and_move_media_files
from utils.pruning import prune_media_paths


def main():
    args = parse_args()
    output_directory = (
        args.output if args.output is not None else get_default_output_directory()
    )
    try:
        log_path = configure_logging(output_directory)
    except OSError as error:
        print(
            f"Could not create output directory or log file: {error}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    print(f"Log file: {log_path}")

    tool_name = args.tool
    directory_to_check = args.directory

    if tool_name == "find_dupes" or tool_name == "prune_media":
        files_to_process = get_file_paths_in_directories(directory_to_check)
        hash_result = get_media_hashes(files_to_process)
        media_hashes = hash_result.media_hashes

        for hashing_error in hash_result.errors:
            error_message = (
                f"Could not hash {hashing_error.file_path}: "
                f"{hashing_error.reason}"
            )
            print(error_message, file=sys.stderr)
            LOGGER.error("%s", error_message)

    if tool_name == "find_dupes":
        report_path = output_directory / "image_hashes.txt"
        try:
            with report_path.open("w", encoding="utf-8") as hash_text:
                for media_hash, duplicate_paths in media_hashes.items():
                    if len(duplicate_paths) > 1:
                        hash_text.write(f"{media_hash}:\n")
                        for image_path in duplicate_paths:
                            hash_text.write(f"  {image_path}\n")
                        hash_text.write("\n")
        except OSError as error:
            print(f"Could not write report {report_path}: {error}", file=sys.stderr)
            raise SystemExit(1)

    if tool_name == "prune_media":
        pruning_result = prune_media_paths(
            media_hashes,
            dry_run=args.test,
            file_content_hashes=hash_result.file_content_hashes,
            file_sizes=hash_result.file_sizes,
        )

        for kept_path in pruning_result.kept_paths:
            print(f"Keeping: {kept_path}")
            LOGGER.info("Keeping duplicate-file original: %s", kept_path)

        for proposed_path in pruning_result.proposed_paths:
            print(f"Would trash: {proposed_path}")
            LOGGER.info("Would trash duplicate file: %s", proposed_path)

        for trashed_path in pruning_result.trashed_paths:
            print(f"Trashed: {trashed_path}")
            LOGGER.info("Trashed duplicate file: %s", trashed_path)

        for pruning_error in pruning_result.errors:
            error_message = (
                f"Could not prune {pruning_error.file_path}: "
                f"{pruning_error.reason}"
            )
            print(error_message, file=sys.stderr)
            LOGGER.error("%s", error_message)
        if pruning_result.errors:
            raise SystemExit(1)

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
