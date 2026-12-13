"""Health and stamina bars."""
import pygame

from arena import COLORS


def draw_hud(screen, font, match):
    for i, fighter in enumerate(match.fighters.values()):
        x = 40 + i * 600
        title = f"{fighter.name}   {fighter.motion.name.lower()}"
        screen.blit(font.render(title, True, COLORS[fighter.name]), (x, 10))
        for j, (label, bar, color) in enumerate((
                ("HP", fighter.health, (200, 70, 70)),
                ("STA", fighter.stamina, (90, 180, 90)))):
            y = 34 + j * 20
            screen.blit(font.render(label, True, (230, 230, 240)), (x, y))
            pygame.draw.rect(screen, (60, 60, 75), (x + 45, y + 2, 200, 13))
            pygame.draw.rect(screen, color,
                             (x + 45, y + 2, 200 * bar.current / bar.maximum, 13))
            number = f"{bar.current:.0f}"
            screen.blit(font.render(number, True, (230, 230, 240)), (x + 252, y))
    help_text = ("MASTER: WASD + Space    WARRIOR: arrows + Enter    "
                 "R new battle    T swap spawns")
    if match.over:
        help_text = (f"{match.winner} WINS" if match.winner else "DRAW") + \
            "  -  press R for a new battle"
    text = font.render(help_text, True, (255, 235, 190))
    screen.blit(text, text.get_rect(midbottom=(500, 694)))
