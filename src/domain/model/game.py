from dataclasses import dataclass
from uuid import UUID

from domain.model.board import Board


@dataclass(frozen=True)
class Game:
    uuid: UUID
    board: Board
