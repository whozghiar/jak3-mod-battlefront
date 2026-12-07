# Robotguard

This page describes the robotguard of both sides in the Battlefront mod: its health, its weapons, its
controls and the animations it plays. Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/robotguard.gif" width="400" alt="Robotguard: shots, shield, ball and grenade">
  <img src="../img/mod/robotguard-punch.gif" width="400" alt="A robotguard punching three times while walking, its legs walking on">
</p>

| | |
|---|---|
| Sides | Both: blue for the Freedom League, red for the Krimzon Guard |
| Health | 35 |
| Armor | 3 |

## Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Twin shots | 5 each, two shots 0.12 s apart |
| Grenade | 25, 10 a life |
| Punch | 12 |
| Red shield | Stops every hit for 5 s, back 25 s later |
| Ball | Rolls at 5.4 times Jak's own speed (2.1 times on foot) |

## Controls

| Button | Action |
|---|---|
| R1 | Twin shots |
| L1 | Grenade |
| Square | Punch, standing or walking; nothing as a ball |
| Circle | Red shield |
| R2 | Roll as a ball |

## Animations

| Animation | What plays |
|---|---|
| Idle, walk, run | The robotguard's `idle0`, `walk`, `run` |
| Shots | `idle-shoot0-loop` |
| Ball | Its ball clip |
| Punch | `punch-close-rotate` (wind-up), `punch-close-go` (the blow), `punch-close-end` (back): standing on the whole body, walking or running on the upper body, the legs going on. Rolling up stops it at once |
| Shield | Held still inside the red sphere |
| Fall from the sky, landing | Its ball, then its ball-to-idle clip |
| Death | An explosion |
