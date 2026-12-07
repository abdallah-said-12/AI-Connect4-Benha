"""Owner: Member 6. Test: letters, out of range, full column, empty input."""
from game.board import Board
from game.constants import HUMAN, COLS
from ui.input_validator import parse_column


def test_valid_column_is_converted():
    """1..7 from the user becomes 0..6 in the code."""
    board = Board()
    assert parse_column("1", board) == (0, None)
    assert parse_column("7", board) == (6, None)
    assert parse_column("4", board) == (3, None)


def test_letters_rejected():
    """Letters are not a column."""
    board = Board()
    col, error = parse_column("abc", board)
    assert col is None
    assert error


def test_out_of_range_rejected():
    """0 and 8 are outside 1..7."""
    board = Board()
    for text in ("0", "8", "99", "-1"):
        col, error = parse_column(text, board)
        assert col is None, text
        assert error, text


def test_empty_input_rejected():
    """An empty line is not a column."""
    board = Board()
    col, error = parse_column("   ", board)
    assert col is None
    assert error


def test_full_column_rejected():
    """A column that already has 6 pieces is refused."""
    board = Board()
    for _ in range(6):
        board.drop_piece(2, HUMAN)
    col, error = parse_column("3", board)
    assert col is None
    assert error


def test_whitespace_is_trimmed():
    """Spaces around the number are fine."""
    board = Board()
    assert parse_column(" 5 ", board) == (4, None)

