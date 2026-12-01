import time
import tkinter as tk
from tkinter import messagebox, ttk
from solver import (
    solve_backtracking,
    solve_csp,
    generate_puzzle,
    is_valid,
    validate_initial_board,
    get_smart_hint
)


class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku CSP Solver (AC-3 + Backtracking)")
        self.cells = {}
        self.initial_cells = set()
        self.is_animating = False

        self.vcmd = (self.root.register(self.validate_input), '%P')

        self.create_top_controls()
        self.create_main_layout()
        self.create_bottom_buttons()

    def validate_input(self, P):
        if P == "" or (P.isdigit() and len(P) == 1 and P != '0'):
            return True
        return False

    def create_top_controls(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=(10, 5), padx=10, fill=tk.X)

        tk.Label(top_frame, text="Difficulty:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 5))
        self.difficulty_var = tk.StringVar(value="Easy")
        diff_menu = ttk.Combobox(
            top_frame, textvariable=self.difficulty_var,
            values=["Easy", "Intermediate", "Hard"], state="readonly", width=12
        )
        diff_menu.pack(side=tk.LEFT, padx=5)

        tk.Button(
            top_frame, text="Generate Puzzle (Mode 1)", command=self.load_random_puzzle,
            bg="#2196F3", fg="white", font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT, padx=5)

        self.visualize_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            top_frame, text="Animate AC-3 Steps", variable=self.visualize_var,
            font=('Arial', 9)
        ).pack(side=tk.RIGHT, padx=5)

    def create_main_layout(self):
        container = tk.Frame(self.root)
        container.pack(padx=10, pady=5)

        grid_frame = tk.Frame(container, bg="black", bd=2)
        grid_frame.pack(side=tk.LEFT, padx=(0, 10))

        for r in range(9):
            for c in range(9):
                pad_x = (2, 0) if c % 3 == 0 and c != 0 else (1, 0)
                pad_y = (2, 0) if r % 3 == 0 and r != 0 else (1, 0)

                cell_frame = tk.Frame(grid_frame, bg="black", width=52, height=52)
                cell_frame.grid(row=r, column=c, padx=pad_x, pady=pad_y)
                cell_frame.pack_propagate(False)

                entry = tk.Entry(
                    cell_frame, font=('Arial', 18, 'bold'),
                    justify='center', bd=0, bg="white", fg="black",
                    disabledbackground="#D6D6D6", disabledforeground="#111111",
                    validate="key", validatecommand=self.vcmd
                )
                entry.pack(fill=tk.BOTH, expand=True)
                self.cells[(r, c)] = entry

                entry.bind('<KeyPress>', lambda e, r=r, c=c: self.handle_navigation(e, r, c))
                entry.bind('<KeyRelease>', lambda e: self.check_duplicates())

        log_frame = tk.Frame(container)
        log_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(log_frame, text="Arc Consistency (AC-3) Trace Log:", font=('Arial', 10, 'bold')).pack(anchor="w")

        text_container = tk.Frame(log_frame)
        text_container.pack(fill=tk.BOTH, expand=True, pady=(5, 5))

        scrollbar = tk.Scrollbar(text_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.log_text = tk.Text(
            text_container, width=38, height=22, font=('Consolas', 9),
            yscrollcommand=scrollbar.set, state="disabled", bg="#FAFAFA"
        )
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)

        self.stats_label = tk.Label(
            log_frame, text="Status: Ready (Mode 2: Enter board or Generate)",
            font=('Arial', 9, 'bold'), fg="#333333", justify="left"
        )
        self.stats_label.pack(anchor="w")

    def log_message(self, msg):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def clear_log(self):
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state="disabled")

    def load_random_puzzle(self):
        if self.is_animating:
            return
        self.clear_board()
        difficulty = self.difficulty_var.get()
        puzzle = generate_puzzle(difficulty)

        for r in range(9):
            for c in range(9):
                val = puzzle[r][c]
                if val != 0:
                    entry = self.cells[(r, c)]
                    entry.insert(0, str(val))
                    entry.config(state="disabled", disabledbackground="#D6D6D6", disabledforeground="#111111")
                    self.initial_cells.add((r, c))

        self.stats_label.config(text=f"Loaded {difficulty} puzzle. Play or click Solve.")
        self.log_message(f"--- Generated {difficulty} Puzzle ---")

    def check_duplicates(self):
        if self.is_animating:
            return

        for pos, entry in self.cells.items():
            if pos not in self.initial_cells and entry.cget("state") == "normal":
                entry.config(bg="white")

        temp_board = self.get_board_matrix()
        for r in range(9):
            for c in range(9):
                num = temp_board[r][c]
                if num != 0:
                    temp_board[r][c] = 0
                    if not is_valid(temp_board, r, c, num):
                        self.cells[(r, c)].config(bg="#FFCDD2")
                    temp_board[r][c] = num

    def handle_navigation(self, event, r, c):
        moves = {'Up': (r - 1, c), 'Down': (r + 1, c), 'Left': (r, c - 1), 'Right': (r, c + 1)}
        if event.keysym in moves:
            nr, nc = moves[event.keysym]
            if 0 <= nr < 9 and 0 <= nc < 9:
                self.cells[(nr, nc)].focus_set()

    def get_board_matrix(self):
        board = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[(r, c)].get().strip()
                row.append(int(val) if val.isdigit() and len(val) == 1 else 0)
            board.append(row)
        return board

    def solve_clicked(self):
        if self.is_animating:
            return

        board = self.get_board_matrix()
        self.clear_log()

        # Delegate initial conflict check and solvability check to solver.py
        ok, error_msg, given_positions = validate_initial_board(board)
        if not ok:
            messagebox.showerror("Error", error_msg)
            return

        self.initial_cells.update(given_positions)
        for pos in self.initial_cells:
            self.cells[pos].config(state="disabled", disabledbackground="#D6D6D6", disabledforeground="#111111")

        start_time = time.perf_counter()
        solved_board, steps_log, pure_ac3 = solve_csp(board, record_steps=True)
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        if solved_board is None:
            messagebox.showerror("Error", "CSP Solver failed to find a solution.")
            return

        if self.visualize_var.get():
            self.animate_steps(steps_log, solved_board, elapsed_ms, pure_ac3)
        else:
            for step in steps_log:
                xi, xj = step["arc"]
                if xj == "GUESS":
                    self.log_message(f"[MAC Guess] {xi} = {step['new_domain'][0]}")
                else:
                    self.log_message(f"Arc {xi}->{xj}: -{step['removed']} => {step['new_domain']}")
            self.display_final_board(solved_board, elapsed_ms, len(steps_log), pure_ac3)

    def animate_steps(self, steps_log, solved_board, elapsed_ms, pure_ac3):
        self.is_animating = True
        for step in steps_log:
            xi, xj = step["arc"]
            snapshot = step["domains_snapshot"]

            if xj == "GUESS":
                self.log_message(f"[MAC Guess] {xi} = {step['new_domain'][0]}")
            else:
                self.log_message(f"Arc {xi}->{xj}: -{step['removed']} => {step['new_domain']}")

            for (r, c), dom in snapshot.items():
                if (r, c) not in self.initial_cells:
                    entry = self.cells[(r, c)]
                    entry.config(validate="none")
                    entry.delete(0, tk.END)
                    if len(dom) == 1:
                        entry.insert(0, str(dom[0]))
                        entry.config(font=('Arial', 18, 'bold'), bg="#E3F2FD", fg="#1976D2")
                    else:
                        dom_str = "".join(map(str, dom))
                        entry.insert(0, dom_str)
                        entry.config(font=('Arial', 7), bg="#FFF9C4", fg="#555555")

            self.root.update()
            time.sleep(0.015)

        self.is_animating = False
        self.display_final_board(solved_board, elapsed_ms, len(steps_log), pure_ac3)

    def display_final_board(self, solved_board, elapsed_ms, total_revisions, pure_ac3):
        for r in range(9):
            for c in range(9):
                if (r, c) not in self.initial_cells:
                    entry = self.cells[(r, c)]
                    entry.config(validate="none", font=('Arial', 18, 'bold'), bg="#E3F2FD", fg="#1976D2")
                    entry.delete(0, tk.END)
                    entry.insert(0, str(solved_board[r][c]))
                    entry.config(validate="key")

        method_str = "Pure AC-3" if pure_ac3 else "AC-3 + Backtracking (MAC)"
        self.stats_label.config(
            text=f"Solved via {method_str}\nTime: {elapsed_ms:.3f} ms | Domain Revisions: {total_revisions}"
        )
        self.log_message(f"=== Done ({method_str}) in {elapsed_ms:.3f} ms ===")

    def clear_board(self):
        if self.is_animating:
            return
        self.initial_cells.clear()
        self.clear_log()
        for entry in self.cells.values():
            entry.config(state="normal", validate="none", font=('Arial', 18, 'bold'), bg="white", fg="black")
            entry.delete(0, tk.END)
            entry.config(validate="key")
        self.stats_label.config(text="Status: Cleared")

    def give_hint(self):
        if self.is_animating:
            return

        board = self.get_board_matrix()
        cell, val, err = get_smart_hint(board)

        if cell is None:
            messagebox.showinfo("Hint", err)
            return

        r, c = cell
        entry = self.cells[(r, c)]
        entry.config(state="normal", validate="none")
        entry.delete(0, tk.END)
        entry.insert(0, str(val))
        entry.config(bg="#C8E6C9", fg="#2E7D32", font=('Arial', 18, 'bold'), validate="key")
        entry.focus_set()

        self.log_message(f"[Hint - MRV] Revealed cell ({r}, {c}) = {val}")
        self.stats_label.config(text=f"Hint: Cell ({r}, {c}) set to {val}")
        self.check_duplicates()

        self.initial_cells.add((r, c))
        entry.config(
            state="disabled",
            disabledbackground="#C8E6C9",
            disabledforeground="#1B5E20",
            font=('Arial', 18, 'bold'),
            validate="key"
        )

    def create_bottom_buttons(self):
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame, text="Solve with AC-3", command=self.solve_clicked,
            bg="#4CAF50", fg="white", font=('Arial', 10, 'bold'), width=16
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="Clear All", command=self.clear_board,
            bg="#f44336", fg="white", font=('Arial', 10, 'bold'), width=14
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="Hint (MRV)", command=self.give_hint,
            bg="#FF9800", fg="white", font=('Arial', 10, 'bold'), width=12
        ).pack(side=tk.LEFT, padx=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()