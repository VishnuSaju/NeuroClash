"""One competitor: a physics body plus its combat resources and states."""
from combat import config
from combat.resources import Resource
from combat.states import Activity, Condition, Motion
from fighter import Fighter


class Combatant:
    def __init__(self, name, spawn):
        self.name = name
        self.body = Fighter(*spawn)
        self.health = Resource(config.MAX_HEALTH)
        self.stamina = Resource(config.MAX_STAMINA, config.STAMINA_REGEN)
        self.motion = Motion.IDLE
        self.activity = Activity.NONE
        self.condition = Condition.NORMAL

    @property
    def defeated(self):
        return self.health.empty

    def update_state(self, walked):
        if not self.body.grounded:
            self.motion = Motion.JUMPING if self.body.vz > 0 else Motion.FALLING
        else:
            self.motion = Motion.MOVING if walked else Motion.IDLE
        if self.defeated:
            self.condition = Condition.DEFEATED
