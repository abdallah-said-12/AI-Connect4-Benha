"""Input validation. Owner: Member 6.
The ONLY place that converts user columns 1..7 to code columns 0..6."""

from game.constants import COLS


def parse_column(text, board):
    """Return (col_index, error_message).
    On success: (0..6, None). On failure: (None, clear message).
    Check: is a number, in range 1..7, column not full."""
    text = str(text).strip()

    if not text.isdigit():
        return None, "Enter a column number from 1 to {0}.".format(COLS)

    number = int(text)

    if number < 1 or number > COLS:
        return None, "Column must be between 1 and {0}.".format(COLS)

    col = number - 1

    if not board.is_valid_move(col):
        return None, "Column {0} is full. Pick another one.".format(number)

    return col, None
