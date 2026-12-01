"""Game loop. Owner: Member 5."""


class Game:
    """Manages turns: get move, validate, apply, check result, switch turn."""

    def __init__(self, board, player1, player2, ui):
        raise NotImplementedError

    def play(self):
        """Run the full game and announce the result."""
        raise NotImplementedError
