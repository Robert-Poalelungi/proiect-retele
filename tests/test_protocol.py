import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from server.protocol import encode, decode, MSG_JOIN, MSG_JOIN_OK, MSG_GUESS, MSG_GUESS_RESULT

def test_encode_decode_roundtrip():
    msg = {"type": MSG_JOIN, "name": "Alice"}
    line = encode(msg)
    assert line.endswith("\n")
    result = decode(line)
    assert result == msg

def test_encode_produces_single_line():
    msg = {"type": MSG_GUESS, "number": "1234"}
    line = encode(msg)
    assert line.count("\n") == 1

def test_decode_join_ok():
    line = '{"type": "join_ok"}\n'
    result = decode(line)
    assert result["type"] == MSG_JOIN_OK

def test_decode_invalid_json_returns_none():
    result = decode("not valid json\n")
    assert result is None
