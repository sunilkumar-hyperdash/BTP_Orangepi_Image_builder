import sys
import fnmatch
import os
import zipfile
from pathlib import Path
from shutil import copyfile
from typing import List

from domain.device.system.file_system.file_system import FileSystem


def sync(func):
    def decorator(*args, **kwargs):
        value = func(*args, **kwargs)
        if sys.platform != "win32":
            os.sync()
        return value
    return decorator


class OsFileSystem(FileSystem):

    @sync
    def copy(self, from_: str, to: str) -> None:
        copyfile(src=from_, dst=to)

    @sync
    def delete(self, path: str) -> None:
        if self.path_exists(path):
            os.remove(path)

    def path_exists(self, path: str) -> bool:
        return Path(path).exists()

    def list(self, path: str, pattern: str) -> List[str]:
        return fnmatch.filter(os.listdir(path), pattern)

    def read(self, path: str) -> str:
        with open(path, "r") as file:
            return file.read()

    @sync
    def write(self, path: str, content: str) -> None:
        with open(path, "w+") as file:
            file.write(content)

    @sync
    def zip_into(self, from_: str, to_zipped: str) -> None:
        with zipfile.ZipFile(to_zipped, mode="w") as file:
            file.write(filename=from_, arcname=os.path.basename(from_),
                       compress_type=zipfile.ZIP_DEFLATED,
                       compresslevel=9)

    @sync
    def zip_files_into(self, file_paths: List[str], to_zipped: str) -> None:
        with zipfile.ZipFile(to_zipped, mode="w") as file:
            for from_ in file_paths:
                file.write(filename=from_, arcname=os.path.basename(from_),
                           compress_type=zipfile.ZIP_DEFLATED,
                           compresslevel=9)
