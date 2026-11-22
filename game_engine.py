import constants as const
from bot import Bot
from pygame import Vector2
import numpy as np
from cell_state import CellState
from pygame.typing import ColorLike
import numpy.typing as npt
import pygame, math

class GameEngine:
    def __init__(self) -> None:
        # initialize bots
        self.bots = []
        distance_from_center = (0.8 * const.DISPLAY_SIZE) // 2
        d_theta = (2 * math.pi) / const.NUM_BOTS
        for i in range(const.NUM_BOTS):
            theta = i * d_theta
            center_offset_vector = distance_from_center * Vector2(math.cos(theta), math.sin(theta))
            pos = const.CENTER + center_offset_vector
            color = const.BOT_COLORS[i]
            self.bots.append(Bot(color=color, pos=pos))
        
        # intialize state grids
        self.territory_grid = np.full((const.DISPLAY_SIZE, const.DISPLAY_SIZE), CellState.EMPTY, dtype=np.uint8)
        self.trail_grid = np.full((const.DISPLAY_SIZE, const.DISPLAY_SIZE), CellState.EMPTY, dtype = np.uint8)
        for y in range(const.DISPLAY_SIZE):
            for x in range(const.DISPLAY_SIZE):
                center_to_pos = Vector2(x, y) - const.CENTER
                max_distance = const.DISPLAY_SIZE / 2
                if center_to_pos.length() >= max_distance:
                    self.territory_grid[y][x] = CellState.BOUNDARY
                    self.trail_grid[y][x] = CellState.BOUNDARY
                    
        # create starting territory
        for bot in self.bots:
            center = bot.pos
            x = int(center.x)
            y = int(center.y)
            radius = const.DISPLAY_SIZE // 25
            top = y - radius
            bottom = y + radius
            left = x - radius
            right = x + radius
            sub_grid = self.territory_grid[top:bottom, left:right]
            for row in range(len(sub_grid)):
                for col in range(len(sub_grid[row])):
                    center_to_pos = Vector2(col + left, row + top) - center
                    if center_to_pos.length() <= radius:
                        sub_grid[row, col] = bot.id
            self.territory_grid[top:bottom, left:right] = sub_grid

        # initialize rgb map grid
        self.map_rgb = np.zeros((const.DISPLAY_SIZE, const.DISPLAY_SIZE, 3), dtype=np.uint8)
        for row in range(const.DISPLAY_SIZE):
            for col in range(const.DISPLAY_SIZE):
                cell_state = self.territory_grid[row][col]
                if cell_state == CellState.EMPTY:
                    self.map_rgb[row, col, :] = 255
                if cell_state == CellState.BOUNDARY:
                    self.map_rgb[row, col, :] = self._unravel_color(const.BOUNDARY_COLOR)
                for bot in self.bots:
                    if cell_state == bot.id:
                        self.map_rgb[row, col, :] = self._unravel_color(bot.territory_color)
    
    def step(self):
        for bot in self.bots:
            # movement
            new_pos = bot.pos + (bot.direction * const.MOVE_SPEED)
            max_distance = (const.DISPLAY_SIZE - const.BOT_SIZE) / 2
            bot.pos = new_pos
            if new_pos.distance_to(const.CENTER) > max_distance:
                center_to_player = bot.pos - const.CENTER
                center_to_player.scale_to_length(max_distance)
                bot.pos = center_to_player + const.CENTER

            # auto turn
            future_pos = bot.pos + bot.direction * const.MOVE_SPEED * 2
            if future_pos.distance_to(const.CENTER) > max_distance:
                bot.turn(const.TURN_SPEED)

            in_own_territory = self._in_own_territory(bot)
            if not in_own_territory:
                bounds = bot.bound_box()
                self.trail_grid[bounds[0]:bounds[1], bounds[2]:bounds[3]] = bot.id
                self.map_rgb[bounds[0]:bounds[1], bounds[2]:bounds[3], :] = self._unravel_color(bot.trail_color)

    def _unravel_color(self, color: ColorLike) -> npt.NDArray:
        color = pygame.Color(color)
        return np.array([color.r, color.g, color.b], dtype=np.uint8)

    def _in_own_territory(self, bot: Bot) -> bool:
        x = int(bot.pos.x)
        y = int(bot.pos.y)
        bounds = bot.bound_box()
        sub_grid = np.ravel(self.territory_grid[bounds[0]:bounds[1], bounds[2]:bounds[3]])
        return bool(np.any(sub_grid == bot.id))