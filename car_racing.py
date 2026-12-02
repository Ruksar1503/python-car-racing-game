import pygame
import random
import sys
import math
import io
import wave
import struct

pygame.init()

# SOUND SETTINGS
sound_enabled = True

try:
    pygame.mixer.init()
except pygame.error:
    sound_enabled = False

def make_sound(frequency, duration, volume, crash=False):
    if not sound_enabled:
        return None

    sample_rate = 22050
    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)

        frames = []

        for i in range(int(sample_rate * duration)):
            t = i / sample_rate

            if crash:
                value = random.uniform(-1, 1) * math.exp(-5 * t)
            else:
                freq = frequency + 20 * math.sin(t * 8)
                value = (
                    math.sin(2 * math.pi * freq * t)
                    + 0.25 * math.sin(2 * math.pi * freq * 2 * t)
                ) / 1.25

            sample = int(value * volume * 32767)
            frames.append(struct.pack("<h", sample))

        wav.writeframes(b"".join(frames))

    buffer.seek(0)
    return pygame.mixer.Sound(file=buffer)


engine_sound = make_sound(85, 0.5, 0.12)
crash_sound = make_sound(100, 0.6, 0.8, crash=True)

# SCREEN
WIDTH = 500
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Super Car Racing")

clock = pygame.time.Clock()

# COLORS
WHITE = (255, 255, 255)
BLACK = (15, 15, 15)
GREY = (65, 65, 65)
GREEN = (30, 130, 50)
RED = (220, 20, 30)
BLUE = (20, 100, 240)
GLASS = (120, 210, 240)
YELLOW = (255, 230, 50)

font = pygame.font.SysFont("Arial", 30, bold=True)

# CAR DRAWING FUNCTION
def draw_car(rect, color, player_car=False):

    x, y = rect.x, rect.y

    # Wheels
    pygame.draw.rect(screen, BLACK, (x-5, y+17, 12, 25), border_radius=4)
    pygame.draw.rect(screen, BLACK, (x+43, y+17, 12, 25), border_radius=4)

    pygame.draw.rect(screen, BLACK, (x-5, y+60, 12, 25), border_radius=4)
    pygame.draw.rect(screen, BLACK, (x+43, y+60, 12, 25), border_radius=4)

    # Main car body
    pygame.draw.rect(screen, color, (x, y, 50, 90), border_radius=12)

    # Roof
    pygame.draw.rect(screen, color, (x+7, y+20, 36, 50), border_radius=8)

    # Windows
    pygame.draw.polygon(
        screen, GLASS,
        [(x+10,y+25), (x+40,y+25),
         (x+40,y+43), (x+10,y+43)]
    )

    pygame.draw.polygon(
        screen, GLASS,
        [(x+10,y+48), (x+40,y+48),
         (x+40,y+65), (x+10,y+65)]
    )

    # Headlights and tail lights
    if player_car:
        pygame.draw.rect(screen, YELLOW, (x+5,y+3,10,7), border_radius=3)
        pygame.draw.rect(screen, YELLOW, (x+35,y+3,10,7), border_radius=3)
        pygame.draw.rect(screen, RED, (x+5,y+80,10,6))
        pygame.draw.rect(screen, RED, (x+35,y+80,10,6))
    else:
        pygame.draw.rect(screen, YELLOW, (x+5,y+80,10,6))
        pygame.draw.rect(screen, YELLOW, (x+35,y+80,10,6))
        pygame.draw.rect(screen, RED, (x+5,y+3,10,7))
        pygame.draw.rect(screen, RED, (x+35,y+3,10,7))


# PLAYER AND ENEMY
player = pygame.Rect(220, 550, 50, 90)
enemy = pygame.Rect(145, -100, 50, 90)

score = 0
speed = 5
line_y = 0
game_over = False
muted = False

# START ENGINE SOUND
if engine_sound:
    engine_sound.play(-1)

running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r and game_over:
                player.x = 220
                enemy.y = -100
                score = 0
                speed = 5
                game_over = False

                if engine_sound and not muted:
                    engine_sound.play(-1)

            if event.key == pygame.K_m:
                muted = not muted

                if engine_sound:
                    if muted:
                        engine_sound.stop()
                    elif not game_over:
                        engine_sound.play(-1)

    if not game_over:

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and player.left > 105:
            player.x -= 6

        if keys[pygame.K_RIGHT] and player.right < 395:
            player.x += 6

        # Enemy movement
        enemy.y += speed

        if enemy.y > HEIGHT:

            enemy.y = -100
            enemy.x = random.choice([145, 225, 305])

            score += 1
            speed += 0.3

        # Collision
        if player.colliderect(enemy):

            game_over = True

            if engine_sound:
                engine_sound.stop()

            if crash_sound and not muted:
                crash_sound.play()

    # BACKGROUND
    screen.fill(GREEN)

    # ROAD
    pygame.draw.rect(screen, GREY, (100, 0, 300, HEIGHT))

    # ROAD BOUNDARIES
    pygame.draw.line(screen, WHITE, (100,0), (100,HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (400,0), (400,HEIGHT), 5)

    # ROAD DIVIDER
    line_y += speed

    if line_y >= 80:
        line_y = 0

    for y in range(-80, HEIGHT, 160):
        pygame.draw.rect(
            screen, YELLOW,
            (247, y + int(line_y), 6, 80)
        )

    # DRAW CARS
    draw_car(player, RED, True)
    draw_car(enemy, BLUE)

    # SCORE
    score_text = font.render(
        f"Score: {score}", True, WHITE
    )

    screen.blit(score_text, (15, 15))

    # SPEED
    speed_text = font.render(
        f"Speed: {int(speed)}", True, WHITE
    )

    screen.blit(speed_text, (15, 50))

    # MUTE STATUS
    mute_text = font.render(
        "Muted" if muted else "Sound ON", True, WHITE
    )

    screen.blit(mute_text, (350, 15))

    # GAME OVER
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        message = font.render("GAME OVER!", True, RED)
        restart = font.render("Press R to Restart", True, WHITE)

        screen.blit(message, (150, 300))
        screen.blit(restart, (110, 360))

    pygame.display.update()

pygame.quit()
sys.exit()
