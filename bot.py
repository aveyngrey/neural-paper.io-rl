from pygame.typing import ColorLike
from pygame import Vector2
import constants as const
import numpy as np
import pygame, math

class Bot:
    id_count = 1

    def __init__(self, color: ColorLike = pygame.Color("black"), 
                 pos: Vector2 = Vector2(const.DISPLAY_SIZE / 2, const.DISPLAY_SIZE / 2), 
                 angle: float = math.pi / 2) -> None:
        self.color = color
        self.color = pygame.Color(color)
        self.territory_color = self.color.lerp(pygame.Color(0, 0, 0), 0.3)
        self.trail_color = self.color.lerp(pygame.Color(255, 255, 255), 0.4)
        self.start_pos = pos
        self.pos = pos
        self.angle = angle
        self.direction = Vector2(math.cos(self.angle), -1 * math.sin(self.angle))
        self.alive = True
        self.last_pos = self.pos
        self.recent_points = [self._vector_to_int_tuple(self.pos)]
        self.bound_box = self._bound_box()
        self.in_own_territory = True
        self.territory_fill_bounds = [
                    self.pos.y - const.DISPLAY_SIZE // 25,
                    self.pos.y + const.DISPLAY_SIZE // 25,
                    self.pos.x - const.DISPLAY_SIZE // 25,
                    self.pos.x + const.DISPLAY_SIZE // 25
                ] # bottom, top, left, right
        
        # each number is a normalized distance
        # each row represents a different raycast
        # each column represents a "channel": 
        # boundary, own territory, own trail, enemy territory, enemy trail
        self.rays = np.zeros((const.NUM_RAYS, const.NUM_RAY_CHANNELS))
        self.ray_angles = np.linspace(0, 2 * math.pi, num=const.NUM_RAYS, endpoint=False) + self.angle
        self.update_raycasts()

        self.id = Bot.id_count
        Bot.id_count += 1

    def set_pos(self, pos: Vector2) -> None:
        self.bound_box = self._bound_box()
        
        pos_tuple = self._vector_to_int_tuple(self.pos)
        y_min = max(pos_tuple[1] - 1, 0)
        y_max = min(pos_tuple[1] + 1, const.DISPLAY_SIZE)
        x_min = max(pos_tuple[0] - 1, 0)
        x_max = min(pos_tuple[0] + 1, const.DISPLAY_SIZE)
        for i in range(x_min, x_max + 1):
            for j in range(y_min, y_max + 1):
                if (i, j) not in self.recent_points:
                    self.recent_points.append((i, j))
        y_min, y_max, x_min, x_max = self._bound_box()
        self.recent_points = [(x, y) for (x, y) in self.recent_points
                              if x_min <= x <= x_max and y_min <= y < y_max]  
        self.pos = pos

        if pos.y < self.territory_fill_bounds[0]:
            self.territory_fill_bounds[0] = pos.y
        elif pos.y > self.territory_fill_bounds[1]:
            self.territory_fill_bounds[1] = pos.y
        if pos.x < self.territory_fill_bounds[2]:
            self.territory_fill_bounds[2] = pos.x
        elif pos.x > self.territory_fill_bounds[3]:
            self.territory_fill_bounds[3] = pos.x
    
    def turn(self, d_angle) -> None:
        self.angle += d_angle
        self.direction = Vector2(math.cos(self.angle), -1 * math.sin(self.angle))
        self.ray_angles += d_angle

    def update_raycasts(self) -> None:
        pass
        
    def _bound_box(self, offset: int = 0) -> tuple[int, int, int, int]:
        x = int(self.pos.x)
        y = int(self.pos.y)
        half_size = (const.BOT_SIZE // 2) + offset
        top = max(y - half_size, 0)
        bottom = min(y + half_size, const.DISPLAY_SIZE)
        left = max(x - half_size, 0)
        right = min(x + half_size, const.DISPLAY_SIZE)
        return (top, bottom, left, right)

    def _vector_to_int_tuple(self, vector: Vector2) -> tuple[int, int]:
        x = int(vector.x)
        y = int(vector.y)
        return (x, y)
        
    