import fnmatch
from typing import Dict, List

from common.path.tools import absolute_path_of, name_of
from domain.device.system.file_system.file_system import FileSystem


class VirtualFileSystem(FileSystem):
    def __init__(self) -> None:
        self.__paths: Dict[str, str] = {}

    def copy(self, from_: str, to: str) -> None:
        from_ = absolute_path_of(from_)
        to = absolute_path_of(to)
        self.__paths = {**self.__paths, to: self.__paths[from_]}

    def delete(self, path: str) -> None:
        path = absolute_path_of(path)
        if path not in self.__paths:
            raise FileNotFoundError(f"path: {path} not found")
        self.__paths = {path_: content for path_, content in self.__paths.items() if path_ != path}

    def path_exists(self, path: str) -> bool:
        path = absolute_path_of(path)
        return path in self.__paths

    def list(self, path: str, pattern: str) -> List[str]:
        path_matching = fnmatch.filter(list(self.__paths.keys()), path+pattern)
        path_matching[:] = [name_of(file) for file in path_matching]
        return path_matching

    def read(self, path: str) -> str:
        path = absolute_path_of(path)
        if path not in self.__paths:
            raise FileNotFoundError(f"path: {path} not found")
        return self.__paths[path]

    def write(self, path: str, content: str) -> None:
        if "\0" in path:
            raise Exception("embedded null byte")
        path = absolute_path_of(path)
        self.__paths = {**self.__paths, path: content}

    def zip_into(self, from_: str, to_zipped: str) -> None:
        from_ = absolute_path_of(from_)
        to_zipped = absolute_path_of(to_zipped)
        if from_ not in self.__paths:
            raise FileNotFoundError(f"source path: {from_} not found")
        self.__paths = {**self.__paths, to_zipped: f"ZIP {self.read(from_)}"}

    def zip_files_into(self, file_paths: List[str], to_zipped: str) -> None:
        paths = ",".join(file_paths)
        self.__paths = {**self.__paths, to_zipped: f"ZIP {paths}"}
