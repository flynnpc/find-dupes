import os
import subprocess

from utils.error_handling import exiftool_organize_error

EXIFTOOL_TEST_CMD = "-testname<"
EXIFTOOL_DIRECTORY_CMD = "-filename<"

EXIFTOOL_TAGS = ["quicktime:createdate", "exif:datetimeoriginal"]

EXIFTOOL_DATE_FILENAME_FMT = "%Y-%m-%d_%H:%M:%S%%c.%%e"


EXIFTOOL_PARAMS = [
    "-r",  # Recursive
    "-d",  # Use date format
]


def rename_and_move_media_files(directory: str, target_path: str, test=False):
    """
    needs description

    Args:
        target_path (str:):
        file_paths_to_process list(str):

    Returns:
        None
    """

    output_path = os.path.join(target_path, f"%Y/%m/{EXIFTOOL_DATE_FILENAME_FMT}")

    if test:
        tag_command: list[str] = [f"{EXIFTOOL_TEST_CMD}{tag}" for tag in EXIFTOOL_TAGS]

    else:
        tag_command: list[str] = [
            f"{EXIFTOOL_DIRECTORY_CMD}{tag}" for tag in EXIFTOOL_TAGS
        ]

    # for dir in file_paths_to_process:
    # exiftool_result = subprocess.run(["exiftool", *EXIFTOOL_PARAMS, output_path, *tag_command, dir], capture_output=True, text=True)
    exiftool_result = subprocess.run(
        ["exiftool", *EXIFTOOL_PARAMS, output_path, *tag_command, directory],
        capture_output=True,
        text=True,
    )

    if exiftool_result.stderr:
        exiftool_organize_error(directory, exiftool_result)
