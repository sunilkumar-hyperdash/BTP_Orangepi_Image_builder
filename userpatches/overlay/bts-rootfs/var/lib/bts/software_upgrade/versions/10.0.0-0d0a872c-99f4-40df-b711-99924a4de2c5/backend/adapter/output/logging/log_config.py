import json
import logging
import os
import threading
from datetime import datetime, timedelta
from enum import Enum
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler

from adapter.output.logging.log_filters import filter_messages

LOG_CONFIG_JSON = 'log_configuration.json'
MODULE_TCP_FW = 'FIRMWARE_LOG'
MODULE_EFFECTS = "EFFECTS_LOG"
MODULE_ABSORBANCE = "ABSORBANCE_LOG"
ROTATION_BY_MAX_SIZE = 'ROTATION_BY_MAX_SIZE'
ROTATION_BY_MIDNIGHT = 'ROTATION_BY_MIDNIGHT'
_FW_LOG_FORMATTER = '%(message)s'


logger_dict = {}


class LogLevel(Enum):
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR


class CustomLogger(logging.Logger):
    def __init__(self, file_path='', name=None, num_of_accumulated_messages=1, filters=[], log_timeout_secs=1):
        super().__init__(name)
        self._total_message_count = 0
        self._log_accumulated_message = ''
        self._num_of_accumulated_messages = num_of_accumulated_messages
        self._filePath = file_path
        self._filters = filters
        self._log_timeout_secs = log_timeout_secs
        self._last_log_time = datetime.now()  # Initialize with the current time

        # Create a lock for thread safety
        self._lock = threading.Lock()

    def get_file_path(self) -> str:
        return self._filePath

    def log_message(self, message: str, subsystem: str = '', log_level: str = 'INFO', force=False):
        with self._lock:
            to_filter = filter_messages(self._filters, message, subsystem)
            if not to_filter:
                self._total_message_count += 1
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                formatted_message_to_log = f'{timestamp} - {message}'

                # Check if it's been more than _log_timeout_secs seconds since the last log
                if datetime.now() - self._last_log_time > timedelta(seconds=self._log_timeout_secs):
                    force = True

                # Log debug message every __num_of_accumulated_messages messages
                if force or (self._total_message_count % self._num_of_accumulated_messages == 0):
                    self._log_accumulated_message += f'{formatted_message_to_log}'
                    log_level = getattr(LogLevel, log_level, LogLevel.INFO)
                    self.log(log_level.value, self._log_accumulated_message)
                    self._log_accumulated_message = ''
                    self._last_log_time = datetime.now()  # Reset the last log time
                else:
                    self._log_accumulated_message += f'{formatted_message_to_log}\n'


class LogConfig:
    def __init__(self,
                 module_name,
                 file_path,
                 maxBytes,
                 log_level,
                 backupCount,
                 log_message_count,
                 rotationType,
                 periodicity,
                 filters,
                 log_timeout_secs):

        self._file_path = file_path
        self.__check_file_path()

        self._log_level = getattr(logging, log_level, None)
        self._rotationType = rotationType
        self._filters = filters

        # Create an instance of CustomLogger
        self._logger = CustomLogger(file_path=file_path, name=module_name,
                                    num_of_accumulated_messages=log_message_count,
                                    filters=self._filters,
                                    log_timeout_secs=log_timeout_secs)
        self._logger.setLevel(self._log_level)

        if rotationType == ROTATION_BY_MAX_SIZE:
            handler = RotatingFileHandler(file_path, maxBytes=maxBytes, backupCount=backupCount)
        elif rotationType == ROTATION_BY_MIDNIGHT:
            handler = TimedRotatingFileHandler(file_path, when="midnight",
                                               interval=periodicity, backupCount=backupCount)
        else:  # by default
            handler = TimedRotatingFileHandler(file_path, when="midnight",
                                               interval=periodicity, backupCount=0)

        formatter = logging.Formatter(_FW_LOG_FORMATTER)
        handler.setFormatter(formatter)

        self._logger.addHandler(handler)

    def __check_file_path(self):
        # Create the directory if it does not exist
        log_directory = os.path.dirname(self._file_path)
        if not os.path.exists(log_directory):
            os.makedirs(log_directory)

    def get_logger(self) -> CustomLogger:
        return self._logger


def __init_log_config():

    json_data = read_json_file(LOG_CONFIG_JSON)

    if json_data:
        for module_config in json_data:
            key_name = module_config['MODULE_NAME']
            file_path = module_config['LOG_FILE_PATH']
            log_level = module_config['LOG_LEVEL']
            max_log_size_mb = module_config['ROTATION_MAX_SIZE_MB']
            backupCount = module_config['BACKUP_FILES_COUNT']
            log_message_count = module_config['LOG_MESSAGE_COUNT']
            rotation_type = module_config['ROTATION_TYPE']
            periodicity = module_config['PERIODICITY']
            filters = module_config.get('FILTERS', [])
            log_timeout_secs = module_config['LOG_MESSAGE_TIMEOUT']

            config_instance = LogConfig(module_name=key_name,
                                        file_path=file_path,
                                        maxBytes=1024 * 1024 * max_log_size_mb,
                                        log_level=log_level,
                                        backupCount=backupCount,
                                        log_message_count=log_message_count,
                                        rotationType=rotation_type,
                                        periodicity=periodicity,
                                        filters=filters,
                                        log_timeout_secs=log_timeout_secs)

            logger_dict[key_name] = config_instance.get_logger()


def get_logger_by_key(key: str) -> CustomLogger:
    logger = logger_dict.get(key)
    if logger is None:
        # Logger not found, initialize it
        __init_log_config()
        logger = logger_dict.get(key)

    return logger


def get_filepath_log_by_key(key: str) -> str:
    logger: CustomLogger = logger_dict.get(key)
    if logger is None:
        # Logger not found, initialize it
        __init_log_config()
        logger = logger_dict.get(key)

    return logger.get_file_path()


def read_json_file(file_path):
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        return None
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON in '{file_path}': {e}")
        return None
