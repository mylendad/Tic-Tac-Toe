from datasource.repository.game_repository import GameRepository
from datasource.service.game_service_impl import GameService
from datasource.storage.game_storage import GameStorage


class Container:
    def __init__(self) -> None:
        self.storage = GameStorage()
        self.repository = GameRepository(self.storage)
        self.service = GameService(self.repository)
