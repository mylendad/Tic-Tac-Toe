from collections.abc import Iterable
from enum import IntEnum


class Mark(IntEnum):
    EMPTY = 0
    X = 1
    O = 2  # noqa: E741


Cell = tuple[int, int]


class Board:
    SIZE = 3

    def __init__(self, rows: Iterable[Iterable[int]] = ()) -> None:
        self._rows = tuple(tuple(row) for row in rows)

    @classmethod
    def empty(cls) -> "Board":
        return cls([[Mark.EMPTY] * cls.SIZE for _ in range(cls.SIZE)])

    @property
    def rows(self) -> tuple[tuple[int, ...], ...]:
        return self._rows

    def __getitem__(self, cell: Cell) -> int:
        row, col = cell
        return self._rows[row][col]

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Board) and self._rows == other._rows

    def __hash__(self) -> int:
        return hash(self._rows)

    def __repr__(self) -> str:
        return f"Board({self._rows!r})"

    def with_cell(self, cell: Cell, mark: Mark) -> "Board":
        row, col = cell
        rows = [list(r) for r in self._rows]
        rows[row][col] = int(mark)
        return Board(rows)

    def is_full(self) -> bool:
        return all(mark != Mark.EMPTY for row in self._rows for mark in row)

    def winner(self) -> Mark | None:
        n = self.SIZE
        lines = [list(row) for row in self._rows]
        lines += [[self._rows[r][c] for r in range(n)] for c in range(n)]
        lines.append([self._rows[i][i] for i in range(n)])
        lines.append([self._rows[i][n - 1 - i] for i in range(n)])
        for line in lines:
            first = line[0]
            if first != Mark.EMPTY and all(mark == first for mark in line):
                return Mark(first)
        return None
