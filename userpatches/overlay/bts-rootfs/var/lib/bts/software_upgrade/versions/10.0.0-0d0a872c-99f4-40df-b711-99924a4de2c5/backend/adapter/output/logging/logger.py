import logging

import coloredlogs
from apps.api.config.photometer_config import PhotometerConfig

# Configure TRACE log level
# https://stackoverflow.com/questions/2183233/how-to-add-a-custom-loglevel-to-pythons-logging-facility/13638084#13638084
TRACE_LEVEL_NUMBER = 5  # Debug level is 10, Info is 20, and so on

logging.addLevelName(TRACE_LEVEL_NUMBER, "TRACE")


def trace(self, message, *args, **kws):
    if self.isEnabledFor(TRACE_LEVEL_NUMBER):
        # Yes, logger takes its '*args' as 'args'.
        self._log(TRACE_LEVEL_NUMBER, message, args, **kws)


logging.Logger.trace = trace


# Add milliseconds
# See coloredlogs.DEFAULT_LOG_FORMAT
_CUSTOM_DEFAULT_LOG_FORMAT = '%(asctime)s.%(msecs)03d %(hostname)s %(name)s[%(process)d] %(levelname)s %(message)s'


def get_logger(name: str):
    name = name.split('.')[-1]
    _valid_log_levels = {
        "CRITICAL": logging.CRITICAL,
        "ERROR": logging.ERROR,
        "WARNING": logging.WARNING,
        "INFO": logging.INFO,
        "DEBUG": logging.DEBUG,
        "TRACE": TRACE_LEVEL_NUMBER
    }
    logger = logging.getLogger(name)
    config = PhotometerConfig.get_config()

    level = _valid_log_levels.get(config.log_level, 'INFO')
    logging.basicConfig(level=level)
    logger.setLevel(level)
    # No milliseconds on datetime format
    # coloredlogs.install(level=level)
    # Add milliseconds on datetime format
    coloredlogs.install(level=level, fmt=_CUSTOM_DEFAULT_LOG_FORMAT)

    return logger
