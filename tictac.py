# Initialize board
board = ["-"] * 9

# Function to print the board
def print_board():
    print("\n" + board[0] + " | " + board[1] + " | " + board[2])
    print("--+---+--")
    print(board[3] + " | " + board[4] + " | " + board[5])
    print("--+---+--")
    print(board[6] + " | " + board[7] + " | " + board[8] + "\n")

# Function to handle a player's turn
def take_turn(player):
    print(f"{player}'s turn.")
    position = input("Choose a position from 1-9: ")

    while position not in [str(i) for i in range(1, 10)]:
        position = input("Invalid input. Choose a position from 1-9: ")

    position = int(position) - 1

    while board[position] != "-":
        position = int(input("Position already taken. Choose a different position: ")) - 1

    board[position] = player
    print_board()

# Function to check for a winner or tie
def check_game_over():
    win_conditions = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
        (0, 4, 8), (2, 4, 6)              # Diagonals
    ]

    for a, b, c in win_conditions:
        if board[a] == board[b] == board[c] != "-":
            return "win"
    if "-" not in board:
        return "tie"
    return "play"

# Main function to play the game
def play_game():
    print("Welcome to Tic-Tac-Toe!")
    print_board()
    current_player = "X"
    game_over = False

    while not game_over:
        take_turn(current_player)
        result = check_game_over()

        if result == "win":
            print(f"{current_player} wins! 🎉")
            game_over = True
        elif result == "tie":
            print("It's a tie! 🤝")
            game_over = True
        else:
            current_player = "O" if current_player == "X" else "X"

# Start the game
play_game()
