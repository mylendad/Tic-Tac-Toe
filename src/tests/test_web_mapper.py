from uuid import UUID, uuid4

import pytest

from domain.model.board import Board
from domain.model.errors import InvalidGameError
from domain.model.game import Game
from web.mapper.game_mapper import game_to_json, parse_game

GAME_ID = "12345678-1234-5678-1234-567812345678"
BOARD = [[1, 0, 0], [0, 2, 0], [0, 0, 1]]


def test_correct_body_becomes_domain_game():
    game = parse_game({"uuid": GAME_ID, "board": BOARD})
    assert isinstance(game, Game)
    assert isinstance(game.board, Board)
    assert str(game.uuid) == GAME_ID
    assert game.board.rows == ((1, 0, 0), (0, 2, 0), (0, 0, 1))


@pytest.mark.parametrize("body", [None, [], "text", 5])
def test_non_object_body_gives_error_description(body):
    with pytest.raises(InvalidGameError, match="JSON"):
        parse_game(body)


@pytest.mark.parametrize("field", ["uuid", "board"])
def test_missing_required_field_gives_error_description(field):
    body = {"uuid": GAME_ID, "board": BOARD}
    del body[field]
    with pytest.raises(InvalidGameError, match=f"Отсутствует обязательное поле {field}"):
        parse_game(body)


@pytest.mark.parametrize("uuid", [123, None, [GAME_ID]])
def test_uuid_not_string_gives_error_description(uuid):
    with pytest.raises(InvalidGameError, match="uuid должно быть строкой"):
        parse_game({"uuid": uuid, "board": BOARD})


def test_uuid_not_a_uuid_gives_error_description():
    with pytest.raises(InvalidGameError, match="Некорректный uuid"):
        parse_game({"uuid": "not-a-uuid", "board": BOARD})


@pytest.mark.parametrize(
    "board",
    [
        "000000000",
        [[1, 0, 0], [0, 2, 0], [0, 0, "1"]],
        [[1, 0, 0], [0, 2, 0], 1],
        [[1, 0, 0], [0, 2, 0], [0, 0, 1.0]],
        [[1, 0, 0], [0, 2, 0], [0, 0, True]],
        [1, 0, 0],
    ],
)
def test_board_not_integer_matrix_gives_error_description(board):
    with pytest.raises(InvalidGameError, match="board должно быть матрицей целых чисел"):
        parse_game({"uuid": GAME_ID, "board": board})


def test_game_to_json_returns_lists_and_str_uuid():
    game = Game(UUID(GAME_ID), Board(BOARD))
    assert game_to_json(game) == {"uuid": GAME_ID, "board": BOARD}
    assert isinstance(game_to_json(game)["board"], list)


def test_json_roundtrip_preserves_game():
    game = Game(UUID(GAME_ID), Board(BOARD))
    assert parse_game(game_to_json(game)) == game


def test_random_uuid_body_is_parsed():
    game_id = str(uuid4())
    assert str(parse_game({"uuid": game_id, "board": BOARD}).uuid) == game_id
