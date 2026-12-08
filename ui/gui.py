"""Connect 4 graphical interface - Bonus project."""

import pygame
import sys
import math
import random
from array import array
from concurrent.futures import ThreadPoolExecutor

from game.board import Board
from game.constants import ROWS, COLS, EMPTY, HUMAN, AI
from ai.ai_player import AIPlayer


# =========================================================
# CONFIGURATION
# =========================================================

WIDTH = 1000
HEIGHT = 750
FPS = 60

CELL_SIZE = 82
BOARD_WIDTH = COLS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE

BOARD_X = (WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 150

FPS = 60

# Colors
WHITE = (255, 255, 255)
LIGHT_BLUE = (100, 200, 255)
BLUE = (55, 130, 220)
DARK_BLUE = (30, 65, 130)

RED = (245, 75, 90)
YELLOW = (255, 205, 80)

BACKGROUND_TOP = (20, 25, 55)
BACKGROUND_BOTTOM = (45, 35, 90)

BOARD_COLOR = (35, 100, 190)
EMPTY_COLOR = (20, 35, 75)


# =========================================================
# BUTTON
# =========================================================

class Button:

    def __init__(self, x, y, width, height, text):

        self.rect = pygame.Rect(x, y, width, height)
        self.text = text

    def draw(self, screen, font, mouse_pos, selected=False):

        hovering = self.rect.collidepoint(mouse_pos)

        if selected:
            color = BLUE
        elif hovering:
            color = DARK_BLUE
        else:
            color = (40, 50, 90)

        pygame.draw.rect(
            screen,
            color,
            self.rect,
            border_radius=14
        )

        pygame.draw.rect(
            screen,
            YELLOW if selected else LIGHT_BLUE,
            self.rect,
            width=2,
            border_radius=14
        )

        text = font.render(self.text, True, WHITE)

        screen.blit(
            text,
            text.get_rect(center=self.rect.center)
        )

    def is_clicked(self, position):
        return self.rect.collidepoint(position)


# =========================================================
# SOUND GENERATION
# =========================================================

def generate_sound(notes, duration=0.22, gap=0.07):

    sample_rate = 22050
    samples = array("h")

    for frequency in notes:

        count = int(sample_rate * duration)

        for i in range(count):

            t = i / sample_rate

            # Smooth fade in and fade out
            attack = min(1.0, i / 500)
            release = min(1.0, (count - i) / 1500)
            envelope = attack * release

            wave = (
                math.sin(2 * math.pi * frequency * t)
                + 0.25 * math.sin(2 * math.pi * frequency * 2 * t)
            )

            value = int(wave * envelope * 6500)

            samples.append(value)

        # Small silence between notes
        silence_count = int(sample_rate * gap)

        for _ in range(silence_count):
            samples.append(0)

    return pygame.mixer.Sound(buffer=samples.tobytes())

def create_sounds():

    try:
        return {
            "drop": generate_sound([420], 0.07, 0),

            "win": generate_sound(
                [523, 659, 784, 1046],
                0.25,
                0.06
            ),

            "lose": generate_sound(
                [494, 440, 392, 330, 262],
                0.30,
                0.09
            ),

            "draw": generate_sound(
                [440, 440, 440],
                0.20,
                0.08
            ),

            "click": generate_sound([650], 0.05, 0),
        }

    except pygame.error as error:
        print("Sound creation error:", error)
        return {}

# =========================================================
# BACKGROUND
# =========================================================

def draw_background(screen):

    for y in range(HEIGHT):

        ratio = y / HEIGHT

        color = tuple(
            int(
                BACKGROUND_TOP[i]
                + (BACKGROUND_BOTTOM[i] - BACKGROUND_TOP[i])
                * ratio
            )
            for i in range(3)
        )

        pygame.draw.line(
            screen,
            color,
            (0, y),
            (WIDTH, y)
        )


def draw_title(screen, fonts):

    title = fonts["title"].render(
        "CONNECT 4",
        True,
        WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 145))
    )

    subtitle = fonts["subtitle"].render(
        "Challenge your strategy!",
        True,
        LIGHT_BLUE
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(WIDTH // 2, 205))
    )


# =========================================================
# MENU
# =========================================================

def draw_menu(
    screen,
    fonts,
    difficulty_buttons,
    play_button,
    quit_button,
    selected_difficulty
):

    draw_background(screen)
    draw_title(screen, fonts)

    section = fonts["section"].render(
        "SELECT DIFFICULTY",
        True,
        WHITE
    )

    screen.blit(
        section,
        section.get_rect(center=(WIDTH // 2, 320))
    )

    mouse = pygame.mouse.get_pos()

    for difficulty, button in difficulty_buttons.items():

        button.draw(
            screen,
            fonts["button"],
            mouse,
            selected=(difficulty == selected_difficulty)
        )

    play_button.draw(screen, fonts["button"], mouse)
    quit_button.draw(screen, fonts["button"], mouse)

    pygame.display.flip()


# =========================================================
# PARTICLES AND FIREWORKS
# =========================================================

class Particle:

    def __init__(self, x, y, color):

        self.x = float(x)
        self.y = float(y)

        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-8, 3)

        self.gravity = 0.16

        self.color = color
        self.life = random.randint(45, 90)
        self.size = random.randint(3, 7)

    def update(self):

        self.x += self.vx
        self.y += self.vy

        self.vy += self.gravity

        self.life -= 1

    def draw(self, screen):

        if self.life > 0:

            pygame.draw.circle(
                screen,
                self.color,
                (int(self.x), int(self.y)),
                self.size
            )


class Celebration:

    def __init__(self):

        self.particles = []

    def burst(self, x, y):

        colors = [
            RED,
            YELLOW,
            LIGHT_BLUE,
            WHITE,
            (180, 100, 255),
            (100, 255, 160)
        ]

        for _ in range(65):

            color = random.choice(colors)

            particle = Particle(x, y, color)

            particle.vx *= 1.5
            particle.vy *= 1.5

            self.particles.append(particle)

    def update(self):

        for particle in self.particles:
            particle.update()

        self.particles = [
            p for p in self.particles if p.life > 0
        ]

    def draw(self, screen):

        for particle in self.particles:
            particle.draw(screen)


# =========================================================
# BOARD
# =========================================================

def draw_piece(screen, x, y, color, radius=30):

    # Shadow
    pygame.draw.circle(
        screen,
        (10, 15, 35),
        (x + 3, y + 5),
        radius
    )

    # Main piece
    pygame.draw.circle(
        screen,
        color,
        (x, y),
        radius
    )

    # Highlight
    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (x - 9, y - 10),
        7
    )


def draw_board(screen, board, animation=None, mouse_x=None,
               show_preview=False):

    board_rect = pygame.Rect(
        BOARD_X,
        BOARD_Y,
        BOARD_WIDTH,
        BOARD_HEIGHT
    )

    pygame.draw.rect(
        screen,
        BOARD_COLOR,
        board_rect,
        border_radius=18
    )

    hover_col = None

    if show_preview and mouse_x is not None:

        if BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH:

            hover_col = (
                mouse_x - BOARD_X
            ) // CELL_SIZE

            if not board.is_valid_move(hover_col):
                hover_col = None

    # Highlight hovered column
    if hover_col is not None:

        highlight = pygame.Rect(
            BOARD_X + hover_col * CELL_SIZE,
            BOARD_Y,
            CELL_SIZE,
            BOARD_HEIGHT
        )

        pygame.draw.rect(
            screen,
            (65, 135, 215),
            highlight,
            border_radius=8
        )

    animated_cell = None

    if animation:

        animated_cell = (
            animation["row"],
            animation["col"]
        )

    for row in range(ROWS):

        for col in range(COLS):

            x = BOARD_X + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_Y + row * CELL_SIZE + CELL_SIZE // 2

            piece = board.grid[row][col]

            if animated_cell == (row, col):
                continue

            if piece == HUMAN:
                color = RED

            elif piece == AI:
                color = YELLOW

            else:

                pygame.draw.circle(
                    screen,
                    EMPTY_COLOR,
                    (x, y),
                    30
                )

                pygame.draw.circle(
                    screen,
                    (65, 90, 135),
                    (x, y),
                    30,
                    2
                )

                continue

            draw_piece(screen, x, y, color)

    # Falling piece animation
    if animation:

        x = (
            BOARD_X
            + animation["col"] * CELL_SIZE
            + CELL_SIZE // 2
        )

        y = int(animation["y"])

        color = RED if animation["piece"] == HUMAN else YELLOW

        draw_piece(screen, x, y, color)

    # Mouse preview
    elif show_preview and hover_col is not None:

        x = (
            BOARD_X
            + hover_col * CELL_SIZE
            + CELL_SIZE // 2
        )

        y = BOARD_Y - 28

        pygame.draw.circle(
            screen,
            RED,
            (x, y),
            25,
            3
        )


# =========================================================
# GAME DISPLAY
# =========================================================

def draw_game(
    screen,
    fonts,
    board,
    difficulty,
    game_state,
    restart_button,
    menu_button,
    animation,
    celebration,
    move_count,
    thinking_dots
):

    draw_background(screen)

    title = fonts["game_title"].render(
        "CONNECT 4",
        True,
        WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 30))
    )

    difficulty_text = fonts["small"].render(
        f"DIFFICULTY: {difficulty.upper()}",
        True,
        LIGHT_BLUE
    )

    screen.blit(
        difficulty_text,
        difficulty_text.get_rect(center=(WIDTH // 2, 72))
    )

    messages = {
        "human_turn": ("YOUR TURN", RED),
        "ai_thinking": ("AI IS THINKING" + "." * thinking_dots, YELLOW),
        "dropping": ("MAKING MOVE...", LIGHT_BLUE),
        "human_win": ("YOU WIN!", RED),
        "ai_win": ("BETTER LUCK NEXT TIME!", YELLOW),
        "draw": ("IT'S A DRAW!", WHITE),
    }

    message, color = messages[game_state]

    status = fonts["status"].render(
        message,
        True,
        color
    )

    screen.blit(
        status,
        status.get_rect(center=(WIDTH // 2, 112))
    )

    move_text = fonts["small"].render(
        f"MOVES: {move_count}",
        True,
        WHITE
    )

    screen.blit(
        move_text,
        move_text.get_rect(center=(WIDTH // 2, 650))
    )

    mouse_x = pygame.mouse.get_pos()[0]

    draw_board(
        screen,
        board,
        animation,
        mouse_x,
        show_preview=(game_state == "human_turn")
    )

    mouse = pygame.mouse.get_pos()

    restart_button.draw(
        screen,
        fonts["small"],
        mouse
    )

    menu_button.draw(
        screen,
        fonts["small"],
        mouse
    )

    celebration.draw(screen)

    pygame.display.flip()


# =========================================================
# GAME LOGIC
# =========================================================

def create_new_game(difficulty):

    return Board(), AIPlayer(difficulty=difficulty.lower())


def check_game_result(board, player):

    if player == HUMAN and board.check_win(HUMAN):
        print("HUMAN WON!")
        return "human_win"

    if player == AI and board.check_win(AI):
        print("AI WON!")
        return "ai_win"

    if board.is_full():
        print("DRAW!")
        return "draw"

    return None


def start_move(board, col, piece):

    row = board.get_next_open_row(col)

    if row is None:
        return None

    board.drop_piece(col, piece)

    target_y = (
        BOARD_Y
        + row * CELL_SIZE
        + CELL_SIZE // 2
    )

    return {
        "row": row,
        "col": col,
        "piece": piece,
        "y": float(BOARD_Y - 35),
        "target_y": float(target_y),
        "speed": 0
    }


# =========================================================
# MAIN
# =========================================================

def main():

    pygame.mixer.pre_init(
        frequency=22050,
        size=-16,
        channels=1
    )

    pygame.init()

    try:
        pygame.mixer.init(
            frequency=22050,
            size=-16,
            channels=1
        )
    except pygame.error as error:
        print("Sound initialization error:", error)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption(
        "Connect 4 - AI Challenge"
    )

    clock = pygame.time.Clock()

    sounds = create_sounds()

    def play_sound(name):

        if name in sounds:
            sounds[name].play()

    fonts = {

        "title": pygame.font.SysFont(
            "arial", 76, bold=True
        ),

        "subtitle": pygame.font.SysFont(
            "arial", 27
        ),

        "section": pygame.font.SysFont(
            "arial", 30, bold=True
        ),

        "button": pygame.font.SysFont(
            "arial", 23, bold=True
        ),

        "small": pygame.font.SysFont(
            "arial", 20
        ),

        "game_title": pygame.font.SysFont(
            "arial", 35, bold=True
        ),

        "status": pygame.font.SysFont(
            "arial", 25, bold=True
        ),
    }

    # Menu
    difficulty_buttons = {

        "EASY": Button(
            190, 380, 190, 65, "EASY"
        ),

        "MEDIUM": Button(
            405, 380, 190, 65, "MEDIUM"
        ),

        "HARD": Button(
            620, 380, 190, 65, "HARD"
        ),
    }

    play_button = Button(
        350, 510, 300, 65, "PLAY"
    )

    quit_button = Button(
        400, 595, 200, 55, "QUIT"
    )

    # Game buttons
    restart_button = Button(
        300, 680, 180, 50, "PLAY AGAIN"
    )

    menu_button = Button(
        520, 680, 180, 50, "MAIN MENU"
    )

    selected_difficulty = "MEDIUM"

    screen_state = "menu"
    game_state = "human_turn"

    board = None
    ai_player = None

    animation = None

    move_count = 0

    celebration = Celebration()

    celebration_started = False

    thinking_dots = 0
    dot_timer = 0

    # AI runs in background
    executor = ThreadPoolExecutor(max_workers=1)
    ai_future = None

    running = True

    try:

        while running:

            dt = clock.tick(FPS) / 1000

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                ):

                    if screen_state == "menu":

                        for difficulty, button in difficulty_buttons.items():

                            if button.is_clicked(event.pos):

                                selected_difficulty = difficulty
                                play_sound("click")

                        if play_button.is_clicked(event.pos):

                            board, ai_player = create_new_game(
                                selected_difficulty
                            )

                            screen_state = "game"
                            game_state = "human_turn"

                            animation = None
                            move_count = 0

                            celebration = Celebration()
                            celebration_started = False

                            play_sound("click")

                        if quit_button.is_clicked(event.pos):
                            running = False

                    elif screen_state == "game":

                        if restart_button.is_clicked(event.pos):

                            board, ai_player = create_new_game(
                                selected_difficulty
                            )

                            game_state = "human_turn"
                            animation = None
                            move_count = 0

                            celebration = Celebration()
                            celebration_started = False

                            play_sound("click")

                        elif menu_button.is_clicked(event.pos):

                            screen_state = "menu"
                            animation = None
                            ai_future = None

                            play_sound("click")

                        elif game_state == "human_turn":

                            mouse_x, mouse_y = event.pos

                            if (
                                BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH
                                and BOARD_Y <= mouse_y < BOARD_Y + BOARD_HEIGHT
                            ):

                                col = (
                                    mouse_x - BOARD_X
                                ) // CELL_SIZE

                                if board.is_valid_move(col):

                                    animation = start_move(
                                        board,
                                        col,
                                        HUMAN
                                    )

                                    move_count += 1
                                    game_state = "dropping"

                                    play_sound("drop")

            # =================================================
            # ANIMATION UPDATE
            # =================================================

            if screen_state == "game":

                if animation:

                    animation["speed"] += 1800 * dt
                    animation["y"] += animation["speed"] * dt

                    if animation["y"] >= animation["target_y"]:

                        animation["y"] = animation["target_y"]

                        piece = animation["piece"]

                        animation = None

                        result = check_game_result(
                            board,
                            piece
                        )

                        if result:

                            game_state = result

                        elif piece == HUMAN:

                            game_state = "ai_thinking"

                            # Give the player a brief visual pause.
                            ai_future = None
                            ai_delay = 0.35

                        else:

                            game_state = "human_turn"

                # =================================================
                # AI THINKING
                # =================================================

                if game_state == "ai_thinking":

                    dot_timer += dt

                    if dot_timer >= 0.35:

                        thinking_dots = (
                            thinking_dots + 1
                        ) % 4

                        dot_timer = 0

                    if ai_future is None:

                        if "ai_delay" in locals() and ai_delay > 0:

                            ai_delay -= dt

                        else:

                            ai_delay = 0

                            # Search on a copy so the displayed board
                            # cannot be modified by the background task.
                            search_board = board.copy()

                            ai_future = executor.submit(
                                ai_player.get_move,
                                search_board
                            )

                    elif ai_future.done():

                        try:

                            col = ai_future.result()

                            ai_future = None

                            if board.is_valid_move(col):

                                animation = start_move(
                                    board,
                                    col,
                                    AI
                                )

                                move_count += 1
                                game_state = "dropping"

                                play_sound("drop")

                            else:

                                game_state = "draw"

                        except Exception as error:

                            print("AI error:", error)

                            ai_future = None
                            game_state = "human_turn"

                # =================================================
                # END GAME EFFECTS
                # =================================================

                if game_state in (
                    "human_win",
                    "ai_win",
                    "draw"
                ):

                    if not celebration_started:

                        celebration_started = True

                        if game_state == "human_win":

                            play_sound("win")

                            for _ in range(5):

                                celebration.burst(
                                    random.randint(150, WIDTH - 150),
                                    random.randint(100, 450)
                                )

                        elif game_state == "ai_win":

                            play_sound("lose")

                        else:

                            play_sound("draw")

                    if game_state == "human_win":

                        celebration.update()

                        if random.random() < 0.08:

                            celebration.burst(
                                random.randint(100, WIDTH - 100),
                                random.randint(80, 450)
                            )

                    elif game_state == "ai_win":

                        celebration.update()

            # =================================================
            # DRAW
            # =================================================

            if screen_state == "menu":

                draw_menu(
                    screen,
                    fonts,
                    difficulty_buttons,
                    play_button,
                    quit_button,
                    selected_difficulty
                )

            else:

                draw_game(
                    screen,
                    fonts,
                    board,
                    selected_difficulty,
                    game_state,
                    restart_button,
                    menu_button,
                    animation,
                    celebration,
                    move_count,
                    thinking_dots
                )

    finally:

        executor.shutdown(wait=False, cancel_futures=True)

        pygame.quit()


if __name__ == "__main__":
    main()