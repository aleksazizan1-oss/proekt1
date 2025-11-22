import pygame
import random
import sys
import io
import requests

pygame.init()

# Автоматическое определение разрешения экрана
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Динозаврик с текстурами - Исправленная версия")

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Игровые параметры (масштабируемые под разрешение)
clock = pygame.time.Clock()
ground_level = HEIGHT - HEIGHT // 20  # 5% от высоты экрана

# Масштабируемые размеры
BASE_WIDTH = 1920
BASE_HEIGHT = 1080
scale_x = WIDTH / BASE_WIDTH
scale_y = HEIGHT / BASE_HEIGHT

# ИСПРАВЛЕННЫЕ ПАРАМЕТРЫ
GRAVITY = 1.2 * scale_y  # Увеличена гравитация
JUMP_POWER = -18 * scale_y
OBSTACLE_SPEED = 12 * scale_x
MIN_OBSTACLE_DISTANCE = int(800 * scale_x)  # МИНИМАЛЬНОЕ расстояние между препятствиями
OBSTACLE_SPAWN_CHANCE = 0.008  # Вероятность спавна препятствия каждый кадр

# Шрифты (масштабируемые)
base_font_size = 48
font_size = int(base_font_size * min(scale_x, scale_y))
font = pygame.font.Font(None, font_size)


# Создание текстуры земли
def create_ground_texture():
    texture_width = int(200 * scale_x)
    texture_height = int(200 * scale_y)
    ground_texture = pygame.Surface((texture_width, texture_height))

    # Основной цвет земли
    ground_texture.fill((160, 120, 40))

    # Добавляем детали текстуры (камушки, трещины)
    for i in range(100):  # Количество деталей
        x = random.randint(0, texture_width - 1)
        y = random.randint(0, texture_height - 1)
        size = random.randint(1, 3)
        color_variation = random.randint(-20, 20)
        color = (
            max(0, min(255, 160 + color_variation)),
            max(0, min(255, 120 + color_variation)),
            max(0, min(255, 40 + color_variation))
        )
        pygame.draw.circle(ground_texture, color, (x, y), size)

    return ground_texture


# Создание текстуры травы
def create_grass_texture():
    texture_width = int(200 * scale_x)
    texture_height = int(20 * scale_y)
    grass_texture = pygame.Surface((texture_width, texture_height))

    # Основной цвет травы
    grass_texture.fill((100, 200, 100))

    # Добавляем детали текстуры (траву)
    for i in range(50):  # Количество травинок
        x = random.randint(0, texture_width - 1)
        height = random.randint(1, int(8 * scale_y))
        color_variation = random.randint(-30, 30)
        color = (
            max(0, min(255, 100 + color_variation)),
            max(0, min(255, 200 + color_variation)),
            max(0, min(255, 100 + color_variation))
        )
        pygame.draw.line(grass_texture, color, (x, texture_height), (x, texture_height - height), 1)

    return grass_texture


# Загрузка изображения из URL для динозавра
def load_dino_image():
    try:
        url = "https://raw.githubusercontent.com/CodeNerve/SimpleDinoGame/main/assets/dino.png"
        response = requests.get(url)
        image_data = io.BytesIO(response.content)
        image = pygame.image.load(image_data)
        new_width = int(120 * scale_x)
        new_height = int(140 * scale_y)
        return pygame.transform.scale(image, (new_width, new_height))
    except Exception as e:
        print(f"Не удалось загрузить изображение динозавра: {e}")
        surface = pygame.Surface((int(120 * scale_x), int(140 * scale_y)), pygame.SRCALPHA)
        pygame.draw.rect(surface, GREEN, (20, 30, 80, 80))
        pygame.draw.rect(surface, GREEN, (90, 20, 30, 30))
        pygame.draw.circle(surface, BLACK, (105, 30), 5)
        pygame.draw.rect(surface, GREEN, (30, 110, 15, 30))
        pygame.draw.rect(surface, GREEN, (75, 110, 15, 30))
        return surface


# Загрузка изображения для препятствий
def load_obstacle_image():
    try:
        width = int(60 * scale_x)
        height = int(120 * scale_y)
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))

        scale_img_x = width / 60
        scale_img_y = height / 120

        # Основная часть бутылки (зеленая)
        for y in range(int(30 * scale_img_y), int(120 * scale_img_y)):
            for x in range(int(15 * scale_img_x), int(45 * scale_img_x)):
                if x < width and y < height:
                    surface.set_at((x, y), (0, 150, 0, 255))

        # Горлышко бутылки (светло-зеленое)
        for y in range(int(15 * scale_img_y), int(30 * scale_img_y)):
            for x in range(int(20 * scale_img_x), int(40 * scale_img_x)):
                if x < width and y < height:
                    surface.set_at((x, y), (100, 200, 100, 255))

        # Пена (белая)
        for y in range(int(110 * scale_img_y), int(120 * scale_img_y)):
            for x in range(int(15 * scale_img_x), int(45 * scale_img_x)):
                if x < width and y < height and (x + y) % 3 == 0:
                    surface.set_at((x, y), (255, 255, 255, 255))

        # Этикетка (желтая)
        for y in range(int(50 * scale_img_y), int(90 * scale_img_y)):
            for x in range(int(15 * scale_img_x), int(45 * scale_img_x)):
                if x < width and y < height:
                    surface.set_at((x, y), (255, 255, 0, 255))

        # Контур бутылки (темно-зеленый)
        for y in range(int(30 * scale_img_y), int(120 * scale_img_y)):
            for x in [int(15 * scale_img_x), int(44 * scale_img_x)]:
                if x < width and y < height:
                    surface.set_at((x, y), (0, 100, 0, 255))

        for x in range(int(15 * scale_img_x), int(45 * scale_img_x)):
            for y in [int(30 * scale_img_y), int(119 * scale_img_y)]:
                if x < width and y < height:
                    surface.set_at((x, y), (0, 100, 0, 255))

        return surface
    except Exception as e:
        print(f"Не удалось создать текстуру препятствия: {e}")
        surface = pygame.Surface((int(60 * scale_x), int(140 * scale_y)))
        surface.fill(GRAY)
        return surface


# Создание текстур
ground_texture = create_ground_texture()
grass_texture = create_grass_texture()


# Функция инициализации игры
def init_game():
    dino_img = load_dino_image()
    obstacle_img = load_obstacle_image()

    dino_width, dino_height = dino_img.get_size()
    dino_x = int(50 * scale_x)
    dino_y = ground_level - dino_height
    dino_velocity_y = 0
    dino_is_jumping = False

    obstacle_width, obstacle_height = obstacle_img.get_size()
    obstacles = []

    score = 0
    ground_offset = 0

    return {
        'dino_img': dino_img,
        'obstacle_img': obstacle_img,
        'dino_width': dino_width,
        'dino_height': dino_height,
        'dino_x': dino_x,
        'dino_y': dino_y,
        'dino_velocity_y': dino_velocity_y,
        'dino_is_jumping': dino_is_jumping,
        'obstacle_width': obstacle_width,
        'obstacle_height': obstacle_height,
        'obstacles': obstacles,
        'score': score,
        'game_over': False,
        'ground_offset': ground_offset,
        'last_obstacle_time': 0
    }


# Инициализация игры
game_state = init_game()


# Фон
def draw_background(ground_offset):
    screen.fill((135, 206, 235))

    ground_texture_width = ground_texture.get_width()
    ground_texture_height = ground_texture.get_height()
    offset_x = ground_offset % ground_texture_width
    num_tiles_x = (WIDTH // ground_texture_width) + 2

    for i in range(num_tiles_x):
        x_pos = i * ground_texture_width - offset_x
        for y_pos in range(ground_level, HEIGHT, ground_texture_height):
            screen.blit(ground_texture, (x_pos, y_pos))

    grass_texture_width = grass_texture.get_width()
    grass_texture_height = grass_texture.get_height()
    grass_offset_x = ground_offset % grass_texture_width
    num_grass_tiles_x = (WIDTH // grass_texture_width) + 2

    for i in range(num_grass_tiles_x):
        x_pos = i * grass_texture_width - grass_offset_x
        screen.blit(grass_texture, (x_pos, ground_level - grass_texture_height))


# Функция отрисовки экрана поражения
def draw_game_over_screen():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    game_over_font_size = int(72 * min(scale_x, scale_y))
    game_over_font = pygame.font.Font(None, game_over_font_size)
    game_over_text = game_over_font.render("ИГРА ОКОНЧЕНА", True, RED)

    score_final_text = font.render(f"Ваш счет: {game_state['score']}", True, WHITE)
    restart_text = font.render("Нажмите SPACE или R для перезапуска", True, WHITE)

    screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - int(100 * scale_y)))
    screen.blit(score_final_text, (WIDTH // 2 - score_final_text.get_width() // 2, HEIGHT // 2))
    screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + int(80 * scale_y)))


# Функция для создания улучшенных хитбоксов
def get_dino_hitbox(dino_x, dino_y, dino_width, dino_height):
    padding_x = dino_width * 0.15
    padding_y = dino_height * 0.1
    return pygame.Rect(
        dino_x + padding_x,
        dino_y + padding_y,
        dino_width - 2 * padding_x,
        dino_height - 2 * padding_y
    )


def get_obstacle_hitbox(obstacle_x, obstacle_y, obstacle_width, obstacle_height):
    padding_x = obstacle_width * 0.2
    padding_y = obstacle_height * 0.1
    return pygame.Rect(
        obstacle_x + padding_x,
        obstacle_y + padding_y,
        obstacle_width - 2 * padding_x,
        obstacle_height - 2 * padding_y
    )


# Функция для проверки можно ли спавнить новое препятствие
def can_spawn_obstacle(obstacles, obstacle_width):
    if not obstacles:
        return True

    # Проверяем расстояние от последнего препятствия до правого края экрана
    last_obstacle_x = max(obstacle[0] for obstacle in obstacles)
    return (WIDTH - last_obstacle_x) >= MIN_OBSTACLE_DISTANCE


# Основной цикл
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not game_state['game_over'] and not game_state['dino_is_jumping']:
                    game_state['dino_velocity_y'] = JUMP_POWER
                    game_state['dino_is_jumping'] = True
                elif game_state['game_over']:
                    game_state = init_game()
            elif event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r and game_state['game_over']:
                game_state = init_game()

    if not game_state['game_over']:
        # Обновление позиции динозавра
        game_state['dino_velocity_y'] += GRAVITY
        game_state['dino_y'] += game_state['dino_velocity_y']
        if game_state['dino_y'] >= ground_level - game_state['dino_height']:
            game_state['dino_y'] = ground_level - game_state['dino_height']
            game_state['dino_is_jumping'] = False

        # ИСПРАВЛЕННЫЙ СПАВН ПРЕПЯТСТВИЙ
        current_time = pygame.time.get_ticks()

        # Спавним препятствия только если:
        # 1. Прошло достаточно времени с последнего препятствия
        # 2. Случайное число меньше вероятности спавна
        # 3. Расстояние от последнего препятствия достаточное
        if (can_spawn_obstacle(game_state['obstacles'], game_state['obstacle_width']) and
                random.random() < OBSTACLE_SPAWN_CHANCE):
            obstacle_x = WIDTH
            game_state['obstacles'].append((obstacle_x, ground_level - game_state['obstacle_height']))

        # Обновление смещения текстуры
        game_state['ground_offset'] += OBSTACLE_SPEED

        # Обновление положения препятствий
        new_obstacles = []
        for obstacle_x, obstacle_y in game_state['obstacles']:
            new_x = obstacle_x - OBSTACLE_SPEED
            new_obstacles.append((new_x, obstacle_y))
        game_state['obstacles'] = new_obstacles

        # Проверка на столкновение
        dino_hitbox = get_dino_hitbox(
            game_state['dino_x'], game_state['dino_y'],
            game_state['dino_width'], game_state['dino_height']
        )

        for obstacle_x, obstacle_y in game_state['obstacles']:
            obstacle_hitbox = get_obstacle_hitbox(
                obstacle_x, obstacle_y,
                game_state['obstacle_width'], game_state['obstacle_height']
            )

            if dino_hitbox.colliderect(obstacle_hitbox):
                game_state['game_over'] = True

        # Удаление прошедших препятствий
        game_state['obstacles'] = [obstacle for obstacle in game_state['obstacles']
                                   if obstacle[0] > -game_state['obstacle_width']]

        # Увеличиваем счет за каждое пройденное препятствие
        for obstacle in game_state['obstacles'][:]:
            if (obstacle[0] + game_state['obstacle_width'] < game_state['dino_x'] and
                    obstacle[0] + game_state['obstacle_width'] > game_state['dino_x'] - OBSTACLE_SPEED):
                game_state['score'] += 1

    # Отрисовка
    draw_background(game_state['ground_offset'])

    # Отрисовка динозавра и препятствий
    screen.blit(game_state['dino_img'], (game_state['dino_x'], game_state['dino_y']))
    for obstacle_x, obstacle_y in game_state['obstacles']:
        screen.blit(game_state['obstacle_img'], (obstacle_x, obstacle_y))

    # Отладочные хитбоксы (можно закомментировать)
    if not game_state['game_over']:
        dino_hitbox = get_dino_hitbox(
            game_state['dino_x'], game_state['dino_y'],
            game_state['dino_width'], game_state['dino_height']
        )
        pygame.draw.rect(screen, RED, dino_hitbox, 2)

        for obstacle_x, obstacle_y in game_state['obstacles']:
            obstacle_hitbox = get_obstacle_hitbox(
                obstacle_x, obstacle_y,
                game_state['obstacle_width'], game_state['obstacle_height']
            )
            pygame.draw.rect(screen, RED, obstacle_hitbox, 2)

    if game_state['game_over']:
        draw_game_over_screen()
    else:
        score_text = font.render(f'Очки: {game_state["score"]}', True, BLACK)
        screen.blit(score_text, (int(20 * scale_x), int(20 * scale_y)))

        esc_text = font.render("ESC - выход", True, BLACK)
        screen.blit(esc_text, (WIDTH - int(200 * scale_x), int(20 * scale_y)))

        control_text = font.render("SPACE - прыжок", True, BLACK)
        screen.blit(control_text, (WIDTH - int(250 * scale_x), int(70 * scale_y)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
