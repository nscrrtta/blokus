from collections import Counter
from constants import *


# A point on the grid lines, in squares: (x, y)
Point = tuple[float, float]


class Piece:

    def __init__(self, shape_id: int, colour_id: int):
        self.shape_id = shape_id
        self.colour_id = colour_id
        self.colour = COLOURS[colour_id]

    def reset(self):
        self.held = False
        self.placed = False
        self.selected = False

        # Window square of the piece's top-left square
        self.col, self.row = START_POS[self.colour_id][self.shape_id]

        # Top-left pixel position while being dragged by the mouse
        self.drag_x = self.drag_y = 0
        # Offset from the mouse to the top-left of the piece while held
        self.grab_dx = self.grab_dy = 0

        self.shape = SHAPES[self.shape_id][:]

        # Red -> 00
        # Blue -> 01
        # Green -> 10
        # Yellow -> 11
        b1 = (self.colour_id - 1) & 1  # First bit
        b2 = (self.colour_id - 1) >> 1 # Second bit

        if b1: self.flip_y_axis(False)
        if b2: self.flip_x_axis(False)

        self._set_squares()

    def board_squares(self) -> list[tuple[int, int]]:
        """Return the (row, col) board squares this piece covers."""
        return [(self.row + row - BOARD_ROW, self.col + col - BOARD_COL)
            for row, col in self.squares]

    def get_corners(self) -> set[Point]:
        """Return points of the "outer" corners of this piece."""
        corners = Counter()
        for x, y in self._window_squares():
            corners.update([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)])

        # A corner is "outer" if it's used by only one square
        return {corner for corner, count in corners.items() if count == 1}

    def get_edges(self) -> set[Point]:
        """Return the midpoints of the "outer" edges of this piece."""
        edges = Counter()
        for x, y in self._window_squares():
            edges.update([(x, y + 0.5), (x + 1, y + 0.5), (x + 0.5, y), (x + 0.5, y + 1)])

        # An edge is "outer" if it's used by only one square
        return {edge for edge, count in edges.items() if count == 1}

    def move(self, dx: int, dy: int):
        self.col += dx
        self.row += dy
        self._keep_in_bounds()

    def rotate(self, direction: int):
        """direction: 1 = clockwise, -1 = counter-clockwise."""
        self.shape = list(zip(*self.shape[::-direction]))[::direction]
        # Update width/height before checking bounds
        self._set_squares()
        self._keep_in_bounds()

    def flip_x_axis(self, set_squares=True):
        self.shape = self.shape[::-1]
        if set_squares: self._set_squares()

    def flip_y_axis(self, set_squares=True):
        self.shape = [row[::-1] for row in self.shape]
        if set_squares: self._set_squares()

    def contains_point(self, x: int, y: int) -> bool:
        """Return True if pixel (x, y) is on one of this piece's squares."""
        return (y // SQUARE_SIZE - self.row, x // SQUARE_SIZE - self.col) in self.squares

    def pick_up(self, x: int, y: int):
        self.grab_dx = self.col * SQUARE_SIZE - x
        self.grab_dy = self.row * SQUARE_SIZE - y
        self.follow_mouse(x, y)
        self.selected = True
        self.held = True

    def follow_mouse(self, x: int, y: int):
        self.drag_x = x + self.grab_dx
        self.drag_y = y + self.grab_dy

    def drop(self, x: int, y: int):
        # Snap to nearest square
        self.follow_mouse(x, y)
        self.col = (self.drag_x + SQUARE_SIZE // 2) // SQUARE_SIZE
        self.row = (self.drag_y + SQUARE_SIZE // 2) // SQUARE_SIZE

        self.held = False
        self._keep_in_bounds()

    def _window_squares(self) -> list[tuple[int, int]]:
        """Return the (x, y) window squares this piece covers."""
        return [(self.col + col, self.row + row) for row, col in self.squares]

    def _set_squares(self):
        self.height = len(self.shape)
        self.width = len(self.shape[0])

        self.squares = [(row, col)
            for row in range(self.height)
            for col in range(self.width)
            if self.shape[row][col] == 1
        ]

    def _keep_in_bounds(self):
        self.col = min(max(self.col, 0), WINDOW_COLS - self.width)
        self.row = min(max(self.row, 0), WINDOW_ROWS - self.height)
