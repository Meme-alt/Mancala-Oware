"""Console demo for the Mancala rule engine.

Asks for the board size, then repeatedly asks for a player and a
pit, applies the move and prints the board. Invalid input is
reported and asked again.
"""
from board import Board


def read_int(message):
    """Ask the user for a whole number until one is entered.

    Args:
        message: The prompt shown to the user.

    Returns:
        The number the user entered, as an int.
    """
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Please enter a whole number.")


while True:
    try:
        nr_pits = int(input("Input the number of pits: "))
        nr_stones = int(input("Input the number of stones: "))
        board = Board(nr_pits, nr_stones)
        break
    except ValueError as error:
        print("Error:", error)
board.setup_board()
board.print_board()
while True:
    player = read_int("Input the player: ")
    if player == 1:
        board.print_board()
    else:
        board.print_reverse_board()
    pit = read_int("Input the pit: ")
    try:
        board.move(pit, player)
    except ValueError as error:
        print("Error:", error)
        continue
    if player == 1:
        board.print_board()
    else:
        board.print_reverse_board()