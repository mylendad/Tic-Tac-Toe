import threading

from datasource.model.game import Game


class GameStorage:
    def __init__(self) -> None:
        self._games: dict[str, Game] = {}
        self._lock = threading.Lock()

    def get(self, uuid: str) -> Game | None:
        with self._lock:
            return self._games.get(uuid)

    def put(self, game: Game) -> None:
        with self._lock:
            self._games[game.uuid] = game
