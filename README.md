# Connect 4 AI

AI course project (2026/2027). Human vs AI Connect 4 using Minimax with Alpha-Beta Pruning.

## Run
```
pip install -r requirements.txt
python main.py
```

## Test
```
pytest
```

## Structure
- game/       board, players, game loop, constants
- ai/         heuristic, minimax, alpha-beta, AI player
- ui/         CLI, input validation, GUI (bonus)
- tests/      pytest tests
- benchmarks/ Minimax vs Alpha-Beta comparison
- docs/       presentation

## Team
| Member | Task | Files |
|--------|------|-------|
| 1 | Board and Rules | game/board.py, tests/test_board.py |
| 2 | Minimax and Alpha-Beta | ai/minimax.py, ai/alphabeta.py, ai/search_stats.py |
| 3 | Heuristic | ai/heuristic.py |
| 4 | AIPlayer and Difficulty | ai/ai_player.py, tests/test_ai.py |
| 5 | Players and Game Controller | game/player.py, game/game_controller.py, main.py |
| 6 | CLI and Input Validation | ui/cli.py, ui/input_validator.py, tests/test_validation.py |

Team leader owns game/constants.py and README.md. Nobody else edits them.

Bonus (after the first 4 tasks are merged): GUI (ui/gui.py), Benchmark (benchmarks/), Difficulty comparison.
Presentation and README are required, not bonus: every member prepares slides for their own part.

## Git rules
- Never push directly to main.
- One branch per task: `git checkout -b feature/<name>`
- Open a Pull Request, the leader reviews and merges.
- `git pull origin main` before starting each day.
