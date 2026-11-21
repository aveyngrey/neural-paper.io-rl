import constants as const
from bot import Bot
from pygame import Vector2
import numpy as np
from cell_state import CellState
import math, pygame

class GameEngine:
    def __init__(self) -> None:
        self.bots = []
        self.bots.append(Bot(color=pygame.Color("orange"),
                             pos=const.CENTER + Vector2(0, (0.8 * const.DISPLAY_SIZE) // 2)))

        # intialize state grids
        self.territory_grid = np.full((const.DISPLAY_SIZE, const.DISPLAY_SIZE), CellState.EMPTY)
        self.trail_grid = np.full((const.DISPLAY_SIZE, const.DISPLAY_SIZE), CellState.EMPTY)
        for y in range(const.DISPLAY_SIZE):
            for x in range(const.DISPLAY_SIZE):
                pos_to_center = Vector2(x, y) - const.CENTER
                max_distance = const.DISPLAY_SIZE / 2
                if pos_to_center.length() > max_distance:
                    self.territory_grid[y][x] = CellState.BOUNDARY
                    self.trail_grid[y][x] = CellState.BOUNDARY
                    
            
        

    def step(self):
        for bot in self.bots:
            new_pos = bot.pos + (bot.direction * const.MOVE_SPEED)
            max_distance = (const.DISPLAY_SIZE - const.BOT_SIZE) / 2
            bot.pos = new_pos
            # print(max_distance)
            # print(new_pos.distance_to(Vector2(const.CENTER)))
            if new_pos.distance_to(const.CENTER) > max_distance:
                center_to_player = bot.pos - const.CENTER
                center_to_player.scale_to_length(max_distance)
                bot.pos = center_to_player + const.CENTER

            future_pos = bot.pos + bot.direction * const.MOVE_SPEED * 2
            if future_pos.distance_to(const.CENTER) > max_distance:
                bot.turn(const.TURN_SPEED)

