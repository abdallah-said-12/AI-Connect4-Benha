"""AI player with difficulty levels. Owner: Member 4."""
from game.player import Player


class AIPlayer(Player):
    def __init__(self, player_id, difficulty="medium"):
        super().__init__(player_id)
        self.difficulty = difficulty

    def get_move(self, board):
        """Pick depth from DIFFICULTY_DEPTH, run alphabeta, return the column."""
        raise NotImplementedError
