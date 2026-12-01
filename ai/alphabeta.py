"""Minimax with Alpha-Beta Pruning. Owner: Member 2.
Use MOVE_ORDER from constants for move ordering."""


def alphabeta(board, depth, alpha, beta, maximizing, stats):
    """Return (best_col, score).
    maximizing=True means it is the AI's turn, False means the HUMAN's turn.
    First call: alphabeta(board, depth, -INF, INF, True, stats).
    Call stats.visit() on every node. Never modify the original board: use board.copy()."""
    raise NotImplementedError
