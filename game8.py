from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin
from time import sleep
import random
from collections import deque
import gc 

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

# Controls
btn_up = Button(12)
btn_down = Button(13)
btn_left = Button(14)
btn_right = Button(15)
BACK = Pin(1, Pin.IN, Pin.PULL_DOWN)


# Colors
BG = display.create_pen(30, 30, 40)
WALL = display.create_pen(200, 200, 200)
PATH = display.create_pen(60, 60, 80)
PLAYER = display.create_pen(0, 255, 0)
GOAL = display.create_pen(255, 0, 0)
TEXT_PEN = display.create_pen(240, 240, 240)

# Maze dimensions
ROWS, COLS = 13, 13
CELL = min(W // COLS, H // ROWS)
OX = (W - COLS * CELL) // 2
OY = (H - ROWS * CELL) // 2

# Initial maze size
level = 0
BASE_SIZE = 13
MAX_SIZE = 25  # Cap to avoid unreadable mazes


# Game state
maze = [[1] * COLS for _ in range(ROWS)]
player = [0, 0]
goal = [ROWS - 1, COLS - 1]

def generate_maze():
    global maze
    maze = [[1] * COLS for _ in range(ROWS)]
    stack = [(0, 0)]
    maze[0][0] = 0
    visited = {(0, 0)}
    dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]
    while stack:
        r, c = stack[-1]
        nbrs = []
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and (nr, nc) not in visited:
                nbrs.append((nr, nc, dr, dc))
        if nbrs:
            nr, nc, dr, dc = random.choice(nbrs)
            maze[r + dr // 2][c + dc // 2] = 0
            maze[nr][nc] = 0
            visited.add((nr, nc))
            stack.append((nr, nc))
        else:
            stack.pop()

def find_farthest():
    visited = [[False] * COLS for _ in range(ROWS)]
    queue = [(0, 0, 0)]  # (row, col, distance)
    visited[0][0] = True
    farthest = (0, 0)
    max_dist = 0
    while queue:
        r, c, d = queue.pop(0)  # FIFO behavior
        if d > max_dist:
            max_dist = d
            farthest = (r, c)
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and maze[nr][nc] == 0 and not visited[nr][nc]:
                visited[nr][nc] = True
                queue.append((nr, nc, d + 1))
    return farthest

def reset_game():
    global ROWS, COLS, CELL, OX, OY, maze, goal, player, level
    level += 1
    size = min(BASE_SIZE + level, MAX_SIZE)
    ROWS, COLS = size, size
    CELL = min(W // COLS, H // ROWS)
    OX = (W - COLS * CELL) // 2
    OY = (H - ROWS * CELL) // 2
    maze = [[1] * COLS for _ in range(ROWS)]
    player[:] = [0, 0]
    generate_maze()
    goal[:] = list(find_farthest())


def draw():
    display.set_pen(BG)
    display.clear()
    display.text("Level: %d" % level, 4, 20, W, 2)
    for r in range(ROWS):
        for c in range(COLS):
            display.set_pen(PATH if maze[r][c] == 0 else WALL)
            display.rectangle(OX + c * CELL, OY + r * CELL, CELL, CELL)
    display.set_pen(GOAL)
    display.rectangle(OX + goal[1] * CELL, OY + goal[0] * CELL, CELL, CELL)
    display.set_pen(PLAYER)
    display.rectangle(OX + player[1] * CELL, OY + player[0] * CELL, CELL, CELL)
    display.set_pen(TEXT_PEN)
    display.text("Maze", 4, 4, W, 2)
    display.update()

def move(dr, dc):
    nr, nc = player[0] + dr, player[1] + dc
    if 0 <= nr < ROWS and 0 <= nc < COLS and maze[nr][nc] == 0:
        player[0], player[1] = nr, nc

def main_game_loop():
    global level
    level = 0
    while True:
        if BACK.value():
            return
        level += 1
        reset_game()
        while True:
            if BACK.value():
                return
            if btn_up.read():
                move(-1, 0)
                sleep(0.12)
            elif btn_down.read():
                move(1, 0)
                sleep(0.12)
            elif btn_left.read():
                move(0, -1)
                sleep(0.12)
            elif btn_right.read():
                move(0, 1)
                sleep(0.12)
            if player == goal:
                sleep(0.4)
                break
            draw()
            sleep(0.01)
    gc.collect()

main_game_loop()