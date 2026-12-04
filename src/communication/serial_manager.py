import time

import serial

from serial import SerialException


class SerialManager:

    def __init__(
        self,
        port="/dev/ttyACM0",
        baudrate=115200
    ):

        self.port = port
        self.baudrate = baudrate

        self.connection = None

        self.reconnect_interval = 2.0
        self.last_connection_attempt = float("-inf")

        self.last_led_state = None

        self.receive_buffer = bytearray()

        self.max_buffer_size = 4096


    @property
    def is_connected(self):

        return (
            self.connection is not None
            and self.connection.is_open
        )


    def connect(self):

        if self.is_connected:
            return True

        now = time.monotonic()

        if (
            now - self.last_connection_attempt
            < self.reconnect_interval
        ):

            return False

        self.last_connection_attempt = now

        try:

            self.connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=0,
                write_timeout=0
            )

            self.receive_buffer.clear()

            self.last_led_state = None

            print(
                f"[SERIAL] Connected to {self.port}"
            )

            return True

        except (SerialException, OSError):

            self.connection = None

            return False


    def disconnect(self):

        if self.connection is not None:

            try:

                self.connection.close()

            except (SerialException, OSError):

                pass

        self.connection = None

        self.last_led_state = None

        self.receive_buffer.clear()

        print("[SERIAL] Device disconnected")


    def send(self, command):

        if not self.is_connected:

            return False

        try:

            message = (
                command + "\n"
            ).encode("utf-8")

            written = self.connection.write(
                message
            )

            if written != len(message):

                self.disconnect()

                return False

            print(
                f"[SERIAL TX] {command}"
            )

            return True

        except (SerialException, OSError):

            self.disconnect()

            return False


    def set_led(self, enabled):

        enabled = bool(enabled)

        if not self.is_connected:

            return False

        # Evitar transmitir o mesmo
        # estado repetidamente.
        if enabled == self.last_led_state:

            return True

        command = (
            "LED_ON"
            if enabled
            else "LED_OFF"
        )

        if self.send(command):

            self.last_led_state = enabled

            return True

        return False


    def update(self):

        messages = []

        if not self.is_connected:

            if not self.connect():

                return messages

        try:

            available = self.connection.in_waiting

            if available > 0:

                data = self.connection.read(
                    min(available, 1024)
                )

                self.receive_buffer.extend(data)

            # Processar somente mensagens completas.
            while b"\n" in self.receive_buffer:

                line, _, remaining = (
                    self.receive_buffer.partition(b"\n")
                )

                self.receive_buffer = bytearray(
                    remaining
                )

                message = line.decode(
                    "utf-8",
                    errors="replace"
                ).strip()

                if not message:

                    continue

                print(
                    f"[SERIAL RX] {message}"
                )

                # ESP32 foi reiniciado.
                # Sincronizar novamente o LED.
                if message == "READY":

                    self.last_led_state = None

                messages.append(message)

            # Proteção contra mensagens inválidas
            # ou recebimento sem quebra de linha.
            if (
                len(self.receive_buffer)
                > self.max_buffer_size
            ):

                self.receive_buffer.clear()

        except (SerialException, OSError):

            self.disconnect()

        return messages


    def close(self):

        if self.is_connected:

            self.send("LED_OFF")

        if self.connection is not None:

            self.disconnect()