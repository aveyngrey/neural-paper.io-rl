from game_engine import GameEngine
from pygame import Vector2
import constants as const
import numpy as np
import pygame

class App:
    running = False

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((const.DISPLAY_SIZE, const.DISPLAY_SIZE))
        pygame.display.set_caption("Neural Paper.io")
        self.clock = pygame.Clock()
        self.engine = GameEngine()

    def _draw_map(self) -> None:
        map = pygame.surfarray.make_surface(np.swapaxes(self.engine.map_rgb, 0, 1))
        self.screen.blit(map, (0, 0))

    def _draw_bots(self) -> None:
        for bot in self.engine.bots:
            if not bot.alive:
                continue
            rect = pygame.rect.Rect(0, 0, const.BOT_SIZE, const.BOT_SIZE)
            rect.center = bot.pos
            pygame.draw.rect(self.screen, bot.color, rect)

    def _draw_rays(self) -> None:
        for bot in self.engine.bots:
            if not bot.alive:
                continue

            end_x = const.MAX_RAY_RANGE * np.cos(bot.ray_angles) + bot.pos.x
            end_y = -1 * const.MAX_RAY_RANGE * np.sin(bot.ray_angles) + bot.pos.y
            for i in range(len(bot.ray_angles)):
                pygame.draw.line(self.screen, 
                                 const.RAY_COLOR, 
                                 bot.pos,
                                 (end_x[i], end_y[i]))

    def _draw(self) -> None:
        self._draw_map()
        self._draw_bots()
        self._draw_rays()

    def main(self) -> None:
        App.running = True
        while App.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    App.running = False

            # user control of bot 1 for testing
            keys = pygame.key.get_pressed()
            if keys[pygame.K_RIGHT]:
                self.engine.bots[0].turn(-1 * const.TURN_SPEED)
            elif keys[pygame.K_LEFT]:
                self.engine.bots[0].turn(const.TURN_SPEED)

            self._draw()
            self.engine.step()
            pygame.display.update()
            self.clock.tick(const.FPS)

        pygame.quit()