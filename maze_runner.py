import pygame, sys, random, time, collections
import math

# Initialize
pygame.init()
pygame.mixer.init()  # Initialize mixer for sound

# Start in fullscreen mode (user asked for full screen)
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Maze Runner - Fullscreen")

# Colors
WHITE = (255, 255, 255)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 0, 255)
GOLD = (255, 215, 0)  # Moved up to fix the order
CYAN = (0, 255, 255)
PURPLE = (160, 32, 240)
LIME = (50, 205, 50)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)

# Create background instead of loading it
background = pygame.Surface((WIDTH, HEIGHT))
background.fill(BLACK)  # Black background
# Add some grid lines for visual effect
for x in range(0, WIDTH, 50):
    pygame.draw.line(background, (20, 20, 20), (x, 0), (x, HEIGHT))
for y in range(0, HEIGHT, 50):
    pygame.draw.line(background, (20, 20, 20), (0, y), (WIDTH, y))

# Create simple sound effects without numpy
def create_sound(frequency=440, duration=100):
    """Create a simple beep sound using pygame.mixer.Sound"""
    sample_rate = 44100
    n_samples = int(round(duration * 0.001 * sample_rate))
    buf = bytearray()
    
    for i in range(n_samples):
        t = float(i) / sample_rate
        # Simple sine wave
        sample = int(32767.0 * math.sin(2 * math.pi * frequency * t))
        # Convert to 16-bit little endian
        buf.append(sample & 0xff)
        buf.append((sample >> 8) & 0xff)
    
    return pygame.mixer.Sound(buffer=bytes(buf))

# Create simple sound effects
try:
    # Coin collection sound
    coin_sound = create_sound(784, 150)  # High pitch
    # Enemy collision sound  
    enemy_sound = create_sound(220, 300)  # Low pitch
    # Level complete sound
    win_sound = create_sound(523, 200)   # Medium pitch
except:
    print("Sound effects disabled")
    coin_sound = None
    enemy_sound = None
    win_sound = None

# Player
player_size = 30
player_pos = [50, 50]
player_base_speed = 5
player_speed = player_base_speed

# Maze walls function - different mazes for different levels
def create_maze(level):
    base_walls = [
        pygame.Rect(0, 0, WIDTH, 20),           # Top border
        pygame.Rect(0, 0, 20, HEIGHT),          # Left border
        pygame.Rect(0, HEIGHT-20, WIDTH, 20),   # Bottom border
        pygame.Rect(WIDTH-20, 0, 20, HEIGHT),   # Right border
    ]
    
    if level == 1:
        # Simple starter maze
        maze_walls = [
            pygame.Rect(150, 100, 500, 20),
            pygame.Rect(150, 200, 20, 300),
            pygame.Rect(300, 300, 350, 20),
            pygame.Rect(600, 150, 20, 200),
        ]
    elif level == 2:
        # Cross pattern
        maze_walls = [
            pygame.Rect(WIDTH//2 - 10, 100, 20, HEIGHT-200),  # Vertical center
            pygame.Rect(100, HEIGHT//2 - 10, WIDTH-200, 20),  # Horizontal center
            pygame.Rect(200, 200, 100, 20),
            pygame.Rect(WIDTH-300, HEIGHT-250, 100, 20),
            pygame.Rect(300, 400, 20, 150),
        ]
    elif level == 3:
        # Spiral-like maze
        maze_walls = [
            pygame.Rect(100, 100, WIDTH-200, 20),
            pygame.Rect(100, 100, 20, HEIGHT-200),
            pygame.Rect(100, HEIGHT-120, WIDTH-200, 20),
            pygame.Rect(WIDTH-120, 100, 20, HEIGHT-200),
            pygame.Rect(150, 150, WIDTH-300, 20),
            pygame.Rect(150, 150, 20, HEIGHT-300),
            pygame.Rect(150, HEIGHT-170, WIDTH-300, 20),
            pygame.Rect(WIDTH-170, 150, 20, HEIGHT-300),
            pygame.Rect(200, 200, 300, 20),
            pygame.Rect(500, 200, 20, 200),
        ]
    elif level == 4:
        # Complex maze with dead ends
        maze_walls = [
            # Horizontal barriers
            pygame.Rect(100, 100, 400, 20),
            pygame.Rect(600, 100, 300, 20),
            pygame.Rect(200, 200, 300, 20),
            pygame.Rect(600, 200, 200, 20),
            pygame.Rect(100, 300, 200, 20),
            pygame.Rect(500, 300, 400, 20),
            pygame.Rect(200, 400, 400, 20),
            pygame.Rect(100, 500, 300, 20),
            pygame.Rect(600, 500, 200, 20),
            # Vertical barriers
            pygame.Rect(100, 100, 20, 200),
            pygame.Rect(300, 100, 20, 200),
            pygame.Rect(500, 100, 20, 400),
            pygame.Rect(700, 100, 20, 200),
            pygame.Rect(200, 200, 20, 200),
            pygame.Rect(400, 200, 20, 300),
            pygame.Rect(600, 300, 20, 200),
            pygame.Rect(800, 300, 20, 200),
            pygame.Rect(300, 400, 20, 100),
            pygame.Rect(700, 500, 20, 100),
        ]
    elif level == 5:
        # Very complex maze
        maze_walls = [
            # Outer ring
            pygame.Rect(100, 100, WIDTH-200, 20),
            pygame.Rect(100, 100, 20, HEIGHT-200),
            pygame.Rect(100, HEIGHT-120, WIDTH-200, 20),
            pygame.Rect(WIDTH-120, 100, 20, HEIGHT-200),
            # Inner maze structure
            pygame.Rect(200, 200, WIDTH-400, 20),
            pygame.Rect(200, 200, 20, HEIGHT-400),
            pygame.Rect(200, HEIGHT-220, WIDTH-400, 20),
            pygame.Rect(WIDTH-220, 200, 20, HEIGHT-400),
            # Cross barriers
            pygame.Rect(WIDTH//2 - 10, 200, 20, HEIGHT-400),
            pygame.Rect(200, HEIGHT//2 - 10, WIDTH-400, 20),
            # Additional obstacles
            pygame.Rect(300, 300, 200, 20),
            pygame.Rect(300, 300, 20, 200),
            pygame.Rect(500, 300, 20, 200),
            pygame.Rect(300, 500, 200, 20),
            pygame.Rect(WIDTH-400, 300, 200, 20),
            pygame.Rect(WIDTH-400, 300, 20, 200),
            pygame.Rect(WIDTH-200, 300, 20, 200),
            pygame.Rect(WIDTH-400, 500, 200, 20),
            # Small chambers
            pygame.Rect(350, 350, 100, 20),
            pygame.Rect(350, 350, 20, 100),
            pygame.Rect(350, 450, 100, 20),
            pygame.Rect(450, 350, 20, 100),
        ]
    elif level == 6:
        # Final boss maze - extremely complex
        maze_walls = [
            # Hexagonal pattern
            pygame.Rect(200, 100, 400, 20),
            pygame.Rect(200, 100, 20, 200),
            pygame.Rect(600, 100, 20, 200),
            pygame.Rect(200, 300, 400, 20),
            pygame.Rect(100, 200, 100, 20),
            pygame.Rect(700, 200, 100, 20),
            # Diamond shapes
            pygame.Rect(300, 400, 200, 20),
            pygame.Rect(300, 400, 20, 200),
            pygame.Rect(500, 400, 20, 200),
            pygame.Rect(300, 600, 200, 20),
            pygame.Rect(400, 300, 20, 200),
            # Spiral arms
            pygame.Rect(150, 500, 20, 150),
            pygame.Rect(150, 500, 150, 20),
            pygame.Rect(300, 500, 20, 150),
            pygame.Rect(150, 650, 150, 20),
            pygame.Rect(WIDTH-300, 500, 20, 150),
            pygame.Rect(WIDTH-300, 500, 150, 20),
            pygame.Rect(WIDTH-150, 500, 20, 150),
            pygame.Rect(WIDTH-300, 650, 150, 20),
            # Central maze
            pygame.Rect(400, 400, 200, 20),
            pygame.Rect(400, 400, 20, 200),
            pygame.Rect(600, 400, 20, 200),
            pygame.Rect(400, 600, 200, 20),
            # Diagonal-like barriers (using small segments)
            pygame.Rect(250, 350, 20, 100),
            pygame.Rect(270, 350, 100, 20),
            pygame.Rect(WIDTH-320, 350, 20, 100),
            pygame.Rect(WIDTH-370, 350, 100, 20),
            pygame.Rect(250, HEIGHT-350, 20, 100),
            pygame.Rect(270, HEIGHT-370, 100, 20),
            pygame.Rect(WIDTH-320, HEIGHT-350, 20, 100),
            pygame.Rect(WIDTH-370, HEIGHT-370, 100, 20),
            # Additional complexity
            pygame.Rect(500, 200, 20, 100),
            pygame.Rect(500, 200, 100, 20),
            pygame.Rect(600, 200, 20, 100),
            pygame.Rect(500, 300, 100, 20),
        ]
    else:
        # Default maze for any additional levels
        maze_walls = [
            pygame.Rect(150, 100, WIDTH-300, 20),
            pygame.Rect(150, 200, 20, HEIGHT-400),
            pygame.Rect(300, 300, WIDTH-600, 20),
            pygame.Rect(600, 150, 20, 200),
        ]
    
    return base_walls + maze_walls

# Initialize walls for level 1
walls = create_maze(1)
border_walls = walls[:4]
interior_walls = walls[4:]

# Coins - make sure they don't spawn in walls
COIN_SIZE = 15

# Coin types: normal, speed (temporarily increase speed), wall (walk through walls), double (double coin value)
COIN_TYPES = ['normal', 'speed', 'wall', 'double']

def generate_coin_position():
    # generate position that doesn't overlap walls
    while True:
        x = random.randint(40, WIDTH-40 - COIN_SIZE)
        y = random.randint(40, HEIGHT-40 - COIN_SIZE)
        coin_rect = pygame.Rect(x, y, COIN_SIZE, COIN_SIZE)
        if not any(coin_rect.colliderect(wall) for wall in walls):
            return coin_rect

class Coin:
    def __init__(self, ctype=None):
        self.rect = generate_coin_position()
        self.type = ctype if ctype else 'normal'

    def draw(self, surf):
        if self.type == 'normal':
            color = GOLD
        elif self.type == 'speed':
            color = CYAN
        elif self.type == 'wall':
            color = PURPLE
        elif self.type == 'double':
            color = LIME
        else:
            color = GOLD
        pygame.draw.circle(surf, color, self.rect.center, COIN_SIZE//2)

coins = [Coin() for _ in range(5)]

score = 0
enemy_score = 0
start_time = time.time()
time_limit = 60  # seconds
level = 1
MAX_LEVEL = 6
game_victory = None  # None while playing, True if player beat all levels, False if lost
paused = False
pause_time = None
round_result = None  # 'player_win', 'enemy_win', 'final_win'
current_difficulty = 'easy'
game_state = "opening"  # "opening", "playing", "game_over"

# Difficulty settings
DIFFICULTY_SETTINGS = {
    'easy': {
        'enemy_speed_multiplier': 0.8,
        'enemy_intelligence': 1,
        'player_lives': 3,
        'time_limit': 60
    },
    'medium': {
        'enemy_speed_multiplier': 1.0,
        'enemy_intelligence': 3,
        'player_lives': 2,
        'time_limit': 50
    },
    'hard': {
        'enemy_speed_multiplier': 1.2,
        'enemy_intelligence': 5,
        'player_lives': 1,
        'time_limit': 40
    }
}

player_lives = DIFFICULTY_SETTINGS[current_difficulty]['player_lives']

font = pygame.font.SysFont(None, 36)
title_font = pygame.font.SysFont(None, 72)
subtitle_font = pygame.font.SysFont(None, 48)
clock = pygame.time.Clock()

# Active temporary effects: map name -> expiry timestamp
active_effects_player = {}
active_effects_enemy = {}

CELL_SIZE = 20

def build_blocked_set(walls_subset=None):
    # builds a set of grid cells that are blocked by the provided walls_subset
    if walls_subset is None:
        walls_subset = walls
    blocked = set()
    cols = WIDTH // CELL_SIZE
    rows = HEIGHT // CELL_SIZE
    for cx in range(cols):
        for cy in range(rows):
            cell_rect = pygame.Rect(cx*CELL_SIZE, cy*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if any(cell_rect.colliderect(w) for w in walls_subset):
                blocked.add((cx, cy))
    return blocked

def to_cell(pos):
    x, y = pos
    return (int(x)//CELL_SIZE, int(y)//CELL_SIZE)

def to_cell_center(cell):
    cx, cy = cell
    return (cx*CELL_SIZE + CELL_SIZE//2, cy*CELL_SIZE + CELL_SIZE//2)

class Enemy:
    def __init__(self):
        self.size = player_size
        self.pos = [WIDTH - 80, HEIGHT - 80]
        self.intelligence = DIFFICULTY_SETTINGS[current_difficulty]['enemy_intelligence']
        self.set_intelligence(self.intelligence)
        self.speed = self.base_speed
        self.frame = 0
        self.path = None

    def nearest_coin(self):
        if not coins:
            return None
        best = None
        best_d = 10**9
        for c in coins:
            dx = c.rect.centerx - self.pos[0]
            dy = c.rect.centery - self.pos[1]
            d = dx*dx + dy*dy
            if d < best_d:
                best_d = d
                best = c
        return best

    def find_path_to(self, target_rect, blocked):
        start = to_cell(self.pos)
        goal = to_cell(target_rect.center)
        if start == goal:
            return None
        q = collections.deque([start])
        came = {start: None}
        dirs = [(1,0),(-1,0),(0,1),(0,-1)]
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            for d in dirs:
                nxt = (cur[0]+d[0], cur[1]+d[1])
                if nxt in came:
                    continue
                if nxt[0] < 0 or nxt[1] < 0 or nxt[0] >= WIDTH//CELL_SIZE or nxt[1] >= HEIGHT//CELL_SIZE:
                    continue
                if nxt in blocked:
                    continue
                came[nxt] = cur
                q.append(nxt)
        if goal not in came:
            return None
        # reconstruct path
        path = []
        cur = goal
        while cur != start:
            path.append(cur)
            cur = came[cur]
        path.reverse()
        return path

    def update(self):
        # update speed based on effects
        self.speed = self.base_speed * (2 if active_effects_enemy.get('speed',0) > time.time() else 1)
        # When enemy has wall-pass, allow passing interior walls but still block outer borders
        if active_effects_enemy.get('wall',0) > time.time():
            blocked = build_blocked_set(walls_subset=border_walls)
        else:
            blocked = build_blocked_set(walls_subset=walls)

        # path recalculation only at intervals depending on intelligence
        self.frame += 1
        target = self.nearest_coin()
        if target:
            if (self.frame % self.recalc_interval) == 0 or self.path is None:
                self.path = self.find_path_to(target.rect, blocked)

            if self.path and len(self.path) > 0:
                next_cell = self.path[0]
                cx, cy = to_cell_center(next_cell)
                dx = cx - self.pos[0]
                dy = cy - self.pos[1]
                dist = max(1, (dx*dx + dy*dy)**0.5)
                move_x = self.speed * dx / dist
                move_y = self.speed * dy / dist
                self.pos[0] += move_x
                self.pos[1] += move_y
                # if we've reached the center of the next cell, pop it
                if (dx*dx + dy*dy)**0.5 < self.speed * 1.2:
                    # remove first step
                    if len(self.path) > 0:
                        self.path.pop(0)
            else:
                # fallback: move directly towards coin
                dx = target.rect.centerx - self.pos[0]
                dy = target.rect.centery - self.pos[1]
                dist = max(1, (dx*dx + dy*dy)**0.5)
                self.pos[0] += self.speed * dx / dist
                self.pos[1] += self.speed * dy / dist
        # keep inside bounds
        self.pos[0] = max(0, min(WIDTH - self.size, self.pos[0]))
        self.pos[1] = max(0, min(HEIGHT - self.size, self.pos[1]))

    def set_intelligence(self, n: int):
        # n is the current level. Map levels 1-6 into difficulty tiers:
        # levels 1-2 -> easy, 3-4 -> medium, 5-6 -> hard
        global current_difficulty
        lvl = max(1, int(n))
        if lvl <= 2:
            current_difficulty = 'easy'
            mapped = DIFFICULTY_SETTINGS['easy']['enemy_intelligence']
        elif lvl <= 4:
            current_difficulty = 'medium'
            mapped = DIFFICULTY_SETTINGS['medium']['enemy_intelligence']
        else:
            current_difficulty = 'hard'
            mapped = DIFFICULTY_SETTINGS['hard']['enemy_intelligence']
        
        # set intelligence and derived params
        self.intelligence = mapped
        # higher intelligence => more frequent recalculation (lower interval)
        self.recalc_interval = max(1, 11 - self.intelligence)
        # base speed scales with difficulty
        self.base_speed = (1.0 + (self.intelligence * 0.2)) * DIFFICULTY_SETTINGS[current_difficulty]['enemy_speed_multiplier']


# create enemy
enemy = Enemy()

def draw_opening_screen():
    screen.fill(BLACK)
    
    # Draw maze-like pattern in background
    for x in range(0, WIDTH, 40):
        pygame.draw.line(screen, (30, 30, 30), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (30, 30, 30), (0, y), (WIDTH, y))
    
    # Title
    title_text = title_font.render("MAZE RUNNER", True, YELLOW)
    title_rect = title_text.get_rect(center=(WIDTH//2, HEIGHT//3))
    screen.blit(title_text, title_rect)
    
    # Subtitle
    subtitle_text = subtitle_font.render("Collect Coins, Avoid the Enemy!", True, CYAN)
    subtitle_rect = subtitle_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
    screen.blit(subtitle_text, subtitle_rect)
    
    # Instructions
    instructions = [
        "• Use ARROW KEYS to move",
        "• Collect coins to earn points",
        "• Avoid the green enemy ",
        "• Special coins give temporary abilities:",
        "  - CYAN: Speed boost",
        "  - PURPLE: Walk through walls", 
        "  - LIME: Double points",
        "• Each level has a more complex maze!",
        "• Beat the enemy's score before time runs out!",
        "",
        "Press ENTER to start the game",
        "Press ESC to quit"
    ]
    
    for i, line in enumerate(instructions):
        color = WHITE
        if "resets to ZERO" in line:
            color = RED
        elif any(color_word in line for color_word in ["CYAN", "PURPLE", "LIME"]):
            color = YELLOW
            
        text = font.render(line, True, color)
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + i*30))
        screen.blit(text, text_rect)
    
    pygame.display.flip()

def draw_game_screen(active_effects_player, active_effects_enemy):
    screen.blit(background, (0, 0))
    # Draw walls
    for w in walls:
        pygame.draw.rect(screen, BLUE, w)
    # Draw coins
    for c in coins:
        c.draw(screen)
    # Draw player
    pygame.draw.rect(screen, RED, (*player_pos, player_size, player_size))
    # Draw enemy
    pygame.draw.rect(screen, GREEN, (*enemy.pos, enemy.size, enemy.size))

    # Score & Time layout: Enemy left, Level centered top, Player right
    elapsed = time.time() - start_time
    remaining = max(0, int(time_limit - elapsed))
    enemy_text = font.render(f"Enemy: {enemy_score}", True, WHITE)
    level_text = font.render(f"Level {level}", True, WHITE)
    player_text = font.render(f"Player: {score}", True, WHITE)
    time_text = font.render(f"Time: {remaining}", True, WHITE)
    lives_text = font.render(f"Lives: {player_lives}", True, WHITE)
    difficulty_text = font.render(f"Difficulty: {current_difficulty.capitalize()}", True, WHITE)

    # left: player (swapped sides)
    screen.blit(player_text, (20, 10))
    # center top: level
    lvl_x = WIDTH // 2 - level_text.get_width() // 2
    screen.blit(level_text, (lvl_x, 10))
    # right: enemy (swapped sides)
    screen.blit(enemy_text, (WIDTH - enemy_text.get_width() - 20, 10))
    # time slightly under level
    time_x = WIDTH // 2 - time_text.get_width() // 2
    screen.blit(time_text, (time_x, 40))
    # lives and difficulty
    screen.blit(lives_text, (20, 40))
    screen.blit(difficulty_text, (WIDTH - difficulty_text.get_width() - 20, 40))

    # Player abilities on the left side under player score
    p_abilities_x = 20
    p_abilities_y = 70
    screen.blit(font.render("Player Abilities:", True, WHITE), (p_abilities_x, p_abilities_y))
    pay = p_abilities_y + 24
    for k, v in active_effects_player.items():
        if v > time.time():
            rem = int(v - time.time())
            screen.blit(font.render(f"{k}: {rem}s", True, WHITE), (p_abilities_x, pay))
            pay += 22

    # Enemy abilities on the right side under enemy score
    e_abilities_x = WIDTH - 220
    e_abilities_y = 70
    screen.blit(font.render("Enemy Abilities:", True, WHITE), (e_abilities_x, e_abilities_y))
    eay = e_abilities_y + 24
    for k, v in active_effects_enemy.items():
        if v > time.time():
            rem = int(v - time.time())
            screen.blit(font.render(f"{k}: {rem}s", True, WHITE), (e_abilities_x, eay))
            eay += 22

    # If round ended, show top-aligned result text and instruction to press Enter
    if remaining <= 0 or round_result is not None:
        # TIME'S UP header (top center)
        header = font.render("TIME'S UP!", True, RED)
        header_x = WIDTH // 2 - header.get_width() // 2
        screen.blit(header, (header_x, 10))

        # show result based on round_result; if not set yet, derive tentatively
        if round_result is None:
            if score > enemy_score:
                if level < MAX_LEVEL:
                    round_text = f"Level {level} cleared! Press ENTER to go to next level."
                else:
                    round_text = f"Level {level} cleared! You beat the game! Press ENTER to restart."
            else:
                round_text = f"Enemy won Level {level}. Press ENTER to restart."
        else:
            if round_result == 'player_win':
                round_text = f"Level {level} cleared! Press ENTER to go to next level."
            elif round_result == 'final_win':
                round_text = f"Level {level} cleared! You beat the game! Press ENTER to restart."
            else:
                round_text = f"Enemy won Level {level}. Press ENTER to restart."

        rt = font.render(round_text, True, WHITE)
        rt_x = WIDTH // 2 - rt.get_width() // 2
        screen.blit(rt, (rt_x, 40))

    pygame.display.flip()
    return remaining

# Game Loop
while True:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_q:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_RETURN:
                if game_state == "opening":
                    # Start the game from opening screen
                    game_state = "playing"
                    start_time = time.time()
                elif game_state == "playing":
                    # Enter: if game active toggle pause
                    paused = not paused
                else:
                    # advance or restart depending on round_result
                    if round_result == 'player_win':
                        # go to next level
                        score = 0
                        enemy_score = 0
                        coins = [Coin() for _ in range(5)]
                        active_effects_player.clear()
                        active_effects_enemy.clear()
                        enemy.pos = [WIDTH - 80, HEIGHT - 80]
                        level += 1
                        # Create new maze for the next level
                        walls = create_maze(level)
                        border_walls = walls[:4]
                        interior_walls = walls[4:]
                        enemy.set_intelligence(level)
                        player_lives = DIFFICULTY_SETTINGS[current_difficulty]['player_lives']
                        time_limit = DIFFICULTY_SETTINGS[current_difficulty]['time_limit']
                        start_time = time.time()
                        game_state = "playing"
                        round_result = None
                        if win_sound:
                            win_sound.play()
                    else:
                        # restart from level 1
                        level = 1
                        # Reset to level 1 maze
                        walls = create_maze(1)
                        border_walls = walls[:4]
                        interior_walls = walls[4:]
                        enemy.set_intelligence(level)
                        score = 0
                        enemy_score = 0
                        coins = [Coin() for _ in range(5)]
                        active_effects_player.clear()
                        active_effects_enemy.clear()
                        enemy.pos = [WIDTH - 80, HEIGHT - 80]
                        player_lives = DIFFICULTY_SETTINGS[current_difficulty]['player_lives']
                        time_limit = DIFFICULTY_SETTINGS[current_difficulty]['time_limit']
                        start_time = time.time()
                        game_state = "playing"
                        game_victory = None
                        round_result = None
            if event.key == pygame.K_p and game_state == "playing":
                # P key toggles pause
                paused = not paused
        if event.type == pygame.KEYDOWN and game_state == "game_over":
            if event.key == pygame.K_r:  # Restart game
                # Reset game state
                player_pos = [50, 50]
                coins = [Coin() for _ in range(5)]
                score = 0
                enemy_score = 0
                active_effects_player.clear()
                active_effects_enemy.clear()
                enemy.pos = [WIDTH - 80, HEIGHT - 80]
                # Reset to level 1 maze
                walls = create_maze(1)
                border_walls = walls[:4]
                interior_walls = walls[4:]
                player_lives = DIFFICULTY_SETTINGS[current_difficulty]['player_lives']
                time_limit = DIFFICULTY_SETTINGS[current_difficulty]['time_limit']
                start_time = time.time()
                game_state = "playing"

    if game_state == "opening":
        draw_opening_screen()
        
    elif game_state == "playing" and not paused:
        keys = pygame.key.get_pressed()
        move_x = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * player_speed
        move_y = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * player_speed

        new_pos = [player_pos[0] + move_x, player_pos[1] + move_y]
        player_rect = pygame.Rect(new_pos[0], new_pos[1], player_size, player_size)

        # Collision with walls (allow passing interior maze walls when active)
        can_walk_through = active_effects_player.get('wall', 0) > time.time()
        # If player can walk through interior walls, only block by border_walls
        if can_walk_through:
            if not any(player_rect.colliderect(w) for w in border_walls):
                player_pos = new_pos
        else:
            if not any(player_rect.colliderect(w) for w in walls):
                player_pos = new_pos

        # adjust player speed based on effects
        if active_effects_player.get('speed', 0) > time.time():
            player_speed = player_base_speed * 2
        else:
            player_speed = player_base_speed

        # Enemy update
        enemy.update()

        # Check for collision with enemy
        enemy_rect = pygame.Rect(enemy.pos[0], enemy.pos[1], enemy.size, enemy.size)
        if player_rect.colliderect(enemy_rect):
            player_lives -= 1
            score = 0  # Reset score to zero when player touches enemy
            # Reset player position
            player_pos = [50, 50]
            # Play enemy collision sound
            if enemy_sound:
                enemy_sound.play()
            # Flash screen red to indicate damage
            screen.fill(RED)
            pygame.display.flip()
            pygame.time.delay(200)  # Short delay for visual effect
            
            if player_lives <= 0:
                game_state = "game_over"
                round_result = 'enemy_win'

        # Collect coins (player)
        for c in coins[:]:
            if player_rect.colliderect(c.rect):
                coins.remove(c)
                # apply coin effect
                value = 10
                if c.type == 'double' or active_effects_player.get('double',0) > time.time():
                    value *= 2
                score += value
                # apply temporary powerups (4 seconds)
                if c.type in ('speed', 'wall', 'double'):
                    active_effects_player[c.type] = time.time() + 4
                # Play coin collection sound
                if coin_sound:
                    coin_sound.play()
                # Add new coin if there are too few
                if len(coins) < 3:
                    coins.append(Coin(random.choice(COIN_TYPES)))

        # Collect coins (enemy)
        for c in coins[:]:
            if enemy_rect.colliderect(c.rect):
                coins.remove(c)
                value = 10
                if c.type == 'double' or active_effects_enemy.get('double',0) > time.time():
                    value *= 2
                enemy_score += value
                if c.type in ('speed', 'wall', 'double'):
                    active_effects_enemy[c.type] = time.time() + 4
                if len(coins) < 3:
                    coins.append(Coin(random.choice(COIN_TYPES)))

        # Occasionally spawn a special ability coin randomly
        if random.random() < 0.01 and len(coins) < 8:
            coins.append(Coin(ctype=random.choice(['speed','wall','double'])))

        # draw and check timer
        remaining = draw_game_screen(active_effects_player, active_effects_enemy)
        if remaining <= 0:
            # end of level handling
            game_state = "game_over"
            if score > enemy_score:
                # player won this level
                if level >= MAX_LEVEL:
                    game_victory = True
                    round_result = 'final_win'
                    if win_sound:
                        win_sound.play()
                else:
                    round_result = 'player_win'
                    if win_sound:
                        win_sound.play()
            else:
                # enemy won
                game_victory = False
                round_result = 'enemy_win'
                
    elif game_state == "playing" and paused:
        # Show pause message
        draw_game_screen(active_effects_player, active_effects_enemy)
        pause_text = font.render("PAUSED - Press P to resume", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        pygame.draw.rect(screen, (0, 0, 0, 128), pause_rect.inflate(20, 20))
        screen.blit(pause_text, pause_rect)
        pygame.display.flip()
        
    elif game_state == "game_over":
        # game is not active (game over) - still draw final screen and wait for Enter (handled in main event loop)
        remaining = draw_game_screen({}, {})