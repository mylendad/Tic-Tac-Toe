from uuid import UUID

from flask import Response, jsonify, request

from domain.model.errors import InvalidGameError
from domain.service.game_service import IGameService
from web.mapper.game_mapper import game_to_json, parse_game


class GameRoute:
    def __init__(self, service: IGameService) -> None:
        self._service = service

    def post(self, uuid: str) -> tuple[Response, int]:
        try:
            try:
                path_uuid = UUID(uuid)
            except ValueError:
                raise InvalidGameError(f"Некорректный uuid в пути: {uuid}") from None
            game = parse_game(request.get_json(force=True, silent=True))
            if game.uuid != path_uuid:
                raise InvalidGameError("uuid в теле не совпадает с uuid в пути")
            self._service.validate(game)
        except InvalidGameError as error:
            return jsonify(error=str(error)), 400
        return jsonify(game_to_json(self._service.next_move(game))), 200
