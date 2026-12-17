from dataclasses import dataclass

from common.event_scheduler.update_event import UpdateEvent


@dataclass(frozen=True)
class TemperatureStabilizationProgress(UpdateEvent):
    pass
