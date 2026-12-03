from abc import ABC, abstractmethod

from domain.model.game import Game


class IGameService(ABC):
    @abstractmethod
    def validate(self, game: Game) -> None:
        raise NotImplementedError

    @abstractmethod
    def is_finished(self, game: Game) -> bool:
        raise NotImplementedError

    @abstractmethod
    def next_move(self, game: Game) -> Game:
        raise NotImplementedError
