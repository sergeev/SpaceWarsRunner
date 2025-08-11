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