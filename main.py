"""Entry point: start a Connect 4 match. Owner: Member 5."""
from game.player import HumanPlayer
from game.game_controller import Game
from ai.ai_player import AIPlayer


def main():
    """Build the players and run one match."""
    human = HumanPlayer("Human")
    ai = AIPlayer(difficulty="medium")
    game = Game(human, ai)
    game.run()


if __name__ == "__main__":
    main()
