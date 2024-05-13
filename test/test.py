import pygame
import random

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 300, 600
BLOCK_SIZE = 30
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Tetrominoes (Tetris shapes)
tetrominoes = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[1, 1, 0], [0, 1, 1]],  # S
    [[0, 1, 1], [1, 1, 0]]   # Z
]

# Initialize screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tetris")

# Fonts
font = pygame.font.Font(None, 36)

# Initialize game variables
grid = [[0] * (WIDTH // BLOCK_SIZE) for _ in range(HEIGHT // BLOCK_SIZE)]
current_tetromino = None
current_x, current_y = 0, 0
score = 0

# Functions

def new_tetromino():
    global current_tetromino, current_x, current_y
    current_tetromino = random.choice(tetrominoes)
    current_x = WIDTH // BLOCK_SIZE // 2 - len(current_tetromino[0]) // 2
    current_y = 0

def draw_grid():
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] != 0:
                pygame.draw.rect(screen, grid[row][col], (col * BLOCK_SIZE, row * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

# Reste du code (voir le code précédent)
# Reste du code (suite)

def check_collision():
    for row in range(len(current_tetromino)):
        for col in range(len(current_tetromino[row])):
            if current_tetromino[row][col] == 1:
                grid_row = current_y + row
                grid_col = current_x + col
                if (
                    grid_row >= len(grid)
                    or grid_col < 0
                    or grid_col >= len(grid[grid_row])
                    or grid[grid_row][grid_col] != 0
                ):
                    return True
    return False

def place_tetromino():
    for row in range(len(current_tetromino)):
        for col in range(len(current_tetromino[row])):
            if current_tetromino[row][col] == 1:
                grid_row = current_y + row
                grid_col = current_x + col
                grid[grid_row][grid_col] = BLUE

def clear_rows():
    global score
    full_rows = []
    for row in range(len(grid)):
        if all(grid[row]):
            full_rows.append(row)

    for row in full_rows:
        grid.pop(row)
        grid.insert(0, [0] * len(grid[0]))
        score += 100 * len(full_rows)

# Main game loop
clock = pygame.time.Clock()
game_over = False

new_tetromino()

while not game_over:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_over = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                current_x -= 1
            elif event.key == pygame.K_RIGHT:
                current_x += 1
            elif event.key == pygame.K_DOWN:
                current_y += 1
            elif event.key == pygame.K_SPACE:
                while not check_collision():
                    current_y += 1

    # Move the tetromino down
    current_y += 1

    if check_collision():
        current_y -= 1
        place_tetromino()
        clear_rows()
        new_tetromino()
        if check_collision():
            game_over = True

    # Clear the screen
    screen.fill(BLACK)

    # Draw the grid and tetromino
    draw_grid()
    for row in range(len(current_tetromino)):
        for col in range(len(current_tetromino[row])):
            if current_tetromino[row][col] == 1:
                pygame.draw.rect(
                    screen,
                    BLUE,
                    (
                        (current_x + col) * BLOCK_SIZE,
                        (current_y + row) * BLOCK_SIZE,
                        BLOCK_SIZE,
                        BLOCK_SIZE,
                    ),
                )

    # Display the score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()

    clock.tick(FPS)

# Game over screen
while game_over:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_over = False

    game_over_text = font.render("Game Over", True, RED)
    restart_text = font.render("Press Q to Quit", True, WHITE)
    screen.blit(game_over_text, (WIDTH // 2 - 100, HEIGHT // 2 - 50))
    screen.blit(restart_text, (WIDTH // 2 - 100, HEIGHT // 2 + 20))

    pygame.display.flip()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_q]:
        game_over = False

# Quit Pygame
pygame.quit()
