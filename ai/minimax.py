"""Plain Minimax. Owner: Member 2."""

from game.constants import (
    AI,
    HUMAN,
    MOVE_ORDER,
    WIN_SCORE,
)

from ai.heuristic import evaluate


def minimax(board, depth, maximizing, stats):
    """
    Return (best_col, score).

    maximizing=True means it is the AI's turn.
    maximizing=False means it is the HUMAN's turn.

    Call stats.visit() on every node.
    Never modify the original board: use board.copy().
    """

    # Count the current node
    stats.visit()

    # Check terminal states
    if board.check_win(AI):
        return None, WIN_SCORE + depth

    if board.check_win(HUMAN):
        return None, -WIN_SCORE - depth

    if board.is_full():
        return None, 0

    # Evaluate the board when maximum depth is reached
    if depth == 0:
        return None, evaluate(board, AI)

    valid_moves = board.get_valid_moves()

    # AI tries to maximize the score
    if maximizing:
        best_score = float("-inf")
        best_col = None

        for col in MOVE_ORDER:
            if col not in valid_moves:
                continue

            child_board = board.copy()
            child_board.drop_piece(col, AI)

            _, score = minimax(
                child_board,
                depth - 1,
                False,
                stats
            )

            if score > best_score:
                best_score = score
                best_col = col

        return best_col, best_score

    # Human tries to minimize the AI's score
    else:
        best_score = float("inf")
        best_col = None

        for col in MOVE_ORDER:
            if col not in valid_moves:
                continue

            child_board = board.copy()
            child_board.drop_piece(col, HUMAN)

            _, score = minimax(
                child_board,
                depth - 1,
                True,
                stats
            )

            if score < best_score:
                best_score = score
                best_col = col

        return best_col, best_score