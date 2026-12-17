import queue

from adapter.output.logging.logger import get_logger
from common.serial.serial import Serial

logger = get_logger(__name__)

apiWrites = queue.Queue()
apiReads = queue.Queue()


class FakeSerial(Serial):

    def __init__(self, endpoint: str, should_block: bool = False):
        self.should_block = should_block
        self.endpoint = endpoint

    def recv(self) -> str:
        try:
            if self.endpoint == 'API':
                msg = apiReads.get(block=self.should_block)
                self.__log_message(msg, True)
                return msg
            else:
                msg = apiWrites.get(block=self.should_block)
                return msg
        except queue.Empty:
            return ''

    def send(self, message):
        if self.endpoint == 'API':
            self.__log_message(message, False)
            apiWrites.put_nowait(message)
        else:
            apiReads.put_nowait(message)

    def is_connected(self) -> bool:
        return True

    def clear(self):
        apiReads.queue.clear()

    def __log_message(self, message: str, is_received_message: bool) -> None:
        if not len(message) > 0:
            return
        if is_received_message:
            logger.info(f'Message Received from FakeSerialPort: {message}')
        else:
            logger.info(f'Send message to FakeSerialPort: {message}')
