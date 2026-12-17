from abc import ABC, abstractmethod
from typing import List


class FileSystem(ABC):

    @abstractmethod
    def path_exists(self, path: str) -> bool:
        pass

    @abstractmethod
    def list(self, path: str, pattern: str) -> List[str]:
        pass

    @abstractmethod
    def read(self, path: str) -> str:
        pass

    @abstractmethod
    def write(self, path: str, content: str) -> None:
        pass

    @abstractmethod
    def delete(self, path: str) -> None:
        pass

    @abstractmethod
    def copy(self, from_: str, to: str) -> None:
        pass

    @abstractmethod
    def zip_into(self, from_: str, to_zipped: str) -> None:
        pass

    @abstractmethod
    def zip_files_into(self, file_paths: List[str], to_zipped: str) -> None:
        pass
