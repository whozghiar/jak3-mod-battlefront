# Baron Praxis

This page describes Baron Praxis, the Krimzon Guard's special character in the Battlefront mod: his
health, his sword and eco, his controls and the animations he plays. He is on the class page when
the setup's **Special characters** is Yes, and comes as the Krimzon Guard's champion when **AI
champions** is Yes. Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/baron.gif" width="400" alt="Baron Praxis by the Oracle: two thrusts, a spin, a yellow eco ball, a spin in the air">
  <img src="../img/mod/baron-hit.gif" width="400" alt="Baron Praxis hit: he recoils, is knocked back and blinks">
</p>

| | |
|---|---|
| Side | Krimzon Guard |
| Health | 80 |
| Armor | 3, 4 behind his barrier |
| Run | 16 m/s; jump 6 m |

## Attacks and abilities

| Attack | Damage and use |
|---|---|
| Fencing thrust | 20, 0.6 s, up to 4.4 m ahead along his blade |
| Spin | 18, twice, 0.75 s, 3.6 m around him |
| Dive and plant | 25, 5 m around him |
| Spin in the air | 18, twice |
| Yellow eco ball | 32, a quarter of his yellow gauge, which fills in 20 s |
| White barrier | Armor 4, foes within 4 m thrown out, a slow walk |

Hit, he recoils as Jak does, knocked back about 1.5 m and blinking for 0.6 s; no other hit hurts him
meanwhile, and a new reaction comes 1.5 s after the last at the soonest.

## Controls

| Button | Action |
|---|---|
| Left stick | Run; pushed a little, walk; pushed back at a run, he turns about |
| X | Jump |
| Square | Fencing thrust; in the air, dive and plant |
| Circle | Spin; in the air, spin in the air |
| R2 | Yellow eco ball, with a diagonal cut |
| L2 held | White barrier |

## Animations

| Animation | What plays |
|---|---|
| Idle, walk, run, jump | Motion captures put on his model |
| Turn about | A 180 degree turn |
| Fencing thrust | A lunge, his blade pointed ahead (made by `make_baron_clips.py`) |
| Spin, spin in the air | A spinning slash, twice as fast as captured |
| Yellow eco ball | A diagonal cut |
| Dive and plant | His sword raised, then planted on landing |
| Barrier | His guard |
| Hit | A recoil: chest and head back, arms flung out (made by `make_baron_clips.py`) |
| Death | He falls, his sword thrown up comes down planted in him |
