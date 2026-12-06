"""Players: who plays and how each one chooses a move. Owner: Member 5."""
from game.constants import HUMAN, AI
import random


class Player:
    """Base class for any player.

    Every player has a name and a piece (HUMAN or AI),
    and can choose a column to play in.
    """

    def __init__(self, name, piece):
        self.name = name
        self.piece = piece

    def get_move(self, board):
        """Return the column this player wants to play in.

        Subclasses must override this method.
        """
        raise NotImplementedError

    def __str__(self):
        return self.name


class HumanPlayer(Player):
    """A human playing from the keyboard."""

    def __init__(self, name="You"):
        super().__init__(name, HUMAN)

    def get_move(self, board):
        """Ask the UI for a column and return it."""
        from ui.cli import ask_move
        return ask_move(board)


class RandomPlayer(Player):
    """A temporary opponent that picks a random legal column.

    Used to test the game before the real AIPlayer is ready.
    """

    def __init__(self, name="Random", piece=AI):
        super().__init__(name, piece)

    def get_move(self, board):
        """Return a random column that is not full."""
        return random.choice(board.get_valid_moves())
