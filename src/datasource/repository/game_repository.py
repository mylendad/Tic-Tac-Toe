from uuid import UUID

from datasource.mapper.game_mapper import to_datasource, to_domain
from datasource.storage.game_storage import GameStorage
from domain.model.game import Game


class GameRepository:
    def __init__(self, storage: GameStorage) -> None:
        self._storage = storage

    def save(self, game: Game) -> None:
        self._storage.put(to_datasource(game))

    def get_by_id(self, uuid: UUID) -> Game | None:
        stored = self._storage.get(str(uuid))
        return None if stored is None else to_domain(stored)
