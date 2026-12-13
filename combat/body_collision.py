"""Fighters are solid to each other. Both are always treated the same way."""
import math

from combat import config
from fighter import BODY, RADIUS


def overlapping(a, b):
    return (abs(a.x - b.x) < 2 * RADIUS and abs(a.y - b.y) < 2 * RADIUS
            and abs(a.z - b.z) < BODY)


def _snapshot(body):
    return body.x, body.y, body.z, body.grounded, body.peak


def _restore(body, saved):
    body.x, body.y, body.z, body.grounded, body.peak = saved


def walk_together(a, b, move_a, move_b, dt):
    """Move both one axis at a time, THEN check for a bump. Neither goes first."""
    for axis in (0, 1):
        before_a, before_b = _snapshot(a), _snapshot(b)
        for body, move in ((a, move_a), (b, move_b)):
            length = math.hypot(*move)
            if length:
                part = [0.0, 0.0]
                part[axis] = move[axis] / length
                body.step(part[0], part[1], dt)
        if not overlapping(a, b):
            continue

        def approached(body, old, other_old):
            return (math.dist((body.x, body.y), other_old[:2])
                    < math.dist(old[:2], other_old[:2]) - 1e-12)

        a_in = approached(a, before_a, before_b)
        b_in = approached(b, before_b, before_a)
        if a_in:
            _restore(a, before_a)
        if b_in:
            _restore(b, before_b)


def separate(a, b, dt):
    """If one dropped onto the other, slide both apart by the same amount."""
    if not overlapping(a, b):
        return
    dx, dy = b.x - a.x, b.y - a.y
    length = math.hypot(dx, dy)
    ux, uy = (dx / length, dy / length) if length > 1e-9 else (1.0, 0.0)
    step = config.PUSH_SPEED * dt / 2
    a.nudge(-ux * step, -uy * step)
    b.nudge(ux * step, uy * step)