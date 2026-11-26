import tkinter as tk
from tkinter import messagebox
from solver import solve, is_valid

class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver Pro")
        self.cells = {}

        # Register the validation command
        self.vcmd = (self.root.register(self.validate_input), '%P')

        self.create_grid()
        self.create_buttons()

    def validate_input(self, P):
        # Only allow empty string or a single digit 1-9
        if P == "" or (P.isdigit() and len(P) == 1 and P != '0'):
            return True
        return False

    def create_grid(self):
        main_frame = tk.Frame(self.root, bg="black", bd=2)
        main_frame.pack(padx=10, pady=10)

        for r in range(9):
            for c in range(9):
                pad_x = (2, 0) if c % 3 == 0 and c != 0 else (1, 0)
                pad_y = (2, 0) if r % 3 == 0 and r != 0 else (1, 0)

                cell_frame = tk.Frame(main_frame, bg="black")
                cell_frame.grid(row=r, column=c, padx=pad_x, pady=pad_y)

                entry = tk.Entry(cell_frame, width=3, font=('Arial', 18, 'bold'),
                                 justify='center', bd=0, bg="white",
                                 validate="key", validatecommand=self.vcmd)
                entry.pack()

                self.cells[(r, c)] = entry

                # Bindings for navigation and real-time duplicate checking
                entry.bind('<KeyPress>', lambda e, r=r, c=c: self.handle_navigation(e, r, c))
                entry.bind('<KeyRelease>', lambda e: self.check_duplicates())

    def check_duplicates(self):
        # Reset all colors to white first
        for entry in self.cells.values():
            # If the text color is the "solved" blue, don't reset it to black
            current_fg = entry.cget("fg")
            entry.config(bg="white")

        # Create a temporary board matrix
        temp_board = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[(r, c)].get()
                row.append(int(val) if val else 0)
            temp_board.append(row)

        # Check each cell for conflicts
        for r in range(9):
            for c in range(9):
                num = temp_board[r][c]
                if num != 0:
                    temp_board[r][c] = 0 # Hide current cell to check against others
                    if not is_valid(temp_board, r, c, num):
                        self.cells[(r, c)].config(bg="#FFCDD2") # Light red background
                    temp_board[r][c] = num

    def handle_navigation(self, event, r, c):
        moves = {'Up': (r-1, c), 'Down': (r+1, c), 'Left': (r, c-1), 'Right': (r, c+1)}
        if event.keysym in moves:
            nr, nc = moves[event.keysym]
            if 0 <= nr < 9 and 0 <= nc < 9:
                self.cells[(nr, nc)].focus_set()

    def solve_clicked(self):
        # Final validation check before solving
        board = []
        original_entries = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[(r, c)].get()
                if val:
                    num = int(val)
                    row.append(num)
                else:
                    row.append(0)
            board.append(row)

        # Re-verify no red cells exist
        for r in range(9):
            for c in range(9):
                num = board[r][c]
                if num != 0:
                    board[r][c] = 0
                    if not is_valid(board, r, c, num):
                        messagebox.showerror("Error", "Please fix duplicate numbers before solving.")
                        return
                    board[r][c] = num
                    original_entries.append((r, c))

        if solve(board):
            for r in range(9):
                for c in range(9):
                    if (r, c) not in original_entries:
                        self.cells[(r, c)].delete(0, tk.END)
                        self.cells[(r, c)].insert(0, str(board[r][c]))
                        self.cells[(r, c)].config(bg="#E3F2FD", fg="#1976D2")
        else:
            messagebox.showerror("Error", "No solution exists!")

    def clear_board(self):
        for entry in self.cells.values():
            entry.delete(0, tk.END)
            entry.config(bg="white", fg="black")

    def create_buttons(self):
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Solve Board", command=self.solve_clicked,
                  bg="#4CAF50", fg="white", font=('Arial', 10, 'bold'), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Clear All", command=self.clear_board,
                  bg="#f44336", fg="white", font=('Arial', 10, 'bold'), width=12).pack(side=tk.LEFT, padx=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()