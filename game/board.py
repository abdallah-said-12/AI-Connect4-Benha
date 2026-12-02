"""Board: the state of the game and its rules. Owner: Member 1."""

from game.constants import ROWS, COLS, CONNECT, EMPTY, HUMAN, AI


class Board:
    """6x7 grid stored as a list of lists.
    Index as grid[row][col].
    Row 0 is the TOP row, row 5 is the BOTTOM row.
    """

    def __init__(self):
        """Create an empty board."""
        self.grid = [
            [EMPTY for _ in range(COLS)]
            for _ in range(ROWS)
        ]

    def copy(self):
        """Return an independent copy of the board."""
        new_board = Board()
        new_board.grid = [row[:] for row in self.grid]
        return new_board

    def is_valid_move(self, col):
        """True if col is in range and the column is not full."""
        if not isinstance(col, int) or isinstance(col, bool):
            return False

        if col < 0 or col >= COLS:
            return False

        return self.grid[0][col] == EMPTY

    def get_valid_moves(self):
        """Return the list of columns that are not full."""
        return [
            col for col in range(COLS)
            if self.is_valid_move(col)
        ]

    def get_next_open_row(self, col):
        """Return the lowest empty row index in col, or None if full."""
        if not isinstance(col, int) or isinstance(col, bool):
            return None

        if col < 0 or col >= COLS:
            return None

        for row in range(ROWS - 1, -1, -1):
            if self.grid[row][col] == EMPTY:
                return row

        return None

    def drop_piece(self, col, player):
        """Place player's piece in col and return the row it landed in.
        Raise ValueError if the move is invalid.
        """
        if player not in (HUMAN, AI):
            raise ValueError("Invalid player.")

        if not self.is_valid_move(col):
            raise ValueError("Invalid move.")

        row = self.get_next_open_row(col)
        self.grid[row][col] = player

        return row

    def check_win(self, player):
        """True if player has CONNECT in a row:
        horizontal, vertical, or diagonal.
        """

        for row in range(ROWS):
            for col in range(COLS - CONNECT + 1):
                if all(
                    self.grid[row][col + offset] == player
                    for offset in range(CONNECT)
                ):
                    return True

        for row in range(ROWS - CONNECT + 1):
            for col in range(COLS):
                if all(
                    self.grid[row + offset][col] == player
                    for offset in range(CONNECT)
                ):
                    return True

        for row in range(CONNECT - 1, ROWS):
            for col in range(COLS - CONNECT + 1):
                if all(
                    self.grid[row - offset][col + offset] == player
                    for offset in range(CONNECT)
                ):
                    return True

        for row in range(ROWS - CONNECT + 1):
            for col in range(COLS - CONNECT + 1):
                if all(
                    self.grid[row + offset][col + offset] == player
                    for offset in range(CONNECT)
                ):
                    return True

        return False

    def is_full(self):
        """True if no valid move is left."""
        return len(self.get_valid_moves()) == 0

    def is_terminal(self):
        """True if someone won or the board is full."""
        return (
            self.check_win(HUMAN)
            or self.check_win(AI)
            or self.is_full()
        )

    def __str__(self):
        """Return a printable representation of the board."""
        return "\n".join(
            " ".join(str(cell) for cell in row)
            for row in self.grid
        )
    