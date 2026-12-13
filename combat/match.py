"""Runs a battle, one fixed tick at a time. No Pygame anywhere."""
from dataclasses import dataclass

import damage
import level
from combat import body_collision, config
from combat.actions import Action
from combat.combatant import Combatant
from combat.damage_events import DamageEvent, DamageType, apply_damage

NAMES = ("MASTER", "WARRIOR")
SPAWNS = (level.find("M"), (3.5, 8.5))  # terrace, courtyard


@dataclass(frozen=True)
class StepResult:
    tick: int
    damage: tuple           # DamageRecords from this tick
    over: bool
    winner: str | None      # None while running, or for a draw


class Match:
    def __init__(self, swap_spawns=False):
        """For evaluation, alternate swap_spawns from battle to battle."""
        spawns = SPAWNS[::-1] if swap_spawns else SPAWNS
        self.fighters = {n: Combatant(n, s) for n, s in zip(NAMES, spawns)}
        self.tick = 0
        self.over = False
        self.winner = None
        self.pending = []   # damage waiting for the end of this tick

    def queue_damage(self, event):
        """How every future attack, spell and summon deals damage."""
        if event.target not in self.fighters:
            raise ValueError(f"unknown target {event.target}")
        self.pending.append(event)

    def step(self, actions=None):
        """actions: {name: Action}. A missing fighter does nothing."""
        if self.over:
            return StepResult(self.tick, (), True, self.winner)
        actions = actions or {}
        dt = config.DT
        self.tick += 1
        a, b = (self.fighters[n] for n in NAMES)
        chosen = [actions.get(f.name, Action()) for f in (a, b)]

        for f, action in zip((a, b), chosen):
            if action.jump:
                f.body.jump()
        start = [(f.body.x, f.body.y) for f in (a, b)]
        body_collision.walk_together(
            a.body, b.body, *[(c.move_x, c.move_y) for c in chosen], dt)
        walked = [(f.body.x, f.body.y) != s for f, s in zip((a, b), start)]

        for f in (a, b):
            self._environment(f, f.body.update(dt))
        body_collision.separate(a.body, b.body, dt)

        records = apply_damage(self.pending, self.fighters)
        self.pending = []
        for f, moved in zip((a, b), walked):
            f.stamina.regenerate(dt)
            f.update_state(moved)
        self._check_defeat()
        return StepResult(self.tick, tuple(records), self.over, self.winner)

    def _environment(self, fighter, report):
        """Turn a fall or lava report from the physics into damage."""
        if report is None:
            return
        cause, distance = report
        amount = (damage.LAVA_DAMAGE if cause == "lava"
                  else damage.fall_damage(distance))
        if amount > 0:
            self.queue_damage(DamageEvent(
                fighter.name, amount, DamageType.ENVIRONMENTAL, cause))

    def _check_defeat(self):
        standing = [f.name for f in self.fighters.values() if not f.defeated]
        if len(standing) < 2:
            self.over = True
            self.winner = standing[0] if standing else None
