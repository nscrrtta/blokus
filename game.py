from constants import COLOURS
from player import Player
from board import Board
import pygame
import random


class Game:

    def __init__(self):
        self.board = Board()
        self.players = [Player(colour_id) for colour_id in COLOURS]

        # Title screen doubles as the pause screen
        self.show_title_screen = True

        self._new_game()

    def _new_game(self):
        self.board.reset()
        for player in self.players:
            player.reset()
        self.active_player = random.choice(self.players)

    def handle_event(self, event: pygame.event.Event):
        piece = self.active_player.selected_piece

        if event.type == pygame.KEYDOWN:
            self._key_down(event)
        # Can't pick up pieces while the title screen is showing
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
            if not self.show_title_screen:
                self.active_player.select_piece(*event.pos)
        elif piece is None or not piece.held:
            return
        elif event.type == pygame.MOUSEBUTTONUP and event.button == pygame.BUTTON_LEFT:
            piece.drop(*event.pos)
        elif event.type == pygame.MOUSEMOTION:
            piece.follow_mouse(*event.pos)

    def _key_down(self, event: pygame.event.Event):
        piece = self.active_player.selected_piece
        shift = event.mod & pygame.KMOD_SHIFT
        key = event.key

        if key == pygame.K_ESCAPE:
            self.show_title_screen = not self.show_title_screen
        elif self.show_title_screen:
            return
        elif key == pygame.K_n and shift:
            self._new_game()
        elif key == pygame.K_TAB:
            self._next_player()
        elif piece is None or piece.held:
            return
        elif key == pygame.K_UP:
            piece.move(0,-1)
        elif key == pygame.K_DOWN:
            piece.move(0, 1)
        elif key == pygame.K_LEFT:
            piece.move(-1, 0)
        elif key == pygame.K_RIGHT:
            piece.move(1, 0)
        elif key == pygame.K_a:
            piece.rotate(-1)
        elif key == pygame.K_d:
            piece.rotate(1)
        elif key == pygame.K_w:
            piece.flip_x_axis()
        elif key == pygame.K_s:
            piece.flip_y_axis()
        elif key == pygame.K_RETURN:
            self._place_piece()

    def _next_player(self):
        if self.active_player.selected_piece is not None:
            self.active_player.selected_piece.reset()
            self.active_player.selected_piece = None
        self.active_player = self.players[self.active_player.colour_id % 4]

    def _place_piece(self):
        if self.active_player.can_place_piece(self.board):
            self.active_player.place_piece(self.board)
            self._next_player()
