"""AI player with difficulty levels. Owner: Member 4."""

from ai.alphabeta import alphabeta
from ai.search_stats import SearchStats
from game.constants import AI, DIFFICULTY_DEPTH, INF
from game.player import Player


class AIPlayer(Player):
    """An AI opponent whose search depth comes from its difficulty level.

    easy   -> shallow search, makes mistakes
    medium -> balanced
    hard   -> deepest search the heuristic can handle
    """

    def __init__(self, player_id=AI, difficulty="medium"):
        super().__init__("AI", player_id)
        self.player_id = player_id
        self.difficulty = difficulty
        self.last_stats = None

    @property
    def depth(self):
        """Return the search depth for the current difficulty."""
        if self.difficulty not in DIFFICULTY_DEPTH:
            raise ValueError(
                "Unknown difficulty {0!r}. Choose one of: {1}.".format(
                    self.difficulty,
                    ", ".join(sorted(DIFFICULTY_DEPTH)),
                )
            )

        return DIFFICULTY_DEPTH[self.difficulty]

    def get_move(self, board):
        """Pick depth from DIFFICULTY_DEPTH, run alphabeta, return the column."""
        valid_moves = board.get_valid_moves()

        if not valid_moves:
            raise ValueError("No valid moves left on the board.")

        depth = self.depth

        # Nothing to search: only one column is open.
        if len(valid_moves) == 1:
            return valid_moves[0]

        stats = SearchStats()
        best_col, _score = alphabeta(board, depth, -INF, INF, True, stats)
        self.last_stats = stats

        # alphabeta returns None when the root itself is terminal.
        if best_col is None or best_col not in valid_moves:
            return valid_moves[0]

        return best_col

    def __str__(self):
        return "{0} ({1})".format(self.name, self.difficulty)
