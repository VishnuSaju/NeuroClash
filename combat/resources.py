"""A bar that stays between 0 and its maximum: health, stamina, later MP."""
import math


def _check(amount):
    """A negative 'damage' would heal, so refuse bad numbers loudly."""
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(f"amount must be a number >= 0, got {amount}")


class Resource:
    def __init__(self, maximum, regen_per_second=0.0):
        self.maximum = float(maximum)
        self.current = self.maximum
        self.regen_per_second = regen_per_second

    @property
    def empty(self):
        return self.current == 0.0

    def remove(self, amount):
        """Take up to 'amount' (damage). Returns what was really removed."""
        _check(amount)
        removed = min(amount, self.current)
        self.current -= removed
        if self.current < 1e-9:  # no invisible slivers from fractions
            self.current = 0.0
        return removed

    def spend(self, amount):
        """Pay a cost in full or not at all (attacks). True if paid."""
        _check(amount)
        if amount > self.current:
            return False
        self.remove(amount)
        return True

    def restore(self, amount):
        _check(amount)
        added = min(amount, self.maximum - self.current)
        self.current += added
        return added

    def regenerate(self, dt):
        self.restore(self.regen_per_second * dt)
