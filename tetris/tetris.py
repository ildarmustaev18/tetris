import pygame
import random

# Инициализация Pygame
pygame.init()

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),  # I - голубой
    (0, 0, 255),  # J - синий
    (255, 165, 0),  # L - оранжевый
    (255, 255, 0),  # O - желтый
    (0, 255, 0),  # S - зеленый
    (128, 0, 128),  # T - фиолетовый
    (255, 0, 0),  # Z - красный
]

# Настройки игры
CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * (GRID_WIDTH + 6)
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT

# Фигуры тетриса
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 0, 0], [1, 1, 1]],  # J
    [[0, 0, 1], [1, 1, 1]],  # L
    [[1, 1], [1, 1]],  # O
    [[0, 1, 1], [1, 1, 0]],  # S
    [[0, 1, 0], [1, 1, 1]],  # T
    [[1, 1, 0], [0, 1, 1]]  # Z
]


class Tetris:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Тетрис')
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 25)
        self.reset_game()

    def reset_game(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.game_over = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_speed = 0.5  # секунды между падением
        self.fall_time = 0

    def new_piece(self):
        # Выбираем случайную фигуру
        shape = random.choice(SHAPES)
        color = COLORS[SHAPES.index(shape) % len(COLORS)]
        # Начальная позиция - по центру сверху
        x = GRID_WIDTH // 2 - len(shape[0]) // 2
        y = 0
        return {'shape': shape, 'x': x, 'y': y, 'color': color}

    def valid_move(self, piece, x_offset=0, y_offset=0):
        for y, row in enumerate(piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    new_x = piece['x'] + x + x_offset
                    new_y = piece['y'] + y + y_offset

                    if (new_x < 0 or new_x >= GRID_WIDTH or
                            new_y >= GRID_HEIGHT or
                            (new_y >= 0 and self.grid[new_y][new_x])):
                        return False
        return True

    def rotate_piece(self):
        # Поворачиваем фигуру
        shape = self.current_piece['shape']
        rotated = list(zip(*shape[::-1]))  # Транспонирование матрицы
        rotated = [list(row) for row in rotated]

        old_shape = self.current_piece['shape']
        self.current_piece['shape'] = rotated

        # Если поворот невозможен - возвращаем старую форму
        if not self.valid_move(self.current_piece):
            self.current_piece['shape'] = old_shape

    def lock_piece(self):
        for y, row in enumerate(self.current_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    grid_y = self.current_piece['y'] + y
                    grid_x = self.current_piece['x'] + x
                    if grid_y >= 0:  # Проверяем, что не вышли за верхнюю границу
                        self.grid[grid_y][grid_x] = self.current_piece['color']

        # Проверяем заполненные линии
        self.clear_lines()

        # Создаем новую фигуру
        self.current_piece = self.next_piece
        self.next_piece = self.new_piece()

        # Проверяем game over
        if not self.valid_move(self.current_piece):
            self.game_over = True

    def clear_lines(self):
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y]):
                lines_to_clear.append(y)

        for line in lines_to_clear:
            del self.grid[line]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])

        # Обновляем счет
        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)
            self.score += {1: 100, 2: 300, 3: 500, 4: 800}[len(lines_to_clear)] * self.level
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(0.05, 0.5 - (self.level - 1) * 0.05)

    def draw_grid(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    pygame.draw.rect(self.screen, self.grid[y][x],
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, WHITE,
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

    def draw_current_piece(self):
        for y, row in enumerate(self.current_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(self.screen, self.current_piece['color'],
                                     ((self.current_piece['x'] + x) * CELL_SIZE,
                                      (self.current_piece['y'] + y) * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, WHITE,
                                     ((self.current_piece['x'] + x) * CELL_SIZE,
                                      (self.current_piece['y'] + y) * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE), 1)

    def draw_next_piece(self):
        # Рисуем следующую фигуру справа от игрового поля
        start_x = GRID_WIDTH * CELL_SIZE + 20
        start_y = 50

        text = self.font.render("Следующая:", True, WHITE)
        self.screen.blit(text, (start_x, start_y - 30))

        for y, row in enumerate(self.next_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(self.screen, self.next_piece['color'],
                                     (start_x + x * CELL_SIZE,
                                      start_y + y * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, WHITE,
                                     (start_x + x * CELL_SIZE,
                                      start_y + y * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE), 1)

    def draw_info(self):
        # Рисуем информацию справа от игрового поля
        start_x = GRID_WIDTH * CELL_SIZE + 20

        score_text = self.font.render(f"Счет: {self.score}", True, WHITE)
        level_text = self.font.render(f"Уровень: {self.level}", True, WHITE)
        lines_text = self.font.render(f"Линии: {self.lines_cleared}", True, WHITE)

        self.screen.blit(score_text, (start_x, 150))
        self.screen.blit(level_text, (start_x, 180))
        self.screen.blit(lines_text, (start_x, 210))

        # Рисуем управление
        controls_text = [
            "Управление:",
            "← → - двигать",
            "↑ - повернуть",
            "↓ - ускорить",
            "Пробел - сбросить"
        ]

        for i, text in enumerate(controls_text):
            control = self.font.render(text, True, WHITE)
            self.screen.blit(control, (start_x, 260 + i * 30))

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        game_over_text = self.font.render("ИГРА ОКОНЧЕНА", True, WHITE)
        score_text = self.font.render(f"Финальный счет: {self.score}", True, WHITE)
        restart_text = self.font.render("Нажмите ПРОБЕЛ для restart", True, WHITE)

        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2))

    def run(self):
        running = True
        last_time = pygame.time.get_ticks()

        while running:
            current_time = pygame.time.get_ticks()
            delta_time = (current_time - last_time) / 1000.0  # в секундах
            last_time = current_time

            # Обработка событий
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if not self.game_over:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_LEFT and self.valid_move(self.current_piece, x_offset=-1):
                            self.current_piece['x'] -= 1
                        elif event.key == pygame.K_RIGHT and self.valid_move(self.current_piece, x_offset=1):
                            self.current_piece['x'] += 1
                        elif event.key == pygame.K_DOWN and self.valid_move(self.current_piece, y_offset=1):
                            self.current_piece['y'] += 1
                        elif event.key == pygame.K_UP:
                            self.rotate_piece()
                        elif event.key == pygame.K_SPACE:
                            # Hard drop
                            while self.valid_move(self.current_piece, y_offset=1):
                                self.current_piece['y'] += 1
                            self.lock_piece()
                else:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        self.reset_game()

            # Автоматическое падение
            if not self.game_over:
                self.fall_time += delta_time
                if self.fall_time >= self.fall_speed:
                    self.fall_time = 0
                    if self.valid_move(self.current_piece, y_offset=1):
                        self.current_piece['y'] += 1
                    else:
                        self.lock_piece()

            # Отрисовка
            self.screen.fill(BLACK)

            # Рисуем сетку
            for x in range(GRID_WIDTH):
                for y in range(GRID_HEIGHT):
                    pygame.draw.rect(self.screen, GRAY,
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

            self.draw_grid()
            if not self.game_over:
                self.draw_current_piece()
            self.draw_next_piece()
            self.draw_info()

            if self.game_over:
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    game = Tetris()
    game.run()