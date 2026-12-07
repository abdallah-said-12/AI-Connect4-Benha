"""Text interface. Owner: Member 6."""

from game.constants import COLS, EMPTY, HUMAN, AI
from ui.input_validator import parse_column

SYMBOLS = {EMPTY: ".", HUMAN: "X", AI: "O"}


def show_board(board):
    """Print the board, with the column numbers underneath."""
    lines = []

    for row in board.grid:
        lines.append(" ".join(SYMBOLS[cell] for cell in row))

    lines.append(" ".join(str(col + 1) for col in range(COLS)))

    print("\n".join(lines))
    print()


def show_message(text):
    """Print a message for the player."""
    print(text)


def ask_move(board):
    """Loop until the user gives a valid column, return 0..6."""
    while True:
        text = input("Your move, column 1-{0}: ".format(COLS))
        col, error = parse_column(text, board)

        if error is None:
            return col

        print(error)
