from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from datasource.mapper.game_mapper import to_datasource, to_domain
from datasource.model.board import Board as DatasourceBoard
from datasource.model.game import Game as DatasourceGame
from datasource.repository.game_repository import GameRepository
from datasource.storage.game_storage import GameStorage
from domain.model.board import Board
from domain.model.game import Game


def _game(board=None):
    rows = board or [[1, 0, 0], [0, 2, 0], [0, 0, 1]]
    return Game(uuid4(), Board(rows))


def test_mapper_roundtrip_preserves_uuid_and_cells():
    game = _game()
    assert to_domain(to_datasource(game)) == game


def test_mapper_to_datasource_uses_lists_and_str_uuid():
    game = _game()
    datasource_game = to_datasource(game)
    assert isinstance(datasource_game, DatasourceGame)
    assert isinstance(datasource_game.uuid, str)
    assert datasource_game.board.rows == [[1, 0, 0], [0, 2, 0], [0, 0, 1]]


def test_mapper_to_domain_builds_immutable_board():
    datasource_game = DatasourceGame(
        "12345678-1234-5678-1234-567812345678", DatasourceBoard([[0] * 3] * 3)
    )
    game = to_domain(datasource_game)
    assert str(game.uuid) == "12345678-1234-5678-1234-567812345678"
    assert game.board == Board.empty()


def test_storage_saves_20_games_from_20_threads():
    storage = GameStorage()
    games = [_game() for _ in range(20)]
    with ThreadPoolExecutor(max_workers=20) as pool:
        list(pool.map(storage.put, [to_datasource(game) for game in games]))
    for game in games:
        stored = storage.get(str(game.uuid))
        assert stored is not None
        assert to_domain(stored) == game


def test_storage_returns_none_for_missing_uuid():
    assert GameStorage().get(str(uuid4())) is None


def test_storage_is_in_memory_and_empty_after_restart():
    first = GameStorage()
    game = _game()
    first.put(to_datasource(game))
    assert GameStorage().get(str(game.uuid)) is None


def test_repository_save_and_get_returns_same_game():
    repository = GameRepository(GameStorage())
    game = _game()
    repository.save(game)
    assert repository.get_by_id(game.uuid) == game


def test_repository_returns_none_for_unsaved_uuid():
    assert GameRepository(GameStorage()).get_by_id(uuid4()) is None


def test_repository_second_save_updates_board():
    repository = GameRepository(GameStorage())
    game = _game()
    repository.save(game)
    updated = Game(game.uuid, Board([[1, 2, 0], [0, 0, 0], [0, 0, 0]]))
    repository.save(updated)
    assert repository.get_by_id(game.uuid) == updated


def test_repository_keeps_games_independent():
    repository = GameRepository(GameStorage())
    first, second = (
        _game([[1, 0, 0], [0, 0, 0], [0, 0, 0]]),
        _game([[0, 1, 0], [0, 0, 0], [0, 0, 0]]),
    )
    for game in (first, second):
        repository.save(game)
    stored_first, stored_second = (
        repository.get_by_id(first.uuid),
        repository.get_by_id(second.uuid),
    )
    assert stored_first is not None and stored_first.board == first.board
    assert stored_second is not None and stored_second.board == second.board
