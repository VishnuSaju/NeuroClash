"""A fighter's physics body (no health, no drawing). x, y = position on the map; z = height of the feet in floors.
Walking changes x and y (move). Gravity and jumping change z (update)."""
import math

import level

SPEED = 4.0         # tiles per second
RADIUS = 0.25       # half the width of the square the feet cover
MAX_STEP = 0.25     # biggest height difference you can walk up or down
BODY = 1.0          # how tall the fighter is, in floors
GRAVITY = 22.0      # floors per second, per second
JUMP_HEIGHT = 1.5   # floors
JUMP_SPEED = math.sqrt(2 * GRAVITY * JUMP_HEIGHT)  # speed that reaches it


def footprint(x, y):
    """The four corners of the fighter's feet."""
    return [(x + dx, y + dy) for dx in (-RADIUS, RADIUS)
            for dy in (-RADIUS, RADIUS)]


def terrain(x, y):
    """Ground height at one point. Lava and off-map are far below."""
    z = level.height_at(x, y)
    return level.BASE_Z if z is None else z


def props_under(x, y):
    """Walls, pillars and beams that overlap the feet, seen from above."""
    return [p for p in level.PROPS
            if x + RADIUS > p[0] and x - RADIUS < p[2]
            and y + RADIUS > p[1] and y - RADIUS < p[3]]


def blocked(x, y, z):
    """SIDEWAYS test: would something solid be in the way at height z?"""
    if any(terrain(cx, cy) > z + MAX_STEP for cx, cy in footprint(x, y)):
        return True  # a cliff or platform side
    return any(top > z + MAX_STEP and bottom < z + BODY
               for _, _, _, _, bottom, top in props_under(x, y))


def ground_at(x, y, z):
    """DOWNWARD test: the highest surface the feet could rest on."""
    tops = [terrain(cx, cy) for cx, cy in footprint(x, y)]
    tops += [p[5] for p in props_under(x, y)]
    highest = max((t for t in tops if t <= z + MAX_STEP), default=level.BASE_Z)
    centre = terrain(x, y)
    # on a slope use the height under the middle, so stairs stay smooth
    if centre <= highest <= centre + MAX_STEP:
        return centre
    return highest


class Fighter:
    def __init__(self, x, y):
        self.start = (x, y)
        self.reset()

    def reset(self):
        self._place(*self.start, level.height_at(*self.start))

    def _place(self, x, y, z):
        """Stand still on solid ground at (x, y, z)."""
        self.x, self.y, self.z = x, y, z
        self.vz = 0.0            # vertical speed: + is up
        self.grounded = True
        self.peak = z            # highest point of the current flight
        self.safe = (x, y, z)    # where to return to after lava

    # ---- horizontal ----
    def move(self, dx, dy, dt):
        """dx, dy = wanted direction (-1, 0 or 1); dt = seconds passed."""
        length = math.hypot(dx, dy)
        if length == 0:
            return
        step = SPEED * dt / length  # diagonals are not faster
        # one axis at a time, so you slide along walls instead of sticking
        self._try(self.x + dx * step, self.y)
        self._try(self.x, self.y + dy * step)

    def step(self, ux, uy, dt):
        """Walk along a direction that is already unit length or shorter."""
        if ux or uy:
            self._try(self.x + ux * SPEED * dt, self.y + uy * SPEED * dt)

    def nudge(self, dx, dy):
        """Be pushed; walls and edges still apply."""
        self._try(self.x + dx, self.y)
        self._try(self.x, self.y + dy)

    def _try(self, x, y):
        if blocked(x, y, self.z):
            return
        self.x, self.y = x, y
        if self.grounded:
            ground = ground_at(x, y, self.z)
            if self.z - ground <= MAX_STEP and ground > level.BASE_Z:
                self.z = ground          # follow floor or stairs
            else:
                self.grounded = False    # walked off an edge
                self.peak = self.z

    # ---- vertical ----
    def jump(self):
        if self.grounded:
            self.vz = JUMP_SPEED
            self.grounded = False
            self.peak = self.z

    def update(self, dt):
        """Apply gravity. Returns None, ("fall", floors) on landing or
        ("lava", floors). It never changes health itself."""
        if self.grounded:
            corners_ok = all(abs(terrain(cx, cy) - self.z) <= MAX_STEP
                             for cx, cy in footprint(self.x, self.y))
            if corners_ok:
                self.safe = (self.x, self.y, self.z)
            return

        ground = ground_at(self.x, self.y, self.z)  # look BEFORE moving down
        new_z = self.z + self.vz * dt - 0.5 * GRAVITY * dt * dt
        self.vz -= GRAVITY * dt

        if new_z > self.z:  # rising: does the head hit the underside of something?
            for prop in props_under(self.x, self.y):
                bottom = prop[4]
                if self.z + BODY <= bottom + 1e-6 < new_z + BODY:
                    new_z, self.vz = bottom - BODY, 0.0
        self.z = new_z
        self.peak = max(self.peak, self.z)

        if self.vz <= 0 and self.z <= ground:
            if ground <= level.BASE_Z:
                return self._hit_lava()
            return self._land(ground)

    def _land(self, ground):
        self.z, self.vz, self.grounded = ground, 0.0, True
        return "fall", self.peak - ground

    def _hit_lava(self):
        distance = self.peak - level.BASE_Z
        self._place(*self.safe)
        return "lava", distance
