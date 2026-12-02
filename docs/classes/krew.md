# Krew

This page describes Krew, the Krimzon Guard's second special character in the Battlefront mod: his
health, his gun and clones, his controls and the animations he plays. He is on the class page when
the setup's **Special characters** is Yes. Only the player plays him: he never comes as a champion.
Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/krew.gif" width="400" alt="Krew firing from his hover chair's lamp, then calling three clones">
  <img src="../img/mod/class-page-krew.jpg" width="400" alt="The class page, Krew picked: his picture and his buttons">
</p>

Krew is Jak 2's Krew as he fights in the castle: he floats on his hover chair, fires its lamp, and
calls holograms of himself. His models are made at install from your Jak 2 disc.

| | |
|---|---|
| Side | Krimzon Guard |
| Health | 70 |
| Armor | 2 |
| Glide | 10 m/s; no jump |

## Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Chair's lamp | 12 a shot, a shot every 0.3 s while R1 is held, no ammo |
| Three clones | His green gauge full (it is at each life, then fills in 30 s): three clones appear at his left, his right and behind him |

Each clone has 20 points and lives 20 s. It glides at the Freedom League unit nearest it within 45 m,
stops 10 m from it, and fires 12 every 1.2 s. The Freedom League's units take the clones as foes.

Hit, Krew is knocked back about 1.7 m and blinks for 0.55 s; no other hit hurts him meanwhile.

## Controls

| Button | Action |
|---|---|
| Left stick | Glide, facing where you aim |
| R1 held | Fire |
| R2 | Call three clones, his green gauge full |

## Animations

| Animation | What plays |
|---|---|
| Idle | Jak 2's `krew-lowres-idle` |
| Glide ahead, to his left, to his right | `run`, `run-left`, `run-right`, by the way he glides against the way he faces |
| Shot | `fire-straight` |
| Calling his clones | `activate-clone`; each clone appears with `krew-clone-birth` |
| A clone fighting | `krew-clone-run` while it glides, `krew-clone-idle` while it fires |
| Hit | `knocked`, knocked back, blinking |
| Death | `death-spin`, then `death-land` |
