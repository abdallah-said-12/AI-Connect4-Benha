"""Compare Minimax and Alpha-Beta: time and nodes per depth. Owner: bonus team."""

from game.board import Board
from game.constants import AI, HUMAN, DIFFICULTY_DEPTH, INF

from ai.minimax import minimax
from ai.alphabeta import alphabeta
from ai.search_stats import SearchStats


def create_benchmark_board():
    """Create a non-empty board for algorithm comparison."""
    board = Board()

    moves = [
        (3, AI),
        (2, HUMAN),
        (3, AI),
        (4, HUMAN),
        (2, AI),
        (4, HUMAN),
        (1, AI),
        (5, HUMAN),
    ]

    for col, player in moves:
        board.drop_piece(col, player)

    return board


def run_benchmark():
    """Run Minimax and Alpha-Beta at different search depths."""

    board = create_benchmark_board()

    print("\nMinimax vs Alpha-Beta Benchmark")
    print("=" * 85)

    print(
        f"{'Depth':<10}"
        f"{'Algorithm':<18}"
        f"{'Nodes Visited':<20}"
        f"{'Time (seconds)':<18}"
    )

    print("-" * 85)

    for difficulty, depth in DIFFICULTY_DEPTH.items():

        # Run Minimax
        minimax_stats = SearchStats()

        minimax_col, minimax_score = minimax(
            board,
            depth,
            True,
            minimax_stats
        )

        print(
            f"{depth:<10}"
            f"{'Minimax':<18}"
            f"{minimax_stats.nodes_visited:<20}"
            f"{minimax_stats.elapsed:<18.6f}"
        )

        # Run Alpha-Beta
        alphabeta_stats = SearchStats()

        alphabeta_col, alphabeta_score = alphabeta(
            board,
            depth,
            -INF,
            INF,
            True,
            alphabeta_stats
        )

        print(
            f"{depth:<10}"
            f"{'Alpha-Beta':<18}"
            f"{alphabeta_stats.nodes_visited:<20}"
            f"{alphabeta_stats.elapsed:<18.6f}"
        )

        # Verify that both algorithms return the same score
        if minimax_score == alphabeta_score:
            print("Result Check: PASSED - Both algorithms returned the same score.")
        else:
            print("Result Check: FAILED - Scores are different!")
            raise AssertionError(
                f"Score mismatch at depth {depth}: "
                f"Minimax={minimax_score}, Alpha-Beta={alphabeta_score}"
            )

        # Calculate node reduction percentage
        reduction = (
            (minimax_stats.nodes_visited - alphabeta_stats.nodes_visited)
            / minimax_stats.nodes_visited
        ) * 100

        print(f"Node Reduction: {reduction:.2f}%")
        print("-" * 85)


if __name__ == "__main__":
    run_benchmark()