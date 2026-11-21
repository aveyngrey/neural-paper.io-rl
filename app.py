from game_engine import GameEngine
from pygame import Vector2
import constants as const
import numpy as np
import pygame

class App:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((const.DISPLAY_SIZE, const.DISPLAY_SIZE))
        pygame.display.set_caption("Neural Paper.io")
        self.clock = pygame.Clock()
        self.engine = GameEngine()

    def draw_map(self) -> None:
        self.screen.fill(const.BOUNDARY_COLOR)
        center = (const.DISPLAY_SIZE / 2, const.DISPLAY_SIZE / 2)
        radius = const.DISPLAY_SIZE / 2
        pygame.draw.circle(self.screen, pygame.Color("white"), center, radius)

    def draw_bots(self) -> None:
        for bot in self.engine.bots:
            rect = pygame.rect.Rect(0, 0, const.BOT_SIZE, const.BOT_SIZE)
            rect.center = bot.pos
            pygame.draw.rect(self.screen, bot.color, rect)

    def draw_territories(self) -> None:
        grid = np.zeros((const.DISPLAY_SIZE, const.DISPLAY_SIZE, 3))

        # set colors
        for row in range(const.DISPLAY_SIZE):
            for col in range(const.DISPLAY_SIZE):
                center_to_pos = Vector2(col, row) - const.CENTER
                max_distance = const.DISPLAY_SIZE / 2
                if center_to_pos.length() <= max_distance:
                    cell_state = self.engine.territory_grid[row][col]
                    if cell_state == 0:
                        grid[row][col][0:3] = 255
                    if cell_state == 255:
                        grid[row][col][0] = const.BOUNDARY_COLOR.r
                        grid[row][col][1] = const.BOUNDARY_COLOR.g
                        grid[row][col][2] = const.BOUNDARY_COLOR.b
                    if cell_state == 1:
                        color = self.engine.bots[0].territory_color
                        grid[row][col][0] = color.r
                        grid[row][col][1] = color.g
                        grid[row][col][2] = color.b
                    if cell_state == 2:
                        color = self.engine.bots[1].territory_color
                        grid[row][col][0] = color.r
                        grid[row][col][1] = color.g
                        grid[row][col][2] = color.b

        map = pygame.surfarray.make_surface(np.swapaxes(grid, 0, 1))
        self.screen.blit(map, (0, 0))

    def draw(self) -> None:
        self.draw_map()
        self.draw_territories()
        self.draw_bots()

    def main(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            self.draw()
            self.engine.step()
            pygame.display.update()
            self.clock.tick(const.FPS)

        pygame.quit()