"""Tests for Minimax, Alpha-Beta and SearchStats."""

import pytest

from game.board import Board
from game.constants import AI, HUMAN, WIN_SCORE, INF

from ai.minimax import minimax
from ai.alphabeta import alphabeta
from ai.search_stats import SearchStats
from ai.heuristic import evaluate


def create_ai_winning_board():
    board = Board()

    board.grid[5][0] = AI
    board.grid[5][1] = AI
    board.grid[5][2] = AI

    return board


def create_human_threat_board():
    board = Board()

    board.grid[5][0] = HUMAN
    board.grid[5][1] = HUMAN
    board.grid[5][2] = HUMAN

    return board


def create_test_board():
    """Create a board for real heuristic evaluation."""
    board = Board()

    board.drop_piece(3, AI)
    board.drop_piece(2, HUMAN)
    board.drop_piece(3, AI)
    board.drop_piece(4, HUMAN)

    return board


def test_minimax_finds_winning_move():
    board = create_ai_winning_board()
    stats = SearchStats()

    col, score = minimax(board, 1, True, stats)

    assert col == 3
    assert score >= WIN_SCORE


def test_alphabeta_finds_winning_move():
    board = create_ai_winning_board()
    stats = SearchStats()

    col, score = alphabeta(
        board, 1, -INF, INF, True, stats
    )

    assert col == 3
    assert score >= WIN_SCORE


def test_minimax_blocks_human_win():
    board = create_human_threat_board()
    stats = SearchStats()

    col, score = minimax(board, 2, True, stats)

    assert col == 3
    assert score > -WIN_SCORE


def test_alphabeta_blocks_human_win():
    board = create_human_threat_board()
    stats = SearchStats()

    col, score = alphabeta(
        board, 2, -INF, INF, True, stats
    )

    assert col == 3
    assert score > -WIN_SCORE


@pytest.mark.parametrize(
    "algorithm",
    [
        lambda b, s: minimax(b, 2, True, s),
        lambda b, s: alphabeta(b, 2, -INF, INF, True, s),
    ]
)
def test_search_does_not_modify_original_board(algorithm):
    board = create_ai_winning_board()
    original_grid = [row[:] for row in board.grid]

    stats = SearchStats()
    algorithm(board, stats)

    assert board.grid == original_grid


def test_search_stats():
    stats = SearchStats()

    assert stats.nodes_visited == 0

    stats.visit()
    stats.visit()

    assert stats.nodes_visited == 2
    assert stats.elapsed >= 0


def test_minimax_and_alphabeta_return_same_score():
    board = Board()

    minimax_stats = SearchStats()
    alphabeta_stats = SearchStats()

    _, minimax_score = minimax(
        board, 4, True, minimax_stats
    )

    _, alphabeta_score = alphabeta(
        board, 4, -INF, INF, True, alphabeta_stats
    )

    assert minimax_score == alphabeta_score


def test_alphabeta_visits_fewer_nodes(monkeypatch):
    monkeypatch.setattr("ai.minimax.evaluate", lambda b, p: 0)
    monkeypatch.setattr("ai.alphabeta.evaluate", lambda b, p: 0)

    board = Board()

    minimax_stats = SearchStats()
    alphabeta_stats = SearchStats()

    minimax(board, 4, True, minimax_stats)

    alphabeta(
        board, 4, -INF, INF, True, alphabeta_stats
    )

    assert alphabeta_stats.nodes_visited < minimax_stats.nodes_visited


def test_minimax_uses_real_heuristic():
    board = create_test_board()
    stats = SearchStats()

    expected_score = evaluate(board, AI)

    _, score = minimax(board, 0, True, stats)

    assert score == expected_score


def test_alphabeta_uses_real_heuristic():
    board = create_test_board()
    stats = SearchStats()

    expected_score = evaluate(board, AI)

    _, score = alphabeta(
        board, 0, -INF, INF, True, stats
    )

    assert score == expected_score


def test_minimax_and_alphabeta_same_score_with_real_heuristic():
    board = create_test_board()

    minimax_stats = SearchStats()
    alphabeta_stats = SearchStats()

    _, minimax_score = minimax(
        board, 3, True, minimax_stats
    )

    _, alphabeta_score = alphabeta(
        board, 3, -INF, INF, True, alphabeta_stats
    )

    assert minimax_score == alphabeta_score