from dataclasses import dataclass

from common.cqrs.effects import Command


@dataclass(frozen=True)
class Reboot(Command):
    pass
