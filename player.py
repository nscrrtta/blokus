from constants import BOARD_SIZE, BOARD_COL, BOARD_ROW, COLOURS
from piece import Piece, Point
from board import Board


class Player:

    def __init__(self, colour_id: int):
        """
        colour_id:
            1 -> Red
            2 -> Blue
            3 -> Green
            4 -> Yellow
        """
        self.colour_id = colour_id
        self.colour = COLOURS[colour_id]
        self.pieces = [Piece(i, colour_id) for i in range(21)]

    def reset(self):
        for piece in self.pieces:
            piece.reset()

        # Red -> 00
        # Blue -> 01
        # Green -> 10
        # Yellow -> 11
        i1 = (self.colour_id - 1) & 1  # First bit
        i2 = (self.colour_id - 1) >> 1 # Second bit

        # Outer corners/edges of this player's placed pieces.
        # First piece must touch this player's corner of the board.
        self.corners: set[Point] = {(BOARD_SIZE * i1 + BOARD_COL, BOARD_SIZE * i2 + BOARD_ROW)}
        self.edges: set[Point] = set()

        self.selected_piece: Piece | None = None

    def select_piece(self, x: int, y: int):
        self.selected_piece = None

        # Pieces are drawn in list order, so the last one is on top
        for piece in reversed(self.pieces):
            if piece.placed:
                continue
            if self.selected_piece is None and piece.contains_point(x, y):
                self.selected_piece = piece
                piece.pick_up(x, y)
            elif piece.selected:
                piece.reset()

    def can_place_piece(self, board: Board) -> bool:
        return self._piece_fits(board) \
            and not self._touching_edge() \
            and self._touching_corner()

    def place_piece(self, board: Board):
        piece = self.selected_piece

        for row, col in piece.board_squares():
            board.set(row, col, self.colour_id)

        self.corners |= piece.get_corners()
        self.edges |= piece.get_edges()

        self.selected_piece = None
        piece.placed = True

    def _touching_corner(self) -> bool:
        return not self.corners.isdisjoint(self.selected_piece.get_corners())

    def _touching_edge(self) -> bool:
        return not self.edges.isdisjoint(self.selected_piece.get_edges())

    def _piece_fits(self, board: Board) -> bool:
        # Not out of bounds and doesn't overlap another piece
        for row, col in self.selected_piece.board_squares():
            if board.invalid(row, col):
                return False
        return True
