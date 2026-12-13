"""What a fighter is doing. Three separate questions, because a fighter can
jump AND attack at the same time (a jump-stab)."""
from enum import Enum, auto


class Motion(Enum):
    IDLE = auto()
    MOVING = auto()
    JUMPING = auto()
    FALLING = auto()


class Activity(Enum):       # filled in by later stages
    NONE = auto()
    ATTACKING = auto()
    BLOCKING = auto()
    PARRYING = auto()
    CASTING = auto()


class Condition(Enum):
    NORMAL = auto()
    STUNNED = auto()        # paralysis: a later stage
    DEFEATED = auto()
