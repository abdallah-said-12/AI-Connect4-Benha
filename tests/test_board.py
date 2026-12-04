"""Owner: Member 1. Test horizontal, vertical, both diagonals, draw, full column."""
import pytest
from game.board import Board
from game.constants import ROWS, COLS, EMPTY, HUMAN, AI


def test_board_initialization():
    board = Board()

    assert len(board.grid) == ROWS
    assert len(board.grid[0]) == COLS
    assert all(cell == EMPTY for row in board.grid for cell in row)


def test_valid_moves():
    board = Board()

    assert board.is_valid_move(3)
    assert not board.is_valid_move(-1)
    assert not board.is_valid_move(7)
    assert not board.is_valid_move("3")
    assert board.get_valid_moves() == list(range(COLS))


def test_get_next_open_row():
    board = Board()

    assert board.get_next_open_row(3) == ROWS - 1
    assert board.get_next_open_row(-1) is None
    assert board.get_next_open_row(7) is None


def test_drop_piece():
    board = Board()

    row = board.drop_piece(3, HUMAN)

    assert row == ROWS - 1
    assert board.grid[row][3] == HUMAN
    assert board.get_next_open_row(3) == ROWS - 2


def test_copy():
    board = Board()
    board.drop_piece(3, HUMAN)

    copied_board = board.copy()
    copied_board.drop_piece(3, AI)

    assert board.grid[ROWS - 2][3] == EMPTY
    assert copied_board.grid[ROWS - 2][3] == AI


def test_invalid_move():
    board = Board()

    with pytest.raises(ValueError):
        board.drop_piece(7, HUMAN)

    with pytest.raises(ValueError):
        board.drop_piece(2, 5)


def test_full_column():
    board = Board()

    for _ in range(ROWS):
        board.drop_piece(3, HUMAN)

    assert board.get_next_open_row(3) is None
    assert not board.is_valid_move(3)

    with pytest.raises(ValueError):
        board.drop_piece(3, AI)


def test_horizontal_win():
    board = Board()

    for col in range(4):
        board.drop_piece(col, HUMAN)

    assert board.check_win(HUMAN)


def test_vertical_win():
    board = Board()

    for _ in range(4):
        board.drop_piece(0, AI)

    assert board.check_win(AI)


def test_diagonal_win():
    board = Board()

    board.grid[5][0] = HUMAN
    board.grid[4][1] = HUMAN
    board.grid[3][2] = HUMAN
    board.grid[2][3] = HUMAN

    assert board.check_win(HUMAN)


def test_opposite_diagonal_win():
    board = Board()

    board.grid[2][0] = AI
    board.grid[3][1] = AI
    board.grid[4][2] = AI
    board.grid[5][3] = AI

    assert board.check_win(AI)


def test_no_win():
    board = Board()

    assert not board.check_win(HUMAN)
    assert not board.check_win(AI)


def test_is_full():
    board = Board()

    board.grid = [
        [HUMAN for _ in range(COLS)]
        for _ in range(ROWS)
    ]

    assert board.is_full()


def test_draw():
    board = Board()

    pattern = [HUMAN, HUMAN, AI, AI, HUMAN, HUMAN, AI]

    board.grid = [
        pattern[:] if row % 2 == 0
        else [AI if cell == HUMAN else HUMAN for cell in pattern]
        for row in range(ROWS)
    ]

    assert board.is_full()
    assert not board.check_win(HUMAN)
    assert not board.check_win(AI)
    assert board.is_terminal()


def test_is_terminal():
    board = Board()

    for col in range(4):
        board.drop_piece(col, HUMAN)

    assert board.is_terminal()


def test_board_string():
    board = Board()

    assert isinstance(str(board), str)
