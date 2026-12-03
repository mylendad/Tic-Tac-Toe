from dataclasses import dataclass

from web.model.board import Board


@dataclass
class Game:
    uuid: str
    board: Board
