import logging
from pathlib import Path
from subprocess import CompletedProcess
import sys


LOGGER = logging.getLogger("find_dupes")


def configure_logging(output_directory: Path) -> Path:
    output_directory.mkdir(parents=True, exist_ok=True)
    log_path = output_directory / "find-dupes.log"

    LOGGER.setLevel(logging.INFO)
    LOGGER.propagate = False

    if not any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename) == log_path
        for handler in LOGGER.handlers
    ):
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(name)s %(message)s"
            )
        )
        LOGGER.addHandler(file_handler)

    if not any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in LOGGER.handlers
    ):
        stderr_handler = logging.StreamHandler(sys.stderr)
        stderr_handler.setLevel(logging.WARNING)
        stderr_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        LOGGER.addHandler(stderr_handler)

    return log_path


def path_to_remove_does_not_exist(file_path: str, error: FileNotFoundError):
    LOGGER.error("FileNotFoundError: %s - %s", file_path, error)


def path_to_remove_is_directory(file_path: str, error: OSError):
    LOGGER.error("OSError: %s - %s", file_path, error)


def path_to_remove_general_error(file_path: str, error: Exception):
    LOGGER.error("Error: %s", error)


def no_directories_to_check():
    LOGGER.error("No directories provided to check")


def directory_does_not_exist(dir_path: str):
    LOGGER.error("Directory does not exist: %s", dir_path)


def directory_to_keep_out_of_range(directories: list[str], dir_to_keep_index: int):
    LOGGER.error(
        "Invalid directory to keep (%s: %s); directory to keep must be within "
        "those selected",
        directories[dir_to_keep_index],
        dir_to_keep_index,
    )


def path_is_not_file(file_path: str):
    LOGGER.error("%s is not a file", file_path)


def exiftool_organize_error(
    dir: str,
    result: CompletedProcess[str] | None = None,
    message: str = "",
):
    LOGGER.error("Failed to organize directory: %s", dir)
    if message:
        LOGGER.error("%s", message)
    if result is not None:
        LOGGER.error("Return code: %s", result.returncode)
        if result.stdout:
            LOGGER.error("ExifTool stdout: %s", result.stdout.rstrip())
        if result.stderr:
            LOGGER.error("ExifTool stderr: %s", result.stderr.rstrip())


def exiftool_organize_warning(dir: str, result: CompletedProcess[str]):
    LOGGER.warning("Warnings while organizing directory: %s", dir)
    LOGGER.warning("Return code: %s", result.returncode)
    if result.stderr:
        LOGGER.warning("ExifTool stderr: %s", result.stderr.rstrip())
