# Baron Praxis

This page describes Baron Praxis, the Krimzon Guard's special character in the Battlefront mod: his
health, his sword and green shot, his controls and the animations he plays. He is on the class page when
the setup's **Special characters** is Yes, and comes as the Krimzon Guard's champion when **AI
champions** is Yes. Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/baron.gif" width="400" alt="Baron Praxis chaining four sword strokes, then planting his sword in the ground in a red shockwave, then firing a green precursor shot">
  <img src="../img/mod/baron-hit.gif" width="400" alt="Baron Praxis hit: he recoils, is knocked back and blinks">
  <img src="../img/mod/baron-plant.gif" width="400" alt="Baron Praxis jumping and planting his sword before a blue guard: the red shockwave strikes the guard and throws it back">
  <img src="../img/mod/baron-run.gif" width="400" alt="Baron Praxis striking with his sword while running, his legs running on, then planting his sword: hit meanwhile, he goes on to the end">
  <img src="../img/mod/baron-guard.gif" width="400" alt="Baron Praxis raising his guard, his sword held across, the third segment of his ring draining until his guard drops">
  <img src="../img/mod/baron-parry.gif" width="400" alt="A blue robotguard's shot meets Baron Praxis's guard and flies back at it">
  <img src="../img/mod/baron-guard-blast.gif" width="400" alt="A grenade bursts at Baron Praxis's feet while he guards: thrown back a short way, his guard kept">
  <img src="../img/mod/baron-knockdown.gif" width="400" alt="Baron Praxis knocked down by a grenade: thrown on his back, lying a moment, then getting up, his sword in hand">
  <img src="../img/mod/baron-death.gif" width="400" alt="Baron Praxis killed: he falls, his sword comes down planted in him, then he dissolves in purple sparks">
</p>

| | |
|---|---|
| Side | Krimzon Guard |
| Size | Taller than a guard: his model drawn 1.2 times its size, the champion's too |
| Health | 80 |
| Armor | 3; no hit hurts him in his guard |
| Run | 16 m/s; jump 6 m |

## Attacks and abilities

| Attack | Damage and use |
|---|---|
| Sword combo | Square, then Square again during each stroke: a cut across (18), a backhand rising (18), a high diagonal (18), then a fencing thrust (20, up to 4.4 m ahead along his blade). Each stroke, about 0.4 s as Jak's punch, steps him about 1.3 m ahead (5.1 m over the four in a test); the next one starts 0.08 s after the last one's blow. Walking or running, the strokes play on his upper body and his legs walk or run on. A cut strikes two spheres of 1.6 m, 2 m ahead of him and 1.3 m to each side |
| Spin | 18, twice, 0.5 s, 3.6 m around him |
| Dive and plant | Jump, then Square: he dives and plants his sword in the ground; where it lands a red shockwave bursts (the red gun 2's, 10 m wide, 1 m ahead of him) with the sound of an explosion, heard to 100 m: 25 to every foe within 8 m of him, each thrown back a little as by Jak's yellow shot. Nothing interrupts it, a hit included. The camera pulls back 1.4 times farther meanwhile, then comes back |
| Spin in the air | 18, twice; its first turn 0.38 s, his fall slowed meanwhile |
| Green precursor shot | 32, a quarter of his green gauge, which fills in 20 s; each green eco pickup fills a quarter more. The shot of Jak 3's precursor robot boss, turned green, and its burst. It bursts with the red gun 3's grenade's blast, heard as far as 100 m; with Jak 1 installed it launches with Jak 1's yellow eco shot's sound and its burst adds that shot's, else it launches with Jak 3's yellow gun shot |
| Guard | L2 held: his sword held across, a slow walk; he cannot strike or jump meanwhile. No hit hurts him: a blow pushes him back about 0.5 m, a blast throws him back about 1.6 m (no knockdown), a shot flies back at its shooter as his own, in his side's color. 6 s at most, then it drops; empty, it fills again in 20 s, and rises again from 15 %. The third segment of his ring shows what is left |

The units he kills leave him green eco and health packs (health packs only while he is hurt), never ammo (see [Pickups](../../README.md#pickups)).

Hit, he recoils as Jak does (except while he plants his sword), knocked back about 1.5 m and blinking for 0.6 s; no other hit hurts him
meanwhile, and a new reaction comes 1.5 s after the last at the soonest. A hit reaction keeps his guard down until it ends.

An enemy explosion (a grenade, a rocket, Sig's shot) knocks him down, whether you or the AI plays him: thrown on
his back (0.9 s), on the ground 0.4 s, then up (1.3 s), about 2.6 s in all, during which no hit hurts him except
another champion's blow. In his guard he is thrown back instead.

## Controls

| Button | Action |
|---|---|
| Left stick | Run; pushed a little, walk; pushed back at a run, he turns about |
| X | Jump |
| Square | A sword stroke, again during it the next one (four in a row); in the air, dive and plant |
| Circle | Spin; in the air, spin in the air |
| R2 | Green precursor shot, with a diagonal cut |
| L2 held | Guard |

## Animations

Each clip of his model is named after him and what it shows (`baron-<move>`); the table gives them.

| Animation | What plays |
|---|---|
| Idle, walk, run | Motion captures put on his model (`baron-idle`, `baron-walk`, `baron-run`) |
| Jump | Jak's jump put on him (`baron-jump`, `baron-jump-air`, `baron-jump-land`): its push off while he rises, its loop in the air (his arms up, his legs hanging, his coat tails held down along them), its landing while he stands or walks |
| Turn about | A 180 degree turn (`baron-turn-180`) |
| Sword combo | Three captured cuts (`baron-sword-attack-1`, `-2`, `-3`), a cut across from the top of its backswing (he turns away to wind up, then sweeps across at chest height), a backhand rising, a high diagonal, then the fencing thrust, a lunge made by `make_baron_clips.py` |
| Spin, spin in the air | A spinning slash, twice as fast as captured (`baron-sword-attack-spin`, `baron-sword-attack-air-spin`) |
| Green precursor shot | A diagonal cut (`baron-eco-ball-cast`); the shot is the precursor robot's, turned green |
| Dive and plant | His sword raised over his head as he dives, then driven point down into the ground in front of him, his body bent over it, held there, then pulled out (`baron-sword-attack-plant`, made by `make_baron_clips.py`) |
| Guard | His guard (`baron-block`), on his upper body while he walks |
| Knocked down | Mixamo's Falling Back Death and Getting Up put on him, his sword in his fist: thrown on his back (`baron-knocked`), lying (`baron-down`, the bridge between the two), up again (`baron-get-up`), all made by `make_baron_clips.py` |
| Hit | A recoil: chest and head back, arms flung out (`baron-hit`, made by `make_baron_clips.py`) |
| Death | He falls, his sword thrown up comes down planted in him (`baron-death`, 1.4 times its pace: about 3 s to the sparks), then he dissolves in the purple sparks of the game's enemies |
