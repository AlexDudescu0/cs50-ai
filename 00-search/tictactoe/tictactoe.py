"""
Tic Tac Toe Player
"""

import math
from copy import deepcopy

X = "X"
O = "O"
EMPTY = None

def count_x (board):
    cnt = 0
    i = 0
    while i < 3:
        j = 0
        while j < 3:
            if board[i][j] == X:
                cnt += 1
            j = j + 1
        i = i + 1
    return cnt

def count_o (board):
    cnt = 0
    i = 0
    while i < 3:
        j = 0
        while j < 3:
            if board[i][j] == O:
                cnt += 1
            j = j + 1
        i = i + 1
    return cnt




def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    if board == initial_state():
        return X
    else:
        if count_x(board) > count_o(board):
            return O
        else:
            return X



def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    act = set()
    i = 0
    while i < 3:
        j = 0
        while j < 3:
            if board[i][j] == EMPTY:
                act.add((i, j))
            j = j + 1
        i = i + 1
    return act


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    new_board = deepcopy(board)
    if board[action[0]][action[1]] != EMPTY or action[0] < 0 or action[0] > 2 or action[1] < 0 or action[1] > 2 or action is None:
        raise Exception("Invalid action")
    else:
        new_board[action[0]][action[1]] = player(board)
    return new_board


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    if board[0][0] == board[1][1] == board[2][2]:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0]:
        return board[0][2]

    i = 0
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2]:
            return board[i][0]

    j = 0
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j]:
            return board[0][j]

    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if winner(board) is not None:
        return True

    filled = True
    i = 0
    while i < 3 and filled:
        j = 0
        while j < 3 and filled:
            if board[i][j] == EMPTY:
                filled = False
            j = j + 1
        i = i + 1
    return filled



def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    if winner(board) == X:
        return 1
    if winner(board) == O:
        return -1
    return 0

def max_value(board):
    if terminal(board):
        return utility(board)

    val = -math.inf
    for action in actions(board):
        val = max(val, min_value(result(board, action)))

    return val

def min_value(board):
    if terminal(board):
        return utility(board)

    val = math.inf
    for action in actions(board):
        val = min(val, max_value(result(board, action)))

    return val

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None
    if player(board) == X:
        for action in actions(board):
            if min_value(result(board, action)) == max_value(board):
                return action
    else:
        for action in actions(board):
            if max_value(result(board, action)) == min_value(board):
                return action

    return None
