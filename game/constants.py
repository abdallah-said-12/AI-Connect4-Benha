"""Shared constants. Every number used in the project lives here only.
Owner: team leader. Ask before adding or changing anything."""

ROWS = 6
COLS = 7
CONNECT = 4

EMPTY = 0
HUMAN = 1
AI = 2

# Search depth per difficulty level
DIFFICULTY_DEPTH = {
    "easy": 2,
    "medium": 4,
    "hard": 6,
}

# Columns are 0..6 inside the code, shown to the user as 1..7.
# The conversion happens ONLY in ui/input_validator.py.

# Search order: center first gives better pruning
MOVE_ORDER = [3, 2, 4, 1, 5, 0, 6]

# Scores used by the search
WIN_SCORE = 1_000_000
INF = float("inf")
