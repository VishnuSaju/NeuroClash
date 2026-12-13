"""Turns the keyboard into Actions. An AI will produce the same objects."""
import pygame

from combat.actions import Action

KEYS = {  # name: (west, east, north, south, jump)
    "MASTER": (pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s, pygame.K_SPACE),
    "WARRIOR": (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                pygame.K_RETURN),
}


def read_actions(held, jumps):
    """held: pygame key state; jumps: names that pressed jump since last tick."""
    return {name: Action(held[east] - held[west], held[south] - held[north],
                         name in jumps)
            for name, (west, east, north, south, _) in KEYS.items()}
