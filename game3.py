from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, PWM
from time import sleep, ticks_ms
import random
import gc

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()
display.set_font("bitmap8")

button_up    = Button(12)  # A
button_down  = Button(13)  # B
button_left  = Button(14)  # X
button_right = Button(15)  # Y
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

BLACK = display.create_pen(0, 0, 0)
GREEN = display.create_pen(0, 255, 0)
RED   = display.create_pen(255, 0, 0)
WHITE = display.create_pen(255, 255, 255)

cell_size = 10
cols = W // cell_size
rows = H // cell_size

snake = [(cols//2, rows//2)]
direction = (1, 0)
food = (random.randint(0, cols-1), random.randint(0, rows-1))
score = 0
game_over = False
last_move = ticks_ms()

def draw_snake():
    for x, y in snake:
        display.set_pen(GREEN)
        display.rectangle(x * cell_size, y * cell_size, cell_size, cell_size)

def draw_food():
    fx, fy = food
    display.set_pen(RED)
    display.rectangle(fx * cell_size, fy * cell_size, cell_size, cell_size)

def draw_score():
    display.set_pen(WHITE)
    display.text(f"Score: {score}", 5, 5, W, 1)

def draw_game_over():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Game Over!", W//2 - 40, H//2 - 10, W, 2)
    display.text("Press A to restart", W//2 - 60, H//2 + 20, W, 1)
    display.update()

def reset_game():
    global snake, direction, food, score, game_over
    snake = [(cols//2, rows//2)]
    direction = (1, 0)
    food = (random.randint(0, cols-1), random.randint(0, rows-1))
    score = 0
    game_over = False
    last_move = ticks_ms()

def main_game_loop():
    global snake, direction, food, score, game_over, last_move
    
    draw_snake()
    draw_food()
    draw_score()
    display.update()

    while True:
        if BACK_BUTTON.value() == 1:
            return

        current_time = ticks_ms()

        if button_up.read() and direction != (0, 1): direction = (0, -1)
        if button_down.read() and direction != (0, -1): direction = (0, 1)
        if button_left.read() and direction != (1, 0): direction = (-1, 0)
        if button_right.read() and direction != (-1, 0): direction = (1, 0)

        if game_over:
            draw_game_over()
            if button_up.read():
                reset_game()
                sleep(0.3)
            continue

        if current_time - last_move > 300:
            last_move = current_time

            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])

            if (new_head in snake) or not (0 <= new_head[0] < cols) or not (0 <= new_head[1] < rows):
                game_over = True
                continue

            snake.insert(0, new_head)

            if new_head == food:
                score += 1
                while True:
                    food = (random.randint(0, cols - 1), random.randint(0, rows - 1))
                    if food not in snake:
                        break
            else:
                snake.pop()

        display.set_pen(BLACK)
        display.clear()
        draw_snake()
        draw_food()
        draw_score()
        display.update()
        sleep(0.01)
    gc.collect()

main_game_loop()