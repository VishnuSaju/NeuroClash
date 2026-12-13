# NeuroClash — Complete Combat System Design and Implementation

We are developing **NeuroClash**, a competitive reinforcement-learning environment in which AI agents learn and evolve through combat.

This is NOT intended to be a conventional game. The arena is a simulation environment where AI fighters compete, learn and improve.

I want to build a detailed combat system. Read the entire specification before making any changes. Understand how all the mechanics relate to each other, inspect the existing project, and then help me implement the system incrementally.

**Do not attempt to implement the entire system in one go.**

---

# 1. Existing Project — Preserve What Already Works

The project currently contains:

- `main.py`
- `arena.py`
- `level.py`
- `projection.py`
- `fighter.py`
- `damage.py`

The environment is built using Python and Pygame.

Existing functionality includes:
- Three-quarter top-down/isometric-style arena projection.
- Arena terrain and different floor elevations.
- Stairs connecting different elevations.
- Collision with walls, pillars and terrain.
- Fighter movement using WASD.
- Delta-time-based movement.
- Jumping and falling.
- Gravity and vertical velocity.
- Landing and fall damage.
- Lava damage and respawning at the last safe position.
- Collision between fighters and environmental objects.

Preserve all existing functionality. Do not rewrite working movement or physics systems unnecessarily.

Inspect the existing code before proposing changes.

---

# 2. Combat Philosophy

The combat system should allow fighters to behave dynamically rather than relying on a small collection of fixed attack animations.

The most important requirement is **freedom of movement and attack choice**.

Both fighters must use the same combat mechanics and rules. Neither fighter should receive unfair advantages through different base stats or abilities.

The difference between the agents should come from their learned behaviour and decision-making.

---

# 3. Sword Combat — Free-Form Attacks

Sword attacks should not be restricted to predefined attack buttons or a few fixed animations.

A fighter should be able to swing its sword in different directions and trajectories, including:

- Left to right.
- Right to left.
- Upward swings.
- Downward swings.
- Sideways slashes.
- Rotating the sword.
- Jumping and stabbing.
- Other possible sword movements.

The sword should have its own movement and interact with the environment and opposing fighter.

The system should support different sword positions, angles and movement trajectories.

Hit detection should consider the actual sword movement and contact rather than simply checking whether an attack button was pressed.

Do not reduce this system to a few predefined attack types.

The implementation should be designed so an AI agent can learn to control sword movement.

---

# 4. Fist and Leg Combat

Fighters should also be able to fight without relying exclusively on their swords.

Include:
- Fist attacks.
- Leg kicks.

These should be integrated into the same combat system.

Do not invent individual attack damage values or stamina costs yet.

---

# 5. Health and Damage

Every fighter needs a health system.

Health should be affected by:
- Sword attacks.
- Fist attacks.
- Leg attacks.
- Magical attacks.
- Summon attacks.
- Environmental hazards.
- Special abilities.

I want you to help design sensible damage values and health mechanics later.

Do not randomly assign damage values before discussing them with me.

The system should support:
- Health tracking.
- Damage application.
- Death/defeat detection.
- Damage from multiple sources.
- Temporary effects that influence health.

Keep the system modular so that attacks do not independently implement incompatible health logic.

---

# 6. Stamina

Fighters need a stamina system.

Stamina should be integrated with physical combat and defensive actions.

I want you to help design:
- Maximum stamina.
- Stamina consumption.
- Stamina regeneration.
- How stamina interacts with movement and attacks.

However, do not finalize arbitrary values or costs without discussing them with me.

---

# 7. Defense

There are two primary defensive mechanics.

## Blocking

- A fighter can hold block.
- Blocking reduces incoming physical damage by 20%.
- Magical attacks cannot be blocked.
- Certain special attacks are also unblockable.

## Parrying

Parrying is a precisely timed defensive action.

- The fighter must perform the parry exactly 0.1 seconds before the attack hits.
- A successful parry completely negates the incoming damage.
- Parrying costs 5% of the fighter's stamina.
- Magical attacks cannot be parried.
- Special attacks that are unblockable cannot be parried either.

The distinction between blocking and parrying must be preserved.

Do not silently change the timing requirement or introduce additional defensive mechanics without discussing them.

---

# 8. Magic System

Fighters have a separate MP bar.

MP regenerates according to their magic mastery.

Magic mastery ranges from 0 to 100.

The regeneration progression is:

| Magic mastery | MP regeneration |
|---|---|
| 0–5 | 1 MP every 5 seconds |
| 6–10 | 1 MP every 4 seconds |
| 11–25 | 1 MP every 3 seconds |

Continue the progression sensibly for higher mastery levels, up to 100.

The regeneration system should be configurable and should not require hardcoding separate logic throughout the project.

## Magical sword attacks

Fighters can use magic through their swords.

- A magical sword slash consumes MP.
- It has a range of a few metres.
- It can slash downward and deal damage if it hits the opponent.

## Independent magical abilities

Fighters can also cast magical moves independently of sword attacks.

- These attacks can have medium-to-long range.
- They require casting time.
- Casting time should be balanced.

## Summoning magic

There is a summoning system with different summon choices.

The full summoning rules and summon types are specified below.

Do not invent an additional catalogue of spells. Implement the abilities described here first.

---

# 9. Blood Thrill — Demonic Argo

There is a special ability called **Blood Thrill**.

Requirements:
- Magic mastery must be above 90.
- Maximum magic mastery is 100.

When activated:
- The fighter stabs its own sword into itself.
- The fighter receives damage.
- The fighter gains a temporary power called **Demonic Argo**.

Demonic Argo lasts 30 seconds.

During these 30 seconds, it boosts everything about the fighter.

The exact numerical boosts and effects still need to be designed together. Do not invent final values.

## Wrath of Demons

While Demonic Argo is active, the fighter can use a special projectile called **Wrath of Demons**.

Appearance:
- A small black-flame projectile.

Effects:
- Deals damage to the target.
- Applies a curse/life-leech effect lasting 5 seconds.
- The caster gains 5 HP per second.
- The target loses 2.5 HP per second.
- The remaining 2.5 HP per second is sacrificed and is not transferred to the caster.

The effect must last exactly 5 seconds.

Do not change these values.

---

# 10. Summoning System

A fighter can have only one active summon at a time.

After summoning, the fighter must wait 60 seconds before summoning again.

## Chain Summon

Chain summoning reduces the summoner's current health by 10%.

This health reduction can stack with the Dragon's health sacrifice.

Do not assume a different calculation order for these costs. Ask me if implementation requires deciding the order.

## Evil Summon — Rare Event

There is a 2% chance that an evil summon appears instead of the intended summon.

The evil summon:
- Attacks the summoner's own summons.
- If it wins against them, it attacks the summoner instead of the opponent.

Do not invent additional abilities or statistics for the evil summon.

## Summon Types

### A. Frogs

- Summons five frogs.
- Frogs can attack using poison.
- Frogs can tackle opponents.

### B. Snake

- Uses poison attacks.
- Uses fire attacks.
- Can bite opponents.

### C. Knight

A high-level summon.

- Uses melee sword attacks only.
- Cannot use magic.

### D. Magic Knight

- Uses sword attacks.
- Can use sword magic.

### E. Dragon

The strongest summon.

Properties:
- Stays active for only 4 seconds.
- Has high health.
- Requires a sacrifice of 40% of the summoner's health, regardless of the remaining duration or outcome.
- The 40% health sacrifice can stack with the 10% Chain Summon reduction.
- Paralyzes the summoner for 1 second.
- Can use high-damage dragon breath.
- Can use dragon claw attacks.
- Its attacks have delays of only 1–2 seconds.

Do not change the summon duration, health sacrifice or paralysis duration.

Do not invent the summon damage values or statistics yet.

---

# 11. Temporary Effects and Status Effects

The combat system must be capable of supporting temporary effects.

At minimum, it must support the effects already specified:

- Poison.
- Curse/life-leech.
- Paralysis.
- Temporary power boosts from Demonic Argo.

Effects should have their own duration and update logic.

Avoid duplicating status-effect logic in every attack implementation.

---

# 12. AI and Reinforcement Learning Compatibility

This is one of the most important architectural requirements.

NeuroClash is ultimately intended to train competing AI agents.

The combat system must be designed with AI control in mind.

The agents should eventually be able to:
- Move freely.
- Control sword movement.
- Choose attack trajectories.
- Use fists and kicks.
- Block and parry.
- Manage stamina.
- Manage MP.
- Choose magical attacks.
- Decide when to summon.
- Control their summons.
- Use Blood Thrill when appropriate.
- Adapt their behaviour based on opponents.

Do not design the system around human keyboard input alone.

Human controls can be useful for testing, but the underlying combat mechanics must be accessible programmatically.

The simulation should eventually be separable from Pygame rendering so that reinforcement-learning training can run without rendering every frame.

---

# 13. Architecture Requirements

I want a modular architecture.

Consider separating responsibilities into components such as:

- Fighter attributes and resources.
- Health and damage.
- Stamina.
- Sword physics and hit detection.
- Physical attacks.
- Defense.
- Magic and MP.
- Projectiles.
- Status effects.
- Special abilities.
- Summoning.
- Individual summon behaviour.
- Combat orchestration.

These are architectural responsibilities, not mandatory filenames. Inspect the existing project and recommend the cleanest structure.

Avoid:
- One enormous fighter class containing every mechanic.
- Duplicated damage calculations.
- Hardcoded attack logic scattered across files.
- Combat mechanics tightly coupled to Pygame rendering.
- Breaking the existing movement and jumping physics.

Use clear interfaces so that future AI agents can interact with the combat system.

---

# 14. Implementation Roadmap

Implement the system in stages.

**Stage 1 — Combat foundation**
- Health.
- Damage handling.
- Stamina.
- Fighter combat states.
- Basic combat integration.

**Stage 2 — Sword combat**
- Sword representation.
- Sword position and rotation.
- Free-form sword movement.
- Sword collision and hit detection.
- Physical sword damage.

**Stage 3 — Physical attacks**
- Fists.
- Kicks.
- Integration with stamina and damage.

**Stage 4 — Defense**
- Blocking.
- Parrying.
- Unblockable attack handling.

**Stage 5 — Magic foundation**
- MP.
- Magic mastery.
- Mastery-based MP regeneration.
- Magical sword attacks.

**Stage 6 — Magical abilities**
- Independent magical attacks.
- Casting time.
- Projectile handling.

**Stage 7 — Special abilities**
- Blood Thrill.
- Demonic Argo.
- Wrath of Demons.
- Life-leech effect.

**Stage 8 — Summoning**
- Summon management.
- Cooldown.
- Chain Summon.
- Evil Summon chance.
- Frogs.
- Snake.
- Knight.
- Magic Knight.
- Dragon.

**Stage 9 — Integration and testing**
- Test interactions between all mechanics.
- Check resource consumption.
- Check status-effect durations.
- Check collision and damage consistency.
- Check that both fighters follow identical rules.
- Verify compatibility with future AI training.

---

# 15. How I Want You to Work

Follow these instructions strictly.

1. First inspect the entire existing project.
2. Understand the existing movement, jumping, falling and collision systems.
3. Read and understand this complete combat specification.
4. Propose a clean architecture that accommodates the entire system, including mechanics that will only be implemented later.
5. Identify missing numerical values and unresolved rules. Do not silently invent them.
6. Explain the architecture and implementation order to me.
7. Wait for my approval before modifying files.
8. Implement only one stage at a time.
9. Explain what each new component does and why it exists.
10. Test each stage before moving to the next.
11. Preserve all previously working functionality.
12. Do not skip testing or claim something works without verification.
13. Do not implement future stages prematurely.
14. Do not simplify or remove any of the mechanics described above without my permission.

I want to understand the system as we build it, not simply receive a large collection of generated files.

**Our immediate task is to inspect the project and propose the complete architecture. Do not write or modify code yet.**