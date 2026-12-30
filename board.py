"""Mancala board model and rule engine.

This module contains the Board class, which stores the pits and
stores of a Mancala game and applies the game rules:
sowing stones, skipping the opponent's store and captures.
"""


class Board:
    """A Mancala board.

    The board is made up of a matrix with 2 rows. With each row
    representing a player's pits. Each pit contains the exact same
    number of stones at the start and the last column
    of each row is that player's store.

    Attributes:
        nr_pits: Number of pits on each player's side.
        nr_stones: Number of stones placed in each pit at the start.
        board: The 2-row matrix of stone counts, created by
            setup_board().
        last_path: List of (row, col) slots that received a stone
            in the last move, in order. Created by move().
        current_player: The player whose turn it is, 1 or 2.
            Set to 1 by setup_board() and switched by move().
    """

    def __init__(self, nr_pits, nr_stones):
        """Create a board with the given size.

        Args:
            nr_pits: Number of pits on each player's side.
            nr_stones: Number of stones in each pit at the start.

        Raises:
            ValueError: If nr_pits or nr_stones is less than 1.
        """
        if nr_pits < 1:
            raise ValueError("Invalid number of pits")
        if nr_stones < 1:
            raise ValueError("Invalid number of stones")
        self.nr_pits = nr_pits
        self.nr_stones = nr_stones

    def setup_board(self):
        """Fill every pit with nr_stones and empty both stores.

        Also sets current_player to 1, so player 1 starts.

        Returns:
            The new board matrix.
        """
        self.current_player = 1
        self.board = [
            [self.nr_stones] * self.nr_pits + [0],
            [self.nr_stones] * self.nr_pits + [0],
        ]
        return self.board

    def print_board(self):
        """Print the board from player 1's side.

        Player 1's pits are at the bottom, player 2's pits on top.
        """
        print("Player 2:", self.board[1][:-1][::-1],
              "store:", self.board[1][-1])
        print("Player 1:", self.board[0][:-1],
              "store:", self.board[0][-1])

    def print_reverse_board(self):
        """Print the board from player 2's side.

        Player 2's pits are at the bottom, player 1's pits on top.
        """
        print("Player 1:", self.board[0][:-1][::-1],
              "store:", self.board[0][-1])
        print("Player 2:", self.board[1][:-1],
              "store:", self.board[1][-1])

    def move(self, pit, player):
        """Play all stones from one pit for the given player.

        The stones from the chosen pit are moved with each stone going
        into the next pit and then the next one after that if it
        reaches the end of the player's side it puts a stone in the
        store before it goes to the opponent's side. The function
        returns whether the last stone ends up in the player's store
        (because he should get another turn). The function
        checks for captures if a player's last stone ends up in
        one of their own pits that is empty they capture all the
        opponent's stones in the opposite pit. It also saves every
        slot that receives a stone, in order, in last_path. At
        the end it passes the turn to the other player unless
        there is an extra turn.

        Args:
            pit: Pit number on the player's side, from 1 to nr_pits.
            player: The player making the move, 1 or 2.

        Returns:
            True if the last stone landed in the player's own store,
            which gives the player an extra turn; False otherwise.

        Raises:
            ValueError: If the player or pit number is invalid,
                if it is not this player's turn or
                the chosen pit is empty.
        """
        if player != 1 and player != 2:
            raise ValueError("Invalid player")
        if player != self.current_player:
            raise ValueError(f"It is player {self.current_player}'s turn")
        if pit < 1 or pit > self.nr_pits:
            raise ValueError("Invalid pit")
        row = player - 1
        col = pit - 1
        if self.board[row][col] == 0:
            raise ValueError("Pit is empty")
        stones = self.board[row][col]
        self.board[row][col] = 0
        self.last_path = []
        while stones > 0:
            col = col + 1
            if col > self.nr_pits:
                row = 1 - row
                col = 0
            if col == self.nr_pits and row != player - 1:
                continue
            self.board[row][col] += 1
            self.last_path.append((row, col))
            stones -= 1
        own_row = player - 1
        opposite_col = self.nr_pits - 1 - col
        if (row == own_row and col != self.nr_pits
                and self.board[row][col] == 1
                and self.board[1 - row][opposite_col] > 0):
            captured = self.board[1 - row][opposite_col] + 1
            self.board[row][self.nr_pits] += captured
            self.board[1 - row][opposite_col] = 0
            self.board[row][col] = 0
        extra_turn = row == own_row and col == self.nr_pits
        if not extra_turn:
            self.current_player = 3 - self.current_player
        return extra_turn

    def check_win(self):
        """Check if the game ended and who won the game.

        It goes through each pit and checks if there is at least one
        stone left. If there are no stones in any pits on a row the game
        ends, it will then take all the stones from the other player's
        pits and add them to the store it then compares the amount of
        stones in each store to find the winner.

        Returns:
            -1 if the game hasn't ended
            0 if the game is a draw
            1 or 2 for the winner
        """
        ok = True
        for row in range(2):
            for col in range(self.nr_pits):
                if self.board[row][col] != 0:
                    ok = False
            if ok:
                other = 1 - row
                for col in range(self.nr_pits):
                    self.board[other][self.nr_pits] += self.board[other][col]
                    self.board[other][col] = 0
                if self.board[0][self.nr_pits] > self.board[1][self.nr_pits]:
                    return 1
                if self.board[1][self.nr_pits] > self.board[0][self.nr_pits]:
                    return 2
                return 0
            ok = True
        return -1

    def legal_moves(self, player):
        """Find all legal moves.

        Goes through each pit and checks if there is at least one
        stone inside, every pit that does have at least one stone is
        put in the moves list.

        Args:
            player: The player whose moves are listed.

        Returns:
            A list of pit numbers that have at least one stone.
        """
        row = player - 1
        moves = []
        for col in range(self.nr_pits):
            if self.board[row][col] > 0:
                moves.append(col + 1)
        return moves

    def to_dict(self):
        """Turn the board into a dictionary.

        Returns:
            A dictionary with the following keys:
            nr_pits: the number of pits.
            nr_stones: the number of stones.
            board: the board.
            current_player: the current player.
        """
        return {
            "nr_pits": self.nr_pits,
            "nr_stones": self.nr_stones,
            "board": self.board,
            "current_player": self.current_player,
        }

    def load_dict(self, data):
        """Load the board from the dictionary.

        Takes the information from data and changes
        the values of the board so it matches, raises
        ValueError if the board is damaged.

        Args:
            data: A dictionary with the following keys:
                nr_pits: the number of pits.
                nr_stones: the number of stones.
                board: the board.
                current_player: the current player.

        Raises:
            KeyError: If a key is missing.
            ValueError: If the board has the wrong shape.
        """
        nr_pits = data["nr_pits"]
        nr_stones = data["nr_stones"]
        board = data["board"]
        current_player = data["current_player"]
        if (len(board) != 2 or len(board[0]) != nr_pits + 1
                or len(board[1]) != nr_pits + 1):
            raise ValueError("Saved game is damaged")
        self.nr_pits = nr_pits
        self.nr_stones = nr_stones
        self.board = board
        self.current_player = current_player