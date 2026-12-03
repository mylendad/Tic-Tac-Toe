from datasource.repository.game_repository import GameRepository
from domain.model.board import Board, Mark
from domain.model.errors import InvalidGameError
from domain.model.game import Game
from domain.service.game_service import IGameService
from domain.service.minimax import best_move


class GameService(IGameService):
    def __init__(self, repository: GameRepository) -> None:
        self._repository = repository

    def validate(self, game: Game) -> None:
        self._check_board(game.board)
        stored = self._repository.get_by_id(game.uuid)
        if stored is not None and self.is_finished(stored):
            raise InvalidGameError("Партия уже закончена")
        previous = Board.empty() if stored is None else stored.board
        for row in range(Board.SIZE):
            for col in range(Board.SIZE):
                old = previous[row, col]
                if old != Mark.EMPTY and game.board[row, col] != old:
                    raise InvalidGameError(f"Изменён прежний ход: клетка ({row}, {col}) была {old}")
        new_marks = [
            game.board[row, col]
            for row in range(Board.SIZE)
            for col in range(Board.SIZE)
            if previous[row, col] == Mark.EMPTY and game.board[row, col] != Mark.EMPTY
        ]
        if not new_marks:
            raise InvalidGameError("Ход не сделан: поле совпадает с сохранённым")
        new_x = sum(1 for mark in new_marks if mark == Mark.X)
        if new_x != 1 or len(new_marks) != 1:
            raise InvalidGameError(
                f"Неверное количество новых меток: добавлено {len(new_marks)}, из них X: {new_x}; "
                "ожидается ровно одна X"
            )

    def is_finished(self, game: Game) -> bool:
        self._check_board(game.board)
        return game.board.winner() is not None or game.board.is_full()

    def next_move(self, game: Game) -> Game:
        if not self.is_finished(game):
            game = Game(game.uuid, game.board.with_cell(best_move(game.board), Mark.O))
        self._repository.save(game)
        return game

    def _check_board(self, board: Board) -> None:
        if len(board.rows) != Board.SIZE or any(len(row) != Board.SIZE for row in board.rows):
            raise InvalidGameError("Некорректная форма поля: ожидается матрица 3×3")
        if any(mark not in (Mark.EMPTY, Mark.X, Mark.O) for row in board.rows for mark in row):
            raise InvalidGameError("Недопустимое значение клетки: допустимы 0, 1, 2")
