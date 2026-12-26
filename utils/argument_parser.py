import argparse
import os
from pathlib import Path


def output_directory(directory: str) -> Path:
    path = Path(directory).expanduser().resolve()
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise argparse.ArgumentTypeError(
            f"could not create output directory {path}: {error}"
        ) from error
    if not path.is_dir():
        raise argparse.ArgumentTypeError(f"output path is not a directory: {path}")
    return path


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
    organize_mode = parser.add_mutually_exclusive_group()
    organize_mode.add_argument(
        "--test",
        action="store_true",
        help="Print organize changes without moving or renaming files.",
    )
    organize_mode.add_argument(
        "--move",
        action="store_true",
        help="Move and rename files in organize mode.",
    )
    organize_mode.add_argument(
        "--trash",
        action="store_true",
        help="Send duplicate files to trash in prune mode.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=output_directory,
        help="Directory for logs and reports (uses OS conventions by default).",
    )

    args = parser.parse_args()

    if args.tool == "organize":
        if args.target_directory is None:
            parser.error("--target-directory is required with organize")
        if not args.test and not args.move:
            parser.error("organize requires --test or --move")

        source_directory = os.path.realpath(args.directory)
        target_directory = os.path.realpath(args.target_directory)
        try:
            source_inside_target = os.path.commonpath(
                [source_directory, target_directory]
            ) == target_directory
            target_inside_source = os.path.commonpath(
                [source_directory, target_directory]
            ) == source_directory
        except ValueError:
            source_inside_target = False
            target_inside_source = False

        if source_inside_target or target_inside_source:
            parser.error(
                "organize source and target directories cannot overlap"
            )
    elif args.target_directory is not None:
        parser.error("--target-directory is only valid with organize")
    if args.tool == "prune_media":
        if not args.test and not args.trash:
            parser.error("prune_media requires --test or --trash")
        if args.move:
            parser.error("--move is only valid with organize")
    elif args.tool != "organize" and (args.test or args.trash):
        parser.error("--test and --trash are only valid with organize or prune_media")

    return args
