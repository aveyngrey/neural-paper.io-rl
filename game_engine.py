import constants as const
from bot import Bot
from pygame import Vector2
import numpy as np
from cell_state import CellState
from pygame.typing import ColorLike
import numpy.typing as npt
from collections import deque
import pygame, math, random

class GameEngine:
    step_count = 0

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
            angle = random.uniform(0, 2 * math.pi)
            self.bots.append(Bot(color=color, pos=pos, angle=angle))
        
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
                    self.map_rgb[row, col, :] = self._unravel_color(const.EMPTY_COLOR)
                if cell_state == CellState.BOUNDARY:
                    self.map_rgb[row, col, :] = self._unravel_color(const.BOUNDARY_COLOR)
                for bot in self.bots:
                    if cell_state == bot.id:
                        self.map_rgb[row, col, :] = self._unravel_color(bot.territory_color)
    
    def step(self):
        GameEngine.step_count += 1
        for bot in self.bots:
            # skip dead bots
            if not bot.alive:
                continue
            
            # movement
            bot.last_pos = bot.pos
            new_pos = bot.pos + (bot.direction * const.MOVE_SPEED)
            max_distance = (const.DISPLAY_SIZE - const.BOT_SIZE) / 2
            if new_pos.distance_to(const.CENTER) > max_distance:
                center_to_player = new_pos - const.CENTER
                center_to_player.scale_to_length(max_distance)
                bot.set_pos(center_to_player + const.CENTER)
            else:
                bot.set_pos(new_pos)
            in_own_territory = self._in_own_territory(bot)
            if not bot.in_own_territory and in_own_territory:
                self._fill_territory(bot)
            bot.in_own_territory = in_own_territory
            
            # check collision with own trail
            bot_x_idx = int(bot.pos.x)
            bot_y_idx = int(bot.pos.y)
            bot_pos_idx = Vector2(bot_x_idx, bot_y_idx)
            if any(self.trail_grid[y, x] == bot.id and (x, y) not in bot.recent_points
                   for y in range(bot_y_idx - 1, bot_y_idx + 2)
                   for x in range(bot_x_idx - 1, bot_x_idx + 2)):
                self._kill_bot(bot)
                continue

            # auto turn for testing
            if bot.id != 1:
                future_pos = bot.pos + bot.direction * const.MOVE_SPEED * 2
                if future_pos.distance_to(const.CENTER) > max_distance:
                    bot.turn(const.TURN_SPEED)

            # update raycasts
            bot.update_raycasts()

            # check collisions with other bot trails
            bot_bounds = bot.bound_box
            sub_trail_grid = self.trail_grid[bot_bounds[0]:bot_bounds[1], bot_bounds[2]:bot_bounds[3]]
            enemy_trails_mask = (
                (sub_trail_grid != CellState.EMPTY)
                & (sub_trail_grid != CellState.BOUNDARY)
                & (sub_trail_grid != bot.id)
            )
            if np.any(enemy_trails_mask):
                enemy_ids = np.unique(sub_trail_grid[enemy_trails_mask])
                for enemy_id in enemy_ids:
                    self._kill_bot(self.bots[enemy_id - 1])
            
            # update trail
            self._update_bot_trail(bot)

    def _unravel_color(self, color: ColorLike) -> npt.NDArray:
        color = pygame.Color(color)
        return np.array([color.r, color.g, color.b], dtype=np.uint8)

    def _in_own_territory(self, bot: Bot) -> bool:
        x = int(bot.pos.x)
        y = int(bot.pos.y)
        bounds = bot.bound_box
        sub_grid = np.ravel(self.territory_grid[bounds[0]:bounds[1], bounds[2]:bounds[3]])
        return np.sum(sub_grid == bot.id) > sub_grid.size / 1.5

    def _square_bound(self, center: Vector2, size: int) -> tuple[int, int, int, int]:
        x = int(center.x)
        y = int(center.y)
        top = max(y - size, 0)
        bottom = min(y + size, const.DISPLAY_SIZE)
        left = max(x - size, 0)
        right = min(x + size, const.DISPLAY_SIZE)
        return (top, bottom, left, right)

    def _kill_bot(self, bot: Bot) -> None:
        bot.alive = False
        trail_grid_mask = self.trail_grid == bot.id
        self.trail_grid[trail_grid_mask] = CellState.EMPTY
        self.map_rgb[trail_grid_mask] = self._unravel_color(const.EMPTY_COLOR)
        
        territory_grid_mask = self.territory_grid == bot.id
        self.territory_grid[territory_grid_mask] = CellState.EMPTY
        self.map_rgb[territory_grid_mask] = self._unravel_color(const.EMPTY_COLOR)

        for other_bot in self.bots:
            if other_bot.id == bot.id:
                continue
            enemy_territory_under_trail = trail_grid_mask & (self.territory_grid == other_bot.id)
            self.map_rgb[enemy_territory_under_trail] = self._unravel_color(other_bot.territory_color)

            enemy_trail_on_territory = territory_grid_mask & (self.trail_grid == other_bot.id)
            self.map_rgb[enemy_trail_on_territory] = self._unravel_color(other_bot.trail_color)

    def _update_bot_trail(self, bot: Bot) -> None:
        # draw trail
        if bot.in_own_territory:
            return
        bot_pos_idx = Vector2(int(bot.pos.x), int(bot.pos.y))

        # fill trail gaps
        last_bot_pos_idx = Vector2(int(bot.last_pos.x), int(bot.last_pos.y))
        dx, dy = bot_pos_idx - last_bot_pos_idx
        current_x = int(bot_pos_idx.x)
        current_y = int(bot_pos_idx.y)
        last_x = int(last_bot_pos_idx.x)
        last_y = int(last_bot_pos_idx.y)
        min_x, max_x = sorted((current_x, last_x))
        if current_x != last_x:
            m = (current_y - last_y) / (current_x - last_x)
            b = -1 * m * current_x + current_y
            x_list = list(range(min_x, max_x + 1))
            y_list = [round(m * x + b) for x in range(min_x, max_x + 1)]

            for idx, x in enumerate(x_list):
                y = y_list[idx]
                top = y - 1
                bottom = y + 1
                left = x - 1
                right = x + 1
                self.trail_grid[top:bottom + 1, left:right + 1] = bot.id
                self.map_rgb[top:bottom + 1, left:right + 1, :] = self._unravel_color(bot.trail_color)
        else:
            min_y, max_y = sorted((current_y, last_y))
            for y in range(min_y, max_y + 1):
                top = y - 1
                bottom = y + 1
                left = current_x - 1
                right = current_x + 1
                self.trail_grid[top:bottom + 1, left:right + 1] = bot.id
                self.map_rgb[top:bottom + 1, left:right + 1, :] = self._unravel_color(bot.trail_color)

    def _fill_territory(self, bot: Bot):
        bounds = [int(x) for x in bot.territory_fill_bounds]
        top = max(0, bounds[0] - 1)
        bottom = min(const.DISPLAY_SIZE - 1, bounds[1] + 1)
        left = max(0, bounds[2] - 1)
        right = min(const.DISPLAY_SIZE - 1, bounds[3] + 1)

        sub_trail_grid = self.trail_grid[top:bottom + 1, left:right + 1]
        sub_territory_grid = self.territory_grid[top:bottom + 1, left:right + 1]
        num_rows, num_cols = sub_territory_grid.shape

        barrier = (sub_trail_grid == bot.id) | (sub_territory_grid == bot.id) | (sub_territory_grid == CellState.BOUNDARY)
        fill_territory_mask = np.full((num_rows, num_cols), True)
        queue: deque[tuple[int, int]] = deque()

        # add perimeter to queue
        for r in range(num_rows):
            for c in (0, num_cols - 1):
                if not barrier[r, c] and fill_territory_mask[r, c]:
                    fill_territory_mask[r, c] = False
                    queue.append((c, r))
        for c in range(num_cols):
            for r in (0, num_rows - 1):
                if not barrier[r, c] and fill_territory_mask[r, c]:
                    fill_territory_mask[r, c] = False
                    queue.append((c, r))

        while queue:
            x, y = queue.popleft()
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < num_cols and 0 <= ny < num_rows:
                    if not barrier[ny, nx] and fill_territory_mask[ny, nx]:
                        fill_territory_mask[ny, nx] = False
                        queue.append((nx, ny))

        claim_mask = (fill_territory_mask) \
                     & (sub_territory_grid != CellState.BOUNDARY) \
                     & ((sub_trail_grid == CellState.EMPTY) | (sub_trail_grid == bot.id))
        sub_territory_grid[claim_mask] = bot.id
        self.territory_grid[top:bottom + 1, left:right + 1] = sub_territory_grid
        self.map_rgb[top:bottom + 1, left:right + 1][claim_mask] = self._unravel_color(bot.territory_color)

        # clear old trail
        trail_mask = self.trail_grid == bot.id
        self.trail_grid[trail_mask] = CellState.EMPTY