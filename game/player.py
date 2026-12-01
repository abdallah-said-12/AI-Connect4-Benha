"""Player classes. Owner: Member 5.
AIPlayer lives ONLY in ai/ai_player.py (no duplication)."""


class Player:
    """Base class. Every player has an id and returns a column."""

    def __init__(self, player_id):
        self.player_id = player_id

    def get_move(self, board):
        """Return the chosen column (0..6)."""
        raise NotImplementedError


class HumanPlayer(Player):
    """Asks the user for a column through the UI (ui.ask_move)."""

    def __init__(self, player_id, ui):
        super().__init__(player_id)
        self.ui = ui

    def get_move(self, board):
        raise NotImplementedError
