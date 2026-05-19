import json

MSG_JOIN = "join"
MSG_JOIN_OK = "join_ok"
MSG_JOIN_ERROR = "join_error"
MSG_GUESS = "guess"
MSG_GUESS_RESULT = "guess_result"
MSG_GUESS_INVALID = "guess_invalid"
MSG_ROUND_WON = "round_won"
MSG_NEW_ROUND = "new_round"
MSG_SCOREBOARD = "scoreboard"
MSG_QUIT = "quit"


def encode(msg: dict) -> str:
    return json.dumps(msg, ensure_ascii=False) + "\n"


def decode(line: str) -> dict | None:
    try:
        return json.loads(line.strip())
    except (json.JSONDecodeError, ValueError):
        return None
