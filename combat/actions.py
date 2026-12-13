"""What a controller (keyboard or AI) may ask a fighter to do in one tick."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    move_x: float = 0.0     # -1 west .. +1 east
    move_y: float = 0.0     # -1 north .. +1 south
    jump: bool = False

    def __post_init__(self):
        if not (math.isfinite(self.move_x) and math.isfinite(self.move_y)):
            raise ValueError("movement must be finite")
