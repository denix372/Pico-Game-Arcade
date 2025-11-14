import time
from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, PWM
import gc
import sys

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()
display.set_font("bitmap8")

button_a = Button(12)
button_b = Button(13)
button_x = Button(14)
button_y = Button(15)
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

game_modules = {
    "2048": "game1",
    "Flappy Bird": "game2",
    "Snake": "game3",
    "Pong": "game4",
    "Game5": "game5",
    "Game6": "game6",
    "Game7": "game7",
    "Game8": "game8"
}

bg_colors = {
    "2048": display.create_pen(255, 0, 0),
    "Flappy Bird": display.create_pen(255, 255, 0),
    "Snake": display.create_pen(0, 255, 0),
    "Pong": display.create_pen(0, 0, 255),
    "Space Invader": display.create_pen(128, 0, 128),
    "Tetris": display.create_pen(255, 165, 0),
    "Bubble Shooter": display.create_pen(255, 105, 180),
    "Maze": display.create_pen(144, 238, 144),
    "Game Arcade": display.create_pen(0, 0, 0)
}

text_colors = {
    "2048": display.create_pen(139, 0, 0),
    "Flappy Bird": display.create_pen(128, 128, 0),
    "Snake": display.create_pen(0, 100, 0),
    "Pong": display.create_pen(0, 0, 139),
    "Space Invader": display.create_pen(60, 0, 100),
    "Tetris": display.create_pen(255, 90, 30),
    "Bubble Shooter": display.create_pen(199, 21, 133),
    "Maze": display.create_pen(0, 100, 0),
    "Game Arcade": display.create_pen(255, 255, 255)
}

def draw_menu():
    display.set_pen(display.create_pen(0, 0, 0))
    display.clear()

    grid_size = 3
    tile_w = W // grid_size
    tile_h = H // grid_size
    padding = 4

    games = [
        "2048", "Flappy Bird", "Snake",
        "Pong", "Game Arcade", "Space Invader",
        "Tetris", "Bubble Shooter", "Maze"
    ]

    for i, name in enumerate(games):
        col = i % grid_size
        row = i // grid_size
        x = col * tile_w
        y = row * tile_h

        # Background
        display.set_pen(bg_colors[name])
        display.rectangle(x + padding, y + padding, tile_w - 2 * padding, tile_h - 2 * padding)

        # Text
        display.set_pen(text_colors[name])
        if name == "Game Arcade":
            display.text(name, x + 8, y + tile_h // 2 - 8, tile_w - 16, 2.5)
        else:
            display.text(name, x + 8, y + tile_h // 2 - 8, tile_w - 16, 2)

    display.update()


def launch_game(module_name):
    mod = __import__(module_name)
    mod.main_game_loop()

    del sys.modules[module_name]
    gc.collect()

def check_press(button, short_game, long_game):
    if button.is_pressed:
        start = time.time()
        while button.is_pressed:
            time.sleep(0.01)
        duration = time.time() - start
        if duration > 0.6:
            launch_game(long_game)
        else:
            launch_game(short_game)
        return True
    return False

while True:
    draw_menu()
    while True:
        if check_press(button_a, game_modules["2048"], game_modules["Game5"]):
            break
        elif check_press(button_b, game_modules["Snake"], game_modules["Game6"]):
            break
        elif check_press(button_x, game_modules["Flappy Bird"], game_modules["Game7"]):
            break
        elif check_press(button_y, game_modules["Pong"], game_modules["Game8"]):
            break
        time.sleep(0.05)
