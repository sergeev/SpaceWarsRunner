# Класс игрока
import pygame
from main import player
from game.core.bullet import Bullet
from main import WIDTH, HEIGHT, BLUE, CYAN, GREEN, Decoy


class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = WIDTH // 2
        self.y = HEIGHT - 100
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.shield = 50
        self.max_shield = 100
        self.shield_regen = 0.1
        self.shoot_cooldown = 0
        self.decoy_cooldown = 0
        self.decoy_duration = 0
        self.lives = 3
        self.color = BLUE
        self.shield_color = CYAN
        self.invincible = 0
        self.respawn_pos = (WIDTH // 2, HEIGHT - 100)

    def draw(self, screen):
        # Рисуем щит (если есть)
        if self.shield > 0:
            shield_radius = max(self.width, self.height) + 10
            shield_alpha = min(255, int(self.shield * 2.5))
            shield_surface = pygame.Surface((shield_radius * 2, shield_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(shield_surface, (*self.shield_color[:3], shield_alpha),
                               (shield_radius, shield_radius), shield_radius, 3)
            screen.blit(shield_surface, (self.x - shield_radius + self.width // 2,
                                         self.y - shield_radius + self.height // 2))

        # Рисуем корабль (мерцает при неуязвимости)
        if self.invincible == 0 or self.invincible % 10 < 5:
            pygame.draw.polygon(screen, self.color, [
                (self.x, self.y),
                (self.x + self.width, self.y),
                (self.x + self.width // 2, self.y + self.height)
            ])
            pygame.draw.rect(screen, GREEN, (self.x + 15, self.y - 20, 20, 15))

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > HEIGHT // 2:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < HEIGHT - self.height:
            self.y += self.speed

    def update(self):
        # Регенерация щита
        if self.shield < self.max_shield:
            self.shield += self.shield_regen

        # Кулдаун стрельбы
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Кулдаун тепловой ловушки
        if self.decoy_cooldown > 0:
            self.decoy_cooldown -= 1

        # Длительность ловушки
        if self.decoy_duration > 0:
            self.decoy_duration -= 1

        # Неуязвимость после смерти
        if self.invincible > 0:
            self.invincible -= 1

    def take_damage(self, damage):
        if self.invincible > 0:
            return

        # Сначала урон принимает щит
        if self.shield > 0:
            self.shield -= damage
            if self.shield < 0:
                # Если щита не хватило, остаток урона идёт в здоровье
                self.health += self.shield
                self.shield = 0
        else:
            self.health -= damage

        # Проверка смерти
        if self.health <= 0:
            self.lives -= 1
            if self.lives > 0:
                self.respawn()

    def respawn(self):
        self.health = self.max_health
        self.shield = self.max_shield // 2
        self.x, self.y = self.respawn_pos
        self.invincible = 180  # 3 секунды неуязвимости

    def shoot(self, bullets):
        if self.shoot_cooldown == 0:
            bullets.append(Bullet(self.x + self.width // 2 - 2, self.y, -10))
            self.shoot_cooldown = 15
            return True
        return False

    def deploy_decoy(self, decoys):
        if self.decoy_cooldown == 0 and self.decoy_duration == 0:
            decoys.append(Decoy(self.x + self.width // 2, self.y))
            self.decoy_duration = 300  # 5 секунд действия
            self.decoy_cooldown = 600  # 10 секунд кулдауна
            return True
        return False