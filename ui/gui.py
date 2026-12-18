"""Connect 4 graphical interface - Bonus project (compact version)."""

import math
import random
from array import array
from concurrent.futures import ThreadPoolExecutor

import pygame

from game.board import Board
from game.constants import ROWS, COLS, HUMAN, AI
from ai.ai_player import AIPlayer

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
WIDTH, HEIGHT, FPS = 1000, 750, 60
CELL_SIZE = 82
BOARD_WIDTH, BOARD_HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE
BOARD_X, BOARD_Y = (WIDTH - BOARD_WIDTH) // 2, 150

WHITE = (255, 255, 255)
LIGHT_BLUE = (100, 200, 255)
BLUE = (55, 130, 220)
DARK_BLUE = (30, 65, 130)
RED = (245, 75, 90)
YELLOW = (255, 205, 80)
BG_TOP, BG_BOTTOM = (20, 25, 55), (45, 35, 90)
BOARD_COLOR, EMPTY_COLOR = (35, 100, 190), (20, 35, 75)
PIECE_COLORS = {HUMAN: RED, AI: YELLOW}


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def draw_text(screen, font, msg, color, center):
    surf = font.render(msg, True, color)
    screen.blit(surf, surf.get_rect(center=center))


def make_background():
    """Build the gradient once instead of redrawing it every frame."""
    surf = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * ratio) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (WIDTH, y))
    return surf


class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, screen, font, mouse_pos, selected=False):
        if selected:
            color = BLUE
        elif self.rect.collidepoint(mouse_pos):
            color = DARK_BLUE
        else:
            color = (40, 50, 90)
        pygame.draw.rect(screen, color, self.rect, border_radius=14)
        pygame.draw.rect(screen, YELLOW if selected else LIGHT_BLUE, self.rect, width=2, border_radius=14)
        draw_text(screen, font, self.text, WHITE, self.rect.center)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


# ---------------------------------------------------------
# SOUND
# ---------------------------------------------------------
def generate_sound(notes, duration=0.22, gap=0.07):
    rate = 22050
    count = int(rate * duration)
    samples = array("h")
    for freq in notes:
        for i in range(count):
            t = i / rate
            envelope = min(1.0, i / 500) * min(1.0, (count - i) / 1500)  # fade in/out
            wave = math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t)
            samples.append(int(wave * envelope * 6500))
        samples.extend([0] * int(rate * gap))
    return pygame.mixer.Sound(buffer=samples.tobytes())


def create_sounds():
    try:
        return {
            "drop": generate_sound([420], 0.07, 0),
            "win": generate_sound([523, 659, 784, 1046], 0.25, 0.06),
            "lose": generate_sound([494, 440, 392, 330, 262], 0.30, 0.09),
            "draw": generate_sound([440, 440, 440], 0.20, 0.08),
            "click": generate_sound([650], 0.05, 0),
        }
    except pygame.error as error:
        print("Sound creation error:", error)
        return {}


# ---------------------------------------------------------
# PARTICLES AND FIREWORKS
# ---------------------------------------------------------
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = random.uniform(-5, 5) * 1.5, random.uniform(-8, 3) * 1.5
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
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)


class Celebration:
    COLORS = [RED, YELLOW, LIGHT_BLUE, WHITE, (180, 100, 255), (100, 255, 160)]

    def __init__(self):
        self.particles = []

    def burst(self, x, y):
        self.particles += [Particle(x, y, random.choice(self.COLORS)) for _ in range(65)]

    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)


# ---------------------------------------------------------
# DRAWING
# ---------------------------------------------------------
def draw_piece(screen, x, y, color, radius=30):
    pygame.draw.circle(screen, (10, 15, 35), (x + 3, y + 5), radius)  # shadow
    pygame.draw.circle(screen, color, (x, y), radius)
    pygame.draw.circle(screen, WHITE, (x - 9, y - 10), 7)  # highlight


def draw_board(screen, board, animation=None, mouse_x=None, show_preview=False):
    pygame.draw.rect(screen, BOARD_COLOR, (BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT), border_radius=18)

    hover_col = None
    if show_preview and mouse_x is not None and BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH:
        col = (mouse_x - BOARD_X) // CELL_SIZE
        if board.is_valid_move(col):
            hover_col = col

    if hover_col is not None:
        pygame.draw.rect(
            screen, (65, 135, 215),
            (BOARD_X + hover_col * CELL_SIZE, BOARD_Y, CELL_SIZE, BOARD_HEIGHT),
            border_radius=8,
        )

    animated_cell = (animation["row"], animation["col"]) if animation else None

    for row in range(ROWS):
        for col in range(COLS):
            if animated_cell == (row, col):
                continue
            x = BOARD_X + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_Y + row * CELL_SIZE + CELL_SIZE // 2
            piece = board.grid[row][col]
            if piece in PIECE_COLORS:
                draw_piece(screen, x, y, PIECE_COLORS[piece])
            else:
                pygame.draw.circle(screen, EMPTY_COLOR, (x, y), 30)
                pygame.draw.circle(screen, (65, 90, 135), (x, y), 30, 2)

    if animation:  # falling piece
        x = BOARD_X + animation["col"] * CELL_SIZE + CELL_SIZE // 2
        draw_piece(screen, x, int(animation["y"]), PIECE_COLORS[animation["piece"]])
    elif hover_col is not None:  # mouse preview
        x = BOARD_X + hover_col * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.circle(screen, RED, (x, BOARD_Y - 28), 25, 3)


def draw_menu(screen, fonts, bg, diff_buttons, play_btn, quit_btn, selected):
    screen.blit(bg, (0, 0))
    draw_text(screen, fonts["title"], "CONNECT 4", WHITE, (WIDTH // 2, 145))
    draw_text(screen, fonts["subtitle"], "Challenge your strategy!", LIGHT_BLUE, (WIDTH // 2, 205))
    draw_text(screen, fonts["section"], "SELECT DIFFICULTY", WHITE, (WIDTH // 2, 320))

    mouse = pygame.mouse.get_pos()
    for name, button in diff_buttons.items():
        button.draw(screen, fonts["button"], mouse, selected=(name == selected))
    play_btn.draw(screen, fonts["button"], mouse)
    quit_btn.draw(screen, fonts["button"], mouse)
    pygame.display.flip()


def draw_game(screen, fonts, bg, g, difficulty, restart_btn, menu_btn):
    screen.blit(bg, (0, 0))
    draw_text(screen, fonts["game_title"], "CONNECT 4", WHITE, (WIDTH // 2, 30))
    draw_text(screen, fonts["small"], f"DIFFICULTY: {difficulty.upper()}", LIGHT_BLUE, (WIDTH // 2, 72))

    messages = {
        "human_turn": ("YOUR TURN", RED),
        "ai_thinking": ("AI IS THINKING" + "." * g["dots"], YELLOW),
        "dropping": ("MAKING MOVE...", LIGHT_BLUE),
        "human_win": ("YOU WIN!", RED),
        "ai_win": ("BETTER LUCK NEXT TIME!", YELLOW),
        "draw": ("IT'S A DRAW!", WHITE),
    }
    message, color = messages[g["state"]]
    draw_text(screen, fonts["status"], message, color, (WIDTH // 2, 112))
    draw_text(screen, fonts["small"], f"MOVES: {g['moves']}", WHITE, (WIDTH // 2, 650))

    mouse = pygame.mouse.get_pos()
    draw_board(screen, g["board"], g["anim"], mouse[0], show_preview=(g["state"] == "human_turn"))
    restart_btn.draw(screen, fonts["small"], mouse)
    menu_btn.draw(screen, fonts["small"], mouse)
    g["celeb"].draw(screen)
    pygame.display.flip()


# ---------------------------------------------------------
# GAME LOGIC
# ---------------------------------------------------------
def new_game_state(difficulty):
    return {
        "board": Board(),
        "ai": AIPlayer(difficulty=difficulty.lower()),
        "state": "human_turn",
        "anim": None,
        "moves": 0,
        "celeb": Celebration(),
        "celeb_started": False,
        "dots": 0,
        "dot_timer": 0.0,
        "future": None,
        "delay": 0.0,
    }


def check_game_result(board, player):
    if board.check_win(player):
        return "human_win" if player == HUMAN else "ai_win"
    return "draw" if board.is_full() else None


def start_move(board, col, piece):
    row = board.get_next_open_row(col)
    if row is None:
        return None
    board.drop_piece(col, piece)
    return {
        "row": row, "col": col, "piece": piece,
        "y": float(BOARD_Y - 35),
        "target_y": float(BOARD_Y + row * CELL_SIZE + CELL_SIZE // 2),
        "speed": 0,
    }


def make_move(g, col, piece, play):
    g["anim"] = start_move(g["board"], col, piece)
    g["moves"] += 1
    g["state"] = "dropping"
    play("drop")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
def main():
    pygame.mixer.pre_init(frequency=22050, size=-16, channels=1)
    pygame.init()
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=1)
    except pygame.error as error:
        print("Sound initialization error:", error)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect 4 - AI Challenge")
    clock = pygame.time.Clock()
    sounds = create_sounds()

    def play(name):
        if name in sounds:
            sounds[name].play()

    font_specs = {  # name: (size, bold)
        "title": (76, True), "subtitle": (27, False), "section": (30, True),
        "button": (23, True), "small": (20, False), "game_title": (35, True),
        "status": (25, True),
    }
    fonts = {k: pygame.font.SysFont("arial", size, bold=bold) for k, (size, bold) in font_specs.items()}
    bg = make_background()

    diff_buttons = {
        "EASY": Button(190, 380, 190, 65, "EASY"),
        "MEDIUM": Button(405, 380, 190, 65, "MEDIUM"),
        "HARD": Button(620, 380, 190, 65, "HARD"),
    }
    play_btn = Button(350, 510, 300, 65, "PLAY")
    quit_btn = Button(400, 595, 200, 55, "QUIT")
    restart_btn = Button(300, 680, 180, 50, "PLAY AGAIN")
    menu_btn = Button(520, 680, 180, 50, "MAIN MENU")

    selected = "MEDIUM"
    screen_state = "menu"
    g = None

    executor = ThreadPoolExecutor(max_workers=1)  # AI runs in background
    running = True

    try:
        while running:
            dt = clock.tick(FPS) / 1000

            # ---------------- EVENTS ----------------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue
                if not (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                    continue

                if screen_state == "menu":
                    for name, button in diff_buttons.items():
                        if button.is_clicked(event.pos):
                            selected = name
                            play("click")
                    if play_btn.is_clicked(event.pos):
                        g = new_game_state(selected)
                        screen_state = "game"
                        play("click")
                    if quit_btn.is_clicked(event.pos):
                        running = False

                else:
                    if restart_btn.is_clicked(event.pos):
                        g = new_game_state(selected)
                        play("click")
                    elif menu_btn.is_clicked(event.pos):
                        screen_state = "menu"
                        g["anim"] = g["future"] = None
                        play("click")
                    elif g["state"] == "human_turn":
                        mx, my = event.pos
                        if BOARD_X <= mx < BOARD_X + BOARD_WIDTH and BOARD_Y <= my < BOARD_Y + BOARD_HEIGHT:
                            col = (mx - BOARD_X) // CELL_SIZE
                            if g["board"].is_valid_move(col):
                                make_move(g, col, HUMAN, play)

            # ---------------- UPDATE ----------------
            if screen_state == "game":
                board = g["board"]

                # Falling piece animation
                anim = g["anim"]
                if anim:
                    anim["speed"] += 1800 * dt
                    anim["y"] += anim["speed"] * dt
                    if anim["y"] >= anim["target_y"]:
                        piece = anim["piece"]
                        g["anim"] = None
                        result = check_game_result(board, piece)
                        if result:
                            g["state"] = result
                        elif piece == HUMAN:
                            g["state"] = "ai_thinking"
                            g["future"] = None
                            g["delay"] = 0.35  # brief visual pause
                        else:
                            g["state"] = "human_turn"

                # AI thinking
                if g["state"] == "ai_thinking":
                    g["dot_timer"] += dt
                    if g["dot_timer"] >= 0.35:
                        g["dots"] = (g["dots"] + 1) % 4
                        g["dot_timer"] = 0

                    if g["future"] is None:
                        if g["delay"] > 0:
                            g["delay"] -= dt
                        else:
                            # Search on a copy so the displayed board isn't modified
                            g["future"] = executor.submit(g["ai"].get_move, board.copy())
                    elif g["future"].done():
                        try:
                            col = g["future"].result()
                            g["future"] = None
                            if board.is_valid_move(col):
                                make_move(g, col, AI, play)
                            else:
                                g["state"] = "draw"
                        except Exception as error:
                            print("AI error:", error)
                            g["future"] = None
                            g["state"] = "human_turn"

                # End game effects
                if g["state"] in ("human_win", "ai_win", "draw"):
                    celeb = g["celeb"]
                    if not g["celeb_started"]:
                        g["celeb_started"] = True
                        play({"human_win": "win", "ai_win": "lose", "draw": "draw"}[g["state"]])
                        if g["state"] == "human_win":
                            for _ in range(5):
                                celeb.burst(random.randint(150, WIDTH - 150), random.randint(100, 450))

                    if g["state"] in ("human_win", "ai_win"):
                        celeb.update()
                    if g["state"] == "human_win" and random.random() < 0.08:
                        celeb.burst(random.randint(100, WIDTH - 100), random.randint(80, 450))

            # ---------------- DRAW ----------------
            if screen_state == "menu":
                draw_menu(screen, fonts, bg, diff_buttons, play_btn, quit_btn, selected)
            else:
                draw_game(screen, fonts, bg, g, selected, restart_btn, menu_btn)

    finally:
        executor.shutdown(wait=False, cancel_futures=True)
        pygame.quit()


if __name__ == "__main__":
    main()
