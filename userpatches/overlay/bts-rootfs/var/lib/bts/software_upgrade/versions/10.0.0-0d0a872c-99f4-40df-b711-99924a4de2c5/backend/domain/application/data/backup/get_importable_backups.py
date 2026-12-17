from dataclasses import dataclass

from common.cqrs.effects import Query


@dataclass(frozen=True)
class GetImportableBackupsQuery(Query):
    pass
