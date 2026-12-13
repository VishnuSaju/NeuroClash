"""The ONE path by which anything loses health."""
from dataclasses import dataclass
from enum import Enum, auto


class DamageType(Enum):     # decides which defenses may apply later
    PHYSICAL = auto()
    MAGICAL = auto()
    ENVIRONMENTAL = auto()
    SELF_INFLICTED = auto()


@dataclass(frozen=True)
class DamageEvent:
    target: str                 # who gets hurt
    amount: float
    kind: DamageType
    cause: str                  # "fall", "lava", later "sword", "frog poison"
    attacker: str | None = None  # fighter or summon; None = the world
    unblockable: bool = False
    over_time: bool = False     # poison and curse ticks


@dataclass(frozen=True)
class DamageRecord:
    event: DamageEvent
    dealt: float                # health really removed


def apply_damage(events, fighters):
    """Apply one tick's events TOGETHER. The order of the list never matters,
    so two fighters can defeat each other in the same tick."""
    records = []
    for name, fighter in fighters.items():
        mine = [e for e in events if e.target == name]
        total = sum(e.amount for e in mine)
        if total <= 0:
            continue
        removed = fighter.health.remove(total)
        # on overkill, every source gets its fair share of the credit
        records += [DamageRecord(e, removed * e.amount / total) for e in mine]
    return records
