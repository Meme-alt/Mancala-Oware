"""Mancala AI player.

This module contains the AI class, which is responsible for
choosing the moves of the computer player.
"""
import random


class AI:
    """The AI which can play against the player.

    Attributes:
        board: The Board object of the game.
        nr_pits: The number of pits on each side.
        player: The player the AI controls, 1 or 2.
    """

    def __init__(self, board, nr_pits, player):
        """Store the values the AI needs in order to make decisions.

        Args:
            board: The Board object of the game.
            nr_pits: The number of pits on each side.
            player: The player the AI controls, 1 or 2.
        """
        self.board = board
        self.nr_pits = nr_pits
        self.player = player

    def random_bot(self):
        """Randomly choose a pit.

        Picks a pit at random from the list of legal moves
        given by the legal_moves function.

        Returns:
            The number of the pit, from 1 to nr_pits.
        """
        return random.choice(self.board.legal_moves(self.player))