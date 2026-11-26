def is_valid(board, row, col, num):
    for x in range(9):
        if board[row][x] == num: return False
    for x in range(9):
        if board[x][col] == num: return False

    start_row, start_col = row - row % 3, col - col % 3
    for i in range(3):
        for j in range(3):
            if board[i + start_row][j + start_col] == num: return False
    return True

def solve(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve(board): return True
                        board[row][col] = 0
                return False
    return True