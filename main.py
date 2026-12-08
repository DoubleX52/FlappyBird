from pygame import *
from settings import *
from random import randint

init()

screen = display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = time.Clock()

player_rect = Rect(150, WINDOW_WIDTH / 2 - PLAYER_SIZE, PLAYER_SIZE, PLAYER_SIZE)

def generate_tubes(count):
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

while True:
    for e in event.get():
        if e.type == QUIT:
            quit()

    velocity_y = 0
    player_rect.y += GRAVITY
    keys = key.get_pressed()
    if keys[K_SPACE]:
        velocity_y -= JUMP_SPEED

    player_rect.y += velocity_y
    
    screen.fill(BACKGROUND_COLOR)
    draw.rect(screen, PLAYER_COLOR, player_rect)
    display.update()
    clock.tick(FPS)