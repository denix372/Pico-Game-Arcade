from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from machine import Pin, ADC
from time import sleep
import gc

BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

adc = ADC(26)

WHITE = display.create_pen(255, 255, 255)
BLACK = display.create_pen(135, 206, 235)

def main_game_loop():

    ball_x = W // 2
    ball_y = H // 2
    ball_dx = 5
    ball_dy = 5

    paddle_width = 40
    paddle_height = 6
    paddle_y = H - 20
    paddle_x = W // 2 - paddle_width // 2
    paddle_x_filtered = paddle_x

    score = 0

    def read_paddle():
        nonlocal paddle_x_filtered
        raw = adc.read_u16()
        pos = int((raw / 65535) * (W - paddle_width))
        paddle_x_filtered = int(paddle_x_filtered * 0.8 + pos * 0.2)
        return paddle_x_filtered

    def draw_game(paddle_x):
        display.set_pen(BLACK)
        display.clear()

        display.set_pen(WHITE)
        display.rectangle(paddle_x, paddle_y, paddle_width, paddle_height)
        display.circle(ball_x, ball_y, 4)
        display.text(f"Score: {score}", 10, 10, W, 2)
        display.update()

    while True:
        if BACK_BUTTON.value() == 1:
            return

        paddle_x = read_paddle()
        
        ball_x += ball_dx
        ball_y += ball_dy

        if ball_x <= 0 or ball_x >= W:
            ball_dx *= -1
        if ball_y <= 0:
            ball_dy *= -1

        ball_radius = 4

        if ball_y + ball_radius >= paddle_y and ball_y - ball_radius <= paddle_y + paddle_height:
            if paddle_x <= ball_x <= paddle_x + paddle_width:
                ball_y = paddle_y - ball_radius
                ball_dy *= -1
                score += 1

        if ball_y > H:
            score = 0
            ball_x = W // 2
            ball_y = H // 2
            ball_dx = 3
            ball_dy = 3

        draw_game(paddle_x)
        sleep(0.01)
    gc.collect()
main_game_loop()