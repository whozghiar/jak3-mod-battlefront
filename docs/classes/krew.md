# Krew

This page describes Krew, the Krimzon Guard's second special character in the Battlefront mod: his
health, his gun, rockets, clones and missiles, his controls and the animations he plays. He is on the class page when
the setup's **Special characters** is Yes. Only the player plays him: he never comes as a champion.
Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/krew.gif" width="400" alt="Krew's rocket falling from the sky on a small purple target, five red targets and the missiles falling onto them, then his clones gliding to the enemy and sent away">
  <img src="../img/mod/class-page-krew.jpg" width="400" alt="The class page, Krew picked: his picture and his buttons">
  <img src="../img/mod/krew-clones-go.gif" width="400" alt="Krew's clone sent away goes in a small explosion">
  <img src="../img/mod/magnet.gif" width="400" alt="A dark eco pickup flying to Krew from a few meters away">
  <img src="../img/mod/krew-death.gif" width="400" alt="Krew killed: he falls from his chair, then dissolves in purple sparks behind the respawn box">
</p>

Krew is Jak 2's Krew as he fights in the castle: he floats gently on his hover chair, fires its
lamp, calls rockets from the sky, rises up to 8 m, calls holograms of himself and leads them with R2,
and with dark eco calls five missiles from the sky. His models are made at install from your Jak 2 disc.

| | |
|---|---|
| Side | Krimzon Guard |
| Health | 70 |
| Armor | 2 |
| Glide | 15 m/s; no jump, he rises instead (up to 8 m) |

## Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Chair's lamp | 12 a shot, a shot every 0.3 s while R1 is held, no ammo |
| Rocket from the sky | A small purple target appears on the ground at the crosshair's point (60 m from him at most); 0.6 s later a rocket falls onto it from 45 m: the dark gun 3's missile, bursting as the red gun 3's grenade (10 m around), its explosion heard as far as 100 m. One every 1.5 s, five a life, shown on the HUD under the jetpack guard's rocket icon; only the purple dark ammo pickups refill them (5 each, 5 at most) |
| Five missiles from the sky | His missiles' gauge full (it is at each life; purple in the HUD): five red targets appear on the ground (rings 4.5 m wide), at the crosshair's point (60 m from him at most) and four around it, 11 m away, one every 0.3 s; 0.6 s after each, a dark gun 3 missile falls straight down onto it from 45 m and bursts as the red gun 3's grenade, heard as far as 100 m. A ring closes in on each target until its missile lands |
| Dark eco | Left by the units he kills: each pickup fills a third of his missiles' gauge |
| Height | X raises his chair 5 m a second, Circle lowers it 6 m a second, up to 8 m over the ground under him (the jetpack guards climb to the force field's ceiling); he keeps that height over the ground as he glides |
| Three clones | His green gauge full (it is at each life, then fills in 30 s): three clones appear at his left, his right and behind him, each with the sounds of Jak 2's Krew clones appearing and travelling |
| Orders to the clones | R2 twice within 0.35 s: they go for the foe under the crosshair while it lives. R2 held 0.6 s: they go away. While they are out, R2 calls no clones |

Each clone has 20 points and is 0.8 of Krew's size. It goes 2 s before his green gauge is full
again (27.5 s after it appears); sent away or destroyed, it goes in a small explosion, the jetpack
guards' own. It looks as in Jak 2: a green hologram with lightning along its arms.
It goes for the Freedom League unit nearest it within 100 m that it can reach: one on the ground, never a jetpack guard, and none more than 4 m above or below
it. It rushes at that unit, finding its way round the walls and buildings in between, and strikes
it from 4 m with a green shock (15, a blow every 1.6 s); farther away, it fires 12 every 1.2 s on
its way. The Freedom League's units take the clones as foes: their shots and rockets can destroy a
clone before its time.

The units he kills leave him dark eco and health packs (health packs only while he is hurt), and one fallen jetpack guard or robotguard in ten
leaves the purple dark ammo that refills his rockets. Each pickup his kills leave flies to him 0.4 s after it
appears, wherever he is, in the air too (see [Pickups](../../README.md#pickups)).

Hit, Krew is knocked back about 1.7 m and blinks for 0.55 s; no other hit hurts him meanwhile.

## Controls

| Button | Action |
|---|---|
| Left stick | Glide, facing where you aim |
| R1 held | Fire |
| L1 | Rocket from the sky (five a life) |
| R2 | Call three clones, his green gauge full |
| R2 twice / R2 held | The clones go for the foe under the crosshair / the clones go away |
| L2 | Five missiles from the sky, his missiles' gauge full |
| X / Circle held | Rise / come down |

## Animations

| Animation | What plays |
|---|---|
| Idle | Jak 2's `krew-lowres-idle`, his chair's float 18 cm high (0.7 m in Jak 2) |
| Glide ahead, to his left, to his right | `run`, `run-left`, `run-right`, by the way he glides against the way he faces; a switch keeps the float's beat, so he never hops |
| Shot, rocket | `fire-straight`, at the height he floats at; his chair's fan stays hidden under the ground (in Jak 2's clip it showed under the chair). The rocket's target: a small purple ring with a purple glow, a second ring closing in until it lands |
| Missiles from the sky | `activate-clone` for 0.5 s; the targets on the ground, flat red rings with a red glow, a second ring closing in until the missile lands |
| Calling his clones | `activate-clone`; each clone appears with `krew-clone-birth` |
| A clone fighting | `krew-clone-run` while it rushes, `krew-clone-idle` while it fires |
| A clone striking | `krew-clone-attack`: it dives forward, then rights itself |
| Hit | `knocked`, knocked back, blinking |
| Death | `death-spin`, then `death-land`, then the purple sparks of the game's enemies as he dissolves |
