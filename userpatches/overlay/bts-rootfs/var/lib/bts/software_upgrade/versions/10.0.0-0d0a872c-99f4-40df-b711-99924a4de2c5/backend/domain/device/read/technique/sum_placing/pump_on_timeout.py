from dataclasses import dataclass

from adapter.internal.device.client.device_client import PumpDirections
from common.cqrs.effects import Event


@dataclass(frozen=True)
class PumpOnTimeout(Event):
    direction: PumpDirections
