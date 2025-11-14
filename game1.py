from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, PWM
from time import sleep
import random
import gc

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()
pwm = PWM(Pin(2))
pwm.duty_u16(0)

button_a = Button(12)
button_b = Button(13)
button_x = Button(14)
button_y = Button(15)
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

# --- Colors ---
COLORS = {
    "bg": display.create_pen(30, 30, 30),
    "header": display.create_pen(50, 50, 50),
    "score_text": display.create_pen(255, 255, 255)
}

TILE_COLORS = {
    0:  (239, 231, 242),
    2:  (238, 228, 218),
    4:  (237, 224, 200),
    8:  (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128:(237, 207, 114),
    256:(237, 204, 97),
    512:(237, 200, 80),
    1024:(237, 197, 63),
    2048:(237, 194, 46)
}

grid = [[0]*4 for _ in range(4)]
score = 0

def pen_for_value(val):
    r, g, b = TILE_COLORS.get(val, (60, 58, 50))
    return display.create_pen(r, g, b)

def text_pen_for_value(val):
    if val <= 4:
        return display.create_pen(119, 110, 101)
    else:
        return display.create_pen(255, 255, 255)

def draw_grid():
    display.set_pen(COLORS["bg"])
    display.clear()
    
    display.set_pen(COLORS["header"])
    display.rectangle(0, 0, W, 20)
    display.set_pen(COLORS["score_text"])
    display.text(f"Score: {score}", 5, 5, W, 1)
    
    cell_size = W // 4
    for y in range(4):
        for x in range(4):
            val = grid[y][x]
            display.set_pen(pen_for_value(val))
            display.rectangle(x*cell_size+4, y*cell_size+24, cell_size-8, cell_size-8)
            if val:
                display.set_pen(text_pen_for_value(val))
                text_str = str(val)
                text_w = len(text_str) * 10  # adjust centering
                display.text(text_str, x*cell_size + (cell_size//2 - text_w//4),
                             y*cell_size + 24 + (cell_size//2 - 8), cell_size, 2)
    
    display.update()

def add_tile():
    empty = [(y, x) for y in range(4) for x in range(4) if grid[y][x] == 0]
    if empty:
        y, x = random.choice(empty)
        grid[y][x] = 2 if random.random() < 0.9 else 4

def compress(row):
    global score
    new_row = [i for i in row if i != 0]
    i = 0
    while i < len(new_row) - 1:
        if new_row[i] == new_row[i + 1]:
            new_row[i] *= 2
            score += new_row[i]
            pwm.freq(400)
            pwm.duty_u16(30000)
            sleep(0.05)
            pwm.duty_u16(0)
            del new_row[i + 1]
            new_row.append(0)
        i += 1
    return new_row + [0] * (4 - len(new_row))

def move(direction):
    global grid
    changed = False
    if direction == "up":
        for x in range(4):
            col = compress([grid[y][x] for y in range(4)])
            for y in range(4):
                if grid[y][x] != col[y]:
                    changed = True
                grid[y][x] = col[y]
    elif direction == "down":
        for x in range(4):
            col = compress([grid[y][x] for y in reversed(range(4))])
            for y in range(4):
                if grid[3-y][x] != col[y]:
                    changed = True
                grid[3-y][x] = col[y]
    elif direction == "left":
        for y in range(4):
            row = compress(grid[y])
            if grid[y] != row:
                changed = True
            grid[y] = row
    elif direction == "right":
        for y in range(4):
            row = compress(list(reversed(grid[y])))
            row = list(reversed(row))
            if grid[y] != row:
                changed = True
            grid[y] = row
    if changed:
        add_tile()

def get_input():
    if button_a.read(): return "up"
    if button_b.read(): return "down"
    if button_x.read(): return "left"
    if button_y.read(): return "right"
    if BACK_BUTTON.value() == 1: return "exit"
    return None


def main_game_loop():
    add_tile()
    add_tile()
    draw_grid()

    while True:
        direction = get_input()
        if direction == "exit":
            return 
        if direction:
            move(direction)
            draw_grid()
            sleep(0.15)
        sleep(0.05)
    gc.collect()

main_game_loop()