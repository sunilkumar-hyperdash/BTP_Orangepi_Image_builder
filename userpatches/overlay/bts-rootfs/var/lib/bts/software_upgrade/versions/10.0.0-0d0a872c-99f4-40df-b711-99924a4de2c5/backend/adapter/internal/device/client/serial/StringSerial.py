import queue
from typing import List

from adapter.output.logging.logger import get_logger
from common.serial.serial import Serial

logger = get_logger(__name__)

apiWrites = queue.Queue()
apiReads = queue.Queue()


class StringSerial(Serial):
    def __init__(self, messages: List[str] = None, connected=True):
        self.__connected = connected
        self.messages = messages if messages is not None else []

    def recv(self) -> str:
        return self.messages.pop(0) if self.messages.__len__() > 0 else None

    def send(self, message):
        self.messages.append(message)

    def is_connected(self) -> bool:
        return self.__connected
