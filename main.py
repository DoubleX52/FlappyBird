
from pygame import *
from settings import *
from random import randint

import sounddevice as sd
import numpy as np

# Налаштування мікрофона
sr = 16000
block = 256
mic_level = 0.0

def audio_cb(indata, frames, time, status):
    global mic_level

    if status:
        return

    rms = float(np.sqrt(np.mean(indata ** 2)))
    mic_level = 0.85 * mic_level + 0.15 * rms


THRESH = 0.003 #!!! тут змінювати значення для мікрофона
voice_cooldown = 0

init()

screen = display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = time.Clock()

player_rect = Rect(
    150,
    WINDOW_HEIGHT / 2 - PLAYER_SIZE,
    PLAYER_SIZE,
    PLAYER_SIZE
)

def generate_pipes(count):
    pipes = []
    start_x = WINDOW_WIDTH

    for _ in range(count):
        height = randint(MIN_HEIGHT, MAX_HEIGHT)
        top_pipe = Rect(start_x, 0, PIPE_WIDTH, height)
        bottom_pipe = Rect(
            start_x,
            height + GAP,
            PIPE_WIDTH,
            WINDOW_HEIGHT - height - GAP
        )
        pipes.extend([top_pipe, bottom_pipe])
        start_x += DISTANCE
    return pipes


velocity_y = 0
pipes = generate_pipes(150)
lose = False

with sd.InputStream(
    samplerate=sr,
    channels=1,
    blocksize=block,
    callback=audio_cb
):

    while True:
        for e in event.get():
            if e.type == QUIT:
                quit()
        if not lose:
            # Голосове керування
            if voice_cooldown > 0:
                voice_cooldown -= 1

            if mic_level > THRESH and voice_cooldown == 0:
                velocity_y = -JUMP_SPEED
                voice_cooldown = 12 #!!! Тут змінювати ривки вгору для пташки
            # Керування клавіатурою
            keys = key.get_pressed()
            if keys[K_SPACE]:
                velocity_y = -JUMP_SPEED
            # Гравітація
            velocity_y += GRAVITY
            player_rect.y += velocity_y
            # Рух труб та перевірка зіткнень
            for pipe in pipes:
                pipe.x -= PIPE_SPEED

                if player_rect.colliderect(pipe):
                    lose = True
                    velocity_y = 0
                    break
            # Видалення труб за межами екрана
            for pipe in pipes[:]:
                if pipe.right < 0:
                    pipes.remove(pipe)
            # Генерація нових труб
            if len(pipes) < 8:
                pipes.extend(generate_pipes(150))
            # Перевірка меж екрана
            if player_rect.bottom >= WINDOW_HEIGHT:
                lose = True
                velocity_y = 0
            if player_rect.top <= 0:
                lose = True
                velocity_y = 0

        else:
            # Падіння після програшу
            velocity_y += GRAVITY
            player_rect.y += velocity_y

            # Не дозволяємо гравцю впасти за межі екрана
            if player_rect.bottom >= WINDOW_HEIGHT:
                player_rect.bottom = WINDOW_HEIGHT
                velocity_y = 0

        # Малювання
        screen.fill(BACKGROUND_COLOR)
        draw.rect(screen, PLAYER_COLOR, player_rect)
        for pipe in pipes:
            draw.rect(screen, PIPE_COLOR, pipe)
        display.update()
        clock.tick(FPS)
