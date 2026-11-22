from constants import BOARD_SIZE


class Board:

    def reset(self):
        self.board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    def get(self, row: int, col: int) -> int:
        return self.board[row][col]

    def set(self, row: int, col: int, i: int):
        self.board[row][col] = i

    def out_of_bounds(self, row: int, col: int) -> bool:
        return row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE

    def occupied(self, row: int, col: int) -> bool:
        return self.board[row][col] != 0

    def invalid(self, row: int, col: int) -> bool:
        return self.out_of_bounds(row, col) or self.occupied(row, col)
