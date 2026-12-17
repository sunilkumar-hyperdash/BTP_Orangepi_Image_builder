from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Union, Optional, Tuple, List

from injector import inject
from polypie import polymorphic

from adapter.internal.device.client.device_client import DeviceClient
from common.cqrs.effects import Effect
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.identity.uuidable_id import UuidableId
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.device.beep import Beep
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.temperature.events.system_temperature_setting_timeout import SystemTemperatureSettingTimeout
from domain.device.temperature.events.system_temperature_stabilized import SystemTemperatureStabilized
from domain.device.temperature.events.temperature_reached import TemperatureReached
from domain.device.temperature.events.temperature_stabilization_progress import TemperatureStabilizationProgress
from domain.device.temperature.events.temperature_stabilized import TemperatureStabilized


class TemperatureStages(Enum):
    FREE = 'FREE'
    WAITING_FOR_TEMPERATURE = 'WAITING_FOR_TEMPERATURE'
    STABILIZING_TEMPERATURE = 'STABILIZING_TEMPERATURE'


@dataclass(frozen=True)
class TemperatureSagaState:
    temperature_stages: TemperatureStages = field(default=TemperatureStages.FREE)
    current_temperature: Union[Temperature, None] = None
    last_user_desired_temperature: Union[Temperature, None] = None
    stabilize_temperature_key: Optional[UuidableId] = field(default=None)
    set_temperature_timeout_key: Optional[UuidableId] = field(default=None)
    temperature_stabilization_time: int = field(default=0)


class TemperatureSaga:
    SECONDS_UNTIL_TEMPERATURE_SETTING_TIMEOUT = 600

    @inject
    def __init__(self,
                 client: DeviceClient,
                 device_parameters_provider: DeviceParametersProvider):
        self.client = client
        self.parameters_provider = device_parameters_provider
        self.set_temperature_timeout = self.SECONDS_UNTIL_TEMPERATURE_SETTING_TIMEOUT

    @polymorphic
    def handle(self, state: TemperatureSagaState, effect: SetSampleTemperature) \
            -> Tuple[TemperatureSagaState, List[Effect]]:
        effects = []
        is_same_temperature = effect.temperature == state.last_user_desired_temperature
        is_heating = state.temperature_stages == TemperatureStages.WAITING_FOR_TEMPERATURE
        is_stabilizing = state.temperature_stages == TemperatureStages.STABILIZING_TEMPERATURE
        if not is_same_temperature:
            straight_line = self.parameters_provider.provide().thermal_system_calibration_straight_line()
            temperature = (
                Temperature(straight_line.value_of(effect.temperature.value))) \
                if (straight_line is not None and not effect.ignore_thermal_adjustment) \
                else effect.temperature
            self.client.set_sample_temperature(temperature)
            if is_stabilizing:
                effects += [
                    CancelScheduledEvents(key=state.stabilize_temperature_key.serialize())
                ]
            elif is_heating:
                effects += [
                    CancelScheduledEvents(key=state.set_temperature_timeout_key.serialize())
                ]
            set_temperature_timeout_key = UuidableId()
            new_state = replace(
                state,
                temperature_stabilization_time=effect.temperature_stabilization_time,
                temperature_stages=TemperatureStages.WAITING_FOR_TEMPERATURE,
                stabilize_temperature_key=None,
                set_temperature_timeout_key=set_temperature_timeout_key,
                last_user_desired_temperature=effect.temperature,
                current_temperature=None
            )
            effects += [
                ScheduleEvent(
                    seconds_later=self.set_temperature_timeout,
                    event=SystemTemperatureSettingTimeout(
                        user_desired_temperature=effect.temperature
                    ),
                    key=set_temperature_timeout_key.serialize()
                )]
            return new_state, effects
        elif is_same_temperature and state.temperature_stages != TemperatureStages.FREE:
            effects = []
            return state, effects
        else:
            effects = [
                TemperatureStabilized(
                    temperature=state.current_temperature,
                    user_desired_temperature=state.last_user_desired_temperature
                )]
            return state, effects

    @polymorphic
    def handle(self, state: TemperatureSagaState, effect: TemperatureReached) \
            -> Tuple[TemperatureSagaState, List[Effect]]:
        effects = []
        if state.temperature_stages == TemperatureStages.WAITING_FOR_TEMPERATURE:
            next_state = replace(
                state,
                temperature_stages=TemperatureStages.STABILIZING_TEMPERATURE,
                set_temperature_timeout_key=None,
                stabilize_temperature_key=UuidableId()
            )
            effects = [
                CancelScheduledEvents(
                    key=state.set_temperature_timeout_key.serialize()
                ),
                ScheduleEvent(
                    seconds_later=self.__get_temperature_stabilization_time(state),
                    event=SystemTemperatureStabilized(
                        temperature=effect.temperature,
                        user_desired_temperature=state.last_user_desired_temperature
                    ),
                    update_every=10,
                    update_event_type=TemperatureStabilizationProgress,
                    key=next_state.stabilize_temperature_key.serialize()
                )
            ]
            return next_state, effects
        return state, effects

    @polymorphic
    def handle(self, state: TemperatureSagaState, effect: SystemTemperatureStabilized) \
            -> Tuple[TemperatureSagaState, List[Effect]]:
        effects = []
        if state.temperature_stages == \
                TemperatureStages.STABILIZING_TEMPERATURE:
            new_state = replace(
                state,
                current_temperature=effect.temperature,
                stabilize_temperature_key=None,
                temperature_stages=TemperatureStages.FREE
            )
            effects = [
                TemperatureStabilized(
                    temperature=effect.temperature,
                    user_desired_temperature=effect.user_desired_temperature
                ),
                Beep()
            ]
            return new_state, effects

        return state, effects

    @polymorphic
    def handle(self, state: TemperatureSagaState, _: SystemTemperatureSettingTimeout) \
            -> Tuple[TemperatureSagaState, List[Effect]]:
        new_state = replace(
            state, current_temperature=None,
            temperature_stages=TemperatureStages.FREE
        )
        effects = []
        return new_state, effects

    def __get_temperature_stabilization_time(self, state: TemperatureSagaState):
        if state.temperature_stabilization_time != 0:
            return state.temperature_stabilization_time
        return self.parameters_provider.provide().temperature_stabilization_time
