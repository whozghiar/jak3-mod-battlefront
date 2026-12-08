# Battlefront — classes reference

This reference gives, for developers and agents, the exact numbers, timings, reaches and animation
clips of each class of the Battlefront mod. Players read each class's page in
[`docs/classes`](../../classes/README.md), which keeps to its weapons and buttons; each unit's Claude
artifact (listed in the [developer guide](battlefront_readme.md)) shows every animation in a GIF. A
change to a class updates this reference, its `docs/classes` page and its artifact together.

**Contents:** [Guard](#guard) · [Jetpack guard](#jetpack-guard) · [Robotguard](#robotguard) · [Spider robot](#spider-robot) · [Baron Praxis](#baron-praxis) · [Krew](#krew) · [Ashelin](#ashelin) · [Sig](#sig)

## Guard

The guard faces where it runs, as Jak does: pushed back at a run, the stick turns it about in 0.3 s. Its
weapons fire only once they point at the target: its body turns to its aim first (180 degrees in 0.2 s),
then the rifle shot, the tazer's zap or the grenade leaves with the weapon along the line to its aim.

| | |
|---|---|
| Sides | Both: the blue guard for the Freedom League (Jak 3's guard), the red Krimzon Guard (Jak 2's) |
| Health | 30 |
| Armor | 2 |
| Run | 16.7 m/s, walk about 7 m/s |

### Weapons and abilities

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
[Pickups](../../../README.md#pickups)).

### Animations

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

## Jetpack guard

| | |
|---|---|
| Sides | Both: blue for the Freedom League, red for the Krimzon Guard (Jak 2's model) |
| Health | 20 |
| Armor | 1 |
| Flight | Climbs at 7 m/s, comes down at 6 m/s, hovers otherwise |

### Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Twin shots | 8 each, two shots 0.12 s apart |
| Rocket | 25, 10 a life; a fallen jetpack guard sometimes drops 5 more. It launches with the dark gun 3's sound, whose missile it is, and its explosion is heard as far as 100 m |
| Boost | 24 m/s for 10 s of a full gauge, refilled by dark eco |

Every pickup the units he kills leave flies to him 0.4 s after it appears, wherever he is, in the air too (see
[Pickups](../../../README.md#pickups)).

### Animations

| Animation | What plays |
|---|---|
| Hover | Jak 2's `idle` |
| Flight | `fly-forward`, `fly-right`, `fly-left`, `fly-back`, by the way it flies against the way it looks |
| Shots | No clip: the flight's clip goes on |
| Engines | Flames at its two turbines, larger on the boost |
| Death | Sparks, then a small explosion |

## Robotguard

| | |
|---|---|
| Sides | Both: blue for the Freedom League, red for the Krimzon Guard |
| Health | 35 |
| Armor | 3 |

### Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Twin shots | 5 each, two shots 0.12 s apart |
| Grenade | 25, 10 a life |
| Punch | 12 |
| Red shield | Stops every hit for 5 s, back 25 s later |
| Ball | Rolls at 5.4 times Jak's own speed (1.68 times on foot, a guard's pace) |

### Animations

| Animation | What plays |
|---|---|
| Idle, walk, run | The robotguard's `idle0`, `walk`, `run` |
| Shots | `idle-shoot0-loop` |
| Ball | Its ball clip |
| Punch | `punch-close-rotate` (wind-up), `punch-close-go` (the blow), `punch-close-end` (back): standing on the whole body, walking or running on the upper body, the legs going on. Rolling up stops it at once |
| Shield | Held still inside the red sphere |
| Fall from the sky, landing | Its ball, then its ball-to-idle clip |
| Death | An explosion |

## Spider robot

| | |
|---|---|
| Sides | Both: blue for the Freedom League, its eye lit blue; red for the Krimzon Guard |
| Health | 15 |
| Armor | 0 |

### Attacks and abilities

| Attack | Damage and use |
|---|---|
| Shock headbutt | 32, the shock jumping to 2 more foes within 10 m |
| Blast | 40 to every foe within 60 m, ready 30 s after it appears (orange gauge); the spider dies in it |
| Blue eco sprint | Its blue gauge, refilled by the blue eco your spider's kills drop |
| Bite (the game's spiders) | 15 |

### Animations

| Animation | What plays |
|---|---|
| Idle, walk, run | The spider's `idle`, `walk`, `run` |
| Leap | `jump-wind-up` played once, held crouched until it lands |
| Headbutt | `attack-jump` |
| Blast | A dome of dark light growing from it, the camera pulled back |
| Fall from the sky, landing | `attack-jump`, then its landing |
| Death | A small explosion |

## Baron Praxis

| | |
|---|---|
| Side | Krimzon Guard |
| Size | Taller than a guard: his model drawn 1.2 times its size, the champion's too |
| Health | 80 |
| Armor | 3; no hit hurts him in his guard |
| Run | 16 m/s; jump 6 m |

### Attacks and abilities

| Attack | Damage and use |
|---|---|
| Sword combo | Square, then Square again during each stroke: a cut across (18), a backhand rising (18), a high diagonal (18), then a fencing thrust (20, up to 4.4 m ahead along his blade). Each stroke, about 0.4 s as Jak's punch, steps him about 1.3 m ahead (5.1 m over the four in a test); the next one starts 0.08 s after the last one's blow. Walking or running, the strokes play on his upper body and his legs walk or run on. A cut strikes two spheres of 1.6 m, 2 m ahead of him and 1.3 m to each side |
| Spin | 18, twice, 0.5 s, 3.6 m around him |
| Dive and plant | Jump, then Square: he dives and plants his sword in the ground; where it lands a red shockwave bursts (the red gun 2's, 10 m wide, 1 m ahead of him) with the sound of an explosion, heard to 100 m: 25 to every foe within 8 m of him, each thrown back a little as by Jak's yellow shot. Nothing interrupts it, a hit included. The camera pulls back 1.4 times farther meanwhile, then comes back |
| Spin in the air | 18, twice; its first turn 0.38 s, his fall slowed meanwhile |
| Green precursor shot | 32, a quarter of his green gauge, which fills in 20 s; each green eco pickup fills a quarter more. The shot of Jak 3's precursor robot boss, turned green, and its burst. It bursts with the red gun 3's grenade's blast, heard as far as 100 m; with Jak 1 installed it launches with Jak 1's yellow eco shot's sound and its burst adds that shot's, else it launches with Jak 3's yellow gun shot |
| Guard | L2 held: his sword held across, a slow walk; he cannot strike or jump meanwhile. No hit hurts him: a blow pushes him back about 0.5 m, a blast throws him back about 1.6 m (no knockdown), a shot flies back at its shooter as his own, in his side's color. 6 s at most, then it drops; empty, it fills again in 20 s, and rises again from 15 %. The third segment of his ring shows what is left |

The units he kills leave him green eco and health packs (health packs only while he is hurt), never ammo (see [Pickups](../../../README.md#pickups)).

Hit, he recoils as Jak does (except while he plants his sword), knocked back about 1.5 m and blinking for 0.6 s; no other hit hurts him
meanwhile, and a new reaction comes 1.5 s after the last at the soonest. A hit reaction keeps his guard down until it ends.

An enemy explosion (a grenade, a rocket, Sig's shot) knocks him down, whether you or the AI plays him: thrown on
his back (0.9 s), on the ground 0.4 s, then up (1.3 s), about 2.6 s in all, during which no hit hurts him except
another champion's blow. In his guard he is thrown back instead.

### Animations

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

## Krew

Krew is Jak 2's Krew as he fights in the castle: he floats gently on his hover chair, fires its
lamp, calls rockets from the sky, rises up to 8 m, calls holograms of himself and leads them with R2,
and with dark eco calls five missiles from the sky. His models are made at install from your Jak 2 disc.

| | |
|---|---|
| Side | Krimzon Guard |
| Health | 70 |
| Armor | 2 |
| Glide | 15 m/s; no jump, he rises instead (up to 8 m) |

### Weapons and abilities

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
appears, wherever he is, in the air too (see [Pickups](../../../README.md#pickups)).

Hit, Krew is knocked back about 1.7 m and blinks for 0.55 s; no other hit hurts him meanwhile.

### Animations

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

## Ashelin

| | |
|---|---|
| Side | Freedom League |
| Health | 60 |
| Armor | 2 |
| Run | 13.5 m/s |

### Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Two pistols | One in each hand. 5 a shot, in turn, a magazine of 10, 150 rounds carried; firing while walking or running. Her arms down, R1 raises them first: the first shot leaves once they point (0.15 s after R1). Each shot and its flash leave the pistol's muzzle |
| Punch | 20, Jak's punch at his pace, lunging ahead, the way the left stick points (the way she faces with the stick let go): 0.3 s, landing 0.2 s in, then she is free; standing or running, on her whole body, and on the run she runs on after it. It blends into her next move over 0.15 s, as Jak's. Her right arm stretches a little as it lands, as Jak's does (up to 1.15 times) |
| Spinning kick, jump kick | 18; the spinning kick is Jak's spin kick at his pace, the way the left stick points: its leg out 0.15 s in, free 0.33 s in, its end played after (cut by the stick or a button) and blended into her run over 0.05 s, as Jak's; on the move, her run goes on after it. The jump kick: 0.46 s, its leg out 0.2 s in. Her right leg stretches a little as it lands (up to 1.15 times) |
| Dive | 22 to every foe within 2.6 m of her landing (Square in the air): Jak's flop, a 0.2 s hover, then a fall at 90 m/s and its landing (0.63 s), free 0.3 s into the landing; with the stick held she runs on from there |
| Grenade | 25, 10 a life, thrown overhand in an arc, on the ground or in a jump; its explosion heard as far as 100 m |

The units she kills leave her pistol rounds and health packs (health packs only while she is hurt), and grenades from one fallen jetpack guard or
robotguard in ten; never eco (see [Pickups](../../../README.md#pickups)).

Her HUD shows at the top right a grenade in the dark ammo's purple with her grenades' count in purple
(left/most), under it a red pistol, in the red gun's red, with her rounds in red (magazine/reserve), and two rows
of small red pips, one for each round in her magazine.

As the Freedom League's champion she keeps 10 to 24 m from her foe and fires her pistols at it; within 5 m
she holds her ground, and a foe within 3 m of her takes her spinning kick (0.6 s apart at least). She goes after the Krimzon Guard's champion too, and they hurt each other.

Her blows strike with Jak's own hitboxes. A blow that meets an enemy guard's grenade, in flight or on the
ground, sends it back at its thrower, where it bursts as her own. Hit on the ground, she plays her hit reaction and is knocked
back, away from the blow, about a meter (1.2 m measured); no other hit hurts her meanwhile. Hit in the air, she plays it on her upper body alone and falls on; her hit blends over 0.3 s into
her idle, walk or run. An enemy explosion (a grenade, a rocket, the Baron's shot) knocks her down instead, even
during a hit, whether you or the AI plays her: thrown onto her back (0.5 s), down (1 s), then a back roll onto her
feet (0.9 s); nothing hurts her meanwhile.

### Animations

Each clip of her model is named after her and what it shows (`ashelin-<move>`); the table gives them.

| Animation | What plays |
|---|---|
| Idle, walk, jump, crouch | Jak's own clips put on her (`ashelin-idle`, `ashelin-walk`, `ashelin-jump`, `ashelin-kneel`, `ashelin-kneel-idle`, `ashelin-unkneel`) |
| Run | Her own run, her pistols in hand (`ashelin-run`) |
| Walking aside, walking back | Jak's walk with his gun (`ashelin-strafe-left`, `ashelin-strafe-right`, `ashelin-walk-back`) |
| Shots | Her own shot and recoil (`ashelin-pistols-fire`), on her arms alone, over her legs' clip standing, walking or running; her arms raised to the aim before the first shot |
| Reload | One pistol then the other, on her arms (`ashelin-reload`) |
| Run's stop | Jak's fast run's stop, his foot planted to brake (`ashelin-run-stop`): the stick let go at a run (6 m/s or more), for 0.8 s |
| Punch | Jak's punch (`ashelin-punch`) |
| Spinning kick | Jak's spin kick and its end (`ashelin-kick-spin`, from `attack-from-stance` and `attack-from-stance-end`) |
| Jump kick | A captured spinning kick (`ashelin-kick-jump`) |
| Dive | Jak's flop: its wind-up and fall (`ashelin-dive`, from `flop-down` and `flop-down-loop`), its landing (`ashelin-dive-land`, from `flop-down-land`) |
| Grenade | From her pocket, its pin pulled, thrown overhand (`ashelin-grenade-throw`); in a jump, on her arms alone |
| Side flips | Her own cartwheel (`ashelin-side-flip-left`), and its mirror (`ashelin-side-flip-right`), played over the whole move, then its landing, still, for 0.25 s before the stick cuts it |
| Roll | Jak's own roll and its end (`duck-roll`, `duck-roll-end`) over 0.9 s (`ashelin-roll`), her body lowered key by key until it touches the ground: she rolls on the ground as Jak does |
| Rolling flip | Jak's flip out of a roll, spread over her whole time in the air (0.67 s): a somersault from the roll's crouch, then Jak's jump landing (`ashelin-land`) from the frame she touches the ground, still, for 0.5 s (the stick or a button cuts it after 0.25 s) |
| Landing | Jak's landings (`ashelin-land`, `ashelin-flip-land`) |
| Hit | Mixamo's Hit Reaction put on her (`ashelin-hit`, its 0.5 to 2 s part, made by `make_ashelin_clips.py`), played 2.7 times as fast: about 0.5 s, the length of Jak's hit; in the air, on her upper body alone over her jump; it blends into her next clip over 0.3 s |
| Knocked down | Jak 2's Ashelin thrown back (`ashelin-knocked`, from `ashelin-knocked-back0`), sliding away from the blast |
| On the ground | Her landing on her back, legs up, then that pose held (`ashelin-down`, from `ashelin-knocked-back-land0`) |
| Getting up | The rest of that landing: a back roll onto her feet (`ashelin-get-up`) |
| Death | Her own (`ashelin-death`), then she dissolves in the purple sparks of the game's enemies |

## Sig

Sig is Jak 2's Sig, his Peace Maker in hand. His model and clips are made at install from your Jak 2
disc.

| | |
|---|---|
| Side | Freedom League |
| Size | A colossus: his model drawn 1.3 times its size, a head and more over a guard |
| Health | 100, the most of any class |
| Armor | 3 |
| Run | 12 m/s; 4 m/s while he fires or charges |
| Jump | 7.5 m, the highest of any class |

### Weapons and abilities

| Weapon | Damage and use |
|---|---|
| Scatter shot | The red gun 1's shot: a short cone from his gun's muzzle that strikes every foe in it, 14 each, with the gun's own cone, shards and sound; its flash and beam in purple. A shot every 1.2 s while R1 is held, a round of his magazine each: 10 rounds |
| Reload | Triangle with rounds missing, or R1 on an empty magazine: he lowers his gun, looks at it, slaps the magazine in and raises it again (1.25 s, the rounds in at 0.85 s), on his upper body, standing, walking or running. It fills his magazine from his red ammo: 50 a life and at most, refilled by red ammo pickups. A hit, his blast or his gun swing drops it |
| Charged blast | His blast gauge full: R2 held, he charges his gun as the dark gun 1 does (standing he crouches; with the left stick he walks on at 4 m/s, the charge on his upper body), its ball growing at the muzzle and its charging sound (1 s for a full charge), the gauge's bar draining as the charge grows. Let go, a dark ball flies at the crosshair (80 m at most) and bursts at the first wall or foe it meets, with the Peace Maker's burst and its streamed explosion: the foe nearest the burst is struck, then every 0.1 s the next nearest, each crackling with the Peace Maker's shock and lightning, 30 each, within 14 m of the burst. A full charge strikes up to 10 foes, none 1 |
| Blast gauge | The purple bar at the top right. Empty after a blast; only purple ammo pickups fill it, a third each (three fill it), nothing else, time included |
| Three grenades | L2: three grenades lobbed from his gun, side by side 7 m apart, straight ahead; they leave as L2 is let go. While L2 is held he can walk on at 4 m/s, and his gun glows with the red gun 2's charge and its sound. Tapped, they land 10 m away; held, farther, up to 30 m after 1.5 s; their flight 1.1 s at 14 m, longer farther, high in an arc; 25 each (Ashelin's), launched with the red gun 3's sound, their explosions heard as far as 100 m. A volley every 6 s, three of his grenades: 18 a life and at most, none with fewer than 3 left; a purple dark ammo pickup gives 6 |
| Gun blow | Square, standing, walking or running, the way the left stick points (the camera's way with the stick let go): he lunges as Jak punches (3 m), then his blow strikes with Jak's punch's reach (a 1.3 m sphere at his chest, one at his gun's muzzle): 20, the foe knocked away as by an explosion. The blow plays on his upper body, so he runs on once the lunge is over |
| Gun swing | Circle: his gun swung around him in a full turn (0.4 s), with Jak's spin kick's reach (a 2.2 m sphere around him): 18, the foe knocked away as by an explosion. In the air too: jump then Circle, or X and Circle at once, his fall slowed to 30 % while he turns |

His blows strike all along their swing, as Jak's do (the blow from 0.05 to 0.35 s, the swing over its
turn), each foe once, and sound as Jak's punch landing on a foe. A blow that meets an enemy guard's grenade, in
flight or on the ground, sends it back at its thrower, where it bursts as his own.

His HUD shows at the top right a grenade in the red gun 1's red with his grenades' count in red (left/most, 18/18
at first), under it the red gun 1 in its red with his magazine and his red ammo in red (magazine/reserve), two
rows of small red pips, one for each round in his magazine, and his blast gauge's purple bar.

The units he kills leave him red ammo, purple dark ammo (6 grenades and a third of his blast gauge each) and
health packs (health packs only while he is hurt), and one fallen jetpack guard or robotguard in ten leaves purple
dark ammo too (see [Pickups](../../../README.md#pickups)).

Hit, Sig plays his hit for 0.4 s (on his upper body alone in the air) and drops his charge; his hit
blends over 0.3 s into his next clip. An enemy explosion (a grenade, a rocket, the Baron's shot) knocks him down
instead, even during a hit: thrown back from the blast (0.6 s), on his back (1 s), then up (1 s); nothing hurts
him meanwhile, and his charge and his grenades' hold are dropped. Killed, he plays his death clip, then dissolves
in purple sparks.

### Animations

His clips are Jak 2's, under their own names, and four made from them at install (`sig-reload`, `sig-knocked`, `sig-down`, `sig-get-up`); the game plays them at their own pace unless the table says otherwise.

| Animation | What plays |
|---|---|
| Idle | `sig-ready0`, his gun held ready |
| Walk, run | `sig-walk`, `sig-chased-run0` (his run from Jak 2), each at the pace of his steps |
| Jump | `sig-standing-jump-wind-up`, `-in-air`, `-land` |
| Shot, grenades | `sig-upper-shoot` on his upper body, over his legs' clip |
| Reload | `sig-reload`, made at install from his Jak 2 clips: a blend from `sig-ready0` down to `sig-gun-fix-start`, its look at the gun, `sig-gun-fix-hit`'s slap, and a blend back up to `sig-ready0`; played at 0.8 times its pace on his upper body, over his legs' clip |
| Charge | `sig-charge-to-crouch`, then `sig-charge0` while he charges, the dark gun 1's ball at his gun's muzzle; walking, `sig-charge0` on his upper body over his walk |
| Blast | `sig-blast-forward`: the dark ball leaves, then bursts |
| Gun blow | `sig-whip-forward` on his upper body, over his legs' clip, as he lunges |
| Gun swing | `sig-whip-left` as he turns once, on the ground or in the air |
| Hit | `sig-yellow-hit-forward0` |
| Knocked down | `sig-knocked` (Jak 2's `sig-hard-hit0`): thrown back, sliding away from the blast |
| On the ground | `sig-down`: a blend from the end of `sig-hard-hit0` to the lying pose of `sig-die-in-place0`, then that pose held |
| Getting up | `sig-get-up`: a blend from that lying pose to the crouch of `sig-hard-hit-land`, then that clip's rise to his feet |
| Death | `sig-die-in-place0`, then the purple sparks of the game's enemies as he dissolves |
