"""Owner: Member 4. Test: AI blocks 3 in a row, AI completes 4 when it can."""
"""Tests for the heuristic evaluation. Owner: Member 3."""
from game.board import Board
from game.constants import HUMAN, AI
from ai.heuristic import evaluate


def test_empty_board_scores_zero():
    """An empty board is neutral."""
    board = Board()
    assert evaluate(board, AI) == 0


def test_three_own_with_one_empty():
    """Three AI pieces in a row with one empty space scores +5."""
    board = Board()
    for col in (0, 1, 2):
        board.drop_piece(col, AI)
    assert evaluate(board, AI) == 5


def test_two_own_with_two_empty():
    """Two AI pieces with two empty spaces scores +2."""
    board = Board()
    for col in (0, 1):
        board.drop_piece(col, AI)
    assert evaluate(board, AI) == 2


def test_three_opponent_with_one_empty():
    """Three human pieces with one empty space scores -4."""
    board = Board()
    for col in (0, 1, 2):
        board.drop_piece(col, HUMAN)
    assert evaluate(board, AI) == -4


def test_center_column_bonus():
    """One AI piece in the center column scores the center bonus, +3."""
    board = Board()
    board.drop_piece(3, AI)
    assert evaluate(board, AI) == 3


def test_invalid_player_raises():
    """Passing something that is not HUMAN or AI is an error."""
    board = Board()
    try:
        evaluate(board, 99)
    except ValueError:
        return
    raise AssertionError("evaluate should have raised ValueError")