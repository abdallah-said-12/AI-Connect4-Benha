"""Entry point: start a Connect 4 match. Owner: Member 5."""
from game.player import HumanPlayer, RandomPlayer
from game.game_controller import Game


def main():
    """Build the players and run one match."""
    human = HumanPlayer("You")
    ai = RandomPlayer("Computer")
    game = Game(human, ai)
    game.run()


if __name__ == "__main__":
    main()
