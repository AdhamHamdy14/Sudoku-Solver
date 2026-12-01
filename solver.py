import copy
import random
from collections import deque

# All 81 cells in the 9x9 Sudoku grid (row, column)
VARIABLES = [(r, c) for r in range(9) for c in range(9)]


def get_neighbors(row, col):
    """Return a set of all 20 neighboring cells (same row, column, or 3x3 box)."""
    neighbors = set()
    for i in range(9):
        if i != col:
            neighbors.add((row, i))
        if i != row:
            neighbors.add((i, col))

    start_row, start_col = row - row % 3, col - col % 3
    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            if (r, c) != (row, col):
                neighbors.add((r, c))

    return neighbors


# Precompute neighbors and all 81 * 20 = 1620 binary arcs
NEIGHBORS = {var: get_neighbors(*var) for var in VARIABLES}
ALL_ARCS = [(xi, xj) for xi in VARIABLES for xj in NEIGHBORS[xi]]


def is_valid(board, row, col, num):
    """Check if placing 'num' at (row, col) violates any Sudoku constraint."""
    for x in range(9):
        if board[row][x] == num or board[x][col] == num:
            return False

    start_row, start_col = row - row % 3, col - col % 3
    for i in range(3):
        for j in range(3):
            if board[i + start_row][j + start_col] == num:
                return False
    return True


def solve_backtracking(board):
    """
    Standard Backtracking solver.
    Used to validate that a user-input puzzle is solvable and to generate valid random puzzles.
    """
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve_backtracking(board):
                            return True
                        board[row][col] = 0
                return False
    return True


def validate_initial_board(board):
    """
    Validates user-entered board:
    1. Checks for immediate constraint conflicts (duplicates in row/col/box).
    2. Uses Backtracking to confirm the puzzle has at least one valid solution.
    Returns (is_valid_bool, error_message, set_of_given_cells).
    """
    given_positions = set()
    for r in range(9):
        for c in range(9):
            num = board[r][c]
            if num != 0:
                # Temporarily set board[r][c] = 0 so that the cell doesn't compare
                # itself with itself, and then we restore the original number.
                board[r][c] = 0
                if not is_valid(board, r, c, num):
                    board[r][c] = num
                    return False, "Constraint violation detected (duplicate numbers). Fix before solving.", given_positions
                board[r][c] = num
                given_positions.add((r, c))

    validation_copy = [row[:] for row in board]
    if not solve_backtracking(validation_copy):
        return False, "This board has NO valid solution!", given_positions

    return True, "", given_positions


def initialize_domains(board):
    """
    Initial Domain Reduction:
    - Pre-filled cells get a singleton domain [val].
    - Empty cells (0) get the full domain [1..9].
    """
    domains = {}
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            domains[(r, c)] = [val] if val != 0 else list(range(1, 10))
    return domains


def revise(domains, xi, xj, steps_log=None):
    """
    REVISE(csp, Xi, Xj):
    Removes values from domains[Xi] that have no consistent value in domains[Xj] (x != y).
    Returns True if domains[Xi] was modified.
    """
    revised = False
    for x in list(domains[xi]):
        if not any(x != y for y in domains[xj]):
            domains[xi].remove(x)
            revised = True
            if steps_log is not None:
                steps_log.append({
                    "arc": (xi, xj),
                    "removed": x,
                    "new_domain": list(domains[xi]),
                    "domains_snapshot": copy.deepcopy(domains)
                })
    return revised


def ac3(domains, queue=None, steps_log=None):
    """
    AC-3 Algorithm:
    Iteratively enforces arc consistency across all arcs using a FIFO queue.
    Returns False if a domain becomes empty (inconsistency detected), True otherwise.
    """
    if queue is None:
        queue = deque(ALL_ARCS)
    else:
        queue = deque(queue)

    while queue:
        xi, xj = queue.popleft()
        if revise(domains, xi, xj, steps_log):
            if len(domains[xi]) == 0:
                return False
            for xk in NEIGHBORS[xi] - {xj}:
                queue.append((xk, xi))
    return True


def is_solved(domains):
    """Check if every variable has a singleton domain."""
    return all(len(domains[var]) == 1 for var in VARIABLES)


def select_unassigned_variable_mrv(domains):
    """
    MRV (Minimum Remaining Values) Heuristic:
    Selects the unassigned cell (domain size > 1) with the fewest remaining legal values.
    """
    unassigned = [v for v in VARIABLES if len(domains[v]) > 1]
    return min(unassigned, key=lambda v: len(domains[v]))


def backtrack_with_ac3(domains, steps_log=None):
    """
    Intertwines Backtracking search with AC-3 inference (MAC) for hard puzzles
    that cannot be solved by pure arc consistency alone.
    """
    if is_solved(domains):
        return domains

    var = select_unassigned_variable_mrv(domains)
    for value in list(domains[var]):
        domains_copy = copy.deepcopy(domains)
        domains_copy[var] = [value]

        if steps_log is not None:
            steps_log.append({
                "arc": (var, "GUESS"),
                "removed": None,
                "new_domain": [value],
                "domains_snapshot": copy.deepcopy(domains_copy)
            })

        initial_arcs = [(neighbor, var) for neighbor in NEIGHBORS[var]]
        if ac3(domains_copy, queue=initial_arcs, steps_log=steps_log):
            result = backtrack_with_ac3(domains_copy, steps_log)
            if result is not None:
                return result

    return None


def solve_csp(board, record_steps=True):
    """
    Main CSP Solver entry point:
    1. Initializes domains.
    2. Applies AC-3 preprocessing.
    3. If not completely solved, falls back to Backtracking + AC-3 (MAC).
    Returns (solved_board, steps_log, pure_ac3_solved).
    """
    domains = initialize_domains(board)
    steps_log = [] if record_steps else None

    if not ac3(domains, steps_log=steps_log):
        return None, steps_log, False

    pure_ac3_solved = is_solved(domains)

    if not pure_ac3_solved:
        domains = backtrack_with_ac3(domains, steps_log=steps_log)
        if domains is None:
            return None, steps_log, False

    solved_board = [[domains[(r, c)][0] for c in range(9)] for r in range(9)]
    return solved_board, steps_log, pure_ac3_solved


def generate_puzzle(difficulty="Easy"):
    """
    Generates a valid, solvable Sudoku puzzle using Backtracking:
    1. Fills diagonal 3x3 boxes randomly and solves the board using Backtracking.
    2. Removes cells according to the selected difficulty level.
    """
    board = [[0 for _ in range(9)] for _ in range(9)]

    for box_start in range(0, 9, 3):
        nums = list(range(1, 10))
        random.shuffle(nums)
        idx = 0
        for r in range(box_start, box_start + 3):
            for c in range(box_start, box_start + 3):
                board[r][c] = nums[idx]
                idx += 1

    solve_backtracking(board)

    holes_map = {
        "Easy": 32,
        "Intermediate": 45,
        "Hard": 54
    }
    holes = holes_map.get(difficulty, 32)

    cells = list(VARIABLES)
    random.shuffle(cells)
    for r, c in cells[:holes]:
        board[r][c] = 0

    return board


def get_smart_hint(board):
    """
    Finds the best next cell to reveal using MRV heuristic on current AC-3 domains,
    and returns ((row, col), correct_value) from the valid CSP solution.
    """
    ok, error_msg, _ = validate_initial_board(board)
    if not ok:
        return None, None, error_msg

    # Solve in background without recording animation steps
    solved_board, _, _ = solve_csp(board, record_steps=False)
    if solved_board is None:
        return None, None, "No valid solution exists from the current board state."

    # Run AC-3 on current board to find the most constrained empty cell (MRV)
    current_domains = initialize_domains(board)
    ac3(current_domains)

    empty_cells = [(r, c) for r in range(9) for c in range(9) if board[r][c] == 0]
    if not empty_cells:
        return None, None, "Board is already complete!"

    # Pick the empty cell with the smallest remaining domain (MRV)
    best_cell = min(empty_cells, key=lambda pos: len(current_domains[pos]))
    r, c = best_cell
    return best_cell, solved_board[r][c], ""