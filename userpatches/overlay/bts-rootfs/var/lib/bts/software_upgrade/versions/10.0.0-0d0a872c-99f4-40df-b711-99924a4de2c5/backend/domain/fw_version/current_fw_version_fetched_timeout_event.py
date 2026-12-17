from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class CurrentFWVersionFetchedTimeoutEvent(Event):
    version = '-.-.-'
    key = 'CurrentFWVersionFetchedTimeout'
    timeout_seconds = 5
