from dataclasses import dataclass

from datasource.model.board import Board


@dataclass
class Game:
    uuid: str
    board: Board
