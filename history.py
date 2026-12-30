"""Keeping track of games.

This module is responsible for writing to and reading from
the history file which contains the list of games and
savegame file that contains a state of the board.
"""

import json

HISTORY_FILE = "history.json"
SAVE_FILE = "savegame.json"


def save_game(record):
    """Save a record to a file.

    Appends the record to the history file.

    Args:
        record: a dictionary containing information
            about the game.
    """
    with open(HISTORY_FILE, "a") as file:
        file.write(json.dumps(record) + "\n")


def load_history():
    """Load a history file.

    Opens the history file and puts its contents in a list.

    Returns:
        A list of games.
    """
    games = []
    try:
        with open(HISTORY_FILE, "r") as file:
            for line in file:
                if line.strip():
                    games.append(json.loads(line))
    except FileNotFoundError:
        pass
    return games


def statistics(games):
    """Count the results of the games.

    Takes a list of games and checks the winner of each game
    or if it was a draw then updates the amount of each in stats.

    Args:
        games: List of games.

    Returns:
        A dictionary containing the amount of player 1 wins,
        player 2 wins, draws and the number of games played.
    """
    stats = {"played": len(games), "wins_1": 0, "wins_2": 0, "draws": 0}
    for game in games:
        if game["winner"] == 1:
            stats["wins_1"] += 1
        elif game["winner"] == 2:
            stats["wins_2"] += 1
        else:
            stats["draws"] += 1
    return stats


def save_state(data):
    """Save a state to file.

    Writes the data dictionary containing all information
    about the board into savegame.json.

    Args:
        data: a dictionary containing information
            about the board.
    """
    with open(SAVE_FILE, "w") as file:
        json.dump(data, file)


def load_state():
    """Load a state from file.

    Reads the savegame.json file and returns it as a dictionary.

    Returns:
        A dictionary containing all information.
    """
    with open(SAVE_FILE) as file:
        return json.load(file)