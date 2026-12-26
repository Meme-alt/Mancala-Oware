"""Start the Mancala game.

Asks for the number of pits and stones in the console, then opens
the game window with a board of that size. Invalid sizes are
reported and asked again.
"""
from board import Board
from gui import MancalaGUI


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
    nr_pits = read_int("Input the number of pits: ")
    nr_stones = read_int("Input the number of stones: ")
    try:
        board = Board(nr_pits, nr_stones)
        break
    except ValueError as error:
        print("Error:", error)
board.setup_board()
app = MancalaGUI(board)
app.mainloop()