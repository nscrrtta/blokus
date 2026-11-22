from constants import *
from piece import Piece
from game import Game
import pygame


Colour = tuple[int, int, int]

tile_size = SQUARE_SIZE - 2

# Rect just outside the board
board_border = pygame.Rect(
    LEFT_EDGE - 3,
    TOP_EDGE - 3,
    SQUARE_SIZE * BOARD_SIZE + 6,
    SQUARE_SIZE * BOARD_SIZE + 6
)


class GameRenderer:

    def __init__(self, window: pygame.Surface, game: Game):
        self.window = window
        self.game = game

        # Board and unplaced pieces are made of transparent squares
        self.board_square = self._transparent_square(BOARD_SQUARE_COLOUR)
        self.piece_squares = {
            colour_id: self._transparent_square(colour)
            for colour_id, colour in COLOURS.items()
        }

        self.title_text = self._create_title_text()

    def draw(self):
        self.window.fill(BG_COLOUR)

        # Draw square around board to show whose turn it is
        pygame.draw.rect(self.window, self.game.active_player.colour, board_border, width=2)

        self._draw_board()

        # Draw pieces of inactive players, then active player on top
        for player in self.game.players:
            if player is not self.game.active_player:
                for piece in player.pieces:
                    self._draw_piece(piece)

        for piece in self.game.active_player.pieces:
            self._draw_piece(piece)

        if self.game.show_title_screen:
            self._draw_title_screen()

    def _draw_board(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                left = col * SQUARE_SIZE + LEFT_EDGE + 1
                top  = row * SQUARE_SIZE + TOP_EDGE  + 1
                self.window.blit(self.board_square, (left, top))

    def _draw_piece(self, piece: Piece):
        x, y = piece.col * SQUARE_SIZE, piece.row * SQUARE_SIZE
        if piece.held:
            x, y = piece.drag_x, piece.drag_y

        for row, col in piece.squares:
            left = x + col * SQUARE_SIZE + 1
            top  = y + row * SQUARE_SIZE + 1
            rect = pygame.Rect(left, top, tile_size, tile_size)

            # Transparent square
            self.window.blit(self.piece_squares[piece.colour_id], (left, top))
            # Square outline
            if piece.selected:
                pygame.draw.rect(self.window, piece.colour, rect, width=2)
            # Solid square
            if piece.placed:
                pygame.draw.rect(self.window, piece.colour, rect)

    def _draw_title_screen(self):
        pygame.draw.rect(self.window, TITLE_BG_COLOUR, board_border)

        for row, values in enumerate(TITLE_LOGO):
            for col, value in enumerate(values):
                if value == 0:
                    continue

                left = SQUARE_SIZE * col + LEFT_EDGE + 1
                top  = SQUARE_SIZE * (row + 2) + TOP_EDGE + 1
                rect = pygame.Rect(left, top, tile_size, tile_size)
                pygame.draw.rect(self.window, COLOURS[value], rect)

        for text in self.title_text:
            text.draw(self.window)

    def _create_title_text(self) -> list['Text']:
        heading_font = pygame.font.Font(None, SQUARE_SIZE * 3 // 2)
        controls_font = pygame.font.Font(None, SQUARE_SIZE * 5 // 4)

        def window_center(row: int) -> tuple[int, int]:
            return WINDOW_WIDTH // 2, SQUARE_SIZE * row + TOP_EDGE

        def board_pos(row: int, col: int) -> tuple[int, int]:
            return SQUARE_SIZE * col + LEFT_EDGE, SQUARE_SIZE * row + TOP_EDGE

        text = [
            Text('Welcome to',         heading_font, center=window_center(1)),
            Text('By Nick Sciarretta', heading_font, center=window_center(8)),
        ]
        for i, (action, button) in enumerate(CONTROLS):
            text.append(Text(action, controls_font, topleft=board_pos(i + 11, 4)))
            text.append(Text(button, controls_font, topleft=board_pos(i + 11, 12)))
        return text

    def _transparent_square(self, colour: Colour) -> pygame.Surface:
        surface = pygame.Surface((tile_size, tile_size))
        surface.set_alpha(TRANSPARENT_ALPHA)
        surface.fill(colour)
        return surface


class Text:

    def __init__(self, text: str, font: pygame.font.Font, **rect_kwargs):
        self.surface = font.render(text, True, TEXT_COLOUR)
        self.rect = self.surface.get_rect(**rect_kwargs)

    def draw(self, window: pygame.Surface):
        window.blit(self.surface, self.rect)
