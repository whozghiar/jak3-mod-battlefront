# Guard

This page describes the guard, the foot soldier of both sides in the Battlefront mod: its health,
its weapons, its controls and the animations it plays. Every class also moves with the left stick, aims with the right stick and opens the battle menu with START: see [Controls for every class](../../README.md#controls-for-every-class). Damage, armor and the health ring are explained in [Health, armor and damage](../../README.md#health-armor-and-damage).

<p align="center">
  <img src="../img/mod/guard-transitions.gif" width="400" alt="A red guard raising its rifle and firing standing, then firing while walking and while running, turned side-on, its shots leaving along the barrel">
  <img src="../img/mod/guard-tazer.gif" width="400" alt="A red guard's tazer striking a blue guard, who shakes in blue arcs and flickers, electrocuted, then falls; then a guard it kills falls and dissolves in purple sparks">
  <img src="../img/mod/guard-turns.gif" width="400" alt="A red guard turning about as the stick is pulled back, turning round to fire while running toward the camera, then throwing a grenade while walking">
  <img src="../img/mod/guard-butt.gif" width="400" alt="A red guard's rifle butt standing, his whole body in the blow and his feet in place, then on the run: his arms strike, his legs run on">
  <img src="../img/mod/guard-butt-strike.gif" width="400" alt="A blue guard's rifle butt on a red spider robot before him: the blow lands with a flash as the rifle reaches it">
  <img src="../img/mod/guard-hud-gauge.jpg" width="400" alt="A blue guard's HUD with the rifle, the grenade launcher and the tazer in hand: no blue bar with the rifle or the launcher, the blue tazer bar half full under the tazer's icon">
</p>

The guard faces where it runs, as Jak does: pushed back at a run, the stick turns it about in 0.3 s. Its
weapons fire only once they point at the target: its body turns to its aim first (180 degrees in 0.2 s),
then the rifle shot, the tazer's zap or the grenade leaves with the weapon along the line to its aim.

| | |
|---|---|
| Sides | Both: the blue guard for the Freedom League (Jak 3's guard), the red Krimzon Guard (Jak 2's) |
| Health | 30 |
| Armor | 2 |
| Run | 16.7 m/s, walk about 7 m/s |

## Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Rifle | 10 a shot, 4 shots a second, a magazine of 20, 100 rounds carried; the first shot leaves once the rifle is up (0.15 s after R1) and its barrel lies within 20 degrees of the shot's line (0.4 s at most) |
| Grenade launcher | 25, 5 grenades; standing, walking or running, the grenade leaves once the launcher points the target's way (within 20 degrees across: the grenade falls in an arc) |
| Tazer | 32, one strike every 20 s, 16 m reach; the zap leaves at the end of the stab, the baton out toward its target (in a test, 0.27 s after R1, 6 degrees off its line); what it strikes is electrocuted as Jak is, wrapped in blue arcs and flickering for 0.8 s: a guard shakes where it stands, then falls, and one it kills dissolves in the game's purple sparks as it falls, then goes; a robotguard staggers, then blows up; a spider robot tumbles, then blows up |
| Blue gauge | A bar at the top right under the tazer's icon, in the tazer's blue, as Sig's blast bar, shown only while the tazer is in hand; it fills in 20 s, as the tazer becomes ready again, and brightens once full |
| Rifle butt | 12, with the reach of Jak's punch (a 1.3 m sphere at its chest, one 1 m ahead of it): it strikes as the butt swings home, not at the press. A foe's grenade in its reach goes back at its thrower |

The rifle's spread: 0.3 degrees crouched, 1.5 standing, 3.5 on the move.

The units it kills leave it rifle rounds, grenades, tazer recharges and health packs (health packs only while
it is hurt), never eco (see
[Pickups](../../README.md#pickups)).

## Controls

| Button | Action |
|---|---|
| R1 | Fire the weapon in hand |
| D-pad | Weapon: left the tazer, down the rifle, up the grenade launcher |
| Triangle | Reload |
| Square | Rifle butt, standing, walking or running |
| X | Jump |
| L1 held | Crouch: the precise shot |
| L2 + left stick | Dodge to the side |
| R2 + left stick | Roll |
| Left stick pulled back at a run | Turn about, then run that way |

## Animations

| Animation | What plays |
|---|---|
| Idle, walk, run | The guard's own `idle`, `walk`, `run`, blended into each other over 0.2 s; the walk and the run switch at the same point of their step. It faces where it goes, and standing keeps facing where it last went |
| Turning about | The stick pulled back at a run: its body turned 180 degrees in 0.3 s from the moment the stick goes back, its legs running on |
| Walking back | Firing (its aim up), going away from its aim: the walk or the run reversed, a turn from ahead to back blended in over 0.2 s |
| Turning to fire | R1 while it runs toward the camera: its body turned to its aim at 900 degrees a second (180 in 0.2 s), then the shot, its legs running backward |
| Stopping from a run | Its idle blended in over 0.3 s, the body leaning back up to 14 degrees, then straight |
| Shot standing | `gun-attack`'s aim (its first frame) on the whole body, the guard still: the rifle raised over 0.15 s before the first shot, a short recoil each shot, the rifle up 0.45 s after the last one, then lowered over 0.25 s |
| Shot walking or running | The same aim and recoil on the upper body, held between shots, the legs walking or running on; the upper body turned side-on so the barrel lies on the shot's line |
| Reload, standing or running | `grenade-reload` then `cock-gun` on the upper body, blended in over 7 frames |
| Crouch, crouched shot | `attack-shoot-knee-start` down, `attack-shoot-knee-loop` held, `attack-shoot-knee-end` up |
| Jump | `jump-high` held at its leap in the air; walking or standing, it lands with `notice` from its frame 9 |
| Hit | `yellow-hit0` (a hit from ahead) or `yellow-hit1` (from behind) on the upper body, the legs going on |
| Dodge left, right | `jump-right`, mirrored for the left |
| Roll | `jump-high`, turned head over heels |
| Rifle butt | Standing: `rifle-butt` on the whole body, the guard in place. Walking or running: `rifle-butt` on the upper body, the legs going on |
| Grenade throw | Standing: `grenade-attack` on the whole body, held at its aim (artist frame 12) until the launcher points the target's way. Walking or running: the same on the upper body, then its follow-through (frames 22 to 37), the legs going on |
| Tazer | `stab-idle-to-attack` (the stab), the zap with the baton out, `stab-attack`, `stab-attack-to-stab-idle` |
| A guard the tazer kills | `blue-hit` looped in blue arcs, then `blue-hit-land-death`; 40 % into its fall it dissolves in purple sparks (the game's own enemy death), then goes |
| Fall from the sky, landing | `jump-high`, then `notice` from its frame 9 |
| Death | `die`, then sparks |
