# Sudoku CSP Solver

A desktop Sudoku application built with Python and Tkinter. It combines constraint propagation with search, generates puzzles at three difficulty levels, validates entered boards, visualizes solving steps, and provides hints using the Minimum Remaining Values (MRV) heuristic.

## Features

- 9x9 interactive Sudoku grid
- Constraint-satisfaction solving with AC-3
- Backtracking with AC-3 (MAC) for puzzles that AC-3 cannot solve alone
- Animated arc-consistency trace
- Random puzzle generation for Easy, Intermediate, and Hard difficulty
- MRV-based hint system
- Real-time duplicate detection
- Board validation before solving
- Keyboard arrow navigation
- Clear visual states for given, solved, hinted, and conflicting cells

## How It Works

Each empty board cell starts with a domain containing values `1` through `9`.

1. **Initialize domains**: Given values become singleton domains.
2. **Run AC-3**: The solver repeatedly removes values that cannot match an adjacent cell.
3. **Choose a value**: If a puzzle remains unresolved, the solver uses MRV to select the most constrained cell.
4. **Backtrack with AC-3**: Search tries a candidate value, reapplies AC-3, and backtracks if an inconsistency is found.

The application reports whether the board was solved using pure AC-3 or AC-3 with backtracking, along with elapsed time and the number of domain revisions.

## Project Structure

```text
Sudoku/
├── main.py      # Tkinter interface, controls, validation, and animation
├── solver.py    # CSP domains, AC-3, MAC backtracking, puzzles, and hints
└── README.md
```

## Requirements

- Python 3
- Tkinter

Tkinter is included with most standard Python installations. On some Linux distributions, it may need to be installed separately.

## Run the Application

Clone the repository and start the program from the project directory:

```bash
git clone https://github.com/AdhamHamdy14/Sudoku-Solver.git
cd Sudoku-Solver
python main.py
```

On Windows, if `python` is not available:

```powershell
py main.py
```

## Using the Application

### Enter or import a board

1. Click a cell and enter one digit from `1` to `9`.
2. Use the arrow keys to move between cells.
3. Conflicting entries are highlighted in red.

### Generate a puzzle

1. Select `Easy`, `Intermediate`, or `Hard`.
2. Click **Generate Puzzle (Mode 1)**.

Generated puzzles contain 32, 45, or 54 removed cells for Easy, Intermediate, and Hard respectively.

### Solve

Click **Solve with AC-3**.

- Solved cells appear in light blue.
- The AC-3 trace is displayed in the log panel.
- Enable **Animate AC-3 Steps** to see domains and assignments update during solving.
- Disable it to solve immediately and print the trace as log messages.

The solver validates duplicates and confirms that a board has at least one solution before displaying a result.

### Get a hint

Click **Hint (MRV)**. The application validates the current board, solves it in the background, and reveals a value in the empty cell with the smallest remaining domain.

### Clear

Click **Clear All** to reset the grid and trace log.

## Core Solver API

The solver module also exposes reusable functions:

| Function | Purpose |
|---|---|
| `is_valid(board, row, col, num)` | Checks row, column, and 3x3 block constraints |
| `validate_initial_board(board)` | Checks conflicts and solvability |
| `solve_csp(board, record_steps=True)` | Runs AC-3 and MAC backtracking |
| `generate_puzzle(difficulty)` | Generates an Easy, Intermediate, or Hard puzzle |
| `get_smart_hint(board)` | Finds the MRV hint cell and correct value |

Example:

```python
from solver import solve_csp

board = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

solved, steps, pure_ac3 = solve_csp(board)
print(solved)
print(f"Pure AC-3: {pure_ac3}; revisions: {len(steps)}")
```
