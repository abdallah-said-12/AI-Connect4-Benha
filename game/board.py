"""Board: the state of the game and its rules. Owner: Member 1."""
from game.constants import ROWS, COLS, CONNECT, EMPTY


class Board:
    """6x7 grid stored as a list of lists. Index as grid[row][col].
    Row 0 is the TOP row, row 5 is the BOTTOM row."""

    def __init__(self):
        """Create an empty board."""
        raise NotImplementedError

    def copy(self):
        """Return an independent copy (the AI uses it to try moves)."""
        raise NotImplementedError

    def is_valid_move(self, col):
        """True if col is in 0..COLS-1 and the column is not full."""
        raise NotImplementedError

    def get_valid_moves(self):
        """Return the list of columns that are not full."""
        raise NotImplementedError

    def get_next_open_row(self, col):
        """Return the lowest empty row index in col, or None if the column is full."""
        raise NotImplementedError

    def drop_piece(self, col, player):
        """Place player's piece in col and return the row it landed in.
        Raise ValueError if the move is invalid."""
        raise NotImplementedError

    def check_win(self, player):
        """True if player has CONNECT in a row: horizontal, vertical, two diagonals."""
        raise NotImplementedError

    def is_full(self):
        """True if no valid move is left (draw if nobody won)."""
        raise NotImplementedError

    def is_terminal(self):
        """True if someone won or the board is full."""
        raise NotImplementedError

    def __str__(self):
        """Printable board for the CLI."""
        raise NotImplementedError
