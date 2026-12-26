import os
import platform
from pathlib import Path


APPLICATION_NAME = "find-dupes"


def get_default_output_directory() -> Path:
    system = platform.system()
    home_directory = Path.home()

    if system == "Darwin":
        return home_directory / "Library" / "Logs" / APPLICATION_NAME

    if system == "Windows":
        base_directory = os.environ.get("LOCALAPPDATA")
        if base_directory:
            return Path(base_directory).expanduser() / APPLICATION_NAME / "Logs"
        return home_directory / "AppData" / "Local" / APPLICATION_NAME / "Logs"

    state_directory = os.environ.get("XDG_STATE_HOME")
    if state_directory:
        base_directory = Path(state_directory).expanduser()
    else:
        base_directory = home_directory / ".local" / "state"
    return base_directory / APPLICATION_NAME
