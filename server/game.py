import random
import threading


def validate_guess(number: str) -> tuple[bool, str | None]:
    if not number.isdigit():
        return False, "Propunerea trebuie sa contina doar cifre."
    if len(number) != 4:
        return False, "Propunerea trebuie sa aiba exact 4 cifre."
    if len(set(number)) != 4:
        return False, "Cifrele nu trebuie sa fie repetate."
    return True, None


def compute_result(secret: str, guess: str) -> tuple[int, int]:
    bulls = sum(s == g for s, g in zip(secret, guess))
    cows = sum(g in secret for g in guess) - bulls
    return bulls, cows


def _generate_secret() -> str:
    return "".join(random.sample("0123456789", 4))


class Game:
    def __init__(self):
        self.lock = threading.Lock()
        self.secret: str = _generate_secret()
        self.scores: dict[str, int] = {}
        self.attempts: dict[str, int] = {}
        self.clients: dict[str, object] = {}

    def register_client(self, name: str, handler) -> bool:
        with self.lock:
            if name in self.clients:
                return False
            self.clients[name] = handler
            self.attempts[name] = 0
            if name not in self.scores:
                self.scores[name] = 0
            return True

    def remove_client(self, name: str) -> None:
        with self.lock:
            self.clients.pop(name, None)
            self.attempts.pop(name, None)

    def increment_attempts(self, name: str) -> None:
        with self.lock:
            self.attempts[name] = self.attempts.get(name, 0) + 1

    def record_win(self, name: str) -> None:
        with self.lock:
            self.scores[name] = self.scores.get(name, 0) + 1
            self.attempts = {k: 0 for k in self.attempts}

    def new_round(self) -> None:
        with self.lock:
            self.secret = _generate_secret()
            self.attempts = {k: 0 for k in self.attempts}

    def get_snapshot(self) -> dict:
        with self.lock:
            return {
                "secret": self.secret,
                "scores": dict(self.scores),
                "attempts": dict(self.attempts),
                "client_handlers": dict(self.clients),
            }

    def process_guess(self, name: str, number: str) -> dict:
        with self.lock:
            self.attempts[name] = self.attempts.get(name, 0) + 1
            bulls, cows = compute_result(self.secret, number)
            if bulls == 4:
                attempts_count = self.attempts[name]
                old_secret = self.secret
                self.scores[name] = self.scores.get(name, 0) + 1
                self.secret = _generate_secret()
                self.attempts = {k: 0 for k in self.attempts}
                return {
                    "won": True,
                    "winner": name,
                    "attempts": attempts_count,
                    "secret": old_secret,
                    "handlers": dict(self.clients),
                    "scores": dict(self.scores),
                }
            return {"won": False, "bulls": bulls, "cows": cows}
