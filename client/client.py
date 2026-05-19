import socket
import threading
from typing import Callable
from client.protocol import encode, decode


class SocketClient:
    def __init__(self, on_message: Callable[[dict], None], on_disconnect: Callable[[], None]):
        self._on_message = on_message
        self._on_disconnect = on_disconnect
        self._sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self.connected = False

    def connect(self, host: str, port: int) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.connect((host, port))
        self.connected = True
        self._thread = threading.Thread(target=self._receive_loop, daemon=True)
        self._thread.start()

    def send(self, msg: dict) -> None:
        if self._sock and self.connected:
            try:
                self._sock.sendall(encode(msg).encode("utf-8"))
            except OSError:
                pass

    def disconnect(self) -> None:
        self.connected = False
        if self._sock:
            try:
                self._sock.close()
            except OSError:
                pass

    def _receive_loop(self) -> None:
        try:
            rfile = self._sock.makefile("r", encoding="utf-8")
            for line in rfile:
                msg = decode(line)
                if msg is not None:
                    self._on_message(msg)
        except OSError:
            pass
        finally:
            self.connected = False
            self._on_disconnect()
