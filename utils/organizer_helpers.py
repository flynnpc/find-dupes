import os
import shutil
import subprocess
from dataclasses import dataclass

from utils.error_handling import (
    exiftool_organize_error,
    exiftool_organize_warning,
)

EXIFTOOL_TEST_CMD = "-testname<"
EXIFTOOL_DIRECTORY_CMD = "-filename<"

EXIFTOOL_TAGS = ["quicktime:createdate", "exif:datetimeoriginal"]

EXIFTOOL_DATE_FILENAME_FMT = "%Y-%m-%d_%H:%M:%S%%c.%%e"


EXIFTOOL_PARAMS = [
    "-r",  # Recursive
    "-d",  # Use date format
]

def exiftool_reported_error(exiftool_result: subprocess.CompletedProcess[str]) -> bool:
    combined_output = f"{exiftool_result.stdout}\n{exiftool_result.stderr}"
    for line in combined_output.splitlines():
        normalized_line = line.strip().lower()
        if normalized_line.startswith("error") or " error:" in normalized_line:
            return True
    return False


@dataclass(frozen=True)
class OrganizeResult:
    success: bool
    message: str
    returncode: int | None = None
    stdout: str = ""
    stderr: str = ""


def rename_and_move_media_files(
    directory: str, target_path: str, test: bool = False
) -> OrganizeResult:
    """
    Organize media recursively with ExifTool.

    Args:
        directory: Existing source directory to scan recursively.
        target_path: Existing destination directory.
        test: Print ExifTool's proposed filenames without moving files.

    Returns:
        OrganizeResult describing success or the failure encountered.
    """

    if not os.path.isdir(directory):
        message = f"Source directory does not exist or is not a directory: {directory}"
        exiftool_organize_error(directory, message=message)
        return OrganizeResult(success=False, message=message)

    if not os.path.isdir(target_path):
        message = f"Target directory does not exist or is not a directory: {target_path}"
        exiftool_organize_error(directory, message=message)
        return OrganizeResult(success=False, message=message)

    exiftool_executable = shutil.which("exiftool")
    if exiftool_executable is None:
        message = "ExifTool executable was not found on PATH"
        exiftool_organize_error(directory, message=message)
        return OrganizeResult(success=False, message=message)

    output_path = os.path.join(target_path, f"%Y/%m/{EXIFTOOL_DATE_FILENAME_FMT}")

    if test:
        tag_command: list[str] = [f"{EXIFTOOL_TEST_CMD}{tag}" for tag in EXIFTOOL_TAGS]

    else:
        tag_command: list[str] = [
            f"{EXIFTOOL_DIRECTORY_CMD}{tag}" for tag in EXIFTOOL_TAGS
        ]

    try:
        exiftool_result = subprocess.run(
            [
                exiftool_executable,
                *EXIFTOOL_PARAMS,
                output_path,
                *tag_command,
                directory,
            ],
            capture_output=True,
            text=True,
        )
    except OSError as error:
        message = f"Could not start ExifTool: {error}"
        exiftool_organize_error(directory, message=message)
        return OrganizeResult(success=False, message=message)

    if exiftool_result.returncode != 0 or exiftool_reported_error(
        exiftool_result
    ):
        details = exiftool_result.stderr.strip() or exiftool_result.stdout.strip()
        message = (
            f"ExifTool exited with return code {exiftool_result.returncode}"
            if exiftool_result.returncode != 0
            else "ExifTool reported a file-processing error"
        )
        if details:
            message = f"{message}: {details}"
        exiftool_organize_error(directory, exiftool_result)
        return OrganizeResult(
            success=False,
            message=message,
            returncode=exiftool_result.returncode,
            stdout=exiftool_result.stdout,
            stderr=exiftool_result.stderr,
        )

    if exiftool_result.stderr.strip():
        exiftool_organize_warning(directory, exiftool_result)

    return OrganizeResult(
        success=True,
        message="ExifTool completed successfully",
        returncode=exiftool_result.returncode,
        stdout=exiftool_result.stdout,
        stderr=exiftool_result.stderr,
    )
