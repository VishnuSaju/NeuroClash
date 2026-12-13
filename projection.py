"""The only place where world coordinates become screen pixels."""

# Where one step along each world axis goes on screen (in tiles).
AXIS_X = (1.0, -0.18)   # east: right and slightly up
AXIS_Y = (0.48, 0.62)   # south (towards you): down and to the right
FLOOR = 1.3             # screen height of one floor


class Projection:
    def __init__(self, viewport, cols, rows, z_min, z_max):
        """Pick a tile size and origin so the whole level fits the viewport."""
        self.scale, self.ox, self.oy = 1, 0, 0
        corners = [self.project(x, y, z)
                   for x in (0, cols) for y in (0, rows) for z in (z_min, z_max)]
        xs, ys = zip(*corners)
        self.scale = min(viewport.width / (max(xs) - min(xs)),
                         viewport.height / (max(ys) - min(ys)))
        self.ox = viewport.centerx - (max(xs) + min(xs)) / 2 * self.scale
        self.oy = viewport.centery - (max(ys) + min(ys)) / 2 * self.scale

    def project(self, x, y, z=0):
        """World (x, y, z) -> screen (sx, sy)."""
        sx = x * AXIS_X[0] + y * AXIS_Y[0]
        sy = x * AXIS_X[1] + y * AXIS_Y[1] - z * FLOOR
        return self.ox + sx * self.scale, self.oy + sy * self.scale

    @staticmethod
    def depth(x, y):
        """Bigger = nearer the camera = draw later. South and west are near."""
        return y - x * AXIS_Y[0]
