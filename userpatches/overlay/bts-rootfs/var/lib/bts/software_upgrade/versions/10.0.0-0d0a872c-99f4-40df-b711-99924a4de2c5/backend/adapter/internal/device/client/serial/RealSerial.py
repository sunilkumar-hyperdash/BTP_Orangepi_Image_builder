import string
import time

from adapter.input.controller.custom_exception import CustomException
from adapter.output.logging.logger import get_logger
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.serial.serial import Serial
from serial import Serial as PythonSerial, SerialException
from typing import Optional, Callable, TypeVar

T = TypeVar("T")

_logger = get_logger(__name__)


class RealSerial(Serial):

    def __init__(self, serial_path='/dev/tty.usbmodem1421103', serial_speed=115200, timeout: int = 10):
        self.__serial_path = serial_path
        self.__serial_speed = serial_speed
        self.__timeout = timeout
        self.__python_serial = None
        self.__try_to_reconnect_on_error = True
        _logger.info(f'Creating RealSerial with path: {serial_path} and speed: {serial_speed}')
        self.__connect()

    def recv(self) -> Optional[str]:
        # TODO: can readline() and be considered normal? (old behaviour)
        msg = self.__perform_action(False, lambda: self.__python_serial.readline())
        if len(msg) > 0:
            _logger.info(f'Message Received from SerialPort: {msg}')
            return ''.join(char for char in msg.rstrip().decode() if string.printable)
        else:
            return None

    def send(self, message):
        _logger.info(f'Send message to SerialPort: {message}')
        self.__perform_action(True, lambda: self.__python_serial.write(message.encode('ascii')))

    def is_connected(self) -> bool:
        return self.__python_serial is not None

    def disable(self, try_to_reconnect: bool) -> None:
        # This close will cause current action to be blocked waiting for answer forever, as it is using a selectable
        # under the hood by eventlet.
        _logger.warning('Closing serial port')
        self.__try_to_reconnect_on_error = try_to_reconnect
        self.__python_serial.close()
        self.__python_serial = None

    def enable(self) -> None:
        self.__try_to_reconnect_on_error = True
        self.__connect()

    def __connect(self) -> None:
        _logger.info('Connecting to serial port')
        new_python_serial = None
        retry = 0
        while new_python_serial is None and retry < 5:
            try:
                self.__guard_serial_port_close()
                new_python_serial = PythonSerial(
                    self.__serial_path,
                    baudrate=self.__serial_speed,
                    timeout=self.__timeout,
                    exclusive=True)
                self.__python_serial = new_python_serial
                self.__python_serial.flush()
                _logger.info(f'Connected to serial port with with path: {self.__serial_path}, '
                             f'speed: {self.__serial_speed}, '
                             f'timeout: {self.__timeout}')
            # TODO: which exception(s) indicate connection issues?
            except Exception as e:
                _logger.error(f'Exception while connecting, try {retry}: {e}')
                retry += 1
                time.sleep(1)
        if retry == 5:
            communication_error = self.__get_communication_lost_with_photometer("Max connecting retry reached.")
            raise communication_error

    def __perform_action(self, sending: bool, action: Callable[[], T]) -> T:
        desired_action = 'send' if sending else 'receive'

        if not self.is_connected():
            self.__reconnect(desired_action)
            return ""

        try:
            return action()

        except SerialException as err:
            return self.__handle_error(err, desired_action)

    def __guard_serial_port_close(self) -> None:
        if self.__python_serial is not None and self.__python_serial.isOpen():
            try:
                self.disable(self.__try_to_reconnect_on_error)
            except Exception as e:
                _logger.error(f'Exception while closing serial port: {e}')

    @staticmethod
    def __get_communication_lost_with_photometer(message: str):
        custom_error = AppValidationMessages.communication().communication_lost_with_photometer()
        error_msg = message + ' ' + custom_error.message
        return CustomException(error_msg, custom_error.error_type, custom_error.code,
                               custom_error.source, custom_error.list_value, custom_error.critical_error)

    def __reconnect(self, desired_action: str):
        if self.__try_to_reconnect_on_error:
            _logger.error(f'Trying to {desired_action} a message to/from serial port while disconnected. '
                          'Trying to reconnect...')
            self.enable()

    def __handle_error(self, err: Exception, desired_action: str) -> str:
        # BTS-430: Don't understand why check again this clause, but it was like this before.
        # BTS-430: Refactor this code inverting the clause of if-else (previous clause if self.__python_serial is None:)
        if self.__python_serial is not None:
            self.__guard_serial_port_close()
            communication_error = self.__get_communication_lost_with_photometer(f"Internal error [{err}].")
            raise communication_error
        else:
            # BTS-430: this is previous code. This code is unreachable because the if clause is checked before
            # This try-finally exists in order to make eventlet selectable raise an exception, because it
            #  was locked waiting for some input from the port that was already closed.
            try:
                time.sleep(1)
            finally:
                _logger.error(f'Serial port is None while trying to {desired_action} a message')
                return ""
