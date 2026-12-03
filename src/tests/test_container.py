from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from datasource.repository.game_repository import GameRepository
from datasource.service.game_service_impl import GameService
from datasource.storage.game_storage import GameStorage
from di.container import Container
from domain.model.board import Board, Mark
from domain.model.game import Game


def test_container_creates_storage_repository_and_service():
    container = Container()
    assert isinstance(container.storage, GameStorage)
    assert isinstance(container.repository, GameRepository)
    assert isinstance(container.service, GameService)


def test_repository_is_bound_to_container_storage():
    container = Container()
    game = container.service.next_move(Game(uuid4(), Board([[1, 0, 0], [0, 0, 0], [0, 0, 0]])))
    stored = container.storage.get(str(game.uuid))
    assert stored is not None
    assert stored.board.rows[0][0] == int(Mark.X)


def test_service_is_bound_to_container_repository():
    container = Container()
    game = container.service.next_move(Game(uuid4(), Board([[1, 0, 0], [0, 0, 0], [0, 0, 0]])))
    assert container.repository.get_by_id(game.uuid) == game


def test_repeated_storage_request_returns_same_object():
    container = Container()
    assert container.storage is container.storage


def test_20_threads_get_same_storage_from_new_container():
    container = Container()

    def get_storage(_):
        return container.storage

    with ThreadPoolExecutor(max_workers=20) as pool:
        storages = list(pool.map(get_storage, range(20)))
    assert len({id(storage) for storage in storages}) == 1
