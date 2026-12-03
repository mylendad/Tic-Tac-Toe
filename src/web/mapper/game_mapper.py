from uuid import UUID

from domain.model.board import Board
from domain.model.errors import InvalidGameError
from domain.model.game import Game
from web.model.board import Board as WebBoard
from web.model.game import Game as WebGame


def parse_game(body: object) -> Game:
    if not isinstance(body, dict):
        raise InvalidGameError("Тело запроса должно быть корректным JSON-объектом")
    for field in ("uuid", "board"):
        if field not in body:
            raise InvalidGameError(f"Отсутствует обязательное поле {field}")
    raw_uuid, raw_board = body["uuid"], body["board"]
    if not isinstance(raw_uuid, str):
        raise InvalidGameError("Поле uuid должно быть строкой")
    try:
        game_uuid = UUID(raw_uuid)
    except ValueError:
        raise InvalidGameError(f"Некорректный uuid в теле: {raw_uuid}") from None
    web_game = WebGame(raw_uuid, _parse_board(raw_board))
    return Game(game_uuid, Board(web_game.board.rows))


def game_to_json(game: Game) -> dict[str, object]:
    web_game = WebGame(str(game.uuid), WebBoard([list(row) for row in game.board.rows]))
    return {"uuid": web_game.uuid, "board": web_game.board.rows}


def _parse_board(value: object) -> WebBoard:
    if not isinstance(value, list) or not all(isinstance(row, list) for row in value):
        raise InvalidGameError("Поле board должно быть матрицей целых чисел")
    cells = [cell for row in value for cell in row]
    if not all(type(cell) is int for cell in cells):
        raise InvalidGameError("Поле board должно быть матрицей целых чисел")
    return WebBoard(value)
