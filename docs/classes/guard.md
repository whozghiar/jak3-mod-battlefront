# Guard

This page describes the guard, the foot soldier of both sides in the Battlefront mod: its health,
its weapons, its controls and the animations it plays. Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/guard-transitions.gif" width="400" alt="A red guard firing while walking, then while running, stopping from a run, then reloading on the run">
</p>

| | |
|---|---|
| Sides | Both: the blue guard for the Freedom League (Jak 3's guard), the red Krimzon Guard (Jak 2's) |
| Health | 30 |
| Armor | 2 |
| Run | 16.7 m/s, walk about 7 m/s |

## Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Rifle | 10 a shot, 4 shots a second, a magazine of 20, 100 rounds carried |
| Grenade launcher | 25, 5 grenades |
| Tazer | 32, one strike every 20 s |
| Rifle butt | 12 |

The rifle's spread: 0.3 degrees crouched, 1.5 standing, 3.5 on the move.

## Controls

| Button | Action |
|---|---|
| R1 | Fire the weapon in hand |
| D-pad | Weapon: left the tazer, down the rifle, up the grenade launcher |
| Triangle | Reload |
| Square | Rifle butt |
| X | Jump |
| L1 held | Crouch: the precise shot |
| L2 + left stick | Dodge to the side |
| R2 + left stick | Roll |

## Animations

| Animation | What plays |
|---|---|
| Idle, walk, run | The guard's own `idle`, `walk`, `run` |
| Stopping from a run | Its idle blended in over 0.3 s, the body leaning back up to 14 degrees, then straight |
| Shot standing | `gun-attack` on the whole body, the guard still |
| Shot walking or running | `gun-attack` on the upper body, the legs walking or running on |
| Reload, standing or running | `grenade-reload` then `cock-gun` on the upper body, blended in over 7 frames |
| Crouch, crouched shot | `attack-shoot-knee-loop` |
| Jump | `jump-high` |
| Dodge left, right | `jump-right`, mirrored for the left |
| Roll | `jump-high`, turned head over heels |
| Rifle butt | `rifle-butt` |
| Grenade throw | `grenade-attack` on the whole body |
| Tazer | `stab-idle-to-attack`, `stab-attack`, `stab-attack-to-stab-idle` |
| Fall from the sky, landing | `jump-high`, then `notice` from its frame 9 |
| Death | `die`, then sparks |
