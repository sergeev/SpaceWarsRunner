# Класс самонаводящейся ракеты
import random

import pygame
from pygame import math

from main import PURPLE, YELLOW, WIDTH, HEIGHT


class HomingMissile:
    def __init__(self, x, y, target):
        self.x = x
        self.y = y
        self.speed = 1.5
        self.acceleration = 0.05
        self.target = target
        self.radius = 6
        self.color = PURPLE
        self.trail = []
        self.max_trail_length = 10
        self.attracted_to_decoy = False

    def update(self, decoys):
        # Проверяем тепловые ловушки
        if not self.attracted_to_decoy:
            for decoy in decoys:
                dx = decoy.x - self.x
                dy = decoy.y - self.y
                distance = math.sqrt(dx * dx + dy * dy)

                if distance < decoy.attraction_radius and random.random() < 0.6:
                    self.target = decoy
                    self.attracted_to_decoy = True
                    break

        # Вычисляем направление к цели
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = max(1, math.sqrt(dx * dx + dy * dy))
        dx, dy = dx / dist, dy / dist

        # Обновляем скорость и позицию
        self.speed += self.acceleration
        self.x += dx * self.speed
        self.y += dy * self.speed

        # Обновляем след
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)

    def draw(self, screen):
        # Рисуем след
        for i, pos in enumerate(self.trail):
            alpha = int(255 * i / len(self.trail))
            radius = max(1, int(self.radius * i / len(self.trail)))
            pygame.draw.circle(screen, (*self.color[:3], alpha), pos, radius)

        # Рисуем ракету
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius - 2)

    def is_off_screen(self):
        return (self.x < -20 or self.x > WIDTH + 20 or
                self.y < -20 or self.y > HEIGHT + 20)