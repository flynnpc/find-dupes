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
