from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, ADC
from time import sleep
import random, math

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()
adc = ADC(26)

BUTTON_A = Pin("GP12", Pin.IN, Pin.PULL_UP)
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

COLORS = [
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
    (255, 255, 0),
    (255, 0, 255),
    (0, 255, 255)
]

BG_COLOR = display.create_pen(135, 206, 235)
WHITE = display.create_pen(255, 255, 255)

BUBBLE_RADIUS = 6
SPEED = 7.5
ROW_HEIGHT = BUBBLE_RADIUS * math.sqrt(3)
COLLISION_DIST = BUBBLE_RADIUS * 1.9
COLLISION_DIST2 = COLLISION_DIST * COLLISION_DIST
MATCH_DIST2 = (BUBBLE_RADIUS * 2.2) * (BUBBLE_RADIUS * 2.2)


next_color = random.choice(COLORS)
grid = []
bubble = None

def row_offset(row_idx):
    return 0 if (row_idx % 2 == 0) else BUBBLE_RADIUS

def cols_in_row(x_off):
    usable = (W - BUBBLE_RADIUS) - (BUBBLE_RADIUS + x_off)
    if usable < 0:
        return 0
    step = BUBBLE_RADIUS * 2
    return int(usable // step) + 1

for i in range(5):
    row = []
    x_off = row_offset(i)
    ncols = cols_in_row(x_off)
    for j in range(ncols):
        x_pos = j * (BUBBLE_RADIUS * 2) + BUBBLE_RADIUS + x_off
        y_pos = i * ROW_HEIGHT + BUBBLE_RADIUS
        if x_pos + BUBBLE_RADIUS <= W:
            row.append({"x": x_pos, "y": y_pos, "color": random.choice(COLORS)})
    grid.append(row)

def draw_bubble(x, y, rgb):
    r, g, b = rgb
    rim = display.create_pen(max(0, r - 50), max(0, g - 50), max(0, b - 50))
    base = display.create_pen(r, g, b)
    display.set_pen(rim)
    display.circle(int(x), int(y), BUBBLE_RADIUS)
    display.set_pen(base)
    display.circle(int(x), int(y), max(1, BUBBLE_RADIUS - 1))
    display.set_pen(display.create_pen(255, 255, 255))
    display.circle(int(x - 2), int(y - 2), max(1, BUBBLE_RADIUS // 3))

def draw_gloss(x, y):
    display.set_pen(display.create_pen(255, 255, 255))
    display.circle(int(x + 1), int(y - 1), max(1, BUBBLE_RADIUS // 4))

def shoot_bubble(angle):
    global bubble, next_color
    bubble = {
        "x": W // 2,
        "y": H - 20,
        "dx": SPEED * math.cos(angle),
        "dy": -SPEED * math.sin(angle),
        "color": next_color
    }
    next_color = random.choice(COLORS)

MIN_ANGLE = math.radians(10)   # lowest allowed angle
MAX_ANGLE = math.radians(170)  # highest allowed angle

def read_angle():
    raw = adc.read_u16()
    angle = (raw / 65535.0) * math.pi
    if angle < MIN_ANGLE:
        angle = MIN_ANGLE
    elif angle > MAX_ANGLE:
        angle = MAX_ANGLE
    return angle
 

def draw_game(angle):
    display.set_pen(BG_COLOR)
    display.clear()
    display.set_pen(WHITE)
    x1 = W // 2
    y1 = H - 20
    x2 = int(x1 + 40 * math.cos(angle))
    y2 = int(y1 - 40 * math.sin(angle))
    display.line(x1, y1, x2, y2)
    for row in grid:
        for b in row:
            draw_bubble(b["x"], b["y"], b["color"])
            draw_gloss(b["x"], b["y"])
    if bubble:
        draw_bubble(bubble["x"], bubble["y"], bubble["color"])
        draw_gloss(bubble["x"], bubble["y"])
    display.set_pen(WHITE)
    display.text("Next:", 5, H - 20, 50, 1)
    draw_bubble(40, H - 12, next_color)
    draw_gloss(40, H - 12)
    display.update()

def find_connected_same_color_flexible(x, y, color):
    visited = set()
    to_visit = [(x, y)]
    while to_visit:
        cx, cy = to_visit.pop()
        if (cx, cy) in visited:
            continue
        visited.add((cx, cy))
        for row in grid:
            for bub in row:
                if bub["color"] != color:
                    continue
                dx = cx - bub["x"]
                dy = cy - bub["y"]
                if dx * dx + dy * dy <= MATCH_DIST2:
                    if (bub["x"], bub["y"]) not in visited:
                        to_visit.append((bub["x"], bub["y"]))
    return visited


def snap_to_hex(x, y):
    row_idx = int(round((y - BUBBLE_RADIUS) / ROW_HEIGHT))
    if row_idx < 0:
        row_idx = 0
    x_off = row_offset(row_idx)
    ncols = cols_in_row(x_off)
    if ncols <= 0:
        ncols = 1
    col_idx = int(round((x - (BUBBLE_RADIUS + x_off)) / (BUBBLE_RADIUS * 2)))
    if col_idx < 0:
        col_idx = 0
    if col_idx > ncols - 1:
        col_idx = ncols - 1
    x_snap = col_idx * (BUBBLE_RADIUS * 2) + BUBBLE_RADIUS + x_off
    y_snap = row_idx * ROW_HEIGHT + BUBBLE_RADIUS
    return row_idx, col_idx, x_snap, y_snap

def stick_bubble_to_grid(b):
    row_idx, col_idx, x_snap, y_snap = snap_to_hex(b["x"], b["y"])
    while len(grid) <= row_idx:
        grid.append([])
    grid[row_idx].append({"x": x_snap, "y": y_snap, "color": b["color"]})
    matched = find_connected_same_color_flexible(x_snap, y_snap, b["color"])
    if len(matched) >= 3:
        for bx, by in matched:
            for row in grid:
                row[:] = [bb for bb in row if not (bb["x"] == bx and bb["y"] == by)]

def update_bubble():
    global bubble
    if not bubble:
        return
    bubble["x"] += bubble["dx"]
    bubble["y"] += bubble["dy"]
    if bubble["x"] <= BUBBLE_RADIUS:
        bubble["x"] = BUBBLE_RADIUS
        bubble["dx"] *= -1
    elif bubble["x"] >= W - BUBBLE_RADIUS:
        bubble["x"] = W - BUBBLE_RADIUS
        bubble["dx"] *= -1
    if bubble["y"] <= BUBBLE_RADIUS:
        bubble["y"] = BUBBLE_RADIUS
        stick_bubble_to_grid(bubble)
        bubble = None
        return
    for row in grid:
        for b in row:
            dx = bubble["x"] - b["x"]
            dy = bubble["y"] - b["y"]
            if dx * dx + dy * dy <= COLLISION_DIST2:
                stick_bubble_to_grid(bubble)
                bubble = None
                return

def main_game_loop():
    global bubble
    prev_button_state = 1
    while True:
        if BACK_BUTTON.value():
            return
        angle = read_angle()
        current_button_state = BUTTON_A.value()
        if prev_button_state == 1 and current_button_state == 0 and not bubble:
            shoot_bubble(angle)
        prev_button_state = current_button_state
        update_bubble()
        draw_game(angle)
        sleep(0.01)

main_game_loop()
