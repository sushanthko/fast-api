"""
App utility functions
"""
import logging
import os
import shutil
import sys
import time
from pathlib import Path

from src.constants import STATIC_BASE_URL
from src.models import Source


def get_file_name(filepath: str) -> str:
    return Path(filepath).stem


def get_file_extension(filepath: str) -> str:
    return Path(filepath).suffix


def build_path_string(*args) -> str:
    return str(Path(*args))


def create_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def cleanstr(s: str) -> str:
    """
    Trims the string and replaces spaces with underscores, convenient for directory names
    :param s:
    :return: cleaned string
    """
    return s.strip().replace(' ', '_')


def build_source(path: str, file: str, parts_index: int = 2) -> Source:
    """
    Creates the path using its filesystem path by removing the root directory
    :param file:
    :param parts_index:
    :param path:
    :return: image url
    """
    return Source(url=build_url(path, parts_index), file=file, path=path, title=file)


def build_url(path_string: str, parts_index: int = 2) -> str:
    return f"{STATIC_BASE_URL}/{build_path_string(*Path(path_string).parts[parts_index:])}?{get_current_milliseconds_string()}"


def build_new_file_path(file_name: str, *args) -> str:
    dir_path = build_path_string(*args)

    create_dir(dir_path)

    return build_path_string(dir_path, file_name)


def setup_logger(logger: logging.Logger, log_level=logging.DEBUG) -> logging.Logger:
    logger.setLevel(log_level)

    stream_handler = logging.StreamHandler(sys.stdout)

    log_formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s', '%Y-%m-%d %H:%M:%S')

    stream_handler.setFormatter(log_formatter)

    logger.addHandler(stream_handler)

    return logger


def list_files_in_dir(directory_path: str) -> list[str]:
    return [file_path.name for file_path in get_directory_contents(directory_path)]


def is_valid_input_file(file_path: str) -> bool:
    return Path(file_path).is_file() and get_file_extension(file_path) in ['.jpg', '.jpeg', '.png', '.gif']


def delete_file(file_path: str):
    return Path(file_path).unlink()


def current_milliseconds() -> int:
    return round(time.time() * 1000)


def get_current_milliseconds_string() -> str:
    return str(current_milliseconds())


def delete_directory(directory_path: str) -> None:
    shutil.rmtree(directory_path)


def is_debug_mode() -> bool:
    return int(os.getenv('DEBUG', 0)) == 1


def is_directory(directory_path: str) -> bool:
    return Path(directory_path).is_dir()


def get_directory_contents(directory_path: str) -> list[Path]:
    return [f for f in Path(directory_path).iterdir()]


def list_inner_directories(directory_path: str) -> list[str]:
    return [f.stem for f in get_directory_contents(directory_path) if f.is_dir()]
