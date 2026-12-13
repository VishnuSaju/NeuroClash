"""Health and damage rules. Physics only REPORTS a fall; the rules live here."""

SAFE_FALL = 1.75        # floors you can fall without harm (a flat jump is 1.5)
DAMAGE_PER_FLOOR = 20   # for every floor beyond the safe distance
LAVA_DAMAGE = 25


def fall_damage(distance):
    return round(max(0, distance - SAFE_FALL) * DAMAGE_PER_FLOOR)


class Health:
    def __init__(self, maximum=100):
        self.maximum = self.points = maximum

    def take(self, amount):
        self.points = max(0, self.points - amount)