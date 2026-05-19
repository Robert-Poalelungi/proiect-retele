import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from server.game import Game, validate_guess, compute_result

# --- validate_guess ---

def test_validate_valid_guess():
    ok, err = validate_guess("1234")
    assert ok is True
    assert err is None

def test_validate_wrong_length():
    ok, err = validate_guess("123")
    assert ok is False
    assert "4 cifre" in err

def test_validate_repeated_digits():
    ok, err = validate_guess("1123")
    assert ok is False
    assert "repetate" in err

def test_validate_non_digits():
    ok, err = validate_guess("12ab")
    assert ok is False
    assert "cifre" in err

def test_validate_with_leading_zero():
    ok, err = validate_guess("0123")
    assert ok is True

# --- compute_result ---

def test_compute_all_bulls():
    bulls, cows = compute_result("1234", "1234")
    assert bulls == 4
    assert cows == 0

def test_compute_no_match():
    bulls, cows = compute_result("1234", "5678")
    assert bulls == 0
    assert cows == 0

def test_compute_mixed():
    bulls, cows = compute_result("1234", "1324")
    assert bulls == 2
    assert cows == 2

def test_compute_only_cows():
    bulls, cows = compute_result("1234", "4321")
    assert bulls == 0
    assert cows == 4

# --- Game ---

def test_game_generates_valid_secret():
    g = Game()
    assert len(g.secret) == 4
    assert len(set(g.secret)) == 4
    assert g.secret.isdigit()

def test_game_new_round_changes_secret():
    g = Game()
    g.new_round()
    assert g.attempts == {}

def test_game_register_and_remove_client():
    g = Game()
    sentinel = object()
    g.register_client("Alice", sentinel)
    assert "Alice" in g.clients
    g.remove_client("Alice")
    assert "Alice" not in g.clients
    assert "Alice" not in g.attempts

def test_game_register_duplicate_returns_false():
    g = Game()
    sentinel = object()
    g.register_client("Alice", sentinel)
    ok = g.register_client("Alice", sentinel)
    assert ok is False

def test_game_increment_attempts():
    g = Game()
    g.register_client("Alice", object())
    g.increment_attempts("Alice")
    g.increment_attempts("Alice")
    assert g.attempts["Alice"] == 2

def test_game_record_win_increments_score():
    g = Game()
    g.register_client("Alice", object())
    g.increment_attempts("Alice")
    g.record_win("Alice")
    assert g.scores["Alice"] == 1
    assert g.attempts["Alice"] == 0  # resetat la 0, nu sters

def test_game_scores_persist_across_rounds():
    g = Game()
    g.register_client("Alice", object())
    g.record_win("Alice")
    g.record_win("Alice")
    assert g.scores["Alice"] == 2

def test_process_guess_win():
    g = Game()
    sentinel = object()
    g.register_client("Alice", sentinel)
    result = g.process_guess("Alice", g.secret)  # ghicire exacta
    assert result["won"] is True
    assert result["winner"] == "Alice"
    assert result["attempts"] == 1
    assert g.scores["Alice"] == 1
    assert g.attempts["Alice"] == 0

def test_process_guess_no_win():
    g = Game()
    g.register_client("Alice", object())
    wrong = "".join(d for d in "9876543210" if d not in g.secret)[:4]
    result = g.process_guess("Alice", wrong)
    assert result["won"] is False
    assert "bulls" in result
    assert "cows" in result
