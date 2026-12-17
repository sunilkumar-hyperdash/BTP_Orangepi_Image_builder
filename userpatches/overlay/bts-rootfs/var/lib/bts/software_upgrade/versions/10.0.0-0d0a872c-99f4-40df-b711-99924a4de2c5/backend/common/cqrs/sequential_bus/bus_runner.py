from adapter.output.logging.logger import get_logger

logger = get_logger(__name__)


def bts_platform_bus_runner(bus):
    logger.info("Sequential bus runner starting...")
    while True:
        bus.drain(block=True)
