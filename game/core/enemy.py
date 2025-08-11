# Класс врага
from random import random

import pygame

from main import WIDTH, RED, GREEN, Bullet, HEIGHT


class Enemy:
    def __init__(self):
        self.width = 40
        self.height = 30
        self.x = random.randint(20, WIDTH - 60)
        self.y = random.randint(-100, -40)
        self.speed = random.uniform(1.0, 3.0)
        self.health = 30
        self.max_health = 30
        self.shoot_chance = 0.008
        self.color = RED

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.circle(screen, self.color, (self.x + self.width // 2, self.y - 5), 10)

        # Полоска здоровья
        health_width = int(self.width * (self.health / self.max_health))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 10, health_width, 3))

    def move(self):
        self.y += self.speed

    def update(self, player, enemy_bullets):
        # Случайная стрельба
        if random.random() < self.shoot_chance:
            enemy_bullets.append(Bullet(
                self.x + self.width // 2,
                self.y + self.height,
                5
            ))

        # Преследование игрока
        if self.x < player.x:
            self.x += 0.5
        elif self.x > player.x:
            self.x -= 0.5

    def is_off_screen(self):
        return self.y > HEIGHT