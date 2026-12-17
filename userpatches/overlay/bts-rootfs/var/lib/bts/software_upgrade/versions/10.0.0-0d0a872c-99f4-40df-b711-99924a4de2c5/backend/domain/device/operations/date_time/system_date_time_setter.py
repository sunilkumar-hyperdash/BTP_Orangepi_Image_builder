from dataclasses import replace
from datetime import datetime

from injector import inject
from polypie import polymorphic

from adapter.internal.device.client.device_client import DeviceClient
from domain.device.operations.date_time.current_date_time_fetched import CurrentDateTimeFetched
from domain.device.operations.date_time.current_date_time_updated import CurrentDateTimeUpdated
from domain.device.operations.date_time.set_date_time import SetDateTime
from domain.device.settings.settings_repository import DeviceSettingsRepository
from domain.device.system.system import System


class SystemDateTimeSetter:
    @inject
    def __init__(self, system: System, device: DeviceClient, device_settings_repository: DeviceSettingsRepository):
        self.device = device
        self.system = system
        self.__device_settings_repository = device_settings_repository

    @polymorphic
    def handle(self, effect: CurrentDateTimeFetched):
        settings = self.__device_settings_repository.get()
        from dateutil import tz
        timezone = tz.gettz(settings.time_zone)
        self.system.set_date_time(datetime(year=effect.year,
                                           month=effect.month,
                                           day=effect.day,
                                           hour=effect.hour,
                                           minute=effect.minutes,
                                           tzinfo=timezone),
                                  tz=settings.time_zone)
        return None, [CurrentDateTimeUpdated(year=effect.year,
                                             month=effect.month,
                                             day=effect.day,
                                             hour=effect.hour,
                                             minutes=effect.minutes)]

    @polymorphic
    def execute(self, effect: SetDateTime):
        self.__set_date_time_photometry(effect)
        self.__set_date_time_system(effect)
        self.__update_repository(effect)

        return None, [CurrentDateTimeUpdated(year=effect.year,
                                             month=effect.month,
                                             day=effect.day,
                                             hour=effect.hour,
                                             minutes=effect.minutes)]

    def __set_date_time_photometry(self, effect: SetDateTime):
        self.device.set_datetime(year=effect.year,
                                 month=effect.month,
                                 day=effect.day,
                                 hour=effect.hour,
                                 minutes=effect.minutes,
                                 day_of_week=1,
                                 daylight_saving=0)

    def __set_date_time_system(self, effect: SetDateTime):
        from dateutil import tz
        timezone = tz.gettz(effect.time_zone)
        self.system.set_date_time(datetime(year=effect.year,
                                           month=effect.month,
                                           day=effect.day,
                                           hour=effect.hour,
                                           minute=effect.minutes,
                                           tzinfo=timezone),
                                  tz=effect.time_zone)

    def __update_repository(self, effect: SetDateTime):
        settings = self.__device_settings_repository.get()
        self.__device_settings_repository.save(replace(settings, time_zone=effect.time_zone))
