from uuid import uuid4

import pytest

from datasource.repository.game_repository import GameRepository
from datasource.service.game_service_impl import GameService
from datasource.storage.game_storage import GameStorage
from domain.model.board import Board, Cell, Mark
from domain.model.errors import InvalidGameError
from domain.model.game import Game

ALL_CELLS: list[Cell] = [(r, c) for r in range(3) for c in range(3)]

USER_WIN = [[1, 1, 1], [2, 2, 0], [0, 0, 0]]
COMPUTER_WIN = [[2, 0, 1], [1, 2, 0], [1, 0, 2]]
DRAW = [[1, 1, 2], [2, 2, 1], [1, 2, 1]]
ONGOING = [[1, 0, 0], [0, 2, 0], [0, 0, 1]]
FIRST_MOVE = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]


@pytest.fixture
def repository():
    return GameRepository(GameStorage())


@pytest.fixture
def service(repository):
    return GameService(repository)


def _game(board, game_id=None):
    return Game(game_id or uuid4(), Board(board))


def _stored(repository, game_id):
    game = repository.get_by_id(game_id)
    assert game is not None
    return game


def _cells(board, mark):
    return [cell for cell in ALL_CELLS if board[cell] == mark]


def test_correct_first_move_is_valid(service):
    service.validate(_game(FIRST_MOVE))


def test_correct_second_move_is_valid(service):
    game = service.next_move(_game(FIRST_MOVE))
    service.validate(Game(game.uuid, game.board.with_cell((2, 2), Mark.X)))


def test_first_move_with_two_x_is_invalid(service):
    with pytest.raises(InvalidGameError, match="новых меток"):
        service.validate(_game([[1, 0, 1], [0, 0, 0], [0, 0, 0]]))


def test_first_move_with_o_is_invalid(service):
    with pytest.raises(InvalidGameError, match="новых меток"):
        service.validate(_game([[2, 0, 0], [0, 0, 0], [0, 0, 0]]))


def test_first_move_with_empty_board_is_invalid(service):
    with pytest.raises(InvalidGameError, match="Ход не сделан"):
        service.validate(_game([[0, 0, 0], [0, 0, 0], [0, 0, 0]]))


def test_first_move_with_x_and_o_is_invalid(service):
    with pytest.raises(InvalidGameError, match="новых меток"):
        service.validate(_game([[1, 0, 0], [0, 2, 0], [0, 0, 0]]))


def test_previous_x_replaced_by_empty_is_invalid(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    stored = _stored(repository, game.uuid)
    with pytest.raises(InvalidGameError, match="Изменён прежний ход"):
        service.validate(Game(game.uuid, stored.board.with_cell((0, 0), Mark.EMPTY)))


def test_previous_o_replaced_by_x_is_invalid(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    stored = _stored(repository, game.uuid)
    (o_cell,) = _cells(stored.board, Mark.O)
    with pytest.raises(InvalidGameError, match="Изменён прежний ход"):
        service.validate(Game(game.uuid, stored.board.with_cell(o_cell, Mark.X)))


def test_two_new_marks_are_invalid(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    stored = _stored(repository, game.uuid)
    r1, r2 = _cells(stored.board, Mark.EMPTY)[:2]
    with pytest.raises(InvalidGameError, match="добавлено 2"):
        service.validate(Game(game.uuid, stored.board.with_cell(r1, Mark.X).with_cell(r2, Mark.X)))


def test_new_o_instead_of_x_is_invalid(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    stored = _stored(repository, game.uuid)
    (empty,) = _cells(stored.board, Mark.EMPTY)[:1]
    with pytest.raises(InvalidGameError, match="из них X: 0"):
        service.validate(Game(game.uuid, stored.board.with_cell(empty, Mark.O)))


def test_missing_move_is_invalid(service):
    game = service.next_move(_game(FIRST_MOVE))
    with pytest.raises(InvalidGameError, match="Ход не сделан"):
        service.validate(game)


@pytest.mark.parametrize("board", [[[0] * 3, [0] * 3], [[1, 0], [0, 0], [0, 0]], []])
def test_board_not_3x3_is_invalid(service, board):
    with pytest.raises(InvalidGameError, match="3×3"):
        service.validate(_game(board))


def test_cell_value_5_is_invalid(service):
    with pytest.raises(InvalidGameError, match="0, 1, 2"):
        service.validate(_game([[1, 5, 0], [0, 0, 0], [0, 0, 0]]))


def test_finished_game_rejects_final_board(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    repository.save(Game(game.uuid, Board(USER_WIN)))
    with pytest.raises(InvalidGameError, match="уже закончена"):
        service.validate(Game(game.uuid, Board(USER_WIN)))


def test_finished_game_rejects_unchanged_board(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    repository.save(Game(game.uuid, Board(DRAW)))
    with pytest.raises(InvalidGameError, match="уже закончена"):
        service.validate(game)


@pytest.mark.parametrize(
    ("board", "finished"),
    [(USER_WIN, True), (COMPUTER_WIN, True), (DRAW, True), (ONGOING, False), (FIRST_MOVE, False)],
)
def test_is_finished(service, board, finished):
    assert service.is_finished(_game(board)) is finished


@pytest.mark.parametrize(
    ("board", "winner"), [(USER_WIN, Mark.X), (COMPUTER_WIN, Mark.O), (DRAW, None)]
)
def test_winner(service, board, winner):
    assert _game(board).board.winner() is winner


def test_computer_move_is_saved_in_repository(service, repository):
    game = service.next_move(_game(FIRST_MOVE))
    assert _stored(repository, game.uuid) == game
    assert game.board[0, 0] == Mark.X
    assert len(_cells(game.board, Mark.O)) == 1


@pytest.mark.parametrize(
    ("stored_board", "final_board", "winner"),
    [
        ([[1, 1, 2], [2, 2, 1], [1, 2, 0]], DRAW, None),
        ([[1, 1, 0], [2, 2, 0], [0, 0, 0]], USER_WIN, Mark.X),
    ],
)
def test_user_finishing_move_is_saved_without_computer_move(
    service, repository, stored_board, final_board, winner
):
    game = _game(FIRST_MOVE)
    repository.save(Game(game.uuid, Board(stored_board)))
    final = Game(game.uuid, Board(final_board))
    service.validate(final)
    assert service.is_finished(final)
    assert final.board.winner() is winner
    assert service.next_move(final) == final
    assert _stored(repository, final.uuid) == final


def test_two_games_do_not_influence_each_other(service, repository):
    first = service.next_move(_game([[1, 0, 0], [0, 0, 0], [0, 0, 0]]))
    second = service.next_move(_game([[0, 0, 0], [0, 0, 0], [0, 0, 1]]))
    first = service.next_move(Game(first.uuid, first.board.with_cell((2, 2), Mark.X)))
    second = service.next_move(Game(second.uuid, second.board.with_cell((0, 0), Mark.X)))
    assert _stored(repository, first.uuid) == first
    assert _stored(repository, second.uuid) == second
    assert _cells(first.board, Mark.X) == [(0, 0), (2, 2)]
    assert _cells(second.board, Mark.X) == [(0, 0), (2, 2)]
    assert first.board[2, 2] == second.board[2, 2] == Mark.X
    assert len(_cells(first.board, Mark.O)) == len(_cells(second.board, Mark.O)) == 2
