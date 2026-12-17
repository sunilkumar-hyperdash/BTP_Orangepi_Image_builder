from dataclasses import dataclass
from typing import List

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ZipFiles(Command):
    operation_id: OperationId
    file_paths: List[str]
    zipped_path: str
