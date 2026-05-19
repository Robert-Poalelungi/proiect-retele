import socket
import threading
from server.game import Game, validate_guess
from server.protocol import (
    encode, decode,
    MSG_JOIN, MSG_JOIN_OK, MSG_JOIN_ERROR,
    MSG_GUESS, MSG_GUESS_RESULT, MSG_GUESS_INVALID,
    MSG_ROUND_WON, MSG_NEW_ROUND, MSG_SCOREBOARD, MSG_QUIT,
)

HOST = "0.0.0.0"
PORT = 5000


class ClientHandler(threading.Thread):
    def __init__(self, conn: socket.socket, addr, game: Game):
        super().__init__(daemon=True)
        self.conn = conn
        self.addr = addr
        self.game = game
        self.name: str | None = None
        self.rfile = conn.makefile("r", encoding="utf-8")

    def send(self, msg: dict) -> None:
        try:
            self.conn.sendall(encode(msg).encode("utf-8"))
        except OSError:
            pass

    def run(self) -> None:
        try:
            self._handle()
        finally:
            if self.name:
                self.game.remove_client(self.name)
            try:
                self.conn.close()
            except OSError:
                pass

    def _handle(self) -> None:
        for line in self.rfile:
            msg = decode(line)
            if msg is None:
                continue
            mtype = msg.get("type")

            if mtype == MSG_JOIN:
                self._handle_join(msg)
            elif mtype == MSG_GUESS:
                if self.name:
                    self._handle_guess(msg)
            elif mtype == MSG_QUIT:
                break

    def _handle_join(self, msg: dict) -> None:
        name = str(msg.get("name", "")).strip()
        if not name:
            self.send({
                "type": MSG_JOIN_ERROR,
                "reason": "Numele nu poate fi gol.",
            })
            return
        ok = self.game.register_client(name, self)
        if not ok:
            self.send({
                "type": MSG_JOIN_ERROR,
                "reason": f"Numele '{name}' este deja folosit.",
            })
            return
        self.name = name
        self.send({"type": MSG_JOIN_OK})
        snap = self.game.get_snapshot()
        self.send({"type": MSG_SCOREBOARD, "scores": snap["scores"]})

    def _handle_guess(self, msg: dict) -> None:
        number = str(msg.get("number", "")).strip()
        valid, err = validate_guess(number)
        if not valid:
            self.send({"type": MSG_GUESS_INVALID, "reason": err})
            return

        result = self.game.process_guess(self.name, number)

        if result["won"]:
            for h in result["handlers"].values():
                h.send({
                    "type": MSG_ROUND_WON,
                    "winner": result["winner"],
                    "attempts": result["attempts"],
                    "secret": result["secret"],
                })
                h.send({"type": MSG_NEW_ROUND})
                h.send({"type": MSG_SCOREBOARD, "scores": result["scores"]})
        else:
            self.send({"type": MSG_GUESS_RESULT, "bulls": result["bulls"], "cows": result["cows"]})


def run_server(host: str = HOST, port: int = PORT) -> None:
    game = Game()
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((host, port))
    server_sock.listen()
    print(f"[SERVER] Ascult pe {host}:{port} | Secret: {game.secret}")
    try:
        while True:
            conn, addr = server_sock.accept()
            print(f"[SERVER] Conexiune noua: {addr}")
            ClientHandler(conn, addr, game).start()
    except KeyboardInterrupt:
        print("[SERVER] Oprire.")
    finally:
        server_sock.close()


if __name__ == "__main__":
    run_server()
