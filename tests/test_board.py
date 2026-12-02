"""Owner: Member 1. Test horizontal, vertical, both diagonals, draw, full column."""
import pytest
from game.board import Board
from game.constants import ROWS, COLS, EMPTY, HUMAN, AI


def test_board_all():
    board = Board()

    assert len(board.grid) == ROWS
    assert len(board.grid[0]) == COLS
    assert all(cell == EMPTY for row in board.grid for cell in row)

    assert board.is_valid_move(3)
    assert not board.is_valid_move(-1)
    assert not board.is_valid_move(7)
    assert not board.is_valid_move("3")

    assert board.get_valid_moves() == list(range(COLS))

    assert board.get_next_open_row(3) == ROWS - 1
    assert board.get_next_open_row(-1) is None
    assert board.get_next_open_row(7) is None

    row = board.drop_piece(3, HUMAN)
    assert row == ROWS - 1
    assert board.grid[row][3] == HUMAN
    assert board.get_next_open_row(3) == ROWS - 2

    copied_board = board.copy()
    copied_board.drop_piece(3, AI)

    assert board.grid[ROWS - 2][3] == EMPTY
    assert copied_board.grid[ROWS - 2][3] == AI

    with pytest.raises(ValueError):
        board.drop_piece(7, HUMAN)

    with pytest.raises(ValueError):
        board.drop_piece(2, 5)

    horizontal_board = Board()
    for col in range(4):
        horizontal_board.drop_piece(col, HUMAN)
    assert horizontal_board.check_win(HUMAN)

    vertical_board = Board()
    for _ in range(4):
        vertical_board.drop_piece(0, AI)
    assert vertical_board.check_win(AI)

    diagonal_board = Board()
    diagonal_board.grid[5][0] = HUMAN
    diagonal_board.grid[4][1] = HUMAN
    diagonal_board.grid[3][2] = HUMAN
    diagonal_board.grid[2][3] = HUMAN
    assert diagonal_board.check_win(HUMAN)

    opposite_diagonal_board = Board()
    opposite_diagonal_board.grid[2][0] = AI
    opposite_diagonal_board.grid[3][1] = AI
    opposite_diagonal_board.grid[4][2] = AI
    opposite_diagonal_board.grid[5][3] = AI
    assert opposite_diagonal_board.check_win(AI)

    assert not board.check_win(HUMAN)
    assert not board.is_full()
    assert not board.is_terminal()

    winning_board = Board()
    for col in range(4):
        winning_board.drop_piece(col, HUMAN)
    assert winning_board.is_terminal()

    full_board = Board()
    full_board.grid = [[HUMAN for _ in range(COLS)] for _ in range(ROWS)]
    assert full_board.is_full()
    assert full_board.is_terminal()

    assert isinstance(str(board), str)