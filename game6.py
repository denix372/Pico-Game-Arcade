from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin
from time import sleep, ticks_ms
import random
import gc 

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

# Controls
button_a = Button(13)
button_b = Button(15)
button_x = Button(12)
button_y = Button(14)

BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)
grid = [[0] * 10 for _ in range(20)]
color_grid = [[0] * 10 for _ in range(20)]

GRID_W = 10
GRID_H = 20
CELL_SIZE = min(W // GRID_W, H // GRID_H)
BOARD_W = GRID_W * CELL_SIZE
BOARD_H = GRID_H * CELL_SIZE
ORIGIN_X = (W - BOARD_W) // 2
ORIGIN_Y = (H - BOARD_H) // 2
BG_COLOR = display.create_pen(30, 30, 30)
BORDER_COLOR = display.create_pen(50, 50, 50)
FALL_DELAY = 900

display.set_font("bitmap8")

TETROMINOES = {
    "I": ([[1, 1, 1, 1]], display.create_pen(0, 255, 255)),
    "O": ([[1, 1], [1, 1]], display.create_pen(255, 255, 0)),
    "T": ([[0, 1, 0], [1, 1, 1]], display.create_pen(128, 0, 128)),
    "L": ([[1, 0], [1, 0], [1, 1]], display.create_pen(255, 165, 0)),
    "J": ([[0, 1], [0, 1], [1, 1]], display.create_pen(0, 0, 255)),
    "S": ([[0, 1, 1], [1, 1, 0]], display.create_pen(0, 255, 0)),
    "Z": ([[1, 1, 0], [0, 1, 1]], display.create_pen(255, 0, 0))
}

def draw_grid():
    display.set_pen(BG_COLOR)
    display.clear()
    display.set_pen(BORDER_COLOR)
    display.rectangle(ORIGIN_X - 1, ORIGIN_Y - 1, BOARD_W + 2, BOARD_H + 2)
    for y in range(GRID_H):
        for x in range(GRID_W):
            if grid[y][x]:
                display.set_pen(color_grid[y][x])
                display.rectangle(
                    ORIGIN_X + x * CELL_SIZE,
                    ORIGIN_Y + y * CELL_SIZE,
                    CELL_SIZE - 2, CELL_SIZE - 2
                )

def draw_piece(piece):
    for ry, row in enumerate(piece["shape"]):
        for rx, cell in enumerate(row):
            if not cell:
                continue
            px = piece["x"] + rx
            py = piece["y"] + ry
            if 0 <= px < GRID_W and 0 <= py < GRID_H:
                display.set_pen(piece["color"])
                display.rectangle(
                    ORIGIN_X + px * CELL_SIZE,
                    ORIGIN_Y + py * CELL_SIZE,
                    CELL_SIZE - 2, CELL_SIZE - 2
                )

def spawn_piece():
    name = random.choice(list(TETROMINOES.keys()))
    tmpl, color = TETROMINOES[name]
    shape = [row[:] for row in tmpl]
    return {
        "shape": shape,
        "color": color,
        "x": GRID_W // 2 - len(shape[0]) // 2,
        "y": 0
    }

def can_move(piece, dx, dy):
    for ry, row in enumerate(piece["shape"]):
        for rx, cell in enumerate(row):
            if not cell:
                continue
            nx = piece["x"] + rx + dx
            ny = piece["y"] + ry + dy
            if nx < 0 or nx >= GRID_W or ny >= GRID_H:
                return False
            if ny >= 0 and grid[ny][nx]:
                return False
    return True

def place_piece(piece):
    for ry, row in enumerate(piece["shape"]):
        for rx, cell in enumerate(row):
            if not cell:
                continue
            gx = piece["x"] + rx
            gy = piece["y"] + ry
            if 0 <= gx < GRID_W and 0 <= gy < GRID_H:
                grid[gy][gx] = 1
                color_grid[gy][gx] = piece["color"]

def rotate(piece):
    new_shape = [list(r) for r in zip(*piece["shape"][::-1])]
    test = {"shape": new_shape, "x": piece["x"], "y": piece["y"]}
    if can_move(test, 0, 0):
        piece["shape"] = new_shape
    elif can_move(test, -1, 0):
        piece["x"] -= 1
        piece["shape"] = new_shape
    elif can_move(test, 1, 0):
        piece["x"] += 1
        piece["shape"] = new_shape

def clear_lines():
    global grid, color_grid
    new_rows, new_cols = [], []
    for y in range(GRID_H):
        if all(grid[y]):
            continue
        new_rows.append(grid[y])
        new_cols.append(color_grid[y])
    while len(new_rows) < GRID_H:
        new_rows.insert(0, [0] * GRID_W)
        new_cols.insert(0, [0] * GRID_W)
    grid, color_grid = new_rows, new_cols

def main_game_loop():
    piece = spawn_piece()
    last_fall = ticks_ms()
    while True:
        if BACK_BUTTON.value():
            return
        if button_x.read() and can_move(piece, -1, 0):
            piece["x"] -= 1
            sleep(0.1)
        if button_y.read() and can_move(piece, 1, 0):
            piece["x"] += 1
            sleep(0.1)
        if button_b.read():
            if can_move(piece, 0, 1):
                piece["y"] += 1
            else:
                place_piece(piece)
                clear_lines()
                piece = spawn_piece()
                if not can_move(piece, 0, 0):
                    display.set_pen(display.create_pen(255, 0, 0))
                    display.text("Game Over", ORIGIN_X + BOARD_W // 2 - 40, ORIGIN_Y + BOARD_H // 2 - 10, W, 2)
                    display.update()
                    sleep(2)
                    return
            last_fall = ticks_ms()
            sleep(0.05)

        if button_a.read():
            rotate(piece)
            sleep(0.1)
        now = ticks_ms()
        if now - last_fall > FALL_DELAY:
            if can_move(piece, 0, 1):
                piece["y"] += 1
            else:
                place_piece(piece)
                clear_lines()
                piece = spawn_piece()
                if not can_move(piece, 0, 0):
                    display.set_pen(display.create_pen(255, 0, 0))
                    display.text("Game Over", ORIGIN_X + BOARD_W // 2 - 40, ORIGIN_Y + BOARD_H // 2 - 10, W, 2)
                    display.update()
                    sleep(2)
                    return
            last_fall = now
        draw_grid()
        draw_piece(piece)
        display.update()
        sleep(0.02)
    gc.collect()
    
main_game_loop()