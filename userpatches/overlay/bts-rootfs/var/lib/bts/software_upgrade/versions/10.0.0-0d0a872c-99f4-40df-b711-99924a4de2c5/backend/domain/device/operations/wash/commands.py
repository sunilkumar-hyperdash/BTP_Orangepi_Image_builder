from dataclasses import dataclass

from common.cqrs.effects import Command


@dataclass(frozen=True)
class Wash(Command):
    pass
