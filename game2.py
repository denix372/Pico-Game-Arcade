from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, PWM
from time import sleep, ticks_ms
import random
import gc

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()
pwm = PWM(Pin(2))
pwm.duty_u16(0)

flap_button = Button(12)
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)

WHITE = display.create_pen(255,255,255)
BLACK = display.create_pen(0,0,0)
GREEN = display.create_pen(0,200,0)
BG    = display.create_pen(135,206,235)

bird_y       = H//2
bird_velocity= 0
gravity      = 300
flap_strength= -120
pipe_gap     = 60
pipe_width   = 20
pipe_speed   = 60
score        = 0
game_over    = False

in_tunnel = False
tunnel_pipes_left = 0
tunnel_top = 0
tunnel_last_x = 0
last_tunnel_score = -1

pipes = [{"x": W, "top": random.randint(20, H-pipe_gap-20), "score": 1}]

def draw_bird():
	y = int(bird_y)
	display.set_pen(display.create_pen(255,255,0))
	display.circle(30, y, 6)
	display.set_pen(WHITE)
	display.circle(33, y-2, 2)
	display.set_pen(BLACK)
	display.pixel(33, y-2)
	display.set_pen(display.create_pen(255,165,0))
	display.triangle(36, y, 40, y-2, 40, y+2)
	display.set_pen(display.create_pen(200,200,0))
	display.triangle(26, y-3, 22, y, 26, y+3)
	display.triangle(30, y-3, 34, y, 30, y+3)

def draw_pipes():
	for p in pipes:
		x = int(p["x"]); t = p["top"]
		display.set_pen(GREEN)
		display.rectangle(x, 0, pipe_width, t)
		display.rectangle(x, t+pipe_gap, pipe_width, H - t - pipe_gap)

def draw_score():
	display.set_pen(BLACK)
	display.text(f"Score: {score}", 5, 5, W, 2)

def draw_game_over():
	display.set_pen(BLACK)
	display.clear()
	display.set_pen(WHITE)
	display.text("Game Over!", W//2-50, H//2-10, W, 2)
	display.text("Press A to restart", W//2-70, H//2+20, W, 1)
	display.update()

last_time = ticks_ms()

def main_game_loop():
    global bird_y, bird_velocity, score, game_over, pipes, in_tunnel, tunnel_pipes_left, tunnel_top, tunnel_last_x, last_tunnel_score
    last_time = ticks_ms()

    while True:
        if BACK_BUTTON.value() == 1:
            return

        now = ticks_ms()
        delta = (now - last_time) / 1000.0
        if delta > 0.05:
            delta = 0.05
        last_time = now

        for p in pipes:
            p["x"] -= pipe_speed * delta

        if pipes[0]["x"] + pipe_width < 0:
            sc = pipes.pop(0)["score"]
            if sc == 0:
                continue
            score += sc
            
            if score % 3 == 0 and score != last_tunnel_score:
                last_tunnel_score = score
                in_tunnel = True
                tunnel_pipes_left = 4
                min_t = 30
                max_t = H - pipe_gap - 30
                tunnel_top = random.randint(min_t, max_t)
                tunnel_last_x = W
                for i in range(5):
                    pipes.append({
                        "x": tunnel_last_x + (pipe_width + 5) * i,
                        "top": tunnel_top,
                        "score": 1 if i == 4 else 0
                    })
            else:
                pipes.append({
                    "x": W,
                    "top": random.randint(20, H - pipe_gap - 20),
                    "score": 1
                })

        bird_velocity += gravity * delta
        bird_y += bird_velocity * delta

        if game_over:
            draw_game_over()
            if flap_button.read():
                bird_y = H // 2
                bird_velocity = 0
                score = 0
                game_over = False
                in_tunnel = False
                tunnel_pipes_left = 0
                tunnel_cooldown = 0
                pipes = [{"x": W, "top": random.randint(20, H - pipe_gap - 20), "score": 1}]
                sleep(0.5)
            continue

        if flap_button.read():
            bird_velocity = flap_strength

        if bird_y < 0 or bird_y > H:
            game_over = True

        bx, br = 30, 6
        for p in pipes:
            px = p["x"]
            pt = p["top"]
            if bx + br > px and bx - br < px + pipe_width:
                if bird_y < pt or bird_y > pt + pipe_gap:
                    game_over = True
                    pwm.duty_u16(0)

        display.set_pen(BG)
        display.clear()
        draw_bird()
        draw_pipes()
        draw_score()
        display.update()

        sleep(0.01)
    gc.collect()

main_game_loop()