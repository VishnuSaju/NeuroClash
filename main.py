import pygame
from arena import Arena
from combat import config
from combat.match import Match
from controls import KEYS, read_actions
from hud import draw_hud
pygame.init()
WIDTH = 1000
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
arena = Arena(40, 100, 920, 560)
font = pygame.font.Font(None, 24)
pygame.display.set_caption("AI Fighter Arena")
clock = pygame.time.Clock()                            # Game clock
match, swapped = Match(), False
waiting = 0.0                                          # time not yet simulated
jumps = set()
running = True
while running:
    # The screen may run fast or slow; the battle always advances in fixed ticks
    waiting += min(clock.tick(60) / 1000, 0.1)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                match = Match(swapped)
            if event.key == pygame.K_t:
                swapped = not swapped
                match = Match(swapped)
            jumps |= {name for name, keys in KEYS.items() if event.key == keys[4]}
    while waiting >= config.DT:
        match.step(read_actions(pygame.key.get_pressed(), jumps))
        jumps.clear()                                  # one press = one jump
        waiting -= config.DT
    screen.fill((20, 25, 35))
    arena.draw(screen, {n: f.body for n, f in match.fighters.items()})
    draw_hud(screen, font, match)
    pygame.display.flip()
pygame.quit()
