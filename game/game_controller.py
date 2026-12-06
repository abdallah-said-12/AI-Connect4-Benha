"""Game controller: runs one Connect 4 match. Owner: Member 5."""
from game.board import Board
from game.constants import HUMAN, AI


class Game:
    """Runs a match between a human player and the AI player.

    The Game owns the Board and the turn order. It knows nothing about
    how each player chooses a move; it only calls get_move().
    """

    def __init__(self, human, ai):
        self.board = Board()
        self.players = {HUMAN: human, AI: ai}
        self.current = HUMAN
        self.winner = None
        self.over = False

    def other(self, piece):
        """Return the other piece."""
        return AI if piece == HUMAN else HUMAN

    def play_turn(self):
        """Ask the current player for a move and apply it.

        Returns "win", "draw", "invalid" or "continue".
        """
        player = self.players[self.current]
        col = player.get_move(self.board)

        if not self.board.is_valid_move(col):
            return "invalid"

        self.board.drop_piece(col, self.current)

        if self.board.check_win(self.current):
            self.winner = self.current
            self.over = True
            return "win"

        if self.board.is_full():
            self.over = True
            return "draw"

        self.current = self.other(self.current)
        return "continue"

    def run(self, ui=None):
        """Play until someone wins or the board is full."""
        if ui is None:
            from ui import cli as ui

        ui.show_board(self.board)
        while not self.over:
            result = self.play_turn()
            ui.show_board(self.board)
            if result == "invalid":
                ui.show_message("Invalid move, try again.")
            elif result == "win":
                ui.show_message(self.players[self.winner].name + " wins!")
            elif result == "draw":
                ui.show_message("It is a draw.")
        return self.winner
