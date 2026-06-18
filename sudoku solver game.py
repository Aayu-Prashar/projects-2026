def print_board(board):
    for i in range(9):
        for j in range(9):
            print(board[i][j], end=" ")
        print()

def find_empty(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i, j)  # row, col
    return None

def is_valid(board, num, pos):
    row, col = pos

    # Check row
    for j in range(9):
        if board[row][j] == num and j != col:
            return False

    # Check column
    for i in range(9):
        if board[i][col] == num and i != row:
            return False

    # Check 3x3 box
    box_x = col // 3
    box_y = row // 3

    for i in range(box_y * 3, box_y * 3 + 3):
        for j in range(box_x * 3, box_x * 3 + 3):
            if board[i][j] == num and (i, j) != pos:
                return False

    return True

def solve(board):
    empty = find_empty(board)
    if not empty:
        return True  # Solved!
    row, col = empty

    for num in range(1, 10):
        if is_valid(board, num, (row, col)):
            board[row][col] = num

            if solve(board):
                return True

            board[row][col] = 0  # Backtrack

    return False

def get_user_input():
    board = []
    print("Enter the Sudoku board row by row.")
    print("Use 0 for empty cells.")
    for i in range(9):
        while True:
            try:
                row = input(f"Row {i+1}: ").strip().split()
                if len(row) != 9:
                    raise ValueError("Row must have exactly 9 numbers.")
                row = [int(num) for num in row]
                if any(n < 0 or n > 9 for n in row):
                    raise ValueError("Each number must be between 0 and 9.")
                board.append(row)
                break
            except ValueError as ve:
                print(f"Invalid input: {ve}")
    return board

if __name__ == "__main__":
    sudoku_board = get_user_input()

    print("\nSolving Sudoku...\n")
    if solve(sudoku_board):
        print("Solved Sudoku board:\n")
        print_board(sudoku_board)
    else:
        print("No solution exists for the given board.")

