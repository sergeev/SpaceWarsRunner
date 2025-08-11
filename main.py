import pygame
import random
import math
import sys

# Инициализация Pygame
pygame.init()

# Настройки экрана
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Быстроходный военный корабль")

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
PURPLE = (180, 50, 230)
ORANGE = (255, 150, 0)


# Класс игрока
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


# Класс тепловой ловушки
class Decoy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 15
        self.color = ORANGE
        self.pulse = 0
        self.attraction_radius = 200

    def draw(self, screen):
        # Пульсация
        self.pulse = (self.pulse + 0.1) % math.pi

        # Внешний круг притяжения
        alpha = int(50 + 50 * math.sin(self.pulse))
        attraction_surface = pygame.Surface((self.attraction_radius * 2, self.attraction_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(attraction_surface, (*self.color[:3], alpha),
                           (self.attraction_radius, self.attraction_radius), self.attraction_radius, 2)
        screen.blit(attraction_surface, (self.x - self.attraction_radius, self.y - self.attraction_radius))

        # Основной круг
        pulse_radius = self.radius + int(3 * math.sin(self.pulse * 3))
        pygame.draw.circle(screen, self.color, (self.x, self.y), pulse_radius)
        pygame.draw.circle(screen, YELLOW, (self.x, self.y), pulse_radius - 5)


# Класс пули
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


# Класс врага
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


# Класс самонаводящейся ракеты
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


# Класс босса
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


# Класс взрыва
class Explosion:
    def __init__(self, x, y, big=False, damage_radius=0):
        self.x = x
        self.y = y
        self.radius = 5
        self.max_radius = 40 if big else 30
        self.growth_rate = 2 if big else 1.5
        self.color = YELLOW
        self.damage_radius = damage_radius
        self.damage_applied = False

    def update(self):
        self.radius += self.growth_rate
        return self.radius >= self.max_radius

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius, 2)
        pygame.draw.circle(screen, RED, (self.x, self.y), self.radius - 5, 1)

    def apply_damage(self, player):
        if self.damage_applied or self.damage_radius == 0:
            return False

        # Вычисляем расстояние до игрока
        dx = player.x + player.width // 2 - self.x
        dy = player.y + player.height // 2 - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        # Если игрок в радиусе взрыва
        if distance < self.damage_radius:
            # Урон уменьшается с расстоянием
            damage = int(30 * (1 - distance / self.damage_radius))
            player.take_damage(damage)
            self.damage_applied = True
            return True
        return False


# Основные игровые объекты
player = Player()
bullets = []
enemies = []
enemy_bullets = []
homing_missiles = []  # Для ракет босса
decoys = []  # Тепловые ловушки
explosions = []
score = 0
wave = 1
boss = None
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

# Игровой цикл
clock = pygame.time.Clock()
running = True
game_over = False


def spawn_enemies(count):
    for _ in range(count):
        enemies.append(Enemy())


while running:
    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                player.shoot(bullets)
            if event.key == pygame.K_d and not game_over:
                player.deploy_decoy(decoys)
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r and game_over:
                # Рестарт игры
                player = Player()
                bullets = []
                enemies = []
                enemy_bullets = []
                homing_missiles = []
                decoys = []
                explosions = []
                score = 0
                wave = 1
                boss = None
                game_over = False

    if game_over:
        # Отрисовка экрана проигрыша
        screen.fill(BLACK)
        game_over_text = big_font.render("GAME OVER", True, RED)
        score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press 'R' to Restart", True, GREEN)

        screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 + 20))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 70))

        pygame.display.flip()
        clock.tick(60)
        continue

    # Обновление объектов
    keys = pygame.key.get_pressed()
    player.move(keys)
    player.update()

    # Спавн врагов (если нет босса)
    if boss is None and len(enemies) < 3 + wave:
        if random.random() < 0.03:
            enemies.append(Enemy())

    # Спавн босса каждые 5 волн
    if wave % 5 == 0 and boss is None and wave > 0:
        # Уничтожение всех врагов с взрывами
        for enemy in enemies[:]:
            explosions.append(Explosion(
                enemy.x + enemy.width // 2,
                enemy.y + enemy.height // 2,
                False,
                100  # Радиус урона
            ))
        enemies.clear()

        boss = Boss()
        wave += 1  # Чтобы не спавнить босса постоянно

    # Обновление босса
    if boss is not None:
        boss.update(player, homing_missiles)
        if boss.health <= 0:
            explosions.append(Explosion(
                boss.x + boss.width // 2,
                boss.y + boss.height // 2,
                True
            ))
            boss = None
            score += 300  # Бонус за босса

    # Обновление пуль
    for bullet in bullets[:]:
        bullet.move()
        if bullet.is_off_screen():
            bullets.remove(bullet)

    for bullet in enemy_bullets[:]:
        bullet.move()
        if bullet.is_off_screen():
            enemy_bullets.remove(bullet)

    # Обновление самонаводящихся ракет
    for missile in homing_missiles[:]:
        if isinstance(missile, HomingMissile):
            missile.update(decoys)
            if missile.is_off_screen():
                homing_missiles.remove(missile)
        else:  # Обычные пули
            missile.move()
            if missile.is_off_screen():
                homing_missiles.remove(missile)

    # Обновление врагов
    for enemy in enemies[:]:
        enemy.move()
        enemy.update(player, enemy_bullets)

        # Проверка столкновений с пулями
        for bullet in bullets[:]:
            if (bullet.x > enemy.x and bullet.x < enemy.x + enemy.width and
                    bullet.y > enemy.y and bullet.y < enemy.y + enemy.height):
                enemy.health -= 10
                bullets.remove(bullet)

                if enemy.health <= 0:
                    explosions.append(Explosion(
                        enemy.x + enemy.width // 2,
                        enemy.y + enemy.height // 2
                    ))
                    enemies.remove(enemy)
                    score += 10
                    break

        if enemy.is_off_screen():
            enemies.remove(enemy)
            player.take_damage(5)

    # Обновление взрывов
    for explosion in explosions[:]:
        # Применяем урон от взрыва
        explosion.apply_damage(player)

        if explosion.update():
            explosions.remove(explosion)

    # Проверка столкновений пуль с игроком
    for bullet in enemy_bullets[:]:
        if (bullet.x > player.x and bullet.x < player.x + player.width and
                bullet.y > player.y and bullet.y < player.y + player.height):
            player.take_damage(5)
            enemy_bullets.remove(bullet)

    # Проверка столкновений ракет с игроком
    for missile in homing_missiles[:]:
        if (missile.x > player.x and missile.x < player.x + player.width and
                missile.y > player.y and missile.y < player.y + player.height):
            player.take_damage(15)
            explosions.append(Explosion(missile.x, missile.y))
            homing_missiles.remove(missile)

    # Проверка столкновений пуль игрока с боссом
    if boss is not None:
        for bullet in bullets[:]:
            if (bullet.x > boss.x and bullet.x < boss.x + boss.width and
                    bullet.y > boss.y and bullet.y < boss.y + boss.height):
                boss.take_damage(5)
                bullets.remove(bullet)
                if boss.health <= 0:
                    explosions.append(Explosion(
                        boss.x + boss.width // 2,
                        boss.y + boss.height // 2,
                        True
                    ))
                    boss = None
                    score += 300
                    break

    # Удаление ловушек с истекшим временем
    if player.decoy_duration == 0 and decoys:
        decoys.clear()

    # Проверка здоровья игрока
    if player.health <= 0 and player.lives <= 0:
        game_over = True

    # Увеличение сложности
    if score > wave * 100:
        wave += 1
        # При появлении новой волны добавляем врагов
        spawn_enemies(3 + wave)

    # Отрисовка
    screen.fill(BLACK)

    # Звездный фон
    for i in range(100):
        x = (i * 17) % WIDTH
        y = (i * 23) % HEIGHT
        size = (i % 3) + 1
        brightness = random.randint(100, 255)
        pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)

    # Отрисовка объектов
    for decoy in decoys:
        decoy.draw(screen)

    for bullet in bullets:
        bullet.draw(screen)

    for bullet in enemy_bullets:
        bullet.draw(screen)

    for missile in homing_missiles:
        if isinstance(missile, HomingMissile):
            missile.draw(screen)
        else:
            missile.draw(screen)

    for enemy in enemies:
        enemy.draw(screen)

    for explosion in explosions:
        explosion.draw(screen)

    player.draw(screen)

    if boss is not None:
        boss.draw(screen)

    # Отрисовка интерфейса
    # Полоски здоровья и щитов
    pygame.draw.rect(screen, RED, (20, 20, player.max_health * 2, 20))
    pygame.draw.rect(screen, GREEN, (20, 20, player.health * 2, 20))
    pygame.draw.rect(screen, BLUE, (20, 50, player.max_shield * 2, 20))
    pygame.draw.rect(screen, CYAN, (20, 50, player.shield * 2, 20))

    # Жизни
    lives_text = font.render(f"Жизни: {player.lives}", True, GREEN)
    screen.blit(lives_text, (20, 80))

    # Индикатор тепловой ловушки
    if player.decoy_duration > 0:
        decoy_status = "Ловушка: АКТИВНА"
        color = GREEN
    elif player.decoy_cooldown > 0:
        decoy_status = f"Ловушка: {player.decoy_cooldown // 60}с"
        color = YELLOW
    else:
        decoy_status = "Ловушка: ГОТОВА (D)"
        color = CYAN

    decoy_text = font.render(decoy_status, True, color)
    screen.blit(decoy_text, (20, 110))

    # Счет и волна
    score_text = font.render(f"Очки: {score}", True, YELLOW)
    wave_text = font.render(f"Волна: {wave}", True, YELLOW)
    screen.blit(score_text, (WIDTH - 150, 20))
    screen.blit(wave_text, (WIDTH - 150, 60))

    # Отображение предупреждения о боссе
    if boss is not None:
        boss_text = font.render("БОСС!", True, PURPLE)
        screen.blit(boss_text, (WIDTH // 2 - boss_text.get_width() // 2, 10))

    # Инструкция
    help_text = font.render("Управление: Стрелки, Пробел - огонь, D - ловушка", True, GREEN)
    screen.blit(help_text, (WIDTH // 2 - 250, HEIGHT - 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()