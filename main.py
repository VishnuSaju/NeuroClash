import pygame
from arena import Arena
from fighter import Fighter
pygame.init()
WIDTH = 1000
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
arena = Arena(40, 100, 920, 560)
debug = Fighter(5.5, 5.5)                              # start in the courtyard
font = pygame.font.Font(None, 26)
pygame.display.set_caption("AI Fighter Arena")
clock = pygame.time.Clock()                            # Game clock
running = True
while running:
    # Seconds since the last frame (capped so a lag spike cannot skip walls)
    dt = min(clock.tick(60) / 1000, 0.05)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            debug.reset()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            debug.jump()
    keys = pygame.key.get_pressed()
    debug.move(keys[pygame.K_d] - keys[pygame.K_a],    # east / west
               keys[pygame.K_s] - keys[pygame.K_w],    # south / north
               dt)
    debug.update(dt)                                    # gravity
    screen.fill((20, 25, 35))
    arena.draw(screen, debug)
    state = "ground" if debug.grounded else "air"
    lines = [
        "WASD move   SPACE jump   R reset",
        f"x={debug.x:.2f}  y={debug.y:.2f}  z={debug.z:+.2f}  vz={debug.vz:+.1f}  {state}",
        f"HP {debug.health.points}   last fall {debug.last_fall:.2f} floors, damage {debug.last_damage}",
    ]
    for i, line in enumerate(lines):
        screen.blit(font.render(line, True, (230, 230, 240)), (40, 12 + i * 22))
    pygame.display.flip()
pygame.quit()