"""Every combat number in one place."""

# 60 ticks per second: the 0.1 s parry lead is then exactly 6 ticks.
TICK_RATE = 60
DT = 1.0 / TICK_RATE
PARRY_LEAD_TICKS = 6          # used from Stage 4

# Approved base resources, identical for both fighters
MAX_HEALTH = 100.0
MAX_STAMINA = 100.0
STAMINA_REGEN = 0.0           # per second; not designed yet

# Speed at which two overlapping bodies slide apart (physics, not damage)
PUSH_SPEED = 4.0
