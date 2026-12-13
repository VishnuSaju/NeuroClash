"""The world: what is where, and how high. No drawing happens here."""

# One character = one tile. Top row is the BACK of the arena.
# 0 courtyard   1 terrace   M MASTER   L lower section   . open lava
# A terrace stairs (rise eastward)     B lower stairs (fall southward)
MAP = [
    "000000000001111111",  # row 0
    "000000000001111M11",
    "000000000001111111",
    "000000000AA1111111",  # rows 3-5: terrace stairs
    "000000000AA1111111",
    "000000000AA1111111",
    "000000000001111111",
    "000000000000000000",  # row 7
    "000000000000000000",
    "00000000000000000.",
    "00000000000000000.",
    "LLLLLLLLLBBB00000.",  # rows 11-12: lower stairs
    "LLLLLLLLLBBBLLLLL.",
    "LLLLLLLLLLLLLLLL..",
]
ROWS, COLS = len(MAP), len(MAP[0])

FLOORS = {"0": 0, "1": 1, "M": 1, "L": -1}
# stairs: low level, high level, axis, first tile on that axis, length
STAIRS = {"A": (0, 1, "x", 9, 2), "B": (-1, 0, "y", 11, 2)}
BASE_Z = -2  # every column reaches down to the lava

# Floor grates (walkable): set of (col, row)
GRATES = {(c, r) for c0, r0 in ((1, 4), (8, 1), (11, 8))
          for c in (c0, c0 + 1) for r in (r0, r0 + 1)}
WALL_GRATE_ROWS = (1, 2)  # barred opening in the terrace's west face

# Solid structures: (x0, y0, x1, y1, bottom, top), each inside ONE tile
PROPS = []


def _wall(col, row, side, floor, height=0.5, thick=0.35):
    """A thin wall along one side (N, S, W or E) of a tile."""
    x0, y0, x1, y1 = col, row, col + 1, row + 1
    if side == "N":
        y1 = row + thick
    elif side == "S":
        y0 = row + 1 - thick
    elif side == "W":
        x1 = col + thick
    else:
        x0 = col + 1 - thick
    PROPS.append((x0, y0, x1, y1, floor, floor + height))


def _pillar(col, row, floor, height=1.6, inset=0.18):
    PROPS.append((col + inset, row + inset, col + 1 - inset,
                  row + 1 - inset, floor, floor + height))


for c in range(11):
    if c not in (2, 3, 4):          # gap for the arch
        _wall(c, 0, "N", 0)
for c in range(11, 18):
    _wall(c, 0, "N", 1)
for r in range(11):
    _wall(0, r, "W", 0)
for r in range(7):
    _wall(17, r, "E", 1)
for c in range(9):
    _wall(c, 10, "S", 0, height=0.3)
for c in range(12, 17):
    _wall(c, 11, "S", 0, height=0.3)

for spot in ((0, 0, 0), (0, 4, 0), (0, 10, 0), (8, 10, 0), (12, 10, 0),
             (11, 0, 1), (17, 0, 1), (11, 6, 1), (17, 6, 1),
             (8, 12, -1), (12, 12, -1)):
    _pillar(*spot)
_pillar(2, 0, 0, height=2.4, inset=0.05)    # arch: two posts...
_pillar(4, 0, 0, height=2.4, inset=0.05)
for c in (2, 3, 4):                          # ...and the beam on top
    PROPS.append((c, 0.05, c + 1, 0.95, 2.4, 2.9))


def height_at(x, y):
    """Ground level at world (x, y), or None if there is no ground.
    Gameplay uses this, never the pixels on screen."""
    if not (0 <= x < COLS and 0 <= y < ROWS):
        return None
    tile = MAP[int(y)][int(x)]
    if tile in FLOORS:
        return FLOORS[tile]
    if tile in STAIRS:
        low, high, axis, start, length = STAIRS[tile]
        if axis == "x":
            return low + (x - start) / length * (high - low)
        return high - (y - start) / length * (high - low)
    return None


def find(symbol):
    """Centre of the first tile marked with symbol."""
    for row, line in enumerate(MAP):
        if symbol in line:
            return line.index(symbol) + 0.5, row + 0.5
