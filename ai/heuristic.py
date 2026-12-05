"""Board evaluation. Owner: Member 3."""


def evaluate(board, player):
    """Score a non-terminal board from player's point of view.
    Use windows of 4 cells, plus a bonus for the center column.
    Suggested: 3 own + 1 empty = +5, 2 own + 2 empty = +2, 3 opponent + 1 empty = -4."""
    raise NotImplementedError
from game.constants import ROWS, COLS, CONNECT, EMPTY, HUMAN, AI

# Weights (tune these)
SCORE_THREE_OWN = 5     
SCORE_TWO_OWN = 2       
SCORE_THREE_OPP = -4    
CENTER_BONUS = 3        
CENTER_COL = COLS // 2


def score_window(window, player, opponent):

    own = window.count(player)
    opp = window.count(opponent)
    empty = window.count(EMPTY)

    if own == CONNECT - 1 and empty == 1:
        return SCORE_THREE_OWN

    if own == CONNECT - 2 and empty == 2:
        return SCORE_TWO_OWN

    if opp == CONNECT - 1 and empty == 1:
        return SCORE_THREE_OPP

    return 0


def evaluate(board, player):
    
    if player not in (HUMAN, AI):
        raise ValueError("Invalid player.")

    if player == AI:
        opponent = HUMAN
    else:
        opponent = AI

    grid = board.grid
    score = 0

    # 1. Center column bonus
    for row in range(ROWS):
        if grid[row][CENTER_COL] == player:
            score += CENTER_BONUS

    # 2. Horizontal windows
    for row in range(ROWS):
        for col in range(COLS - CONNECT + 1):
            window = [grid[row][col + i] for i in range(CONNECT)]
            score += score_window(window, player, opponent)

    # 3. Vertical windows
    for row in range(ROWS - CONNECT + 1):
        for col in range(COLS):
            window = [grid[row + i][col] for i in range(CONNECT)]
            score += score_window(window, player, opponent)

    # 4. Diagonal windows going down-right
    for row in range(ROWS - CONNECT + 1):
        for col in range(COLS - CONNECT + 1):
            window = [grid[row + i][col + i] for i in range(CONNECT)]
            score += score_window(window, player, opponent)

    # 5. Diagonal windows going up-right
    for row in range(CONNECT - 1, ROWS):
        for col in range(COLS - CONNECT + 1):
            window = [grid[row - i][col + i] for i in range(CONNECT)]
            score += score_window(window, player, opponent)

    return score
