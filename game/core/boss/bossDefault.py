# Класс босса
import pygame

from main import WIDTH, PURPLE, RED, GREEN, Bullet, HomingMissile


class Boss:
    def __init__(self):
        self.width = 120
        self.height = 90
        self.x = WIDTH // 2 - self.width // 2
        self.y = 50
        self.speed = 2
        self.health = 500
        self.max_health = 500
        self.shoot_cooldown = 0
        self.missile_cooldown = 0
        self.color = PURPLE
        self.direction = 1
        self.phase = 0

    def draw(self, screen):
        # Рисуем корпус
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.circle(screen, self.color, (self.x + self.width // 2, self.y - 20), 30)

        # Орудия
        pygame.draw.rect(screen, RED, (self.x + 20, self.y, 15, 25))
        pygame.draw.rect(screen, RED, (self.x + self.width - 35, self.y, 15, 25))

        # Полоса здоровья
        pygame.draw.rect(screen, RED, (self.x, self.y - 50, self.width, 15))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 50,
                                         self.width * (self.health / self.max_health), 15))

    def update(self, player, homing_missiles):
        # Движение из стороны в сторону
        self.x += self.speed * self.direction
        if self.x <= 20 or self.x >= WIDTH - self.width - 20:
            self.direction *= -1

        # Смена фаз
        self.phase = (self.phase + 0.005) % 1

        # Обычные выстрелы
        if self.shoot_cooldown <= 0:
            homing_missiles.append(Bullet(
                self.x + 20 + 7,
                self.y + 25,
                3
            ))
            homing_missiles.append(Bullet(
                self.x + self.width - 35 + 7,
                self.y + 25,
                3
            ))
            self.shoot_cooldown = 30
        else:
            self.shoot_cooldown -= 1

        # Пуск самонаводящихся ракет
        if self.missile_cooldown <= 0:
            homing_missiles.append(HomingMissile(
                self.x + self.width // 2,
                self.y + self.height,
                player
            ))
            self.missile_cooldown = 90  # Ракеты каждые 1.5 секунды
        else:
            self.missile_cooldown -= 1

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0