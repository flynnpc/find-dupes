import argparse
import os


def existing_directory(directory: str) -> str:
    if not os.path.exists(directory):
        raise argparse.ArgumentTypeError(f"directory does not exist: {directory}")
    if not os.path.isdir(directory):
        raise argparse.ArgumentTypeError(f"path is not a directory: {directory}")
    return directory


def parse_args():
    parser = argparse.ArgumentParser(
        description="Find duplicate media, prune duplicate media, or organize media files."
    )
    parser.add_argument(
        "tool",
        choices=["find_dupes", "prune_media", "organize"],
        help="Operation to perform.",
    )
    parser.add_argument(
        "directory",
        type=existing_directory,
        help="Directory to scan for media files.",
    )
    parser.add_argument(
        "-t",
        "--target-directory",
        type=existing_directory,
        help="Destination directory for organize (required with organize).",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Print organize changes without moving or renaming files.",
    )

    args = parser.parse_args()

    if args.tool == "organize":
        if args.target_directory is None:
            parser.error("--target-directory is required with organize")
    elif args.target_directory is not None:
        parser.error("--target-directory is only valid with organize")
    if args.tool != "organize" and args.test:
        parser.error("--test is only valid with organize")

    return args
