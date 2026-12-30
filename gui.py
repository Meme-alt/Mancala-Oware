"""Mancala GUI and animation.

This module contains the MancalaGUI class, which is responsible for
generating the window, displaying the pits and stores on the window,
reacting when a pit is selected and animating the sowing of the
stones.
"""

import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from ai import AI
from history import save_game, load_history, statistics
from history import save_state, load_state

PIT = 80
GAP = 20
STORE = 100
MARGIN = 30


class MancalaGUI(tk.Tk):
    """The window that displays and controls a Mancala board.

    Attributes:
        board: The Board object being displayed.
        canvas: The canvas the board is drawn on.
        message: The label under the board that shows errors.
        animating: True while a move is being animated.
        game_over: True once the game has ended.
        turn_label: The label that shows whose turn it is or who won.
        ai_player: The player controlled by a computer, 1 or 2
            or None if both players are human.
        ai: The AI object that chooses the computer's moves, or
            None if there is no computer player.
        score_label: The label that shows the score.
        new_game_button: The button used to start a new game.
        stats_button: The button used to display statistics.
        save_button: The button used to save the game.
        load_button: The button used to load the saved game.
    """

    def __init__(self, board, ai_player=None):
        """Create a window and display for the given board.

        Args:
            board: The board object that must be displayed.
            ai_player: The player controlled by a computer, 1 or 2
                or None if both players are human.
        """
        tk.Tk.__init__(self)
        self.board = board
        self.ai_player = ai_player
        if ai_player is None:
            self.ai = None
        else:
            self.ai = AI(board, board.nr_pits, ai_player)
        width = self.pit_x(board.nr_pits) + STORE + MARGIN
        height = 2 * MARGIN + 2 * PIT + GAP
        self.canvas = tk.Canvas(self, width=width, height=height, bg="orange")
        self.canvas.pack()
        self.message = tk.Label(self, text="", font=("Arial", 14))
        self.message.pack()
        self.animating = False
        self.game_over = False
        self.turn_label = tk.Label(self, text="Player 1's turn",
                                   font=("Arial", 16))
        self.turn_label.pack()
        self.score_label = tk.Label(self, text="", font=("Arial", 16))
        self.score_label.pack()
        self.new_game_button = tk.Button(self, text="New game",
                                         command=self.new_game)
        self.new_game_button.pack()
        self.stats_button = tk.Button(self, text="Statistics",
                                      command=self.show_statistics)
        self.stats_button.pack()
        self.save_button = tk.Button(self, text="Save game",
                                     command=self.save_current_game)
        self.save_button.pack()
        self.load_button = tk.Button(self, text="Load game",
                                     command=self.load_saved_game)
        self.load_button.pack()
        self.draw()

    def pit_x(self, col):
        """Calculate the position of the pit on the x-axis.

        Args:
            col: The column of the pit.

        Returns:
            The exact position of the pit on the x-axis.
        """
        return MARGIN + STORE + GAP + col * (PIT + GAP)

    def draw_pit(self, x, y, stones, n, player, pit):
        """Draw a pit on the canvas.

        If the pit has at least 1 stone, the game isn't over,
        the pit belongs to the current player
        and no animation is running,
        it gets a green highlight, otherwise it gets a black one.
        Each pit is given a tag, and every time a pit is clicked it
        triggers the pit_clicked function for that specific pit.
        It also does not give highlights to the pits of an
        ai player.

        Args:
            x: The position of the pit on the x-axis.
            y: The position of the pit on the y-axis.
            stones: The number of stones in the pit.
            n: 1 if the pit is in the top row, 0 if in the bottom row.
            player: The player the pit belongs to, 1 or 2.
            pit: The pit number on the player's side, from 1 to
                nr_pits.
        """
        tag = f"pit_{player}_{pit}"
        if (stones > 0 and not self.animating and not self.game_over
                and player == self.board.current_player and
                player != self.ai_player):
            outline = "green"
            width = 5
        else:
            outline = "black"
            width = 1
        if n == 1:
            self.canvas.create_oval(x, y, x + PIT, y + PIT, fill="cyan",
                                    outline=outline, width=width, tags=tag)
        else:
            self.canvas.create_oval(x, y, x + PIT, y + PIT, fill="red",
                                    outline=outline, width=width, tags=tag)
        self.canvas.create_text(x + PIT / 2, y + PIT / 2, text=str(stones),
                                font=("Arial", 18), fill="black", tags=tag)
        self.canvas.tag_bind(tag, "<Button-1>",
                             lambda event: self.pit_clicked(player, pit))

    def draw_store(self, x, stones, n):
        """Draw a store on the canvas.

        Args:
            x: The position of the store on the x-axis.
            stones: The number of stones in the store.
            n: 1 for the store of the top player, 0 for the bottom one.
        """
        bottom = MARGIN + 2 * PIT + GAP
        if n == 1:
            self.canvas.create_oval(x, MARGIN, x + STORE, bottom, fill="cyan")
        else:
            self.canvas.create_oval(x, MARGIN, x + STORE, bottom, fill="red")
        self.canvas.create_text(x + STORE / 2, (MARGIN + bottom) / 2,
                                text=str(stones), font=("Arial", 22),
                                fill="black")

    def draw(self, cells=None):
        """Draw the board.

        Deletes everything from the previous board first and
        then draws a new board using the new values also updates
        the score label.

        Args:
            cells: The stone counts to display. If not given, the
                real board is drawn.
        """
        self.canvas.delete("all")
        if cells is None:
            cells = self.board.board
        n = self.board.nr_pits
        top_y = MARGIN
        bottom_y = MARGIN + PIT + GAP
        for i in range(n):
            self.draw_pit(self.pit_x(n - 1 - i), top_y, cells[1][i],
                          1, 2, i + 1)
            self.draw_pit(self.pit_x(i), bottom_y, cells[0][i],
                          0, 1, i + 1)
        self.draw_store(MARGIN, cells[1][n], 1)
        self.draw_store(self.pit_x(n), cells[0][n], 0)
        self.score_label.config(
            text=f"Player 1: {cells[0][n]}    Player 2: {cells[1][n]}")

    def pit_clicked(self, player, pit):
        """Handle a click on a pit.

        If an animation is running, the game is over or it is
        the ai's turn to move, it does nothing. Otherwise it
        triggers the play_move function.

        Args:
            player: The player the pit belongs to, 1 or 2.
            pit: The pit number on the player's side, from 1 to
                nr_pits.
        """
        if self.animating or self.game_over:
            return
        if self.board.current_player == self.ai_player:
            return
        self.play_move(player, pit)

    def animate(self, cells, step):
        """Play one step of the move animation.

        Using last_path, which is a list with every slot that gets one
        more stone from the current move, it adds one stone at a time
        to cells and displays the new board. It then schedules the
        next step after 300 milliseconds. When all stones are placed,
        it calls end_turn.

        Args:
            cells: The copy of the board being filled in for display.
            step: The index of the next slot in last_path.
        """
        if step == len(self.board.last_path):
            self.animating = False
            self.end_turn()
            return
        row, col = self.board.last_path[step]
        cells[row][col] += 1
        self.draw(cells)
        self.after(300, self.animate, cells, step + 1)

    def end_turn(self):
        """End the turn of the player and draw the board.

        If the check_win function says the game is over
        it will show either a draw or the winner depending
        on the result from check_win and records the game
        sending it to be saved in history.json otherwise ends the turn
        of the player and draws the board.
        """
        result = self.board.check_win()
        if result == -1:
            player = self.board.current_player
            if player == self.ai_player:
                self.turn_label.config(text="Computer's turn")
                self.after(500, self.ai_turn)
            else:
                self.turn_label.config(text=f"Player {player}'s turn")
        else:
            self.game_over = True
            self.record_game(result)
            if result == 0:
                self.turn_label.config(text="Draw!")
            else:
                self.turn_label.config(text=f"Player {result} wins!")
        self.draw()

    def play_move(self, player, pit):
        """Make the move on the board.

        It calls the move function, if the move isn't legal
        it shows an error. Otherwise it sets self.animating true
        and triggers the animate function.

        Args:
            player: The player the pit belongs to, 1 or 2.
            pit: The pit number on the player's side.
        """
        before = [row[:] for row in self.board.board]
        try:
            self.board.move(pit, player)
        except ValueError as error:
            self.message.config(text=str(error))
            return
        self.message.config(text="")
        before[player - 1][pit - 1] = 0
        self.animating = True
        self.animate(before, 0)

    def ai_turn(self):
        """Make the ai's chosen move.

        Receives the pit the ai wants to move and triggers
        the play_move function. If the game is over,
        is currently animating or it is
        not the ai's turn it does nothing.
        """
        if (self.animating or self.game_over
                or self.board.current_player != self.ai_player):
            return
        pit = self.ai.random_bot()
        self.play_move(self.ai_player, pit)

    def new_game(self):
        """Generate a new game on the board.

        Sets up a new board identical to the one in the beginning
        and starts a new game.
        """
        if self.animating:
            return
        self.board.setup_board()
        self.game_over = False
        self.message.config(text="")
        self.turn_label.config(text="Player 1's turn")
        self.draw()

    def record_game(self, result):
        """Save all information about the game on the board.

        This function first takes all necessary information such as
        time, mode, number of stones, number of pits, score
        and the winner and gives them to the save_game function.

        Args:
            result: The result of the game being recorded.
        """
        n = self.board.nr_pits
        if self.ai_player is None:
            mode = "two players"
        else:
            mode = "vs computer"
        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mode": mode,
            "pits": n,
            "stones": self.board.nr_stones,
            "score_1": self.board.board[0][n],
            "score_2": self.board.board[1][n],
            "winner": result,
        }
        save_game(record)

    def show_statistics(self):
        """Display the statistics of the game.

        Takes the information from the history file and
        then gives them to the statistics function, afterwards
        it puts the information into lines and displays it.
        """
        games = load_history()
        stats = statistics(games)
        lines = [
            f"Games played: {stats['played']}",
            f"Player 1 wins: {stats['wins_1']}",
            f"Player 2 wins: {stats['wins_2']}",
            f"Draws: {stats['draws']}",
            "",
            "Last games:",
        ]
        for game in games[-5:]:
            lines.append(f"{game['date']}  {game['mode']}  "
                         f"{game['score_1']} - {game['score_2']}")
        messagebox.showinfo("Statistics", "\n".join(lines))

    def save_current_game(self):
        """Save the current game on the board.

        Takes all information about the current board using
        the to_dict function and saves it using
        the save_state function.
        """
        if self.animating or self.game_over:
            self.message.config(text="Nothing to save right now")
            return
        data = self.board.to_dict()
        data["ai_player"] = self.ai_player
        save_state(data)
        self.message.config(text="Game saved")

    def load_saved_game(self):
        """Load the saved game on the board.

        Reads the dictionary from the file and
        using the load_dict function puts it into the board.
        """
        if self.animating:
            return
        try:
            data = load_state()
            self.board.load_dict(data)
            self.ai_player = data["ai_player"]
        except FileNotFoundError:
            self.message.config(text="No saved game")
            return
        except (KeyError, ValueError):
            self.message.config(text="Saved game is damaged")
            return
        if self.ai_player is None:
            self.ai = None
        else:
            self.ai = AI(self.board, self.board.nr_pits, self.ai_player)
        width = self.pit_x(self.board.nr_pits) + STORE + MARGIN
        self.canvas.config(width=width)
        self.game_over = False
        self.message.config(text="Game loaded")
        self.end_turn()