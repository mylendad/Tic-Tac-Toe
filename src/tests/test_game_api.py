from uuid import uuid4

import pytest

from datasource.repository.game_repository import GameRepository
from datasource.service.game_service_impl import GameService
from datasource.storage.game_storage import GameStorage
from domain.model.board import Board, Mark
from domain.model.game import Game
from web.module.game_module import create_app

FIRST_MOVE = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
AFTER_FIRST_MOVE = [[1, 0, 0], [0, 2, 0], [0, 0, 0]]
SECOND_MOVE = [[1, 1, 0], [0, 2, 0], [0, 0, 0]]
AFTER_SECOND_MOVE = [[1, 1, 2], [0, 2, 0], [0, 0, 0]]
DRAW_BEFORE_LAST_MOVE = [[1, 1, 2], [2, 2, 1], [1, 2, 0]]
DRAW = [[1, 1, 2], [2, 2, 1], [1, 2, 1]]


@pytest.fixture
def repository():
    return GameRepository(GameStorage())


@pytest.fixture
def client(repository):
    return create_app(GameService(repository)).test_client()


def _post(client, game_id, board, body_uuid=None):
    return client.post(f"/game/{game_id}", json={"uuid": str(body_uuid or game_id), "board": board})


def _board(response):
    assert response.status_code == 200
    return response.get_json()["board"]


def test_first_move_returns_200_with_one_x_and_one_o(client):
    response = _post(client, uuid4(), FIRST_MOVE)
    board = _board(response)
    assert [cell for row in board for cell in row].count(1) == 1
    assert [cell for row in board for cell in row].count(2) == 1
    assert board[0][0] == 1


def test_response_uuid_matches_path(client):
    game_id = uuid4()
    response = _post(client, game_id, FIRST_MOVE)
    assert response.get_json()["uuid"] == str(game_id) == response.request.path.rsplit("/", 1)[1]


def test_computer_blocks_user_top_row(client):
    game_id = uuid4()
    assert _board(_post(client, game_id, FIRST_MOVE)) == AFTER_FIRST_MOVE
    assert _board(_post(client, game_id, SECOND_MOVE)) == AFTER_SECOND_MOVE


def test_response_keeps_user_marks(client):
    game_id = uuid4()
    board = _board(_post(client, game_id, FIRST_MOVE))
    board = _board(_post(client, game_id, SECOND_MOVE))
    assert board[0][0] == board[0][1] == 1


def test_changed_previous_move_returns_400(client):
    game_id = uuid4()
    _post(client, game_id, FIRST_MOVE)
    response = _post(client, game_id, [[0, 1, 0], [0, 2, 0], [0, 0, 0]])
    assert response.status_code == 400
    assert "прежний ход" in response.get_json()["error"]


def test_non_json_body_returns_400(client):
    response = client.post(f"/game/{uuid4()}", data="{not json", content_type="application/json")
    assert response.status_code == 400
    assert "JSON" in response.get_json()["error"]


def test_empty_body_returns_400(client):
    response = client.post(f"/game/{uuid4()}", data="", content_type="application/json")
    assert response.status_code == 400
    assert "JSON" in response.get_json()["error"]


def test_missing_board_returns_400(client):
    response = client.post(f"/game/{uuid4()}", json={"uuid": str(uuid4())})
    assert response.status_code == 400
    assert "board" in response.get_json()["error"]


def test_body_uuid_mismatch_returns_400(client):
    response = _post(client, uuid4(), FIRST_MOVE, body_uuid=uuid4())
    assert response.status_code == 400
    assert "не совпадает" in response.get_json()["error"]


def test_invalid_path_uuid_returns_400(client):
    response = client.post("/game/not-a-uuid", json={"uuid": "not-a-uuid", "board": FIRST_MOVE})
    assert response.status_code == 400
    assert "Некорректный uuid" in response.get_json()["error"]


def test_invalid_board_shape_returns_400(client):
    response = _post(client, uuid4(), [[1, 0], [0, 0], [0, 0]])
    assert response.status_code == 400
    assert "3×3" in response.get_json()["error"]


def test_finished_game_repeated_returns_400(client, repository):
    game_id = uuid4()
    repository.save(Game(game_id, Board(DRAW)))
    response = _post(client, game_id, DRAW)
    assert response.status_code == 400
    assert "закончена" in response.get_json()["error"]


def test_get_returns_405(client):
    assert client.get(f"/game/{uuid4()}").status_code == 405


def test_user_draw_move_returns_sent_board(client, repository):
    game_id = uuid4()
    repository.save(Game(game_id, Board(DRAW_BEFORE_LAST_MOVE)))
    assert _board(_post(client, game_id, DRAW)) == DRAW


def test_two_interleaved_games_are_independent(client):
    first, second = uuid4(), uuid4()
    first_board = _board(_post(client, first, FIRST_MOVE))
    second_board = _board(_post(client, second, [[0, 0, 0], [0, 0, 0], [0, 0, 1]]))
    first_board = _board(_post(client, first, [[1, 0, 0], [0, 2, 0], [0, 0, 1]]))
    assert first_board[0][0] == 1 and first_board[2][2] == 1
    assert (_count(first_board, Mark.X), _count(first_board, Mark.O)) == (2, 2)
    assert second_board[2][2] == 1 and second_board[0][0] == 0
    assert (_count(second_board, Mark.X), _count(second_board, Mark.O)) == (1, 1)
    second_board = _board(_post(client, second, [[0, 1, 0], [0, 2, 0], [0, 0, 1]]))
    assert second_board[2][2] == 1 and second_board[0][1] == 1
    assert (_count(second_board, Mark.X), _count(second_board, Mark.O)) == (2, 2)


def test_second_move_for_same_uuid_accounts_for_first(client):
    game_id = uuid4()
    assert _post(client, game_id, FIRST_MOVE).status_code == 200
    response = _post(client, game_id, [[1, 0, 1], [0, 2, 0], [0, 0, 0]])
    assert response.status_code == 200
    assert _count(_board(response), Mark.X) == 2
    assert _count(_board(response), Mark.O) == 2


def test_same_second_move_for_new_uuid_is_rejected(client):
    response = _post(client, uuid4(), [[1, 0, 1], [0, 2, 0], [0, 0, 0]])
    assert response.status_code == 400


def _count(board, mark):
    return [cell for row in board for cell in row].count(int(mark))
