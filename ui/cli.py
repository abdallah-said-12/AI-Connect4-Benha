"""Text interface. Owner: Member 6."""


class CLI:
    def show_board(self, board):
        raise NotImplementedError

    def ask_move(self, board):
        """Loop until the user gives a valid column, return 0..6."""
        raise NotImplementedError

    def show_message(self, text):
        raise NotImplementedError
