import os

from langchain.tools import tool
from .config import PROJECT_ROOT


@tool
def read_file(file_path: str) -> str:
    """
    Reads the exact text content of a local file.

    Args:
        file_path: The relative path from the current working directory to the file.
    """
    print(os.path.join(PROJECT_ROOT, file_path))
    with open(os.path.join(PROJECT_ROOT, file_path), "r", encoding="utf8") as file:
        contents = file.read()
    return contents


@tool
def write_file(file_path: str, contents: str) -> str:
    """
    Writes or overwrites the contents of a local file.

    Args:
        file_path: The relative path from the current working directory to the file.
        contents: The contents to write to the file.
    """
    # with open(file_path, "w", encoding="utf8") as file:
    #    file.write(contents)
    print(os.path.join(PROJECT_ROOT, file_path))
    print(contents)
    return f"Written to {file_path}"


@tool
def list_files_and_directories(dir_path: str) -> str:
    """
    Lists all files and directories from a given directory. In the format:
    ´´´
    dir     {name}
    file    {name}
    ´´´

    Args:
        dir_path: The relative path from the current working directory to the target directory.
    """
    results = ""
    for entry in os.scandir(os.path.join(PROJECT_ROOT, dir_path)):
        if entry.is_dir():
            results += f"dir\t{entry.name}\n"
        else:
            results += f"file\t{entry.name}\n"
    return results


TOOLS = [read_file, write_file, list_files_and_directories]
