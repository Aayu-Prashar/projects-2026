def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num or board[i][col] == num:
            return False
    subgrid_row = (row // 3) * 3
    subgrid_col = (col // 3) * 3
    for i in range(3):
        for j in range(3):
            if board[subgrid_row + i][subgrid_col + j] == num:
                return False
    return True

def solve_sudoku(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve_sudoku(board):
                            return True
                        board[row][col] = 0
                return False
    return True

def print_board(board):
    for row in board:
        print(" ".join(str(num) if num != 0 else '.' for num in row))

board = []
for i in range(9):
    while True:
        try:
            row = list(map(int, input(f"Row {i+1}: ").split()))
            if len(row) == 9:
                board.append(row)
                break
            else:
                print("Please enter exactly 9 numbers.")
        except ValueError:
            print("Invalid input. Enter numbers only.")

print("Initial Sudoku Board:")
print_board(board)

if solve_sudoku(board):
    print("\nSolved Sudoku Board:")
    print_board(board)
else:
    print("No solution exists.")
