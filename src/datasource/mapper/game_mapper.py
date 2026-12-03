from uuid import UUID

from datasource.model.board import Board as DatasourceBoard
from datasource.model.game import Game as DatasourceGame
from domain.model.board import Board
from domain.model.game import Game


def to_datasource(game: Game) -> DatasourceGame:
    return DatasourceGame(str(game.uuid), DatasourceBoard([list(row) for row in game.board.rows]))


def to_domain(game: DatasourceGame) -> Game:
    return Game(UUID(game.uuid), Board(game.board.rows))
