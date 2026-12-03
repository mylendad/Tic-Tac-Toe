import time

from domain.model.board import Board, Mark
from domain.service.minimax import best_move


def test_computer_takes_winning_move():
    assert best_move(Board([[2, 2, 0], [1, 1, 0], [0, 0, 0]])) == (0, 2)


def test_computer_blocks_user_win():
    assert best_move(Board([[1, 1, 0], [0, 2, 0], [0, 0, 0]])) == (0, 2)


def test_same_board_gives_same_move():
    board = Board([[1, 0, 0], [0, 0, 0], [0, 0, 1]])
    assert best_move(board) == best_move(board)


def test_first_move_is_center():
    assert best_move(Board([[1, 0, 0], [0, 0, 0], [0, 0, 0]])) == (1, 1)


def test_first_move_is_chosen_within_one_second():
    board = Board([[0, 0, 0], [0, 0, 1], [0, 0, 0]])
    start = time.perf_counter()
    assert best_move(board) == (1, 1)
    assert time.perf_counter() - start < 1


def _empty_cells(board: Board):
    return [(r, c) for r in range(3) for c in range(3) if board[r, c] == Mark.EMPTY]


def _all_games(board: Board):
    for cell in _empty_cells(board):
        after_user = board.with_cell(cell, Mark.X)
        if after_user.winner() is not None or after_user.is_full():
            yield after_user
            continue
        after_computer = after_user.with_cell(best_move(after_user), Mark.O)
        if after_computer.winner() is not None or after_computer.is_full():
            yield after_computer
            continue
        yield from _all_games(after_computer)


def test_computer_never_loses_over_all_user_games():
    finals = list(_all_games(Board.empty()))
    assert len(finals) > 384
    assert all(board.winner() is not None or board.is_full() for board in finals)
    assert all(board.winner() != Mark.X for board in finals)
    assert any(board.winner() == Mark.O for board in finals)
