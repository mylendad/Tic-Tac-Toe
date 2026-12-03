from domain.model.board import Board, Cell, Mark

SIZE = Board.SIZE * Board.SIZE
LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
CELL_ORDER: list[Cell] = [(1, 1), (0, 0), (0, 2), (2, 0), (2, 2), (0, 1), (1, 0), (1, 2), (2, 1)]

WIN = 1
DRAW = 0
LOSS = -1


def best_move(board: Board) -> Cell:
    cells = [mark for row in board.rows for mark in row]
    best: Cell | None = None
    best_score = LOSS - 1
    for cell in CELL_ORDER:
        index = cell[0] * Board.SIZE + cell[1]
        if cells[index] == Mark.EMPTY:
            cells[index] = Mark.O
            score = _minimax(cells, Mark.X)
            cells[index] = Mark.EMPTY
            if score > best_score:
                best, best_score = cell, score
    if best is None:
        raise ValueError("На поле нет пустых клеток")
    return best


def _winner(cells: list[int]) -> int | None:
    for a, b, c in LINES:
        if cells[a] != Mark.EMPTY and cells[a] == cells[b] == cells[c]:
            return cells[a]
    return None


def _minimax(cells: list[int], player: Mark) -> int:
    winner = _winner(cells)
    if winner == Mark.O:
        return WIN
    if winner == Mark.X:
        return LOSS
    if Mark.EMPTY not in cells:
        return DRAW
    scores = []
    for index in range(SIZE):
        if cells[index] == Mark.EMPTY:
            cells[index] = player
            scores.append(_minimax(cells, Mark.X if player == Mark.O else Mark.O))
            cells[index] = Mark.EMPTY
    return max(scores) if player == Mark.O else min(scores)
