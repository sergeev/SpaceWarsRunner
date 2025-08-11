# Класс пули
import pygame

from main import YELLOW, RED, WHITE, HEIGHT


class Bullet:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.speed = speed
        self.radius = 4
        self.color = YELLOW if speed < 0 else RED

    def move(self):
        self.y += self.speed

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        pygame.draw.circle(screen, WHITE, (self.x, self.y), self.radius - 1)

    def is_off_screen(self):
        return self.y < 0 or self.y > HEIGHT