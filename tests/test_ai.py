"""Owner: Member 4. Test: AI blocks 3 in a row, AI completes 4 when it can."""

import pytest

from ai.ai_player import AIPlayer
from game.board import Board
from game.constants import (
    AI,
    DIFFICULTY_DEPTH,
    EMPTY,
    HUMAN,
    ROWS,
)

ALL_DIFFICULTIES = sorted(DIFFICULTY_DEPTH)


def build_ai_win_in_one():
    """AI has 0,1,2 on the bottom row and it is the AI's turn."""
    board = Board()
    board.drop_piece(0, AI)
    board.drop_piece(4, HUMAN)
    board.drop_piece(1, AI)
    board.drop_piece(5, HUMAN)
    board.drop_piece(2, AI)
    board.drop_piece(6, HUMAN)
    return board


def build_human_threat():
    """HUMAN has 0,1,2 on the bottom row and it is the AI's turn."""
    board = Board()
    board.drop_piece(0, HUMAN)
    board.drop_piece(6, AI)
    board.drop_piece(1, HUMAN)
    board.drop_piece(5, AI)
    board.drop_piece(2, HUMAN)
    return board


def build_full_board_except_one_column():
    """A full board with column 0 empty and no winner on it."""
    board = Board()

    pattern = [HUMAN, HUMAN, AI, AI, HUMAN, HUMAN, AI]

    board.grid = [
        pattern[:]
        if row % 2 == 0
        else [AI if cell == HUMAN else HUMAN for cell in pattern]
        for row in range(ROWS)
    ]

    for row in range(ROWS):
        board.grid[row][0] = EMPTY

    return board


@pytest.mark.parametrize("difficulty", ALL_DIFFICULTIES)
def test_ai_completes_four_when_it_can(difficulty):
    """The AI plays the winning column instead of anything else."""
    board = build_ai_win_in_one()
    ai = AIPlayer(difficulty=difficulty)

    col = ai.get_move(board)

    assert col == 3

    board.drop_piece(col, AI)
    assert board.check_win(AI)


@pytest.mark.parametrize("difficulty", ALL_DIFFICULTIES)
def test_ai_blocks_three_in_a_row(difficulty):
    """The AI stops the human from connecting four."""
    board = build_human_threat()
    ai = AIPlayer(difficulty=difficulty)

    col = ai.get_move(board)

    assert col == 3

    board.drop_piece(col, AI)
    board.drop_piece(3, HUMAN)

    assert not board.check_win(HUMAN)


def test_difficulty_sets_the_depth():
    """Each difficulty maps to its own search depth."""
    for difficulty, expected in DIFFICULTY_DEPTH.items():
        assert AIPlayer(difficulty=difficulty).depth == expected

    assert AIPlayer(difficulty="easy").depth < AIPlayer(difficulty="hard").depth


def test_default_difficulty_is_medium():
    """A player built with no difficulty is medium."""
    assert AIPlayer().difficulty == "medium"
    assert AIPlayer().depth == DIFFICULTY_DEPTH["medium"]


def test_unknown_difficulty_raises():
    """A difficulty that is not in the constants is refused."""
    ai = AIPlayer(difficulty="impossible")

    with pytest.raises(ValueError):
        ai.get_move(Board())


def test_move_is_a_valid_column():
    """On an empty board the AI returns a real column."""
    board = Board()
    col = AIPlayer(difficulty="easy").get_move(board)

    assert isinstance(col, int)
    assert not isinstance(col, bool)
    assert 0 <= col < 7
    assert board.is_valid_move(col)


def test_ai_never_picks_a_full_column():
    """A column that is already full is never chosen."""
    board = Board()

    for piece in (HUMAN, AI, HUMAN, AI, HUMAN, AI):
        board.drop_piece(3, piece)

    col = AIPlayer(difficulty="easy").get_move(board)

    assert col != 3
    assert board.is_valid_move(col)


def test_ai_takes_the_only_open_column():
    """When one column is left, that is the move."""
    board = build_full_board_except_one_column()
    ai = AIPlayer(difficulty="medium")

    assert board.get_valid_moves() == [0]
    assert ai.get_move(board) == 0


def test_ai_raises_when_the_board_is_full():
    """A full board has no move to give."""
    board = Board()
    pattern = [HUMAN, HUMAN, AI, AI, HUMAN, HUMAN, AI]

    board.grid = [
        pattern[:]
        if row % 2 == 0
        else [AI if cell == HUMAN else HUMAN for cell in pattern]
        for row in range(ROWS)
    ]

    assert board.is_full()

    with pytest.raises(ValueError):
        AIPlayer().get_move(board)


@pytest.mark.parametrize("difficulty", ALL_DIFFICULTIES)
def test_ai_does_not_modify_the_board(difficulty):
    """Thinking about a move leaves the real board untouched."""
    board = build_human_threat()
    before = [row[:] for row in board.grid]

    AIPlayer(difficulty=difficulty).get_move(board)

    assert board.grid == before


def test_ai_records_search_stats():
    """The last search leaves its node count on the player."""
    ai = AIPlayer(difficulty="medium")
    ai.get_move(Board())

    assert ai.last_stats is not None
    assert ai.last_stats.nodes_visited > 0
