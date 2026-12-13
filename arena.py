"""Draws the level as solid columns, back to front."""
import pygame

import level
from fighter import BODY, RADIUS, footprint, ground_at
from projection import FLOOR, Projection

TOP = {-1: (66, 60, 80), 0: (94, 86, 112), 1: (128, 116, 148)}  # higher = lighter
STAIR_TOP = (150, 136, 166)
WALL_TOP = (156, 140, 170)
SOUTH_FACE = (58, 48, 72)
WEST_FACE = (38, 31, 50)
EDGE = (24, 18, 32)
LAVA = (120, 35, 30)
GRATE_GLOW = (190, 70, 45)
COLORS = {"MASTER": (230, 180, 70), "WARRIOR": (80, 220, 230)}
STEPS_PER_TILE = 3


class Arena:
    def __init__(self, x, y, width, height):
        self.viewport = pygame.Rect(x, y, width, height)
        self.projection = Projection(self.viewport, level.COLS, level.ROWS,
                                     level.BASE_Z, max(prop[5] for prop in level.PROPS))
        # Painter's algorithm: sort once, farthest tile first.
        self.tiles = sorted(
            ((c, r) for r in range(level.ROWS) for c in range(level.COLS)),
            key=lambda t: Projection.depth(t[0] + 0.5, t[1] + 0.5))
        self.props = {}
        for prop in level.PROPS:
            self.props.setdefault((int(prop[0]), int(prop[1])), []).append(prop)
        # within a tile: lowest first, then farthest first
        for group in self.props.values():
            group.sort(key=lambda b: (b[4], Projection.depth(b[0], b[1])))
        self.font = pygame.font.Font(None, 22)

    def _face(self, screen, color, points):
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, EDGE, points, 1)

    def _box(self, screen, x0, y0, x1, y1, top, color, base=level.BASE_Z):
        """A block from 'base' up to 'top'. Only the two faces
        turned towards the camera (south and west) are drawn."""
        p = self.projection.project
        self._face(screen, SOUTH_FACE, [p(x0, y1, top), p(x1, y1, top),
                                        p(x1, y1, base), p(x0, y1, base)])
        self._face(screen, WEST_FACE, [p(x0, y0, top), p(x0, y1, top),
                                       p(x0, y1, base), p(x0, y0, base)])
        self._face(screen, color, [p(x0, y0, top), p(x1, y0, top),
                                   p(x1, y1, top), p(x0, y1, top)])

    def _stairs(self, screen, col, row, kind):
        """Cut one stair tile into thin blocks of different heights."""
        low, high, axis, start, length = level.STAIRS[kind]
        total = length * STEPS_PER_TILE
        first = ((col if axis == "x" else row) - start) * STEPS_PER_TILE
        order = range(STEPS_PER_TILE)
        if axis == "x":
            order = reversed(order)  # east is farther, so draw it first
        for i in order:
            share = (first + i + 1) / (total + 1) * (high - low)
            a, b = i / STEPS_PER_TILE, (i + 1) / STEPS_PER_TILE
            if axis == "x":
                self._box(screen, col + a, row, col + b, row + 1,
                          low + share, STAIR_TOP)
            else:
                self._box(screen, col, row + a, col + 1, row + b,
                          high - share, STAIR_TOP)

    def _quad(self, screen, color, corners):
        pygame.draw.polygon(screen, color,
                            [self.projection.project(*c) for c in corners])

    def _floor_grate(self, screen, col, row, z):
        self._quad(screen, GRATE_GLOW, [(col, row, z), (col + 1, row, z),
                                        (col + 1, row + 1, z), (col, row + 1, z)])
        p = self.projection.project
        for k in range(5):
            t = k / 4
            pygame.draw.line(screen, EDGE, p(col + t, row, z),
                             p(col + t, row + 1, z), 2)
            pygame.draw.line(screen, EDGE, p(col, row + t, z),
                             p(col + 1, row + t, z), 2)

    def _wall_grate(self, screen, x, row):
        """Barred opening in a face that looks west."""
        self._quad(screen, GRATE_GLOW, [(x, row, .75), (x, row + 1, .75),
                                        (x, row + 1, .1), (x, row, .1)])
        p = self.projection.project
        for k in range(4):
            y = row + k / 3
            pygame.draw.line(screen, EDGE, p(x, y, .75), p(x, y, .1), 3)

    def _shadow(self, screen, x, y, ground, height):
        """A dark spot on the surface below. Smaller the higher you are."""
        sx, sy = self.projection.project(x, y, ground)
        w = self.projection.scale * .7 / (1 + max(0, height) * .5)
        pygame.draw.ellipse(screen, EDGE, (sx - w / 2, sy - w * .22, w, w * .44))

    def _marker(self, screen, x, y, z, label, color):
        """Placeholder fighter. (x, y, z) is where its feet are."""
        sx, sy = self.projection.project(x, y, z)
        s = self.projection.scale
        tall = BODY * FLOOR * s  # drawn as tall as the collision body
        body = pygame.Rect(sx - s * .2, sy - tall, s * .4, tall)
        pygame.draw.rect(screen, color, body, border_radius=6)
        text = self.font.render(label, True, (255, 235, 190))
        screen.blit(text, text.get_rect(midbottom=(sx, body.top - 3)))

    def _prop(self, screen, prop):
        x0, y0, x1, y1, bottom, top = prop
        self._box(screen, x0, y0, x1, y1, top, WALL_TOP, bottom)

    def _fighter(self, screen, name, fighter, tiles):
        x, y, z = fighter.x, fighter.y, fighter.z
        ground = ground_at(x, y, z)
        self._shadow(screen, x, y, ground, z - ground)
        self._marker(screen, x, y, z, name, COLORS[name])
        # redraw structures that are in front (south or west) and not below us
        for tile in tiles:
            for prop in self.props.get(tile, []):
                x0, y0, x1, y1, _, top = prop
                if top > z and (y0 >= y + RADIUS or x1 <= x - RADIUS):
                    self._prop(screen, prop)

    def draw(self, screen, bodies):
        """bodies: {name: physics body}. Farther fighters are drawn first."""
        screen.fill(LAVA, self.viewport.inflate(40, 40))
        behind, front, at_tile = [], [], {}
        order = sorted(bodies.items(), key=lambda item: (
            Projection.depth(item[1].x, item[1].y), item[1].z))
        for name, body in order:
            # draw each fighter right after the LAST tile its feet touch
            under = {(int(x // 1), int(y // 1))
                     for x, y in footprint(body.x, body.y)}
            entry = (name, body, under)
            inside = [t for t in under if t in self.tiles]
            if inside:
                anchor = max(inside, key=self.tiles.index)
                at_tile.setdefault(anchor, []).append(entry)
            elif body.y < 0 or body.x >= level.COLS:
                behind.append(entry)
            else:
                front.append(entry)
        for entry in behind:
            self._fighter(screen, *entry)
        for col, row in self.tiles:
            tile = level.MAP[row][col]
            if tile in level.STAIRS:
                self._stairs(screen, col, row, tile)
            elif tile != ".":
                z = level.FLOORS[tile]
                self._box(screen, col, row, col + 1, row + 1, z, TOP[z])
                if (col, row) in level.GRATES:
                    self._floor_grate(screen, col, row, z)
                if tile == "1" and col == 11 and row in level.WALL_GRATE_ROWS:
                    self._wall_grate(screen, col, row)
            # structures standing on this tile
            for prop in self.props.get((col, row), []):
                self._prop(screen, prop)
            for entry in at_tile.get((col, row), []):
                self._fighter(screen, *entry)
        for entry in front:
            self._fighter(screen, *entry)
