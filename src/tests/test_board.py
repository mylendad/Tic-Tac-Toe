from domain.model.board import Board, Mark
from domain.model.game import Game
from domain.model.errors import InvalidGameError
from uuid import uuid4


def test_empty_board_is_3x3_of_zeros():
    assert Board.empty().rows == ((0, 0, 0), (0, 0, 0), (0, 0, 0))


def test_arbitrary_matrix_is_read_row_by_row():
    rows = [[1, 0, 2], [0, 1, 0], [2, 0, 1]]
    assert Board(rows).rows == ((1, 0, 2), (0, 1, 0), (2, 0, 1))
    assert Board(rows)[1, 1] == 1


def test_board_is_immutable():
    board = Board.empty()
    updated = board.with_cell((0, 0), Mark.X)
    assert board[0, 0] == Mark.EMPTY
    assert updated[0, 0] == Mark.X
    assert updated != board


def test_game_holds_uuid_and_board():
    game_id = uuid4()
    board = Board.empty()
    game = Game(game_id, board)
    assert game.uuid == game_id
    assert game.board == board


def test_invalid_game_error_is_exception_with_message():
    err = InvalidGameError("описание")
    assert str(err) == "описание"
    assert isinstance(err, Exception)
