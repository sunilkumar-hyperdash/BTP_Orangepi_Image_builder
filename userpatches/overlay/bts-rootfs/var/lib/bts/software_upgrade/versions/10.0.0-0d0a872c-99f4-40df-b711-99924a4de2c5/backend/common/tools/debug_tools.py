import datetime
import logging

from functools import wraps

logger = logging.getLogger(__name__)


def log_duration(func):
    """
    Usage:

    @log_duration
    def function_to_profile(*args, **kwargs):
        ...

    class RandomClass:
        @log_duration
        def method_to_profile(*args, **kwargs):
            ...

    If the function or the method is called, there should be a trace in the
    info logs like:
    'The duration of the function function_to_profile was <time_in_seconds>'
    'The duration of the function RandomClass.method_to_profile
    was <time_in_seconds>'
    """

    @wraps(func)
    def log_duration_wrapper(*args, **kwargs):
        t_init = datetime.datetime.now()
        result = func(*args, **kwargs)
        t_end = datetime.datetime.now()
        logger.info(
            f"The duration of the function {func.__qualname__} was "
            f"{(t_end - t_init).total_seconds()}"
            f" initial time: {t_init}, end time: {t_end}"
        )
        return result

    return log_duration_wrapper
