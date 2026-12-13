import os
import subprocess
import sys
import unittest

import level
from combat import body_collision, config
from combat.actions import Action
from combat.damage_events import DamageEvent, DamageType
from combat.match import Match, SPAWNS
from combat.states import Condition, Motion
ROOT = os.path.dirname(os.path.abspath(__file__))


def hit(target, amount, attacker=None):
    return DamageEvent(target, amount, DamageType.PHYSICAL, "test", attacker)


def place(match, name, x, y):   
    match.fighters[name].body._place(x, y, level.height_at(x, y))


def run(match, ticks, master=Action(), warrior=Action()):
    for _ in range(ticks):
        match.step({"MASTER": master, "WARRIOR": warrior})


class Resources(unittest.TestCase):
    def test_start_values(self):
        for f in Match().fighters.values():
            self.assertEqual((f.health.current, f.stamina.current), (100, 100))

    def test_bounds(self):
        f = Match().fighters["MASTER"]
        self.assertEqual(f.health.restore(50), 0)
        self.assertEqual(f.health.remove(500), 100)
        self.assertEqual(f.health.current, 0)
        self.assertFalse(f.stamina.spend(101))
        self.assertEqual(f.stamina.current, 100)
        self.assertTrue(f.stamina.spend(100))
        self.assertFalse(f.stamina.spend(1))
        f.stamina.restore(1000)
        self.assertEqual(f.stamina.current, 100)

    def test_bad_amounts_rejected(self):
        bar = Match().fighters["MASTER"].health
        for bad in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                bar.remove(bad)

    def test_regeneration_interface(self):
        m = Match()
        bar = m.fighters["MASTER"].stamina
        run(m, 60)
        bar.spend(50)
        bar.regen_per_second = 6     # test value only
        run(m, 60)
        self.assertAlmostEqual(bar.current, 56)


class Damage(unittest.TestCase):
    def test_source_is_recorded(self):
        m = Match()
        m.queue_damage(hit("WARRIOR", 7, "MASTER"))
        record, = m.step().damage
        self.assertEqual((record.event.attacker, record.event.cause, record.dealt),
                         ("MASTER", "test", 7))

    def test_simultaneous_defeat_is_a_draw(self):
        for order in (("MASTER", "WARRIOR"), ("WARRIOR", "MASTER")):
            m = Match()
            for name in order:
                m.queue_damage(hit(name, 100))
            result = m.step()
            self.assertTrue(result.over)
            self.assertIsNone(result.winner)

    def test_overkill_shares_add_up(self):
        m = Match()
        m.queue_damage(hit("WARRIOR", 90, "MASTER"))
        m.queue_damage(hit("WARRIOR", 30))
        self.assertEqual([r.dealt for r in m.step().damage], [75, 25])
        self.assertEqual(m.fighters["WARRIOR"].health.current, 0)

    def test_defeat_ends_battle_without_reset(self):
        m = Match()
        m.queue_damage(hit("MASTER", 100))
        self.assertEqual(m.step().winner, "WARRIOR")
        self.assertEqual(m.fighters["MASTER"].condition, Condition.DEFEATED)
        x = m.fighters["WARRIOR"].body.x
        run(m, 30, warrior=Action(move_x=1))
        self.assertEqual((m.tick, m.fighters["WARRIOR"].body.x), (1, x))
        self.assertEqual(m.fighters["MASTER"].health.current, 0)


class Movement(unittest.TestCase):
    def test_jump_height_and_landing(self):
        m = Match()
        body = m.fighters["WARRIOR"].body
        m.step({"WARRIOR": Action(jump=True)})
        self.assertEqual(m.fighters["WARRIOR"].motion, Motion.JUMPING)
        top = 0
        while not body.grounded:
            m.step()
            top = max(top, body.z)
        self.assertAlmostEqual(top, 1.5, delta=0.01)
        self.assertEqual(body.z, 0)

    def test_stairs_up_and_down(self):
        m = Match()
        body = m.fighters["WARRIOR"].body
        place(m, "WARRIOR", 8.0, 4.5)
        run(m, 60, warrior=Action(move_x=1))
        self.assertEqual(body.z, 1)
        run(m, 60, warrior=Action(move_x=-1))
        self.assertEqual(body.z, 0)
        self.assertTrue(body.grounded)

    def test_fall_and_lava_use_the_damage_path(self):
        m = Match()
        place(m, "WARRIOR", 5.5, 10.0)
        causes = []
        m.step({"WARRIOR": Action(0, 1, True)})
        for t in range(150):
            move = Action(0, 1) if t < 30 else Action()
            causes += [r.event.cause for r in m.step({"WARRIOR": move}).damage]
        self.assertEqual(causes, ["fall"])
        place(m, "WARRIOR", 17.4, 8.5)
        for t in range(150):
            move = Action(1, 0) if t < 24 else Action()
            causes += [r.event.cause for r in m.step({"WARRIOR": move}).damage]
        self.assertEqual(causes, ["fall", "lava"])


class Bodies(unittest.TestCase):
    def facing(self):
        m = Match()
        place(m, "MASTER", 3.5, 7.5)
        place(m, "WARRIOR", 6.5, 7.5)
        return m, m.fighters["MASTER"].body, m.fighters["WARRIOR"].body

    def test_head_on_is_blocked_and_fair(self):
        m, a, b = self.facing()
        run(m, 120, Action(1, 0), Action(-1, 0))
        self.assertFalse(body_collision.overlapping(a, b))
        self.assertAlmostEqual(a.x - 3.5, 6.5 - b.x)
        self.assertLess(b.x - a.x, 0.65)

    def test_standing_fighter_is_not_shoved(self):
        m, a, b = self.facing()
        run(m, 120, Action(1, 0))
        self.assertEqual(b.x, 6.5)
        self.assertLess(a.x, 6.0 + 1e-9)

    def test_dropping_on_a_head_separates(self):
        m, a, b = self.facing()
        a._place(6.3, 7.5, 0)
        a.z, a.grounded = 1.4, False
        run(m, 90)
        self.assertFalse(body_collision.overlapping(a, b))


class Fairness(unittest.TestCase):
    def test_names_do_not_matter(self):
        """Swap spawns AND inputs: the result must be the exact mirror."""
        one, two = Match(False), Match(True)
        script = [(Action(-1, 1), Action(1, -1)), (Action(0, 1, True), Action(1, 0)),
                  (Action(-1, 0), Action(0, -1, True))]
        for t in range(600):
            a, b = script[(t // 90) % 3]
            one.step({"MASTER": a, "WARRIOR": b})
            two.step({"MASTER": b, "WARRIOR": a})
            for x, y in (("MASTER", "WARRIOR"), ("WARRIOR", "MASTER")):
                p, q = one.fighters[x].body, two.fighters[y].body
                self.assertEqual((p.x, p.y, p.z), (q.x, q.y, q.z), f"tick {t}")

    def test_spawns_swap(self):
        a, b = Match(True).fighters.values()
        self.assertEqual((a.body.start, b.body.start), (SPAWNS[1], SPAWNS[0]))


class Timing(unittest.TestCase):
    def test_parry_lead_is_whole_ticks(self):
        self.assertEqual(config.PARRY_LEAD_TICKS / config.TICK_RATE, 0.1)

    def test_runs_without_pygame(self):
        code = ("import sys\nfrom combat.match import Match\nm = Match()\n"
                "[m.step() for _ in range(1000)]\n"
                "assert 'pygame' not in sys.modules")
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)


if __name__ == "__main__":
    unittest.main()
