from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pimoroni import Button
from machine import Pin, ADC
from time import sleep
import random
import gc

# --- Display Setup ---
display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

# --- Controls ---
button_fire = Button(12)  # Fire / Restart
BACK_BUTTON = Pin(1, Pin.IN, Pin.PULL_DOWN)
adc = ADC(26)              # Potentiometer for movement

# --- Colors ---
WHITE = display.create_pen(255, 255, 255)
RED   = display.create_pen(255, 0, 0)
GREEN = display.create_pen(0, 255, 0)
BLACK = display.create_pen(0, 0, 0)
MENU_TEXT = display.create_pen(255, 255, 255)

# --- Game Entities ---
ship_w, ship_h = 12, 10
ship_y = H - 15
ship_x = W // 2

bullet_speed = 5
enemy_speed = 1.5
enemy_bullet_speed = 2

# Game state variables, global for simplicity
bullets = []
enemy_bullets = []
enemies = []
score = 0
game_over = False

def reset_game():
    global bullets, enemy_bullets, enemies, score, game_over
    bullets = []
    enemy_bullets = []
    enemies = [{"x": random.randint(0, W - 10), "y": random.randint(-100, -10), "color": RED if i % 2 == 0 else GREEN} for i in range(6)]
    score = 0
    game_over = False

stars = [{"x": random.randint(0, W), "y": random.randint(0, H)} for _ in range(40)]

def draw_ship(x, y):
    display.set_pen(WHITE)
    display.rectangle(x, y, ship_w, 2)
    display.rectangle(x + 2, y - 2, ship_w - 4, 2)
    display.pixel(x + ship_w // 2, y - 4)

def draw_game():
    display.set_pen(BLACK)
    display.clear()

    display.set_pen(WHITE)
    for star in stars:
        display.pixel(star["x"], star["y"])

    draw_ship(ship_x, ship_y)

    for b in bullets:
        display.rectangle(int(b["x"]), int(b["y"]), 2, 6)

    for eb in enemy_bullets:
        display.set_pen(RED)
        display.rectangle(int(eb["x"]), int(eb["y"]), 2, 6)

    for e in enemies:
        display.set_pen(e["color"])
        display.rectangle(int(e["x"]), int(e["y"]), 10, 6)

    display.set_pen(WHITE)
    display.text(f"Score: {score}", 10, 10, W, 2)

    display.update()

def draw_game_over():
    display.set_pen(BLACK)
    display.clear()

    display.set_pen(WHITE)
    for star in stars:
        display.pixel(star["x"], star["y"])

    display.text("Game Over!", W // 2 - 50, H // 2 - 10, W, 2)
    display.text("Press A to restart", W // 2 - 70, H // 2 + 20, W, 1)
    display.update()

def second_game_loop():
    global ship_x, game_over
    reset_game()
    while True:
        if BACK_BUTTON.value() == 1:
            return  # Exit the game loop and return to the menu
        
        if not game_over:
            raw = adc.read_u16()
            ship_x = int((raw / 65535) * (W - ship_w))

            if button_fire.read():
                bullets.append({"x": int(ship_x + ship_w // 2 - 1), "y": int(ship_y - 6)})

            for b in bullets:
                b["y"] -= bullet_speed
            bullets[:] = [b for b in bullets if b["y"] > -10]

            for e in enemies:
                e["y"] += enemy_speed
                if e["y"] > H:
                    e["y"] = random.randint(-100, -10)
                    e["x"] = random.randint(0, W - 10)

            for b in bullets:
                for e in enemies:
                    if (b["x"] < e["x"] + 10 and b["x"] + 2 > e["x"] and
                        b["y"] < e["y"] + 6 and b["y"] + 6 > e["y"]):
                        b_to_remove = b
                        e_to_reset = e
                        break
                else:
                    continue
                break
            else:
                b_to_remove = None
                e_to_reset = None

            if b_to_remove and e_to_reset:
                bullets.remove(b_to_remove)
                e_to_reset["y"] = random.randint(-100, -10)
                e_to_reset["x"] = random.randint(0, W - 10)
                global score
                score += 1

            for e in enemies:
                if random.random() < 0.01:
                    enemy_bullets.append({
                        "x": int(e["x"] + 5),
                        "y": int(e["y"] + 6)
                    })

            for eb in enemy_bullets:
                eb["y"] += enemy_bullet_speed
            enemy_bullets[:] = [eb for eb in enemy_bullets if eb["y"] < H]

            for e in enemies:
                if (ship_y < e["y"] + 6 and ship_y + ship_h > e["y"] and
                    ship_x < e["x"] + 10 and ship_x + ship_w > e["x"]):
                    game_over = True

            for eb in enemy_bullets:
                if (ship_y < eb["y"] + 6 and ship_y + ship_h > eb["y"] and
                    ship_x < eb["x"] + 2 and ship_x + ship_w > eb["x"]):
                    game_over = True

            draw_game()
            sleep(0.01)

        else:
            draw_game_over()
            while not button_fire.read():
                if BACK_BUTTON.value() == 1:
                    return
                sleep(0.1)
            reset_game()

def main_game_loop():
    while True:
        display.set_pen(BLACK)
        display.clear()
        display.set_pen(MENU_TEXT)
        display.text("Press A to Play", 20, H // 2 - 10, W, 2)
        display.text("Press Back to Exit", 10, H // 2 + 20, W, 1)
        display.update()
        
        if button_fire.read():
            second_game_loop()
        
        if BACK_BUTTON.value() == 1:
            break

        sleep(0.1)
    gc.collect()

main_game_loop()