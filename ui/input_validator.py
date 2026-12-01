"""Input validation. Owner: Member 6.
The ONLY place that converts user columns 1..7 to code columns 0..6."""


def parse_column(text, board):
    """Return (col_index, error_message).
    On success: (0..6, None). On failure: (None, clear message).
    Check: is a number, in range 1..7, column not full."""
    raise NotImplementedError
