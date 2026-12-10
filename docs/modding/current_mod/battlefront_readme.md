# Battlefront — developer guide

This guide explains how the Battlefront mod for Jak 3 works, for developers and agents who change
it: the ideas it rests on, how a battle runs, where the code lives, which engine limits it raises
and how to test it. Players read the root [`README.md`](../../../README.md) and each class's page in
[`docs/classes`](../../classes/README.md); each class's exact numbers, timings and animation clips are in
[`battlefront_classes.md`](battlefront_classes.md); the smoke tests are in
[`battlefront_tests.md`](battlefront_tests.md); the players' issues, their study and their
resolution are in [`battlefront_issues.md`](battlefront_issues.md).

**The mod's page** (AGENTS.md rule 8): https://claude.ai/artifact/Ub1nL2SLmu6ksaNHxmdwhe presents the mod as
the root `README.md` does, with its pictures; a change to the mod updates it with the README.

**Unit pages** (AGENTS.md rule 7): a Claude artifact for each unit lists every animation it plays in
game (a GIF of each, from a smoke run), its abilities and its stats; a change to a unit updates its
page, its `docs/classes` page, [`battlefront_classes.md`](battlefront_classes.md) and the README together.

| Unit | Artifact | Smoke run |
|---|---|---|
| Guard | https://claude.ai/artifact/BthHg69ea7VS5sne3ANoLQ | Scenarios 160, 164, 165, 167, 169, 173, 179, 206, 220, 223 and 226 |
| Krew | https://claude.ai/artifact/QFCjGvgdaL6mTXaHcnzHJH | Scenarios 159, 161, 162, 163, 166, 172, 177, 188, 193 and 199 |
| Baron Praxis | https://claude.ai/artifact/VHDUEL8JDrSpBXuE8fMgk8 | Scenarios 171, 175, 179, 183, 191, 194, 199, 207, 208, 219, 225 and 227 |
| Ashelin | https://claude.ai/artifact/7yCu6euuJt3eHW3wAjxdJo | Scenarios 170, 176, 178, 185, 195, 199, 200, 208, 209, 215, 216, 220, 221, 225 and 226 |
| Sig | https://claude.ai/artifact/XUFConVmuTYVshoMAhWheW | Scenarios 182, 184, 187, 190, 192, 200, 209, 215, 216, 220 and 223 |
| Robotguard | https://claude.ai/artifact/9pEAyPrtBwQXV7kTMScJZC | Scenario 206 (its idle, walk, run, fall and death not filmed apart yet) |
| Spider robot | https://claude.ai/artifact/SMpkytyvPLCUchnKKLTKnY | Scenario 206 (its idle, walk, run, fall and death not filmed apart yet) |

**Contents:** [1. The idea](#1-the-idea) · [2. Key notions](#2-key-notions) ·
[3. How a battle runs](#3-how-a-battle-runs) · [4. Files](#4-files) ·
[5. Engine limits](#5-engine-limits) · [6. Build and test](#6-build-and-test) ·
[7. Known limits](#7-known-limits)

---

## 1. The idea

Jak 3's Haven City already runs a war. Its **traffic engine** spawns Freedom League guards and
Krimzon Guard robots in the streets, and its **attack controller** makes each one fight the other
faction. The mod writes no AI of its own. It borrows that machinery and adds what a Battlefront
game needs:

| Battlefront needs | The mod gives it |
|---|---|
| Two armies | The city's own units, two of them dressed as Jak 2 models (§2.2) |
| A battlefield | Jak 2's Haven City, rebuilt as one Jak 3 level from the player's discs (§2.8) |
| Objectives | Headquarters and control points that units capture (§2.5) |
| Reinforcements | Troop transports and drops from the sky at held points (§2.6) |
| A soldier to play | Jak, hidden, with a unit's model, moves and weapons drawn over him (§2.4) |
| A game around it | Menus built as pages of the game's START menu (§2.9) |

Everything ships on by default: the mode's switch (`*mod-battlefront-enable*`, `battlefront-h.gc`)
starts `#t` at every boot and is not saved. The Mods menu's L3 + SELECT opens nothing while it is on
(the author's wish, `bf-menu-hook`), so the mod is the game from every boot.

## 2. Key notions

### 2.1 The director and the battle state

One process, `bf-director` (`battlefront.gc`), runs the whole battle. It lives in `*pc-pool*`, so it
survives level changes and Jak's deaths. The battle's data sits in one static structure, `*bf*`:
the phase, the reserves, the points, the player's class, his respawn point, and the handles of the
director and of the class model.

The battle moves through four phases (`BF_PHASE_*`, `battlefront-h.gc`):

| Phase | What happens |
|---|---|
| `off` | No battle. Every hook the mod placed in stock code answers like the stock game. |
| `deploy` | The war zone loads under the class page; Jak waits at the spawn until he stands on solid ground. |
| `fight` | The battle runs: points, reinforcements, HUD, the class model. |
| `over` | The result page; X goes back to the title menu. |

> [!IMPORTANT]
> Keep a process as a **handle**, never as a pointer, across frames. Processes live in dead-pool
> heaps that compact and reuse their slots, so a stale pointer names another process. A global
> symbol holds only 32 of a handle's 64 bits, so the handles live in `*bf*` fields.

### 2.2 Units are the city's traffic

A unit of the battle is a citizen of Haven City's traffic. Three ideas explain how the mod drives
them:

- **Pools.** The traffic keeps one pool per unit type. A pool spawns its processes once; a unit
  that dies goes back to sleep in its pool and comes out again later. It is never respawned, so
  its look is chosen once, when the pool spawns it.
- **Asleep or awake.** A sleeping unit costs nothing. The traffic wakes units onto the streets near
  the camera and puts them back to sleep when they leave its view. During a fight the mod wakes
  them itself (§2.6) and keeps them awake wherever the camera looks (`bf-keep-unit?`).
- **Caps.** Each pool has a `want-count`, rewritten every frame by `traffic-manager-method-22`.
  The mod's one-line change there asks `bf-want-count`, which returns the battle's caps
  (`*bf-pool-caps*`) during a fight.

| Unit | Process type | Pool | Side |
|---|---|---|---|
| Blue guard | `crimson-guard` | `guard-a` | Freedom League (stock) |
| Red Krimzon Guard (Jak 2 model) | `crimson-guard` | `guard-a` | Krimzon Guard: registers as a robot, so the stock hatred sends it against the guards |
| Blue jetpack guard (Jak 2 model) | `flying-turret` | `flying-turret` | Freedom League: registers as a rifle guard |
| Red jetpack guard (Jak 2 model) | `flying-turret` | `flying-turret` | Krimzon Guard |
| Robotguard | `roboguard-city` | `roboguard` | Krimzon Guard (stock) |
| Spider robot | `spydroid` | `spydroid` | Krimzon Guard (stock) |
| Blue robotguard (round 46) | `roboguard-city` | `roboguard` | Freedom League: registers as a rifle guard |
| Blue spider robot (round 46) | `spydroid` | `spydroid` | Freedom League: registers as a rifle guard |

The two sides share every pool. Each new process takes the look of its kind furthest below its
share (`*bf-look-share*`, `bf-guard-skel-name`, `bf-turret-skel-name`, `bf-bot-skel-name`), from
counts the director makes every frame; its side follows from its look (`bf-unit-team`). The setup's
**units at once** count the whole city, both sides (100 to 400, 400 by default since round 80, the
author's wish; 60 to 200 until then; round 45: a side until then), half a side, which sets the caps
(`bf-caps-set!`), the same for both sides since round 46: at 200 a side, 80 guards, 40 jetpacks, 40
robotguards and 40 spiders. Spargus always has `BF_SPARGUS_AT_ONCE` (50) a side, its setup without
the row (30 until round 80). Since round 58 half the
guards of each side carry a rifle and half a grenade launcher (the red ones by their look's share,
the blue ones by a hash of their pid, `bf-guard-weapon`); until then three in four had a rifle, the
author finding the infantry mostly riflemen.

**The blue robots.** Jak 3's own robotguard and spider robot, their red texels turned blue
(`bf-robot-blue` and `bf-spider-blue` in `models.jsonc`, the transport's rule; a turn of 210
degrees, matched on screen to the blue guards' armor: 217 put the robots at a hue of 221 against
the guards' 214), built with one clip
each: like the red guard, they take the stock art group (`roboguard-city`, `spydroid`) as the one
their clips are looked up in (`bf-guard-clips`), the skeletons being the same. They register with
the attack controller as rifle guards, as the blue jetpack does (`bf-attacker-type`, called by each
type's `citizen-method-215` in `roboguard-city.gc` and `spydroid.gc`). Until round 47 those two
methods still gave the Krimzon Guard's types (9 and 11): the blue robots and the blue guards took
each other as foes and fought at no damage all battle long, so the blue guards never marched, and
the red guards found no foe (none of their samples hostile in a minute).

**Reloads.** The stock rifle guard plays its reload between two bursts of one to three shots, and
loops it while its foe is dead; the grenade guard plays its own whenever it stands at its spot.
During a battle a guard with rounds left keeps its ground instead (`bf-guard-hold?`), one with a
full magazine and no foe walks on (`bf-guard-calm!`), and a reload fills the magazine
(`bf-guard-reload-count`): the guards were seen reloading most of the time.

**The guards' drill.** The stock rifle guard fires up to three shots a burst, skips its pause between
bursts in its faction's war mode, and fires as its fire clip begins, wherever it faces. A battle's
guard (`bf-guard-drill?`, `guard-rifle.gc`) fires one or two shots a burst, waits 2 s more than the
stock pause between bursts (`bf-guard-pause`: 4.5 to 6.5 s), aims 0.3 s, its rifle shouldered and
turning to its foe, before its first shot, holds each shot's pose through the clip's blend, and
holds its fire at a foe more than 20 degrees off its way. In scenario 138, 7.3 shots a guard a minute
before (29 of 366 off the foe's way), 3.7 after (none of 228).

**No blows.** The guards and robotguards of a battle keep to their guns: each way into a rifle butt
or a robotguard's punch asks `bf-melee-ok?` (six MOD lines in `guard-rifle.gc`, `guard-grenade.gc`,
`guard-tazer.gc`, `guard-states.gc`, `guard.gc` and `roboguard-city.gc`), and a robotguard shoots at
close range too. The spider robots bite and Baron Praxis strikes as before.

**Shots in a side's color.** A Freedom League unit's guard shot (the player's too) is drawn with
blue copies of the shot's parts (parts 5227 to 5231 swapped into `*part-id-table*` for the call,
`bf-shot-swap!`), in guard-shot's two draw methods; the jetpacks' shots, a type derived from it in
level code, take them at their creation.

**Allies pass through the player.** During a fight a collide-cache fill for Jak leaves out the units
of his side (`bf-cache-drop-allies!`), and a fill or an overlap test for one of them leaves Jak out,
his root prim's collide-as cleared for the call (`bf-fill-for`, the `find-overlapping-shapes`
wrapper). Foes still collide.

**No reaction to a hit from one's own side.** A unit's own side's hits already dealt no damage
(`damage-enemy-from-attack!`), but the stock reaction still came (`msg-for-incoming-attack`: a
flinch, a knock-down), and a knocked flying turret explodes: the Freedom League's jetpack guards
died that way, every one of its 74 jetpack deaths in 90 s (round 46, scenario 132). During a fight
the reaction step returns none for a hit from the unit's own side (the `nav-enemy` override, which
`citizen` and `roboguard-city` call as their parent method).

**The units alive.** The top left corner counts each side's units awake on the map, the player on
theirs (`bf-draw-alive`, from `*bf-unit-dots*`), each in its side's color, while L3's overlay is on
(round 73, the author's wish; always until then).

**Reserves and losses.** The setup's **units per side** (500 by default) are the reserves, the
Battlefront tickets. A unit really dies once, in `traffic-tracker` `set-process-to-killed`
(`traffic-engine.gc`), which calls `bf-unit-killed`: the loss is counted there, and for a unit the player killed
(`bf-player-kill?`: Jak or one of Krew's clones hit it last, within 5 s, `bf-hit-by`) a pickup may be
queued (`bf-queue-drop`, spawned later by the director: the unit's death runs on the traffic
manager's small stack).

**Deaths out of view.** A unit knocked to 0 hit points by another unit, out of view or over 110 m
from the camera, skips its death: the stock knocked state sends it to `die-fast` at once. There, a
guard's process ended (the state's code returns at once, and a process whose code returns is
deactivated), and a robotguard, spider or jetpack went to sleep: the traffic engine heard of
neither, so no loss, no pickup and no respawn wait were counted. Most deaths of a battle happen
there: round 47 counted no guard death in 150 s. During a battle the mod's `die-fast` for
`crimson-guard` and `kg-squad-member` (`battlefront-city.gc`, round 48) reports the death
(`cleanup-for-death`: `'child-killed`, then asleep). Jak 3's protect missions put their own units to
sleep the same way (`assault-enemies.gc`), without the report.

**Speed.** The units walk and run faster than the stock ones (`*bf-unit-pace*`): the guards 1.6
times the stock, the jetpacks 1.5, the robotguards on foot 1.6 (round 81, the author's wish: as fast
as the guards, whose stock walk and run speeds are theirs; 3 before), the spiders 2.4. A rolling
robotguard keeps `BF_ROBOT_ROLL_SPEED` (`bf-city-roll!`). A clip covers its stock
ground times the kind's stride (`*bf-unit-stride*`), and plays at the pace over the stride: the
guards' stride of 1.3 plays their walk and run 1.23 times as fast. With the stock ground (round 36)
the guards' clips played 1.6 times as fast and looked sped up; with a stride of 1.6 their feet slide.

**Pickups the battle does not know.** A stock unit's random ammo pickup (`ammo-random`, 43) at
times reached `birth-pickup-at-point` unresolved, which printed "ERROR: unknown type of eco 43"
(179 times in one 150 s battle); during a battle `verify-pickup-type` turns it into none.

**The Freedom League's shine.** A build-actor model's envmap shine is tinted by the merc extra info
build-actor writes for each effect, always orange (255, 161, 102). The blue robotguard, spider,
jetpack and transport, recolored from red, shone orange; `bf-blue-shine!` (`battlefront-h.gc`)
writes the mirrored blue tint (102, 161, 255) into their loaded art, once a second during a battle
and as each blue transport starts. The blue robotguard takes the stock robotguard's own dim grey
(85, 85, 85, `*bf-robot-shine*`, read from `roboguard-city`'s art) instead: the blue tint made it
about three times as bright as the red one (round 52).

**The champions.** Once a side has lost 10 % of its units (50 with unlimited units; 20 % and 100
until round 58, the author asking for them sooner, round 59), its champion
comes to fight for it, once a battle (`bf-boss-update`, `battlefront-baron.gc`), at its point nearest
the player: Baron Praxis for the Krimzon Guard (round 49), Ashelin for the Freedom League (round 53).
Each process knows its side (`bf-boss` and `bf-boss-body` `team`, `bf-boss-team`); the globals are
arrays by side (`*bf-boss-ref*` champ, `*bf-boss-done*`, `*bf-boss-hps*`, `*bf-boss-pos*`). The
Baron, as the first champion:

- **Two processes, as the player has.** `bf-boss` is the Baron drawn and moving himself, a
  `bf-avatar` of the Baron's class: the class's code reads his own pad (`bf-baron-pad-of`), side
  (`bf-baron-team`) and aim, so his moves, blows and eco ball are the player's Baron's.
  `bf-boss-body` is the shape the units aim at and hit: a process-focusable with the guards'
  collision, registered in the attack controller as a unit of his side (`bf-city-boss-attacker!`:
  a Krimzon Guard robotguard, type 9; Ashelin's as a Freedom League rifle guard, type 4), put at his
  chest each frame.
- **His thinking** (`bf-boss-think`) presses his pad: the nearest foe within 80 m, else the nearest
  Freedom League unit anywhere, else a point to take; a slash, a spin among two foes or more, a jump
  and plant every fourth blow, his eco ball at 8 to 40 m; a jump, then a way around, when stuck.
- **His health and armor** are his class's (§2.3, `bf-boss-hp-max`, `bf-boss-armor`, round 62):
  80 points and 3 of armor, Ashelin's 60 and 2. The player's double damage is not dealt to the
  champions. Until round 61 he had 300 points of a scale where a guard had 24, Ashelin 100.
- **Hit reactions** (round 60, the author's wish). Ashelin and the Baron, the player's and the
  champions', play their hit clip as a hit hurts them, their move broken off, and no attack hurts
  them meanwhile (`bf-avatar-hurt!`, `hurt-until`: the player's through `target-attacked`, the
  champion's through `bf-boss-body-hit`); a new reaction comes 1.5 s after the last at the soonest
  (`BF_HURT_GAP`), the hits between hurting unplayed, so a crowd's fire cannot hold them in it.
  Hers (round 79, the author's wish: the hit of his Mixamo `Hit Reaction.fbx` at Jak's pace) is its
  0.5 to 2 s part put on her (`make_ashelin_clips.py` `ashelin-hit`, the studio clip `m hit
  reaction`), played 2.7 times as fast (`BF_ASH_HIT_RATE`: 0.56 s, Jak's `hit-from-front` 0.53 s;
  scenario 226 counted 26 frames of it over `BF_ASH_HURT_TIME` 0.45 s); Jak's `hit-from-front` from
  round 73 to 78. The studio reads an FBX's first take only (`clips[0]`), and that file's first take
  was one frame: it went in through Blender (the longest action kept, exported as glb). With the
  Baron's knock back on the ground (round 74): her `roll-vel` pushes her away from the blow at
  `BF_BARON_KNOCK_SPEED` for `BF_BARON_KNOCK_TIME` (her speed factor 1 for that time, 0 after while her
  hit plays), 1.18 m measured in scenario 200. Round 73 had taken it out after three runs of scenario
  195 stopped 0.35 s into her hit; those stops came with probe screenshots taken during recordings,
  and two runs of scenario 200 with the knock back ran clean, so their cause is not proven. Jak 3's
  `ashelin-blue-hit-front0` until round 73. His (round 63, the author's wish: a reaction
  like Jak's) is a recoil made by `make_baron_clips.py` (0.6 s: chest and head thrown back, arms
  flung out, knees bent), with Jak's knock back and blinking: pushed back at 8 m/s for 0.15 s
  (`BF_BARON_KNOCK_SPEED`, `BF_BARON_KNOCK_TIME`, 1.5 m measured) and hidden a twentieth of a second
  in two while it runs (`bf-baron-update`; 17 of 40 frames measured). The capture it replaced, an
  impact pose of 0.83 s, hardly moved. His
  health bar shows within
  60 m of the player (`bf-draw-boss-bar`, Ashelin's blue bar above his red one; 110 x 4, the name at
  scale 0.3, since round 75, half its size before). On the L3 map each champion alive is a disc of his
  side's color in a white ring, 2.7 across in 3.6 (`bf-draw-map-marks`, `*bf-boss-pos*`).
  **Champion against champion** (round 75, the author's report: they never fought): the champions
  are in no unit dot, so `bf-boss-pick-foe` and `bf-boss-pick-goal` also take the other side's
  champion (`*bf-boss-ref*`, `*bf-boss-pos*`). A champion's strikes probe every shape near, and
  found the other champion's process rather than his body: `bf-boss`'s `'attack` event now hands such
  a blow to his body, the sender kept. Scenario 208: Ashelin 8 m from the Baron, each the other's foe
  414 frames of 865; the Baron went from 80 to 72 points, Ashelin from 60 to 0. The other side's
  units within 40 m turn onto a champion (`bf-city-retarget`, `bf-city-boss-pull!`): the battle's
  hatred keeps a unit on its foe until it dies, so none picked him before.
  **The player's blows on a champion** (round 77, the author's report: a player champion's blows never
  hurt the other): the player's strikes (`bf-jak-strike`, `bf-sig-gun-strike`) find their foes in
  `*actor-hash*` (`fill-actor-list-for-box`), and `bf-boss-body` was `hit-by-others`, which files a
  shape in `*collide-player-list*` alone. It is `usually-hit-by-player` since, which the actor hash
  holds (the collide-list mapping: Lisp wiki, jak3). Scenario 214: six thrusts of the player's Baron
  on the AI's Ashelin took her health down. The Oracle's body and Krew's clones keep `hit-by-others`.
  **An AI champion's blows on the player** (round 79, the author's report: the Baron's blows, AI or
  player, never reached the other champion). The actor hash is built from
  `*collide-hit-by-others-list*` alone (`actor-hash.gc`), and Jak's shape, made `hit-by-others`, sits in
  `*collide-player-list*` (`logic-target.gc`): `fill-actor-list-for-box` never returns him, so no AI
  champion's sword, kick or clone ever struck a player champion. `bf-fill-blow-shapes`
  (`battlefront-h.gc`) adds Jak's control after the hash's shapes, and every probe of a blow uses it
  (`bf-baron-strike`, `bf-jak-strike`, Krew's clones). Scenario 225 (run r79-225): the AI's Baron
  took the player's Ashelin from 16 to 0 in 8 s, 3 of his 8 blows hurting; the AI's Ashelin now holds
  her ground within 5 m of him (`BF_ASH_HOLD_NEAR`).
- **Knockdowns** (round 77, the author's wish: thrown to the ground by an enemy blast or a shotgun
  blast, then a get-up; Krew none). `bf-avatar-hurt!` takes the attack's sender: one of
  `bf-knock-attack?`'s types (`explosion`, `vehicle-grenade`, `vehicle-grenade-deflect`, `bf-rocket`,
  `bf-grenade`, `bf-lob`, `bf-eco-ball`, `gun-red-shot`) on a class with a knockdown (`bf-knock-span`:
  Sig 0.6, 1.0 and 1.03 s, Ashelin 0.5, 0.97 and 0.9 s, the Baron 0.9, 0.4 and 1.28 s since round 79
  (1.13, 0.5 and 1.6 s in round 78, the author finding them slow);
  0 for Krew) asks one (`knock-new?`, the way from the sender in `knock-yaw`), its three moves covered
  by `hurt-until`. It comes before the hit reaction's own check: in scenario 215's first run a crowd's
  fire kept Sig in his hit clip and a grenade at his feet did nothing; not during a knockdown
  (`down-step`), and not during the Baron's plant. The player's own blasts never knock the player
  (the target's handler passes no sender when the attack's owner is the player). The class's update
  plays it as three whole-body moves (`bf-knock-step`: 0 thrown, 1 down, 2 up as `melee-until`
  passes), facing the blast, sliding away from it at `BF_KNOCK_SPEED` (9 m/s) slowing to 1/e every
  `BF_KNOCK_SLOW` (0.2 s) while thrown; Sig drops his charge and his volley's hold. The champion's
  body hits come through `bf-boss-body-hit`, so the AI's Ashelin falls too. The clips are made at
  install (`models.jsonc`): Ashelin's from Jak 2's `ashelin-knocked-back0` and
  `ashelin-knocked-back-land0` (her landing cut at key 9, its key 8 held 20 keys, then keys 8 to 35,
  a back roll); Sig's from `sig-hard-hit0`, then a tween to the lying pose of `sig-die-in-place0`
  (key 59) held 22 keys, then a tween to the crouch of `sig-hard-hit-land` (key 4) and that clip's
  keys 4 to 23. The Baron's (round 78, the author's wish) are Mixamo's Falling Back Death and Getting Up,
  his sword in his fist, made by `make_baron_clips.py` (`baron-knocked` 1.7 s, `baron-down` a 1 s bridge
  between the fall's last pose and the get-up's first, `baron-get-up` 3.7 s), played at 1.9, 2.5 and 2.9
  times (`bf-baron-knock-rate`, round 79: 1.5, 2 and 2.31 until then; scenario 227 measured 0.9, 0.4
  and 1.3 s, his tunic drawn as at the slower pace) and hooked into `bf-baron-update` as Sig's and Ashelin's are; he does not
  blink through it. Scenario 215: Sig, under fire, went through his clips 17, 18 and 19, Ashelin through
  27, 28 and 29; scenario 216 films both with no blast to hide them; scenario 219 the Baron through 21,
  22 and 23. Since round 78 a champion's blow (`bf-champion-blow?`: the champion's body, or the player
  playing a champion) hurts during a reaction or a knockdown too: a crowd's fire kept the champions in
  their reactions, and the Baron's combos seemed to do nothing to them.
- **Grenades sent back** (round 77, the author's wish: the champions' blows send the infantry's
  grenades back). The guards' grenades are `vehicle-grenade-deflect` (cty-guard-projectile.gc, in
  CWI: matched by type symbol), whose own handler turns an `'attack` with `penetrate` `spin`, moving or
  sitting, from a process other than its owner, back at its owner, the sender its new owner. Every
  frame a blow strikes, `bf-return-grenades` (from `bf-jak-strike` and `bf-sig-gun-strike`) walks the
  active pool (`bf-return-grenade`) for such grenades of the striker's foes within the blow's spheres
  plus 0.5 m and sends them that attack from the striker (the champion's body for an AI champion);
  for the player the grenade's owner becomes `*target*`, so its blast is Jak's. They are in
  `*collide-hit-by-player-list*`, not the actor hash, hence the walk. Scenario 215: a grenade held
  1.6 m before Sig, its owner a red guard, sent back by his Square at 59 m/s, the player its owner.
  Round 78 (the author's wish: every grenade but Krew's missiles and Sig's): the walk also turns the
  mod's own grenades of a foe (`bf-grenade`, the robotguard's; `bf-lob`, Ashelin's) back at their
  thrower (`bf-return-mod-grenade` in `battlefront-ashelin.gc`: a lob in a new arc to the thrower's
  feet at `BF_RETURN_LOB_SPEED`, a straight grenade at its chest, its life counted again), the striker
  its owner, so its blast hurts the thrower's side. The player Sig's `bf-lob`s (his volley) are left
  alone, and the rockets (`bf-rocket`: the jetpacks', Krew's missiles) are no grenades. A guard's
  rifle butt sends grenades back too (`bf-jak-strike`). Scenario 221.

**Ashelin, the Freedom League's special character** (round 53, `battlefront-ashelin.gc`), on its
class page's fifth row with the setup's special characters on (as the Baron on the Krimzon Guard's),
60 points of health and 2 of armor, as a class and as the champion (§2.3):

- **Her model** is Jak 3's own (DESOASIS's `ashelin-lod0`), made at install by `mod_models.py`
  (`models.jsonc` `bf-ashelin`, CTYPESC): her red (top, shoulder pad, buckle, shoe plates, badge)
  turned 216 degrees to the blue guards' blue, her hair and face kept. Her model has one pistol, on
  a `gun` joint the clips key into her right hand; `mirror_props` copies it into her left hand,
  mirrored through the grip read from her firing clip. Until round 70 only one pistol showed (the
  author's report): the copy is a second primitive of the same material, and both the decompiler's
  merc replacement (`decompiler/level_extractor/merc_replacement.cpp`, which bakes a custom model
  into the level's `.fr3` the PC renderer draws) and build-actor (`goalc/build_actor/common/MercExtract.cpp`)
  kept one draw per material, the second primitive's indices overwriting the first's. Each keys its
  draws by material and primitive since (`task build-release-decomp`, `task build-release-game`,
  then `task extract`); scenario 185: a pistol in each hand.
- **Her clips** (round 55, the author's wish: Jak's body moves on hers) are Jak's own clips of the
  player's extraction (`jakb-lod0`: his idle, run, walk, jump, flip out of a roll, crouch, walk aside
  with his gun, spinning kick, and roll with his gun in hand), each written into a glTF of its own and
  put on her skeleton with the Jak Animation Studio (`apply_mocap`, 30 keys a second: the studio
  reads Jak's joint names), then cut, chained, reversed and named by
  `scripts/battlefront/make_ashelin_clips.py` into `custom_assets/jak3/models/bf-ashelin-clips.glb`
  (joint keys only, as the Baron's): the hips' travel goes on `main`, the loops are
  closed, the root's travel across dropped. Jak runs and crouches on bent legs his short body hides:
  on hers the feet floated 0.4 m over the ground, so her body is lowered until her lowest foot
  touches it. Her run is her own (`ashelin-run0`, her two pistols in her hands: Jak's did not suit
  her, round 56), 9.12 m a second at rate 1. Her walk backward is his walk with his gun aimed,
  reversed, her standing up his crouch reversed. Round 56, the author's review of each clip: Jak
  looks at the ground and his head turns aside, so on her jump, crouch, roll, walk backward, throw
  and punch her head is held as in her idle, looking ahead the way she goes
  (`level_head`; it first followed her hips, which swung it as she ran; less as her chest leans
  over in a roll); her chest's two joints (`ltitA`, `rtitA`) stay at rest,
  the studio pulling them up to a metre away; two chained animations fade into each other over
  0.25 s (`fade_in`: his kick's two halves were 94 degrees apart). Jak's spinning kick stayed rigid
  on her (her leg raised stiff, her body still): her kick is round 54's captured spinning kick
  (`m kick`), her head left to it. Her walk aside to the right is her walk to the left played
  backward, her arms as they are (the mirror put them otherwise). Her punch (round 60) is Jak's,
  `attack-punch` then `attack-punch-end`. The studio's copy kept Jak's swing of his torso but not
  where it starts (his shoulders turned back 90 degrees first), so she ended turned 90 degrees too
  far, her fist out to her side: since round 61 `match_jak` puts her body on Jak's at each key, read
  from the extraction's `jakb-lod0` (her hips, then her chest, turned about the up axis to the
  headings of Jak's thighs and shoulders; each arm a two-joint arm reaching where his wrist is from
  his shoulder, in the share of his arm's length, its elbow pointing as his). His fingers grow as on
  him (`fist_scale`: his fingers' scale keys, up to 2.58 times; the game scales a joint alone, its
  children keeping theirs). Her hand does not (round 61): her pistol is skinned to her hand, and in
  round 60 it grew with it, the author seeing her arm swollen. Rounds 56 to 59 had a pistol whip (`make_butt`, removed): a
  left hook then a right hook with her pistols' butts, from her firing pose (both pistols aimed) to
  her firing pose, ready to shoot: her chest turning 45 degrees into each, her elbow high, her fist
  swinging from her side across before her face, the other fist guarding by her chin, her legs held
  in Jak's gun stance (`hold_stance`), landing 0.22 and 0.52 s in, 1.0 s in all (Jak's own blow of
  his gun's butt, two-handed, lunging wide and ending turned aside, was not the author's). Her jump
  kick is her spinning kick in the air: the captured kick's turn and kick (0.2 to 1.3 s), her
  standing leg folded as in Jak's jump (`LEG_TUCK`), its kick 0.47 s in. Her reload is her own lowering and raising of her pistols with 1.1 s between them made by
  `make_reload` (two-joint arms reaching set places): her right pistol before her chest while her
  left hand takes a magazine at her left hip and pushes it into its grip, then the other way, the
  magazine full 1.57 s in, 2.23 s in all. Her grenade throw is made by the script on Jak's gun stance
  (`make_throw`, two-joint arms reaching set places): her left hand to the pocket on her hip, the
  grenade brought before her chest where her right hand pulls the pin, her chest turned and her arm
  back, then over her shoulder and down across her: 41 keys, which the game plays in 0.67 s
  (measured, scenario 153). The grenade leaves her hand at its highest, 0.43 s in
  (`BF_ASH_THROW_AT`, round 62, the author's wish: until then at 0.93 s, after her arm had thrown,
  and she stood still at the clip's last key until 1.33 s).
  At install `mod_models.py` makes her clips from that file and from her rip
  (`made_from`, `made_clips`): her fingers closed on her grips as in her own firing clip
  (`pose_from`, `mirror_limbs` for the left hand), her right pistol kept in her right hand (`attach`,
  and since round 56 bound to it, `mirror_props` `rebind`: her firing on her arms over her legs' clip
  moved her hand without the gun joint, which hangs on the root, and her pistol left her hand);
  her own cartwheel to the left and its mirror to the right; her
  holstering and drawing as her reload; her hit and her death; and her
  firing (`fire`): her own shot and its recoil (`ashelin-standing-fire`, her pistol kicking up), her
  left arm its mirror half a loop later (`mirror_limbs` with a `shift`). The mirror takes each joint's
  skinning matrix from the other side's, mirrored across x (S K S), so it needs no knowledge of the
  joints' axes. Their order is `battlefront-h.gc` `BF_ASHELIN_CLIP_*`. Round 54's other Mixamo
  clips and the Baron's kick stay in the studio creation, unused.
- **Her clips' pace.** They are built 30 frames a second (`game.gp` `:framerate 30`), and build-actor
  gives every clip speed 1, so the game plays one frame a 60th of a second at rate 1: twice the clip's
  own time. Her far flip (0.6 s of keys) at the rate meant for 0.6 s ended halfway through her 0.67 s
  in the air, tucked the rest of it (scenario 170): `BF_ASH_FLIP_TIME`, `BF_ASH_ROLL_RATE`,
  `BF_ASH_STOP_RATE` and her far flip's landing rate count in game frames since round 68. The Baron's
  are built at 60 and play at their own time.
- **Her round 68** (the author's report). Her shots and reload were unseen since round 64: the guard's
  eased upper body (`bf-avatar-top-play` starting at 0.05, eased by `bf-avatar-top-ease`, which she
  does not run) left her arms at 5 %; hers is on at once again. Her roll (`ashelin-roll`) is lowered key by
  key until its lowest joint touches the ground (`make_ashelin_clips.py` height "contact"): Jak's
  roll turned about her hips' height, her head and shoulders rolled over in the air. Her far flip
  spans her whole flight (her clips' pace, above), and its landing plays whatever her speed from the
  frame she touches the ground. The stick let go at a run (6 m/s or more) plays Jak's fast run's stop
  (`ashelin-run-stop`, `jakb-run-to-stance-fast` put on her by the studio, `BF_ASHELIN_CLIP_STOP` 26, 0.8 s).
  Scenario 170: her arms' weight 1.0 at her shots and through her reload; the far flip's clip from
  frame 0 at take-off to 17 at landing (before: 17 halfway up).
- **Her round 69** (the author's reports). Her first shot waits for her arms: arms down (no shot for
  `BF_ASH_ARMS_DOWN`, 0.6 s), R1 plays her firing clip's first frame on her upper body at speed 0, its
  weight eased from 0.05 to 1 over `BF_ASH_RAISE` (0.12 s), and the shot leaves then (`shot-at`).
  Each shot and its flash leave the pistol's muzzle (`bf-ashelin-muzzle`): `*bf-ash-muzzle-r*`, the
  barrel's far end in the right hand's joint frame (measured on `custom_levels/bf-ashelin.glb`: its
  barrel's vertices through the hand's inverse bind matrix), mirrored for the left; until round 68 a
  shot left 0.5 m ahead of the hand along her facing, before her arms rose. Her cartwheels play at
  `BF_ASH_SIDE_RATE` 0.625 (1.25 until round 68: the clip ended halfway, she slid on, still), and the
  stick that started one is still pushed as she lands: the move now ends `BF_ASH_SIDE_LAND` (0.25 s)
  after the cartwheel's air part (`BF_ASH_SIDE_STOP`), so the clip's landing shows, still. Her far
  flip lands in Jak's jump landing as a move of `BF_ASH_FLIP_TOUCH_TIME` (0.5 s, cut by the stick or a
  button after `BF_ASH_FLIP_TOUCH_FREE`), her speed dropped, started on the frame she touches the
  ground (the flip's own move can end a frame or two before: the landing never showed with the stick
  held). L2 in the air throws a grenade on her arms (`lob-at`), as on the run. Scenario 178: the first
  shot 0.15 s after R1, her arms' weight 1.0 then, the muzzle 0.59 m from her hand, 0.82 toward her
  aim; each side flip's landing 12 frames still; the far flip's 15 frames still, the stick held; a
  grenade in the air; her death watched to its end, the model gone at 4.6 s.
- **Her round 70** (the author's reports). Her roll is Jak's own (`make_ashelin_clips.py`: `duck-roll`
  then `duck-roll-end`, still lowered to the ground; Jak's roll with his gun out, `gun-duck-roll`, until
  then, which the author found less clean). Hit in the air, her hit plays on her upper body alone
  (`bf-avatar-top-play`) and her flight goes on: as a move, it held her still up there. Her hit blends
  into her next clip over `BF_ASH_HIT_BLEND` (0.3 s, `bf-guard-blend`): it cut to her idle, walk or run.
  Scenario 185: she fell on, hit in the air; both pistols seen.
- **Her firing on her upper body.** A `top-anim-joint-control` (as the guard classes' weapon clips,
  and Jak's gun clips on his arms) plays her firing clip over her legs' clip on her chest, neck, head,
  arms, pistol and fingers (`BF_ASHELIN_UPPER`: a joint's bit is its node index minus 1; round 56
  added her chest, neck and head: her firing clip's chest is turned 41 degrees to her left, Jak's
  walk backward's 50 to her right, and her arms, on the legs' clip's chest, aimed aside; her firing
  clip's head raised by the script, `ashelin-pistols-fire`). Her right pistol's shot
  pushes it at 1.14 times its pace (two shots, 0.5 s, a loop) from 0.118 of it, where its right
  recoil begins (`BF_ASH_FIRE_FROM`: from its start, each recoil came 0.09 s after its shot, round
  57), her left pistol's recoil coming with her left pistol's shot; let go, her arms go back to her
  legs' clip. Her reload plays there too (round 57): she runs, walks or jumps while she reloads, and
  fires again once it ends. A move (kick, throw, roll, flip) takes either off, a reload not yet
  done with it.
- **Her moves** (rounds 54 to 56, the author's buttons and Jak's; since round 56 no clip of hers
  plays faster than about 1.25 times its pace, the author finding them "ultra fast" in the game) are the Baron's (his collision,
  probes, stick, acceleration and lean): she runs at 13.5 m/s (9 until round 57; 1.5 times, the
  author's wish, round 58), her own run clip with its stride widened 1.3 times at install
  (`make_ashelin_clips.py` STRIDE: 11.3 m a second at rate 1, so it plays 1.2 times its pace, where
  the plain clip would have played 1.48 times), and every loop plays at the rate her feet cover the ground she covers
  (`BF_ASH_*_GROUND`, printed by the script: no sliding, the author's wish); X jumps 4.5 m, X again
  in the air 3.5 m more with her flip (0.2 s after the first at the soonest: a press was read on two
  frames); R1 held (Square until round 56) fires her two pistols in turn toward the crosshair (a shot every 0.25 s, 4
  points each, blue: the guards' shot), facing it and walking at 2.6 m/s with her walk, her walk
  aside or her walk backward by the way she goes, or running at full speed with her run when the
  stick is pushed far within 40 degrees of her aim (`BF_ASH_AIM_AHEAD`, round 56); 10 rounds a magazine (`*bf*` mag
  `BF_WEAPON_PISTOL`), 150 more carried (Jak's yellow ammo, the stock pickups refill it), an empty
  magazine or Triangle reloading it on her arms, one pistol then the other (2.23 s, the magazine
  full 1.57 s in); L1 held crouches (let go, she stands up); L1 with the
  stick pushed rolls her that way as Jak rolls (10 m/s for 0.32 s, then slowing to a stop by 0.9
  s), and X during the roll jumps far with her flip (3.5 m up, 15 m ahead; Jak's 3.52 and 17.3),
  its clip paced over her time in the air, and lands into the run her stick asks for (its 22 m/s
  slid on before round 57);
  her punch and kicks turn her at once the way the stick points, her own heading with the stick let
  go (`bf-blow-yaw`, round 77, the author's wish; scenario 216: running to the camera's right, her
  punch 0 degrees off her run);
  Circle kicks all around her (a captured spinning kick from 0.12 s, its still start cut, played 1.6
  times as fast since round 61: 14 points 0.34 s in, 0.83 s in all; 0.61 and 1.34 s before), and
  in the air flies ahead at 7 m/s with her spinning jump kick (14 points 0.47 s in, ending where she
  lands, into her run as her far flip); Square punches as Jak (16 points 0.2 s in, its clip 1.93 s;
  round 60, the author's wish; a left then a right hook with her pistols' butts, 12 points each, in
  rounds 56 to 59), lunging ahead as he does (round 61, measured on Jak in the game by scenario 149:
  30 m/s at once, then slowing to 1/e every 0.07 s, about 3 m in his punch's 0.35 s; the player
  free to move then, his punch's end being his stance's). Her blows strike with Jak's own hitboxes
  (round 61, `bf-jak-strike`): her kicks with his spin kick's, her punch with his punch's (below,
  "Jak's hitboxes"); R2
  with the stick to a side cartwheels her 9.2 m that way across the camera's heading, moving only
  while the cartwheel is in the air (0.107 to 0.853 s, as Jak 3's Ashelin moves through its loop
  alone, `ash-states.gc`), standing still for its landing (round 57: she slid on), the clip's own
  rise her jump; L2 (R1 until round 56) throws a grenade overhand (`bf-lob`, the robotguard's red gun
  3 grenade falling in an arc, 10 a life: its velocity is its fall alone, `bf-lob-fall`, the guard
  shot's own steering having kept it straight until round 57). A move's parts follow its clip, which
  can start up to 0.3 s late while the avatar waits for a free blend channel, and the same move twice
  plays its clip again. Since round 58 (the author's report: her moves held her still to their
  clips' end, breaking the rhythm) the stick or a move's button ends a move once its part that counts
  is done (`bf-ashelin-free-at`: her spin kick 0.33 s in and her punch 0.3 s in, as Jak's (round 79),
  her dive 0.3 s into its landing,
  her throw 0.1 s after the grenade, her cartwheel at its landing, her roll 0.15 s into
  its slowing, standing up at once): she runs, jumps, fires or starts the next move at once. L2 with
  the stick pushed throws her grenade on her arms over her run (`lob-at`, the throw clip on the
  upper body as her reload), her legs running on; standing, her whole body throws as before. Back on
  the ground after 0.3 s in the air she plays Jak's landing (`ashelin-land`, Jak's jump-land, 1.07 s)
  while she stands: her run takes over at the stick as Jak's does. Out of her far flip (`land-clip`
  `BF_ASHELIN_CLIP_FLIP_LAND`, chosen as she goes up) the landing is a move of its own, below. The gun HUD shows the author's red pistol (round 57, `bf-pixel-icon-of`, the
  yellow rifle's icon hidden under it; since round 74 the author's new drawing,
  `scripts/battlefront/pistol-icon.png`, in the red gun 1's red with every black pixel clear, its
  trigger guard's inside included: `make_hud_icons.py` `RED_GUN` and holes), her magazine (10 yellow shells), her grenades (10 dark
  shells beside them) and "magazine/carried".
- **As the champion** (`bf-ashelin-think`) she keeps 10 to 24 m from her foe, holds her ground
  within 5 m of it (`BF_ASH_HOLD_NEAR`, round 79: backing off, she ran from the Baron, who runs
  faster), kicks one within 3 m at most every 0.6 s,
  fires bursts within 36 m (her magazine reloading itself, without end), throws a grenade at a foe
  beyond 12 m every 4 s, flips aside every 2.5 to 4.5 s, and jumps twice, then goes around, when
  stuck.

**Hard landings.** A respawn's drop from the sky (30 m) lands Jak in his hard landing
(`target-hit-ground-hard`), whose code waits for his painful-land clips on his root channel. Jak
hidden under the class model, they never ended, and he stood until a jump took him out. After 0.8 s
there, `bf-hard-land-release` sends him to `target-stance`.

**Jak unheard and unseen under a class** (round 73, the author's reports: Jak heard falling to the
ground, and seen while a level loads). While no class model is up (a deployment's loading, a respawn
before the model is drawn) Jak's own sounds are silent (`bf-jak-muted?`, in the mod's
`sound-play-by-spec` and `sound-play-by-name`), and his landing thud (`effect-land`, from
`target-land-effect`) is always silent under a class model, its dust kept. The loading page hides
him too (`bf-black-hide` left him drawn), his bones still computed each frame (`bf-target-bones!`).

**Deaths in purple sparks** (round 73, the author's wish). A guard's class model plays its death clip,
then dissolves in the game's enemy fizz (`bf-avatar-die`, `bf-avatar-fizz-out`); since round 73 the
special characters do the same after their own death clips (their last pose held 4 s until then),
and so do the AI champions (`bf-boss` die state; the pose held 3 s until then). Scenarios 192, 194
and 195: Sig's, the Baron's and Ashelin's fizz from 4.5, 4.0 and 2.2 s, the model gone 2 s later.

**Units at NaN.** The stock unit code assumes it fights the player. In unit-against-unit fights a
jetpack's turn could become NaN, then its shots, then the guards those shots knocked: a unit at NaN
never dies and keeps its side's place. `bf-hover-turn-fix!` mends the jetpack's turn, and
`bf-city-nan-sweep` puts any unit at NaN back to sleep.

### 2.3 Sides, targets and damage

**Who fights whom.** The attack controller (`cty-attack-controller.gc`) picks each unit's target
from a hatred table indexed by unit type. During a fight `bf-city-apply-hatred` writes the battle's
table every frame (the stock game rebuilds it at each reset), and twice a second
`bf-city-retarget` makes units look again: the nearest foe they can see, a foe within 40 m stopping
their march. A thin background probe from the unit's eyes to its foe (`bf-city-sees?`) passes over
a foe behind a wall. The player's own side never targets him.

**Health and armor** (round 62, the author's table). Every class and unit has its health in points
and an armor; a hit's points less the armor of the one it hits are taken off, 1 point at least
(`bf-armored`, `*bf-class-hp*`, `*bf-class-armor*` in `battlefront-h.gc`):

| Class or unit | Health | Armor |
|---|---|---|
| Guard (blue or red) | 30 | 2 |
| Jetpack guard | 20 | 1 |
| Robotguard | 35 | 3 |
| Spider robot | 15 | 0 |
| Baron Praxis | 80 | 3; no hit hurts him in his guard (L2) |
| Ashelin | 60 | 2 |
| Krew | 70 | 2 |
| Sig | 100 | 3 |
| The Oracle (Spargus) | 4800, its shield 1200 first (round 63: doubled) | 0 |

The author gave the guards', the Baron's and Ashelin's, and Sig's health (more than the Baron's); the jetpack's, robotguard's and spider's
armor was balanced with the damages, every one of round 61 raised by a quarter with the health:

| Attack | Damage | Attack | Damage |
|---|---|---|---|
| Rifle shot | 10 | Robotguard shot, Ashelin's pistol | 5 |
| Grenade, rocket, Ashelin's grenade | 25 | Jetpack shot | 8 |
| Tazer | 32 | Rifle butt, robot punch, dive kick | 12 |
| Spider bite | 15 | Spider's blast (L1) | 40 |
| Baron: thrust, spin, plant | 20, 18, 25 | Baron's green precursor shot | 32 |
| Sig: scatter shot, blast, blow | 14, 30, 20 | Sig's grenade | 25 |
| Ashelin: punch, kicks | 20, 18 | A health pack gives back | 4 |

Two wrappers turn points into the game's units:

- For units, a `damage-enemy-from-attack!` method on `nav-enemy` takes the attack's share of the
  unit's hit points, less its armor (`bf-unit-armor`), nothing from a unit of the same side, and
  counts the player's kills.
- For the player, the `target-attacked` wrapper refuses his own side's attacks and takes the
  others, less his class's armor (`bf-player-armor`), as the same share of Jak's health ring. The
  ring always shows all its 16 places (`BF_HEALTH_DOTS`, the most `hud-classes.gc` draws), whatever
  the class's points: a spider of 15 points and a guard of 30 both start with 16 green dots and lose
  them in the share of their points a hit takes.

**Only the player's kills leave pickups** (round 73, the author's wish; blue eco alone since round 58):
`bf-unit-killed` queues a drop (`bf-queue-drop`) only when `bf-player-kill?` holds. Scenario 193: a
unit last hit by a guard left none, one last hit by the player its pickups.

**Pickups by class** (round 68, the author's wish: ammo only for the characters who carry it, eco only
for those who need it). Six units in ten the player kills leave a pickup, drawn from two bags of ten
(`bf-bag-draw-of`, the author's shares: eco 3, ammo 4, health 3; yellow 6, red 3, blue 1 of the ammo),
the kinds the player's class does not use left out of the draw and the shares of the rest kept
(`bf-drop-roll`): its eco (`bf-class-eco-drop`: the jetpacks' and Krew's dark eco (Krew's red until round 72), Sig's dark ammo (round 77; dark eco until then),
the Baron's green, the spider's blue, Jak's and the wastelander's dark), its ammo (`bf-class-ammo-drop`: all three for
the foot guards, Jak and the wastelander, yellow for Ashelin, none for the others), and health while
the player is hurt (`bf-player-hurt?`: Jak's health under his full bar; round 73, the author's wish);
with nothing left to draw (a robotguard at full health) no pickup. Scenario 193: Krew at full health
20 dark eco and no health pack, hurt 12 health packs of 20.
The rockets and grenades of a fallen jetpack guard or robotguard (one in ten) go only to the classes
that fire them (`bf-class-dark-ammo?`). Scenario 171 draws 60 for each class: the Baron 30 green eco
and 30 health, Krew 30 red eco (dark since round 73) and 30 health, a guard 21, 12 and 3 ammo and 24 health, a robotguard 60
health. Green and red eco are Jak 3's `eco-green` and `eco-red` pickups: green eco's particles are
Jak 3's own port of Jak 1's (`group-eco-green`), red eco's are in the debug-only `debug-part.gc` and
copied into `battlefront-player.gc` (groups 158, 159 and 171 and their parts, the same ids), as blue
eco's were. `target-handler.gc` `'get-pickup` calls `pickup-collectable!` twice, the amount 0 then
the real one: the gauges fill on the real one alone (until round 67 blue eco filled the spider's
twice, `BF_BLUE_ECO_FILL` 0.5 each, now 1.0 once). Blue eco sounds as Jak 1's too (round 73, the
author's wish, `bf-eco-sound`, `bf-eco-idle-sound!`): taken, humming, and the spider's sprint plays
Jak's crackle of blue eco held (`bf-blue-jak` on its `loop-id`).

**The magnet** (round 73, the author's wish: the pickups come to the player when he is near).
`bf-spawn-drops` keeps the handles of the pickups the battle leaves (`*bf-drop-live*`, `BF_DROP_KEPT`
64, the newest over the oldest), and `bf-drop-magnet`, each frame of a fight, sends every one within
`BF_DROP_MAGNET` (8 m) of Jak the stock `'suck` (collectables.gc: the state of the suck-in-all cheat
and Jak 1's blue eco): it flies into him. Scenario 193: a dark eco pickup 5 m from Krew flew to him,
one 16 m away stayed. Round 77 (the author's wish): for Krew and the jetpack guards (`bf-drop-auto?`),
who fight from the air, every pickup kept is sent once `BF_DROP_AUTO_WAIT` (0.4 s) old, wherever
they are; the pickups are only the player's kills'. Scenario 216: three dark eco pills born 20 m
before a blue jetpack guard all flew to him.

**No pickup in the air** (round 75, the author's report: a jetpack guard or Krew in the air took the
pickups of the units he killed, however far). Every way a collectable is taken checks the stock
`'pickups` setting (`*setting-control*` user-current `pickups`). `bf-drop-airborne!`, each frame of a
fight, turns it off while Jak is more than `BF_DROP_REACH_UP` (3 m) over the ground under him
(`bf-ground-under`), and on again once he is lower (`*bf-drops-off?*`); the magnet waits meanwhile,
and the battle's end removes the setting. Scenario 205: a jetpack guard 5.1 m up over three dark eco pills
kept them 3 s, his fuel 0; landed, he took them, his fuel 1. The far pickup itself never showed in scenarios 202 to 204.
Since round 77 it holds for the other classes alone: Krew and the jetpack guards take their pickups
in the air (`bf-drop-auto?`).

**Dark eco for its classes alone** (round 70, the author's report: it showed for every class; Krew is
one since round 73). The
stock units' facts also drop dark eco at random (`collectables.gc` `drop-pickup`: `eco-pill-random`,
`ammo-dark-light-random`); the mod's `verify-pickup-type` turns it into none during a battle for a class
whose eco is not dark (`bf-class-eco-drop` other than 0). Scenario 183: none born for the Baron;
scenario 182: born for Sig. **Green eco dimmer** (the author's report: "too bright at times"):
Jak 3's green eco pickup is additive puffs, dots and sparks circling it (parts 441 to 443), whose
overlaps flare; `bf-green-eco-dim!` halves their alpha at a battle's start and restores it at its end.
Not compared in game.

The player's shots and blows deal twice a unit's (`BF_PLAYER_DAMAGE`).

### 2.4 The player is Jak in disguise

The player stays Jak: his collision, physics, health and death are Jak's. A class only changes how
he looks and moves.

- **The class model.** `bf-avatar` (`battlefront-player.gc`) draws the class's model in Jak's place
  and hides Jak (`no-draw`). It runs before Jak in the frame, so it places itself again once he
  has moved (`bf-avatar-cam-post`, a camera-post hook), or it would trail one frame behind.
- **The moves.** The class speed goes through the `speed-mult` setting; jetpack flight, the spider's
  leap and sprint and the robotguard's roll are changes to Jak's velocity. A guard's dodge and roll
  send Jak the stock `'launch` event.
- **The camera.** `bf-cam-rig` drives the stock point-of-view camera (`cam-pov`, the one the
  city's sniper turret uses) from a bone it moves itself: behind the class's right shoulder, turned
  by the right stick.
- **The aim.** `bf-free-aim` casts a ray once a frame from the camera through the crosshair, 80 m
  long; the class weapons fire at the point it hits. Only the tazer locks a foe by itself.
- **The weapons.** Rifle shots are stock `guard-shot`s with Jak as their parent, grenades the guard
  grenade, the jetpack's rocket and the robotguard's grenade a `guard-shot` dressed as the dark and
  red guns' projectiles (`bf-rocket`, `bf-grenade`). The guard weapons spend Jak's own gun ammo, so
  the stock ammo pickups refill them; the battle saves Jak's ammo at its start and gives it back at
  its end.
- **The foot guard's transitions** (round 64, the author's wish; the guard's rig has no clip for any
  of them, Jak 2's or Jak 3's). A shot while the left stick is pushed (`*bf-stick-push*`, read by
  `bf-pad-lock!` before any lock) or Jak moves faster than 1.5 m/s plays `gun-attack` on the upper
  body (`bf-avatar-top-play`) over the walk or the run, and the player moves on; standing, the
  whole-body shot that holds him still (round 28). The upper body's weight (`top-anim` interp, which
  the stock control applies at once) rises over about 7 frames (`bf-avatar-top-ease`): a shot or a
  reload blends in, on the run too. The stick let go at a run (faster than 9 m/s in the last 0.5 s)
  goes straight to the idle, not through the walk as Jak slows (15 frames of it in the first test),
  blended in over 0.3 s while the body leans back up to 14 degrees about its feet and straightens
  (`bf-avatar-stop-lean`, `BF_STOP_*`). That lean runs from the camera's hook: it reads the avatar's
  own clock, the caller's being another (the lean was cleared at once in the first test). Scenario
  160: 6.9 m/s walking and 16.7 m/s running while firing, the upper body on 118 of 120 frames, a
  reload on the run the same, the run's idle at the frame the stick let go.
- **The foot guard's smoother moves** (round 66, the author's wish: its shots standing, walking
  and running, its jumps, its turns and its hits; the guard's own clips, none new: Mixamo's need an
  Adobe account). Its idle, walk and run blend into each other over `BF_LOCO_BLEND` (0.2 s; 0.1 s
  for any other change), the walk and the run from the same frame (both 17 frames,
  `bf-guard-stride?`), and a turn round between walking ahead and back, the same clip reversed,
  blends in as a new clip (`was-back?`). Its shots hold the aim, `gun-attack`'s first frame, with a
  recoil each shot: the clip `BF_SHOT_KICK` (0.25) of a frame on toward its raised rifle, back at
  `BF_SHOT_SETTLE`; standing on the whole body (`bf-avatar-rifle-update`), on the move on the upper
  body (`bf-avatar-top-kick`; `bf-avatar-rifle-pose` picks). The first shot waits for the rifle
  (round 67, the author's play: it left as R1 went down, the rifle still across the chest):
  `bf-avatar-fire` raises it, `gun-attack`'s first frame blended in over `BF_AIM_RAISE` (0.15 s,
  `rifle-step` 3 standing) or the kneel's clip down, and the shot leaves at `shot-at`, R1 let go or
  not, the torso turning 0.4 of the way a frame meanwhile. On the move the aim is held between two
  shots: once a push reaches its end, `top-anim` falls back to its base clip, the idle, the rifle
  down (process-drawable.gc), so `bf-avatar-top-ease` pushes the first frame again at speed 0, an
  end never reached, until `aim-until` or a reload. And the upper body is turned so the barrel lies
  on the shot's line (`bf-avatar-barrel-yaw`): the stock guard shoots side-on, its main joint turned,
  and over the walk or the run that joint follows the legs, so the rifle pointed some 60 degrees to
  the side. The turn is the joint-mod's own (world space) plus the barrel's heading off the line
  (nodes 13 to 14, the last frame's bones), so no gain and no drift. `gun-attack` swings its rifle up 1.1 m between its
  first two frames (15 a second) for one shot in 0.67 s: started over at each of the rifle's four
  shots a second it jumped up and down; played whole between two shots it still swung 1.1 m four
  times a second. The rifle stays up `BF_AIM_HOLD` (0.45 s) after the last shot (`aim-until`), then
  lowers over `BF_AIM_DROP` (standing, the idle blends in; on the move, `bf-avatar-top-ease` fades
  the upper body out); the torso turns to the aim 0.4 of the way a frame at a shot (at once before).
  A jump holds `jump-high` at frame `BF_JUMP_AIR` rising, `BF_JUMP_FALL` falling (it looped the
  whole clip, landing crouch and all, a 1.7 m gap between its ends), and lands, slower than 3 m/s,
  with the stock guard's landing for `BF_JUMP_LAND_TIME` (`notice` from frame 9, `land-until`,
  `aloft?`, `bf-avatar-guard-steps`). The kneel plays `attack-shoot-knee-start` down and
  `attack-shoot-knee-end` up (`crouch-time`, `kneel-until`). A hit taken jolts the upper body,
  `yellow-hit0` or `yellow-hit1` by the attacker's side (battlefront.gc target-attacked calls
  `bf-guard-flinch-note!`; `flinch`, one every 0.5 s, not over a reload). Scenario 164 measures each
  move's worst jolt between two frames (a joint's move less its move the frame before, in the
  model's own frame): before, after, in cm: shots standing 140, 32; walking 73, 31; running 82, 31;
  the rifle lowered 37, 16; jump 59, 34; up from the kneel 36, 19; a hit 74, 32. What is left is the
  clips' own steps (15 frames a second: gun-attack's recoil alone is 31 cm at its own pace).
  Scenario 167 measures the barrel (nodes 13 to 14) against the shot's line at each shot, round 66,
  round 67, in degrees: the first shot standing 82, 13; held standing 13, 13; walking 74 to 84, 10
  to 13; running 66 to 72, 4 to 7; kneeling 85, 5. Standing, the 13 is all pitch (heading under 1
  degree). The first shot leaves 0.17 s after R1 (0.37 s from a kneel just begun). The
  left dodge, the right one's clip drawn mirrored (round 34, the author's wish), still flips its
  pose as it ends (342 cm): a mirror is a joint flag, not a pose a blend can join.
- **The foot guard faces its run and fires once aimed** (round 68, the author's wishes). Not firing,
  it faces where it goes, as Jak (`bf-avatar-motion`: `turn` its whole heading off the camera's, from
  the stick while it is pushed, else from its velocity), and standing keeps facing where it last went;
  pushed the other way at a run (`BF_PIVOT_FROM`, 120 degrees, from `BF_PIVOT_SPEED`), it turns about
  in `BF_PIVOT_TIME` (0.3 s). Its body turns toward its heading at `BF_FACE_RATE` (900 degrees a
  second, `face-yaw`, `bf-avatar-place`), no longer at once: firing while it ran toward the camera,
  it swung round in one frame. Each weapon waits for its aim (`bf-avatar-barrel-off`, nodes 13 to 14
  against the line to the aim; `BF_AIM_TOLERANCE` 20 degrees): the first rifle shot (`shot-at`,
  `BF_FACE_WAIT` 0.4 s at most); the tazer's zap, at the stab's end (`zap-at`, `BF_ZAP_WAIT`); the
  grenade, across alone since it falls in an arc (`bf-avatar-barrel-heading-off`), on the whole body
  standing (`bf-avatar-throw-update` holds frame 12), on the upper body walking or running
  (`top-step` 4 to 6 in `bf-avatar-top-update`, its aim pushed at speed 0 while it waits). The
  tazer's recharge shows in a blue bar under the weapon's icon since round 78 (the author's wish: as
  Sig's blast bar, in place of the eco gauge; `bf-draw-tazer-bar`, `bf-tazer-level`; brighter once
  full); in the light eco half of the HUD's disc until then. It shows with the tazer in hand only
  (round 79, the author's wish; under the rifle's and the launcher's shells in round 78),
  `BF_TAZER_BAR_GAP` (34) under its icon, as wide as the other two's icons: the tazer's stock icon
  box is narrower, with the same right end, and the bar under it began half way along the icon
  (`*bf-tazer-bar-span*` keeps their span, read while the rifle or the launcher is in hand).
  Scenario 226: pictures of the three weapons, the bar with the tazer alone.
  Scenario 173: the about-turn in 18 frames from the stick's reversal (it began 0.3 s late while it
  followed Jak's slowing velocity); R1 running toward the camera, the body turned in 0.2 s and the
  first shot 12 degrees off the barrel; the zap 0.27 s after R1, 6 degrees off; a grenade walking,
  out 0.53 s after R1. AI guards are unchanged.
- **The tazer's foes** (round 66, the author's wish: 16 m, 12 before; a guard electrocuted, a robot
  its hit clip). `bf-avatar-zap` strikes as the blue gun does (penetrate `jak-blue-shot`), so the
  game keeps a unit it would kill at 1 point for a second (`fated-time`, enemy.gc
  apply-incoming-hitpoint-mods) and its knocked state ends it. A guard (battlefront-city.gc
  `bf-shocked?`, crimson-guard `knocked-handler` and `knocked-anim-handler`): the knock cut to
  `BF_SHOCK_PUSH` across and `BF_SHOCK_HOP` up, `blue-hit` looped for `BF_SHOCK_SHAKE` (0.8 s), then
  `blue-hit-land-death`, and `BF_SHOCK_FIZZ_AT` (0.4) into that fall the game's own death effect
  (`do-effect` "death-default": the merc dissolve in purple sparks, which also sends `'death-start`;
  a red guard's is the mod's purple sparks, `bf-fizz-start!`); the stock knock threw it 8 to 16 m in
  its plain knocked clip and played no `blue-hit`. Until round 68 a bare `'death-start` was sent: the
  knocked state's end sends `'death-end` once it is set, which hides the guard, so it vanished
  (the author's report). Scenario 179: shaking from frame 20, falling from 70, the dissolve drawn 15
  frames from frame 80, gone at 95. A robotguard: a plain strike that leaves it a twentieth of its
  points (`*bf-tazer-stun*` in `damage-enemy-from-attack!`), so it staggers (`knocked-small`), and the
  finishing strike at `BF_ZAP_FINISH` blows it up; with the blue gun's 1 point it blew up at once
  (roboguard-city.gc). A spider robot tumbles (`knocked0`, `knocked0-land`, 0.8 s) before it blows
  up: two MOD lines in spydroid.gc's knocked state (`bf-shock-tumble?`); the stock spider blows up at
  any knock and has no hit clip (`hit-anim` -1). A unit that dies of the shock alone gets no
  finishing strike (`bf-shock-dies-alone?`): it knocked the guard again into the stock flight.
  Scenario 165: the guard shakes 0.75 s, 0.13 m from where it stood, then falls and dies; the robot
  staggers, 0.5 of its points left, and blows up at 1.1 s; the spider tumbles, then blows up at
  0.8 s. Each foe a shock strikes, the tazer's or the spider's headbutt's, looks as Jak does
  electrocuted (round 67, the author's wish; `bf-shock-look`, a process under the foe, from
  target-death.gc target-hit-push): for `BF_ZAP_TIME` (0.8 s), every `BF_SHOCK_SPARK` (0.03 s), an
  arc from one of its joints to the ground or a wall within 10 m (`process-drawable-shock-effect`,
  lightning spec 1 with its sparks and crackle) and its `color-mult` flickering pale blue (Jak's
  `'shock` colour effect), then 1 again. Scenarios 167 and 169: the guard, the robot and the spider
  flicker (colour 1.0 to 2.5) through the shock, back to 1 after it.
- **The HUD.** It reuses the stock pieces: the gun HUD (fed by an `update-values!` wrapper), the
  health ring's eco gauges for the class gauge (`bf-hud-health-gauges`, called from `hud-classes.gc`).
  That hook also sets the ring's health and dots at once in a fight (round 73, the author's wish: the
  health given at once): the stock ring steps them one dot each 0.3 s, so a respawn's 16 dots took 5 s.
  The reserves meter, the crosshair, the rocket and grenade icons and the maps are drawn by the mod.
  The pixel-art icons (the grenade, the rocket, Ashelin's pistol) fill `BF_PIXEL_ICON_SCALE` (0.4) of
  their box (the author's wishes: 0.8 in round 70, halved in round 71; scenario 188's picture of
  Krew's rocket beside round 70's).
  Sig's (round 72, the author's wish): the stock red gun 1 icon (`BF_WEAPON_SIG`, `*bf-hud-weapons*`
  26) and his red rounds' count (`bf-draw-gun-ammo`).
  **A weapon and its grenades** (round 75, laid out by the author's drawing in round 77, for the
  classes with a gun and grenades: Sig and Ashelin; `bf-gun-boxes`): the weapon's right end
  `BF_TOP_COUNT_W` (54) left of the stock icon's, its count "magazine/reserve" in that room (Sig's
  stock icon, hidden by `draw`, redrawn there); the grenade (`bf-top-grenade-icon`: Sig's in the red
  gun 1's colors, icon 3, `*bf-sig-grenade-icon-colors*`; Ashelin's in the dark ammo's, icon 1),
  `BF_TOP_GRENADE_K` (0.75) of the stock box, right-aligned on the weapon and `BF_TOP_GAP` (3) above it,
  never higher than `BF_TOP_MARGIN` (8), its count "left/most" on its right (`bf-top-grenade-most`:
  18 for Sig, 10 for Ashelin); under the weapon `BF_TOP_ROUNDS` (10) pips, one a round of the
  magazine, in rows of `BF_PIP_ROW` (5), the stock shell at `BF_PIP_SCALE` (0.75), `BF_PIP_DX` (10) and
  `BF_PIP_DY` (6) apart. Under the pips, Sig's blast gauge (`bf-draw-sig-bar`, round 77: the health
  ring's dark eco half until then): a bar `BF_SIG_BAR_H` (4) high, as wide as the weapon and its
  count, purple on a dark track, its level `boost` times one less the charge (`fuel`) while he
  charges, brighter when full. Scenario 215 shot it empty, at a third, full and draining.
  **Ammo colors** (round 75; round 77, the author's wish: each count in its icon's color): the rifle
  yellow and the tazer blue (`bf-weapon-font-color`), the others in a tint no stock font color has
  (`bf-weapon-tint`: the font's red is orange): the rockets and the robotguard's grenades the dark
  ammo's purple (`*bf-tint-purple*`, 92 60 108), the grenade launcher, Ashelin's pistols and Sig's
  gun the red guns' red (`*bf-tint-red*`, 104 4 4); Ashelin's grenades purple, Sig's red; an empty
  count in the font's red. `bf-draw-hud-text` puts the tint into the font's red entry
  (`*font-work*` color-table 3) for its one `draw-string` call, which reads the table as it writes,
  then puts the entry back. Scenarios 209 and 215 shot both HUDs.

Its settings (`gun`, `board`, `darkjak`...) belong to the avatar and leave with it, so Jak gets his
moves back when it goes.

**Krew's rockets, missiles and height** (rounds 68 and 69, the author's wishes). L1 calls a rocket
from the sky onto the crosshair's point on the ground (`bf-krew-rocket`, `bf-krew-ground-aim`: 60 m
from him at most): `bf-krew-strike!` with one missile and a small purple target (`bf-krew-mark`,
parts 5236 to 5238: a 2.5 m ring, a 5 m ring closing in, a glow), the jetpack guards' `bf-rocket`
through `bf-launch-rocket`, one every `BF_KREW_ROCKET_GAP`. He carries `BF_KREW_ROCKETS` (5) a life in
`*bf*` rockets, shown by the gun HUD under the jetpack guard's rocket icon (`bf-gun-hud-weapon`
`BF_WEAPON_ROCKET`, `bf-draw-gun-ammo`; the robotguard's, until round 70, showed a grenade); only the purple dark ammo refills them
(`bf-avatar-dark-ammo`, every class's trans since round 69: it sat in `bf-avatar-moves`, which the
special characters skip, so their pickups gave nothing; `bf-class-dark-ammo?` lets the fallen
jetpack guards and robotguards leave it to him). In round 68 the rocket flew from his lamp. L2, his
missiles' gauge full (`red-eco`, purple in the HUD: full at each life; the dark eco he takes,
`eco-pill-dark` emptied each frame, fills it over `BF_KREW_DARK_FILL` 18, a drop of 6 a third; red eco
until round 72, the author's wish in round 73), calls five missiles from the sky (`bf-krew-strike!`, as Errol's bombs in Jak 3's
factory): five targets on the ground, at the crosshair's point and four `BF_KREW_STRIKE_SPREAD` (11 m,
7 until round 68) around it, one every 0.3 s, drawn by a process of their own every frame
(`bf-krew-mark`, parts 5233 to 5235: Jak 3's common `ring` sprite flat in the 3D sprite system, 4.5 m,
7 until round 68; a second ring closing in from 9 m; a red glow; Errol's reticle textures are the
factory's own), and 0.6 s after each a `bf-rocket` falls from 45 m at 60 m/s onto it. X raises his
chair and Circle lowers it (`krew-high`, up to `BF_KREW_HIGH_MAX` 8 m over the ground under him, which
he follows: `bf-ground-under`). His chair's `fan` joint, 20 m under the ground in his clips but
`fire-straight` (where it is at 0 and showed under his chair), is put under the ground in every clip
(`models.jsonc` `hide_joints`, a `mod_models.py` option). Scenario 172: 15 m/s; the fan's lowest under
his root while he fires, well under the ground; 8.0 m after X held; red eco 0 to 0.34 after a pickup
(dark eco since: scenario 193, 6 units 0.33).
Scenario 177: five rockets at his deploy, one from the sky (one missile fallen), none past the fifth,
none from yellow or red ammo, five again from a purple pickup; the L2 targets 11.0 m from the middle.

**Krew's safe place** (round 71, the author's report: Krew sent back to his respawn for no reason).
Jak, hidden in the air under Krew's raised chair, touches no ground, and `bf-keep-in-zone` takes his
last safe place only while he stands: it stayed where Krew last touched the ground (often where he
came down from the sky), and 20 m (`BF_FALL_DEPTH`) lower, down a slope or off a terrace, the game
put him back there, Krew following him. Every frame Krew's ground (`bf-ground-under`, 80 m down at
most) is the safe place now; over no ground it stays where it was. Scenario 188: from Spargus's
pass (37 m up) his chair at 8 m, flown 0.25 m a frame along nav polys into the east district, 33.5 m
lower: never sent back, the safe place 8 m under him all the way.

**Krew's orders to his clones** (round 69, the author's wishes; `bf-krew-clone-orders`, before his
call each frame). With clones out (`bf-krew-clones-out?`: a clone of the last call not in `die`), R2
calls none: pressed twice within `BF_KREW_DOUBLE_TAP` (0.35 s), the foe under the crosshair
(`*bf*` aim-foe) goes into `*bf-krew*` focus, which `bf-krew-clone-look` takes first while it lives;
held `BF_KREW_DISMISS_HOLD` (0.6 s) from its press, every clone gets `'bf-dismiss` and goes (`die`).
A clone goes 2 s before his green gauge is full again (`BF_KREW_CLONE_LIFE` 27.5 s: the gauge empties
at his call and the clones come `BF_KREW_CLONE_AT` later). Scenario 177: R2 tapped once, they stay;
held, they go 0.61 s after the press; a double R2 set the focus and all three clones' foe on the guard
under the crosshair at once (the guard died in the fight before they got there, so their approach is
not measured); a clone that lived its life went 2.00 s before the gauge was full. The author's
"they don't move to attack": their sight was 45 m and the front is often farther (54 m in that
test); `BF_KREW_CLONE_SIGHT` is 100 m since round 69, and they glided 13 to 34 m to the blue units
and struck three times in 10 s. "They destroy themselves after a blow": not seen; one clone of three
went before its time, destroyed by a blue jetpack guard's rocket (`flying-turret-shot`, 20 points
are two rifle shots), the others at their life's end (`*bf-krew*` hit-by, hit-dmg and gone-why keep
the last one's cause for the tests).

**Krew** (round 64, the author's wish; `battlefront-krew.gc`, `BF_CLASS_KREW` 10), the Krimzon
Guard's second special character: row 5 of its class page with **Special characters** Yes (six rows
then, `bf-class-count` reads the side), portrait slot 10. The player's only: no champion. He is Jak
2's Krew of his castle fight (`krew-lowres`, CAB.DGO) and his clone (`krew-clone`), made at install
(`bf-krew`, `bf-krew-clone` in `models.jsonc`, the rip's own clips) and baked into both war zones'
levels: the ports' `custom_models` with `"build": false`, built once by `game.gp` (two build-actor
declarations of one model clash); his art's level is the war zone's (`bf-class-level`). He moves
himself as the Baron does (`bf-own-mover?`, `bf-baron-step` and its probes, Jak hidden where he
stands), gliding at 15 m/s (10 until round 67) facing the camera's way, no jump; his clip by the way he glides against
the way he faces (`run`, `run-left`, `run-right`). His clips float gently: Jak 2's bob of his chair
(its joint `main`: 0.72 m in his idle, 0.56 m gliding, his firing clip 0.9 m lower) read as hops on a
player's character (round 65, the author's report); `models.jsonc` `steady` keeps a quarter of it
around 2 m in his idle, glides, shot and call (0.18 m), and the avatar's switch between his idle and
glides keeps the clip's frame (`bf-krew-float?`), where a switch from frame 0 popped him up to the
top of the bob. R1 held fires the chair's lamp (node 33,
`lightEnd`) at the crosshair, a guard-shot every 0.3 s (`BF_DMG_KREW_SHOT` 12, no ammo). R2, his
green gauge full (`boost`: full at each life, 30 s to fill): `activate-clone`, and halfway into it
three `bf-krew-clone`s at his left, his right and behind him (4 m, on the ground), each with Jak 2's
sound of the Krew boss's clone appearing (`bf-krew-spawn`, castle-baron.gc `krew-spawn`, the castle
boss's bank; round 71, the author's wish; `warpgate-tele` until then), and as its birth clip ends
Jak 2's travel sound (`bf-krew-travel`, `krew-travel`, on its `travel-id`, stopped as it goes; round
73). A clone goes (`die`) in the jetpack guards' small explosion (`group-kg-small-explosion` and the
common bank's `explosion`, round 73, the author's wish; Jak's spin hit's sparks until then). A clone: its birth
clip, then until its life's end (above) it goes for the Freedom League unit nearest it within 100 m
that it can reach
(`*bf-unit-dots*`, whose `kind` leaves out the jetpack guards, and none more than 4 m above or below
it: round 65, the author's report, they chased jetpack guards over them), rushes at it as Jak 2's
clones rush Jak, stops 2.5 m off and strikes from 4 m: its `krew-clone-attack` clip, the blow 0.1 s
into it (its deepest dive), every foe in a 2 m sphere 2 m before it taking a green shock of 15
(`bf-krew-clone-blow`: `bf-boss-send-attack` with Jak's punch's penetrate, sparks and sound), a blow
every 1.6 s; farther, it fires 12 every 1.2 s on its way; 20 points; a Krimzon Guard unit in the
attack controller (`bf-city-boss-attacker!`, the champions' call), so the blue units hate it. Its
way there goes round walls (round 66, the author's wish: it stopped at the first one): every
`BF_KREW_CLONE_WAY_GAP` (0.1 s) `bf-krew-clone-route` looks up the poly after its own toward its
foe's in the nav mesh under it (`lookup-poly-on-route-to-target`: the mesh's route table, which the
units' own nav-control follows) and heads for the middle of the edge between them, or of the
farthest of the next `BF_KREW_CLONE_LOOK_AHEAD` (6) edges a straight line reaches (`bf-baron-probe`),
or straight at its foe once that line is clear; a prop in its way it slides along (50 degrees either
side). Scenario 166: two spots by the Krimzon Guard's base 34 m apart, a wall between them, three
route polys: the clones put on one reached the other in 5 s, stopping 2.5 m short as at a foe. It is
drawn as Jak 2's clone (castle-baron.gc `krew-boss-clone`): no environment map, light group 1, a
full green glow added to its ambient light (`color-emissive` 0 1 0 0: its vertex colors are a dim
0.125, so it drew dark without it), 0.8 of Krew's size, its model opaque (`models.jsonc` `opaque`:
its textures are PS2-opaque, alpha 128, and build-actor halves a blended material's alpha), and
lightning along its arms (four `lightning-control`s, Jak 2's spec on Jak 3's lightning texture; they
showed only once the lightning engine had room, see §5). Hit, Krew plays `knocked`, is knocked back and
blinks (`bf-avatar-hurt!` with the Baron and Ashelin, 0.55 s). His death: `death-spin` then
`death-land`, then the purple fizz (`bf-avatar-fizz-out`, below). The camera sits 2 times his height behind him and 0.55 times to his right (1.6 and 0.3
for the others): his chair is as wide as he is tall. Scenario 159: 5 shots in 1.5 s, three clones,
no second call before the gauge fills, the clones' 3 to 9 shots in 10 s at four blue guards put
before him (two runs; one blue unit had a clone as its foe in one), his hit and death. Scenario
161: his shots and clones in Spargus. Scenario 162: his float (0.18 m; his chair's fastest move at a
clip switch 1.9 m/s, as fast as his idle's own 15-frame steps, where a pop was 7 m/s or more), the
clones' foes (none a jetpack guard or out of reach), their blows and shots, the units they hurt.
Scenario 163 films him and his clones for his unit page. Scenario 166: the clones' way round a
wall.

**Sig** (round 70, the author's wish; `battlefront-sig.gc`, `BF_CLASS_SIG` 11), the Freedom League's
second special character, "Sieg" in French: row 5 of its class page with **Special characters** Yes
(`bf-row-class`, `bf-class-row`), portrait slot 11. The player's only: no champion. He is Jak 2's Sig
of his missions beside Jak (`sig-lod0`, ATE.DGO, `bf-sig` in `models.jsonc` with 14 of the rip's
clips and `clips_only`, a `mod_models.py` option: the others left out; `sig-whip-left` last, round 71), baked into both war zones'
levels as Krew is (`custom_models` `"build": false`, one `build-actor` in `game.gp`). His clips keep
Jak 2's names; built at 30 keys a second, they play at their own pace at rate 0.5 (`BF_SIG_PACE`).
He moves himself as the Baron does (`bf-own-mover?`), 12 m/s, 4 m/s while he fires or charges, and
jumps 7.5 m (`BF_SIG_JUMP`, the author's wish: higher than any other class). Since round 72 (the
author's wish: a colossus) his model is drawn 1.3 times its size (`bf-class-scale`, `BF_SIG_SCALE`;
his class art's height 4.7 m for the camera); scenario 190 measured his highest joint 1.38 to 1.59
times a guard's. His shots spend a magazine of `BF_SIG_MAG` (10, `*bf*` mag `BF_WEAPON_SIG`; round 73,
the author's wish), which his reload fills from Jak's red ammo, `BF_SIG_SHOTS` (50, the red gun 1's
stock maximum) a life and at most (`bf-refill-ammo`, capped each frame in `bf-sig-update`: a test
must set less than 50 to see a reload spend it). Triangle with rounds missing, or R1 on an empty
magazine, plays his reload (`sig-reload`, `BF_SIG_CLIP_RELOAD`) on his upper body at
`BF_SIG_RELOAD_RATE` (0.8) over `BF_SIG_RELOAD_TIME` (1.25 s), the rounds in at `BF_SIG_RELOAD_AT`
(0.85 s), walking or running. The clip is made at install (round 74, the author's wish: a real
reload; `sig-gun-fix-hit` alone until then) from four temporary `made_clips` joined by `concat`: a
`tween` of 6 keys from `sig-ready0` down to `sig-gun-fix-start`'s key 8, that clip's keys 8 to 41 (he
looks at his gun), `sig-gun-fix-hit`'s keys 0 to 12 (the slap) and a `tween` of 8 keys from its key 11
back up to `sig-ready0`. A `tween` recipe (`mod_models.py`, round 74) blends one key of a clip into
one key of another over `count` keys, eased (smoothstep; slerp for the rotations). Scenario 200: two
reloads, standing and running, the magazine full after each. A
move of his whole body (`bf-sig-start!`: a hit, his blast, his swing) drops it. The gun HUD shows
"magazine/reserve". His grenades
are `*bf*` rockets, `BF_SIG_GRENADES` (18) a life, 3 a volley (`BF_SIG_VOLLEY_COST`), none with
fewer, a purple dark ammo pickup giving `BF_SIG_GRENADE_PICKUP` (6, `bf-avatar-dark-ammo`). The
fallen units leave him red ammo (`bf-class-ammo-drop` 2) and dark ammo (`bf-class-dark-ammo?`).
His weapons:

| Button | Move | Code |
|---|---|---|
| R1 held | The game's red gun 1 shot (`gun-red-shot`, spawned `:to` the avatar, its attacker `*target*`: a short cone that strikes every foe in it), 14 each (`bf-attack-damage` `'gun-red-shot`, `BF_DMG_SIG_SHOT`), every 1.2 s (`BF_SIG_FIRE_GAP`, round 77, the author's wish; 0.55 s until then; scenario 215: 3 shots with R1 held 3 s), from his muzzle (node 24), `sig-upper-shoot` on his upper body. Its beam and flash glows (parts 213 to 215) are turned purple during a battle (`bf-green-eco-dim!`): Jak fires no gun then. Round 71 (the author's report: the red gun 1's look missing) adds what Jak's `gun-fire-red-1` draws beside the shot (`bf-sig-red-look`): part 216's shards and the cone, a `manipy` of `skel-gun-red-cone` playing once, in its own pale red (drawn unlit: no tint reaches it, Lisp wiki jak3), and the red gun 1's sound (`bf-red-fire`) | `bf-sig-fire` |
| R2 held, then let go | His gauge full (`boost`; round 77, the author's wish: only the dark ammo fills it, `BF_SIG_POWER_PICKUP` a third a pickup in `bf-avatar-dark-ammo`, nothing over time; 30 s and dark eco until then; scenario 215: 0.33, 0.67, 1.0, then 0 after the blast): held, he crouches (`sig-charge-to-crouch`, then `sig-charge0`; round 78, the author's wish: with the stick he walks on at `BF_SIG_AIM_WALK`, 4 m/s, `sig-charge0` on his upper body over his walk) and the dark gun 1's ball grows at his muzzle (parts 259 to 261, the Peace Maker's charge sound `bf-pmkr-charge`, its shot `bf-pmkr-fire`: round 71), full in 1 s. Let go (`sig-blast-forward`), a dark ball leaves 1.8 m up and 1 m ahead of his root at 80 m/s toward the crosshair and bursts at the first wall or foe (`bf-baron-probe`, `group-jak-peacemaker-shot-hit`); the foe nearest the burst is struck, then every 0.1 s the next (`bf-sig-blast-foes`, 14 m), each with the Peace Maker's lightning from the first and its shock on it (`bf-sig-shock`, round 73), 30 each in `'explode` mode: 1 + 9 times the charge, 10 at most. The burst sounds as the Peace Maker's (round 73, the author's report): its streamed explosion `pmkrxplo`, queued in `*gui-control*` as the ball leaves (as gun-dark-shot.gc does), played if ready, else the common `explosion`. The charge's loop plays on his own `loop-id` (on `thrust-id` until round 73, the jetpack's sound stopped it every frame) | `bf-sig-blast!` |
| L2 | Three of Ashelin's grenades (`bf-lob-throw-timed`, `BF_SIG_VOLLEY_FLIGHT` 1.1 s: their top 4.5 m over their line; round 73, the author's wish: lobbed higher, 0.45 s and 0.8 m until then), turned at once to the aim, landing side by side `BF_SIG_VOLLEY_SIDE` (7 m) apart across the aim's heading (round 77; 30 degrees apart since round 71, 160 in round 70). Round 77 (the author's wish: the range charged): L2 down starts the hold (`lob-time`), let go throws them `bf-sig-volley` (`lerp` of `BF_SIG_VOLLEY_NEAR` 10 m and `BF_SIG_VOLLEY_FAR` 30 m by the hold over `BF_SIG_VOLLEY_CHARGE` 1.5 s, `bf-sig-lob-charge`) ahead, their flight 1.1 s times the square root of the range over 14 m; a move, his charge or a reload drops the hold. Round 78 (the author's wishes): he walks on while L2 is held (4 m/s), and the hold shows the red gun 2's charge (`bf-sig-hold-look`: `group-red-2-charge` on a part tracker following his muzzle through `bf-sig-fx-follow`, in `fx`, which also sets Jak's gun `fire-point` to his muzzle: three of the group's five parts converge on that point, and Jak's put-away gun leaves it where it last was (run r78-220: that glow far ahead of Sig); the red gun 2's `red2-charge` as the mod's `bf-red2-charge`, copied from `MODEGUR2.SBK` by `models.jsonc`, on his `loop-id`), dropped at the throw. Scenario 215: tapped 10.7 m, held 1.6 s 30 m. One volley every 6 s, with `bf-red-fire`. Aimed from his feet, the muzzle at his side spread them 61 degrees, the middle one 7 off (scenario 187's run a); from the muzzle, 30, 0 and -30 | `bf-sig-volley` |
| Square | `sig-whip-forward` at 0.9 times its pace (0.45 s), on his upper body over his legs' clip since round 73 (the author's wish: struck walking or running, as Jak's punch; his run back once the lunge is over), turned at once the way the stick points, the aim's with the stick let go (`bf-blow-yaw`, round 77, the author's wish; scenario 216: running to the camera's right, the blow 0 degrees off his run, 90 off the camera), lunging as Jak punches (round 71, the author's wish: Jak's reach; `BF_SIG_LUNGE` 30 m/s slowing to 1/e every 0.07 s, still past 0.35 s: 3 m, as Ashelin's punch); 0.2 s in, Jak's punch's spheres (1.3 m at his chest 1.3 m up, 1.3 m at his muzzle where Jak's is on his forearm) strike for 20 in `'explode` mode: the foe is thrown away. Round 70's sphere of 2.2 m 1.8 m ahead missed in some tests | `bf-sig-whip-strike` |
| Circle | `sig-whip-left` at 0.67 (0.5 s) while he turns once in 0.4 s from his heading (`turn-yaw`), round 71 (the author's wish); Jak's spin kick's sphere (2.2 m around a point 1.6 m up) strikes for 18 in `'explode` mode. In the air too (round 72, the author's wish): Circle pressed in the air, or X and Circle at once on the ground (a jump, then the turn), his gravity at `BF_SIG_AIRSPIN_FALL` (0.3) while he falls in it, as the Baron's air spin; scenario 190: 68 frames in the air against a plain jump's 60 | `bf-sig-spin-strike` |

Both blows (`bf-sig-gun-strike`) throw the foe away and land with Jak's punch's sparks, the sound of
his punch landing (`punch-hit`, round 71's wish) and the pad's buzz (`bf-jak-hit-effect`). Since
round 72 (the author's wish again: Jak's reach) they strike every frame of their stroke, as Jak's
collision does: Square from `BF_SIG_BLOW_FROM` (0.05 s) to the end of his lunge (0.35 s), Circle
over his turn (0.4 s), each foe once a blow (`*bf-sig-struck*`, cleared by `bf-sig-start!`); round
71 tested them once, 0.2 s in.

The blast runs in a `process-spawn-function` (Lisp wiki, jak3: its function first runs the next
frame, so it takes the start point as three floats, and it sets its stack to 1024 bytes before it
suspends). Part 258 of the dark gun's charge (its lightning) is left out of the charge: its function
reads the launching process from the particle's key, and a plain `launch-particles` stopped the game.
His health is 100 (more than the Baron's 80, the author's wish), his armor 3. Hit, he plays
`sig-yellow-hit-forward0` for 0.4 s and drops his charge (in the air on his upper body alone); the
hit blends into his next clip over `BF_ASH_HIT_BLEND` (0.3 s, as Ashelin's). An enemy blast knocks
him down instead (§ the champions, Knockdowns). His death:
`sig-die-in-place0`, then the purple fizz (`bf-avatar-fizz-out`), the model gone at 6.5 s (scenario 192). Scenario 182 (runs i and j): his
class page with his portrait, 100 health, 12 m/s, a 7.75 m jump, 5 shots in 1.8 s and their purple
flash, 3 grenades, the dark eco born for him and 6 units of it filling half his gauge, the charge's
clips; run g: a blast struck 1 foe; runs c and i: a blow struck 1. A chain of several foes was not
seen (the battle never put several within 14 m of the burst). Scenario 184: his model in Spargus.
Scenario 187 (round 71, run k): 5 shots drew 5 cones; the three grenades 30, 0 and -30 degrees off
the aim; by the front, three tries of each blow on a guard 2.5 m away (before him for Square,
behind for Circle): Square struck 2 (its lunge 3.16 m), Circle 3, each a 345 degree turn as
sampled. The front's guards roll, dodge and are thrown by other blasts (one moved 18 m between the
placing and the blow), so a try can miss (run i: 1 and 2 of 3).

**Baron Praxis is not Jak in disguise.** The Krimzon Guard's fifth class (`BF_CLASS_BARON`,
`battlefront-baron.gc`), a special character: on the class page only when the battle setup's
**Special characters** is Yes (`*bf-config*` special, `bf-class-count`; Yes by default since round
60, No before). Since round 72 (the author's wish: taller than a guard) his model is drawn 1.2 times
its size, the player's and the champion's (`bf-class-scale`, `BF_BARON_SCALE`, set at their spawns;
his class art's height 4.3 m for the camera); scenario 191: his highest joint 1.6 times a red
guard's. He moves on
his own: `bf-pad-lock!` copies pad 0 into `*bf-baron-pad*` and
clears it for Jak (START, SELECT, L3 and the right stick stay, for the menus and the camera), and
`bf-baron-update` runs him from it every frame: his run on the left stick, his jump, gravity and
collision on probes of the scenery (`bf-baron-step`), his attacks. Jak, hidden, is put where he
stands each frame, so the camera, the units' aim and the hits taken are still Jak's. His moves:

| Button | Move | Code |
|---|---|---|
| Left stick | Run (16 m/s, the player's guard's pace) toward the stick, against the camera; a light push walks (under 4 m/s) | `BF_BARON_RUN`, `bf-baron-stick` |
| Left stick back at a run | He turns about on the spot (his 180 degree turn's clip), then runs off the other way | `BF_BARON_TURN_TIME` |
| X | Jump, the height of Jak's double jump (6 m): Jak's jump put on him (round 68), its push off while he rises faster than 3 m/s, its loop in the air, its landing for `BF_BARON_LAND_TIME` while he stands or walks | `BF_BARON_JUMP`, `bf-baron-pick-anim` |
| Square, again during each stroke | His sword combo (round 68, the author's wishes: strokes chained, a step ahead each, the first a cut across): `baron-sword-attack-1` a cut across, `baron-sword-attack-2` a backhand, `baron-sword-attack-3` a high diagonal (18 damage each as Jak's spin kick, two spheres of 1.6 m 2 m ahead and 1.3 m to each side, `bf-baron-cut-strike`), then the fencing thrust (20 as Jak's punch: two spheres of 1.5 m, 1.4 and 2.9 m ahead of him 1.6 m up). Square during a stroke asks for the next (`combo-next?`, not within 0.05 s of its start: the avatar can run twice on one reading of the pad, and one press chained two strokes), which starts `BF_BARON_CHAIN_AFTER` past its blow; each stroke steps him ahead at `BF_BARON_LUNGE` until its blow. Scenario 171: four strokes, 5.1 m ahead | `bf-baron-cut!`, `bf-baron-thrust-strike` |
| Circle | Spinning slash, 0.75 s, a sphere of 3.6 m around him 1.6 m up, 18 damage as Jak's spin kick, twice | `bf-baron-spin-strike` |
| R2 | The precursor robot's shot of Jak 3's mine, green (round 70, the author's wish; Jak 1's yellow eco ball turned green in rounds 68 and 69): `prebot-part.gc`'s shot trail (group 1335) and burst (1343) copied as groups 1604 and 1605, parts 5244 to 5256, their blue turned green, the mine's code not being loaded in a battle; straight ahead (`bf-eco-ball`, 32 damage) at the blow of a diagonal cut (0.56 s), with the sound of Jak 3's yellow gun firing (`yellow-shot-fir`, round 62), a quarter of his green gauge, which fills in 20 s and by a quarter at each green eco pickup (`BF_GREEN_ECO_FILL`) | `bf-baron-cast` |
| X then Square (in the air, or both at once) | He dives (14 m/s), his sword raised, and drives it into the ground on landing (round 70, the author's wish: the blast as the blade meets the ground, `BF_BARON_PLANT_AFTER` 0.185 s after he lands): 25 damage within 5 m (`bf-baron-strike`, penetrating as `generic-attack lunge jak-yellow-shot`: round 73, the author's wish, the foes thrown back as by Jak's yellow shot, enemy.gc knocked-type yellow-shot), and the red gun 2's shockwave 1 m ahead of him, 6 m wide (`bf-red2-burst`: its `red-2-ring`, part 229's ring and part 353's puffs, in a spawned function as Sig's blast), heard as a plain explosion to 100 m (`bf-blast-sound`; the red gun 2's `bf-red2-shot` until round 73). Scenario 194: a guard 3 m before him killed (7 points to 0) and thrown 4.7 m. The player's camera pulls back to `BF_CAM_PULL` (1.4) times its distance while the plant runs, then comes back, 2 a second (`*bf-cam-pull*`, `bf-cam-rig-update`); scenario 183: 1.39, then 1.00 | `bf-baron-plant-blow` |
| X then Circle (in the air, or both at once) | A full spin of his sword (0.57 s), his fall slowed to 30 %: his spin's sphere of 3.6 m, 18 damage, twice | `BF_BARON_AIRSPIN_*` |
| L2 held | His guard (round 78, the author's wish, in place of round 62's white barrier): `shield?` up, `baron-block` (on his upper body while he walks, 2.5 m/s), no attack, jump or turn about. `bf-avatar-hurt!` hands every attack on him to `bf-baron-guard-hit!` before its other checks: no damage, no reaction; a blast (`bf-knock-attack?`) pushes him back at `BF_BARON_BLAST_PUSH` (16 m/s), any other non-shot attack at `BF_BARON_BLOCK_PUSH` (5 m/s), both away from the sender (`knock-yaw`) slowing to 1/e every `BF_BARON_PUSH_SLOW` (0.12 s) for `BF_BARON_PUSH_TIME` (0.3 s); a shot (a `projectile`) goes back as a guard shot of his from his chest at its shooter (`bf-baron-parry!`, `bf-shot-owner`; Jak shoots it for the player, the champion's body for the AI: its color his side's). `guard-fuel` drains over `BF_BARON_GUARD_TIME` (6 s) while up, fills over `BF_BARON_GUARD_REFILL` (20 s) while down, and the guard rises from `BF_BARON_GUARD_MIN` (15 %); the ring's third segment shows it. Not raised during a hit reaction or a knockdown, nor in the air. Scenario 219: up 3 s in with half left, down at 6 s, a quarter back 5 s later; a blow pushed him 0.50 m, a grenade at his feet 1.59 m with no knockdown, a robotguard's shot went back. The AI's champion never raises it | `bf-baron-guard` |

**Jak's hitboxes** (round 61, the author's wish: Ashelin's punch and kicks and the Baron's sword
"the same as Jak's"; `bf-jak-strike` in `battlefront-baron.gc`). Jak's blows are spheres set by
`target-danger-set!` (`target-util.gc`) with `*TARGET-bank*`'s sizes: his spin kick, on the ground
and in the air, one of 2.2 m around a point 1.6 m above his feet; his punch one of 1.3 m around a
point 1.3 m above his feet and one of 1.3 m on his forearm (node 27, `Rforarm`; her `Relbow`, node
11). The game strikes a foe when one of the foe's collision spheres overlaps one of them, which
`bf-shape-touches?` tests on the foe's own spheres (a crimson guard has two body spheres of 1.5 m,
1.5 and 2.4 m up, and two on its joint 14). A blow is tested once, when it lands. Jak's punch lasts
0.35 s and his spin kick 0.38 s, both striking all along (measured in the game, scenario 149).
Since round 62 (the author's wish: their effect on the foes as Jak's) a blow is sent as Jak's of
its kind: mode `'spin` and penetrate `(touch spin)` for the kicks and the sword, `'punch` and
`(touch punch)` for her punch (`bf-send-attack-mode`, `bf-boss-send-attack`), so a guard is knocked
away as by Jak; and Jak's own sparks and sound fly where the spheres meet (`bf-jak-hit-effect`:
`group-spin-hit` and `spin-hit`, `group-punch-hit` and `punch-hit`), the pad buzzing for the
player's. The game plays those on Jak's side when his collision lands a blow, never for an attack
sent by event (Lisp wiki, jak3 4.53). Since round 63 (the author's wish: his reach as Jak's, to his
sword's length) the Baron's sword strikes with spheres of its own reach, not Jak's (the table above):
Jak's spin kick's 2.2 m was a third of his sword's sweep. Scenario 157 measured a blue guard struck
3.8 m ahead by his thrust and 3.2 m aside by his spin, each knocked away (penetrate punch, spin).

He moves as Jak does (round 45): he speeds up and slows down over a few frames (`BF_BARON_ACCEL`,
`BF_BARON_DECEL`), turns toward the stick at up to 720 degrees a second and leans into the turn by
its rate and his speed (`BF_BARON_LEAN`, `bf-baron-face!`). His run and walk loop as fast as his feet
cover the ground he covers (`bf-baron-play`: the clip's ground a second at rate 1,
`BF_BARON_RUN_GROUND` 8.41 m and `BF_BARON_WALK_GROUND` 1.91 m, measured on the captures put on him
moving); his walk's capture goes 27.6 degrees off the way it faces, so his model turns that much
while he walks (`BF_BARON_WALK_YAW`). His run's stride is widened 1.6 times (round 46): played 2.6
times as fast at 16 m/s, the capture looked sped up; now 1.9 times. His attacks play their clips
whole, the blows landing as the clips strike (`BF_BARON_SLASH_AT`, `BF_BARON_SPIN_AT`,
`BF_BARON_CAST_AT`): since round 73 (the author's wish: the champions' blows at Jak's pace, his
punch 0.35 s and spin kick 0.38 s) each blow over in about that time: the spins 3 times as fast
(`BF_BARON_SPIN_RATE`; 2 since round 63), the thrust 1.6 times (`BF_BARON_THRUST_RATE`; as made
since round 63), the cuts 2 and 2.2 times (1.2 and 1.5), the spin in the air's first turn 0.38 s
(`BF_BARON_AIRSPIN_TIME`); the cast and the plant 1.8 times (`BF_BARON_ATTACK_RATE`, round 63); all
1.3 times until round 63. Ashelin's spin kick is Jak's own since round 79 (the author's wish:
`attack-from-stance` then `attack-from-stance-end`, `ashelin-kick-spin`, at rate 1,
`BF_ASH_KICK_RATE`): her leg out 0.15 s in, free 0.33 s in, the clip's end played on while nothing
else is asked (`bf-ashelin-pick-anim` keeps the kick, the punch and the dive's landing to their end
while she stands); a capture at 2.4 times until then, kept for her jump kick
(`BF_ASH_JUMPKICK_RATE`). In the air his attacks are the two combos above; his body
stops at the foes he runs into (`bf-baron-push-out!`, from `*bf-unit-dots*`), and a faint green aura
rises along his blade (part 5232, `bf-baron-aura`: the blade's two ends in the `sword` joint's
frame, node-list 41).

His model is Jak 2's `baron-highres` (`LDJAKBRN.DGO`), made at install like the other Jak 2 models
(`bf-baron` in `models.jsonc`). Its clips are Mixamo sword motions put on that skeleton with the Jak
Animation Studio (30 keys a second), then cut, renamed and given the sword by
`scripts/battlefront/make_baron_clips.py`; the result, `custom_assets/jak3/models/bf-baron-clips.glb`,
holds joint keys only, and `mod_models.py` puts it on the ripped model (`clip_file`).

**Clip names** (round 69, the author's wish): each made clip is named after its character and what it
shows, `baron-<move>` (`baron-idle`, `baron-jump`, `baron-sword-attack-1`, `baron-sword-attack-spin`...)
and `ashelin-<move>` (`ashelin-pistols-fire`, `ashelin-side-flip-left`...: `make_ashelin_clips.py` and
her `made_clips` in `models.jsonc`). A glb's animation names become the art group's clip names; the
code reads the clips by index (`BF_BARON_CLIP_*`, `BF_ASHELIN_CLIP_*`), so a rename touches only the
first clip's `def-art-elt` and skeleton group (`baron-idle-ja`, `ashelin-idle-ja`). Krew and his clone
play Jak 2's own clips under Jak 2's names (`krew-lowres-*`, `krew-clone-*`).

The script:

- **closes the loops.** None of the captures ends on its first pose (the run 34 degrees off at a
  thigh): the gap is spread over the clip and the first pose added as its last key, so the loop
  never jumps.
- **puts the sword in his right fist** (`sword_keys`): only the hilt's joint (`sword`) moves; the
  scabbard (`swordA`, `swordB`) stays at his left hip. The model has no blade (sheathed, only the
  hilt is modeled): `mod_models.py` makes one along the scabbard it fits (`blades` in
  `models.jsonc`), bound to the hilt's joint.
- **closes his right fist** around the grip (`FIST`): the studio leaves the fingers at rest.
- **widens his run's stride** (`STRIDE`, round 46): each leg joint turned away from its mean pose
  over the cycle 1.6 times as far, his bounce with it, and prints the ground the feet cover.
- **keeps his legs tucked** in his spin in the air (`LEGS_FROM`: his jump's top).
- **holds his coat down in his jump** (`COAT_TAILS`, `COAT_FROM`, round 70, the author's report: his
  coat rose too much): its side tails turned up to 175 degrees in Jak's jump put on him; in his three
  jump clips they keep his idle's first pose.
- **plants his sword** (`PLANT`, `plant_channels`, round 70): the plant's capture to its blow, its
  blade turned to point down, the pose held 0.45 s with the blade in the ground, then back to his idle
  over 0.35 s (the capture swung the blade up past his head).
- **cuts his combo's three strokes** (round 68) out of the slash captures: `great sword slash (6)`
  from 0.95 s, the top of its backswing (its shoulders turned 150 degrees away from 0.3 s on; from
  0.7 s he showed the camera his face before the cut), `slash (3)` from 0.5 s, `slash (1)` from 0.2 s;
  and takes Jak's jump, loop and landing, which the studio put on him (`r68 jump`, `r68 jump-loop`,
  `r68 jump-land`, apply_mocap of the extraction's jakb clips).
- **makes his thrust and his recoil** (`MADE`, round 63): no capture is either move (Jak's own
  `hit-from-front`, put on him by the studio, ended on his sword arm raised overhead). Each starts
  and ends on his idle's first pose, its joints turned in the world frame (`world_turn`), his sword
  arm reaching a point by the analytic two-joint arm of the two-handed grip (`arm_reach`), and for
  the thrust the blade turned to point ahead (`AHEAD`, `thrust_move`).

His plant's capture, `great sword jump attack.fbx`, goes through Blender first (imported and
exported again unchanged): the studio's FBX loader refuses the Mixamo file ("Unknown property
type").

His one eye (the other is under his helmet) is drawn with his eye texture (`texture_files`:
`ldjakbrn-pris/baron-eye.png`): Jak 2 draws its characters' eyes at run time over a 4 x 4
placeholder, `programmer_eye_left`, which the ripped mesh keeps.

**Close attacks on the move** (round 75, the author's wish: every class with a close attack strikes
walking or running, and the rifle butt without its slide). Standing still (the left stick within 0.3
of its middle: Jak's speed was not 0 standing in the tests), `bf-avatar-melee` plays the close attack
on the whole body and holds the player in place. On the move it sets `melee-top?` and `top-step` 7
to 9, and `bf-avatar-top-strike` plays the attack on the upper body (`top-anim`) over the legs' clip:
a guard's `rifle-butt`, or the robotguard's punch through its three clips (`*bf-punch-clips*`:
wind-up, punch, back; its blow as the punch starts). Rolled into a ball the robotguard has no punch,
and rolling up stops one. The Baron's strokes on the move play on his joints above the hips
(`BF_BARON_UPPER`, `bf-baron-cut!`); Ashelin's punch is Jak's on her whole body on the run too
(round 79, the author's wish; on her arms at 1.6 times until then), her run going on after it, as
after her spinning kick. Her moves blend out as Jak's (`bf-guard-blend`): 0.05 s out of the kick,
0.15 s out of the punch. Scenario 206: the butt standing on the whole body, moving 0 m; on the run on the upper
body, 12.5 m; the robot's punch walking through its three clips; rolled, Square did nothing.
Scenarios 207 and 209: the Baron's cut, Ashelin's punch and kick, all on the run.

**A guard's rifle butt lands as it strikes** (round 78, the author's wish: Jak's punch's reach, its
impact when the blow touches). Until then the nearest foe ahead within `BF_MELEE_RANGE` (5 m) took it at
the press. Now `bf-avatar-melee` only starts it (`melee-step` 1), and `bf-avatar-butt`
(`battlefront-baron.gc`, beside Jak's hitboxes) waits for its clip, on the whole body
(`ja-frame-num`) or on the upper body (`top-anim` frame-num, once its push has taken), to pass
`BF_BUTT_FRAME` (3.5: the stock guard's butt turns deadly there, `guard-states.gc`), then strikes
once with Jak's punch's spheres (`bf-jak-strike`, 1.3 m at its chest 1.3 m up and 1.3 m
`BF_BUTT_AHEAD`, 1 m, ahead), its effect Jak's punch's; it sends foes' grenades back too.
Scenario 220 (run r78-220b): a Krimzon Guard spider 2.2 m ahead struck at frame 3.75, its health
1 to 0. The same test from 4.5 m struck too (6.57 to 0.57): the spider leaps at its foe within the
0.5 s before the blow lands, so a miss at that range is not established.

**Ashelin's blows** (round 78, the author's wishes). Her jump kick plays at her captured kick's pace
(`BF_ASH_JUMPKICK_RATE`, 0.46 s, its leg out at 0.2 s). Her limbs stretch as Jak's do in his blows: a
`joint-mod` (`joint-set*`, its children following) on her right shoulder (`BF_ASH_ARM_NODE`, 10) and
right thigh (`BF_ASH_LEG_NODE`, 18), scaled to 1 + `BF_ASH_STRETCH` (0.15) at the blow, eased by a
cosine over `BF_ASH_STRETCH_SPAN` (0.18 s) either side (`bf-ashelin-stretch`, `bf-ashelin-bump`).
Her punch on the run lunges ahead as her standing punch does, on top of her run (applied while it
is faster than her speed), and her move after a punch or a roll eases from the stick's speed rather
than from a stop: `f` is the larger of the push's share of her run and the move's own slowdown. Scenario 220 (run r78-220b): punch and kick stretch her limbs to 1.15; the jump kick lasts
0.46 s; with the stick held she covers 13.7 m in the 0.9 s of a punch on the run and 16.8 m in the
1.4 s of a roll (run r78-220 ran her into a wall: the scenario now turns the camera to open ground
first).

**Ashelin's dive** (round 79, the author's wish: Jak's flop). Square in the air starts
`BF_ASHELIN_CLIP_DIVE` (`ashelin-dive`: Jak's `flop-down` and `flop-down-loop`): her speed across is
cut, she hovers `BF_ASH_DIVE_HOVER` (0.2 s, Jak's), then falls at `BF_ASH_DIVE_FALL` (90 m/s, Jak's
flop). At the landing `bf-jak-strike` strikes every foe within `BF_ASH_DIVE_RADIUS` (2.6 m; Jak's
flop 1.4 m) of her feet, 0.8 m up, for `BF_ASH_DIVE_DAMAGE` (22) in `'spin` mode, with Jak's
`flop-hit` sound, and `ashelin-dive-land` (Jak's `flop-down-land`) plays for `BF_ASH_DIVE_LAND_TIME`
(0.63 s), free after `BF_ASH_DIVE_FREE` (0.3 s): with the stick held she runs on. Scenario 226 (run
r79-226b): the dive 0.26 s from Square to the landing, standing and on the run; on the run she covered
16.5 m in the 1.6 s recorded.

**His plant goes to its end** (round 75, the author's wish: nothing interrupts it). `bf-avatar-hurt!`
asks no hit reaction while it plays (`melee-until`); the hit still hurts him. Its blow reaches
`BF_BARON_PLANT_REACH` (8 m; 5 m before) and the red gun 2's shockwave is drawn
`BF_BARON_PLANT_BLAST` (10 m) wide. Scenario 207: hurt 6 frames into the plant, he went on, and it
killed a guard 7 m away.

### 2.5 Points and victory

Each side has two **headquarters**, held for good, and each of the 13 other districts has a
**control point**, neutral at the start, lettered A to M from the palace to the slums. Four times a
second `bf-update-points` counts each side's units within `BF_POINT_RADIUS` (50 m), and the side
with more units takes the point in two steps (`bf-capture-step!`): a point the other side holds
turns neutral in `BF_NEUTRALIZE_TIME` (20 s), then a neutral point is captured in `BF_CAPTURE_TIME`
(15 s). The holder's majority takes a neutralization back down; equal numbers of both sides
contest it: the progress holds (`bf-point-contested?`). Under the reserves, the point the player
stands in shows as its radar mark filling clockwise in the taking side's color, blinking while
contested (`bf-draw-capture-icon`), its letter in the middle of the disc (`BF_LETTER_DX` and
`BF_LETTER_DY`, measured on 1920 x 1440 shots in round 62: it sat a unit right of the middle and a
unit below). Each point shows as a beam of light in its holder's color.

`bf-check-victory` ends a fight: every control point held for 20 s (`BF_HOLD_WIN`, the **Control
points** condition), the time limit (more points wins, then more units), or a side out of units.

### 2.6 Reinforcements

A side's new units come down where it holds ground, as Battlefront's armies come from their
command posts:

| Where | How |
|---|---|
| A headquarters | A troop transport hovers over it (`bf-transport.gc`, Jak 2's drop-ship ported from the mod Haven City: New Dawn). It wakes a sleeping unit of its pool and sends it out through the stock `exit-transport` state: a guard jumps, a robotguard rolls out as a ball, a spider drops, a jetpack flies. |
| A held control point | No ship: the unit appears 30 m up over a nav poly within 250 m of the point (`BF_SPAWN_REACH`, `bf-city-spawn-spot`) and falls onto it (`bf-city-spawn-tick`). |

While the other side takes one of its control points, a side's units come down at the point
nearest it, the attacked point itself until it turns neutral (`bf-transport-attacked`). Otherwise
each try picks one of the side's headquarters and held points at random (`bf-transport-draw`) and
brings up to `BF_SKY_BURST` units (6, a whole squad, round 80; 3 until then) at a held point, each of
the kind its forming squad asks next (`bf-squad-next-kind`, 2.7b),
else the kind its side lacks most against its caps (`bf-transport-next-kind`). A fallen unit's place stays counted for 5 s. One unit in four dropped
at a control point is **posted** there (3 at most) and guards it while foes come within 150 m.

**The ships leave.** A ship that brought `*bf-ship-load*` units (100) rises into the sky for good, and
its headquarters is no longer a place to come down (`ship-done?`, round 45, the author's wish); so
are all of a side's once it brought as many units as the setup gives it (`*bf*` spawned,
`bf-ships-gone?`; never with unlimited units). The side's units and its player then come down at
the control points it holds. A headquarters stands, with its ship, on the most open ground within
30 m of its continue point (`bf-transport-spot`, `bf-transport-openness`: the free ground in eight
ways), round 45: the first open spot put the Palace, Slums and Stadium HQs' ships in cramped
corners.

### 2.7 How units find their way

The city's walking lanes are loops inside one district: a unit following them never reaches a far
point. So a unit away from its goal **marches over the nav meshes**, which join the districts:

1. **A goal.** `bf-city-unit-goal` gives each unit a point: a contested point within 350 m first,
   then the point it is posted on, else one its side does not hold, drawn at random by its process
   id and kept until its side holds it. On its way, a unit fights the foes it meets (the stock
   attack, `bf-city-foe-ok?`), then goes on (round 45; round 44 let 40 % of them pass by).
2. **The ways.** Every 10 s `bf-ways-build` searches, from each point's nav mesh, every mesh's links
   breadth first: each mesh keeps its link back toward the point (`*bf-ways*`). Meshes that touch
   without a link get a bridge (`bf-ways-bridges`).
3. **The march.** Twice a second `bf-march-plan` sets the unit's destination to the next link on its
   way; every frame `bf-march-apply` moves it onto the next mesh when it stands on the link. Within
   12 m of its point (`BF_MARCH_NEAR`) the unit walks the lanes around it instead.
4. **The seams.** Jak 2's meshes overlap where they link, a link poly inside the other mesh's
   ground. A unit coming from that side stops 4 m short of its destination (a citizen's arrival
   distance), never steps on the link poly, and stood there until its stuck hop. Within 12 m of its
   link (`BF_CROSS_REACH`), a unit standing on its next mesh's ground (a poly of it under its feet,
   within 4 m up or down, `bf-mesh-covers?`) moves onto that mesh (`bf-march-cross!`). There it can
   stand on the new mesh's own link poly back, which sent it back at once (the stock
   `nav-enemy-method-188`): for 1 s after such a crossing, no link poly sends it back to the mesh it
   left (`bf-link-hold!`, the method's override in `battlefront.gc`). A unit still stuck 4 s near its
   waypoint, off its point's own mesh, is put onto it (`BF_STUCK_HOP`): 26 in 150 s of battle, 175
   in 3 minutes before round 47. Round 80 (the author's report: squads' units teleported): the hop
   happens only more than 70 m from the camera (`BF_HOP_UNSEEN`), and every unit's moves are
   tracked twice a second (`bf-city-stuck-track`, from `bf-march-plan`). Until then only a squad's
   leader and lone units refreshed theirs (`bf-city-sticky-goal`): the others counted as stuck 4 s
   after they last led and were put onto their waypoint every 4 s, 2029 hops in 4 minutes of a
   400-unit battle (run r80-230a), 19 after (run r80-230c).
5. **Where units come down.** `bf-city-spawn-spot` skips a mesh with no way to any point (its
   `*bf-ways*` next -1, the Port's mesh 3, round 80): units dropped there never left it.
6. **Across the width.** The march follows links, so the squads all crossed a mesh on one line and
   fought along it. A squad's leader on a leg of 70 m or more (`BF_VIA_MIN`) first heads for a spot
   of that mesh drawn near the leg's middle, within a third of its length (`bf-squad-via`,
   `bf-mesh-spot`: a poly's middle moved up to 70 % of the way to one of its corners, off the lanes
   that keep to a street's sides), its way by it at most 1.35 times the direct one plus 15 m; never
   on a leg that ends at a bridge, whose hop starts near the waypoint.
7. **Bridges between districts.** Round 80 looked for more: `gaps.py` (session tool) listed the 12
   pairs of free poly edges of Jak 2's meshes facing each other within 35 m, and scenario 231 probed
   each in game. Eleven are walled (a 0.3 m sphere stops at 1 m and 2 m up on all three lines across),
   the district walls between the city's levels; the twelfth, 0 m wide between meshes 0 and 23, is
   the runtime bridge 0 already. The level port's `links` cannot cross it: their strip of polys is
   as wide as the gap, so a 0 m gap gives polys of no area. Spargus's manifest has no link on
   purpose (the force field walls the pass).

### 2.7b Squads

Round 79 (the author's wish): both sides' units come onto the field and march in squads of 2 to 6,
as Battlefront's AI squads do. No squad is shown, and the player is in none. The squads live in
`bf-transport.gc` (`*bf-squads*`, 128 at once) and march in `battlefront-city.gc`.

| Step | How |
|---|---|
| A squad's places | Six at most, in this order: rifleman, rifleman, grenadier, jetpack guard, spider, robotguard (`*bf-squad-place-kind*`). `bf-squad-new` keeps the places whose kind the side fields (its cap above 0), then draws a size of 2 to 6 and leaves places out down to it, never the lowest one the side has room for now (its first unit): first those of a kind with no room, then one of the kind fullest against its cap (`bf-squad-fill`). Round 80: dropped at random, the guards' places filled first, the guards reached their cap while the other kinds stood at 45 to 70 of 80, and the forming squads waited for guards: 332 units awake at most of 400 (run r80-230a), 400 after (run r80-230b). |
| Its units | `bf-transport-next-kind` asks `bf-squad-next-kind` first: the forming squad's first place the side can fill now (`bf-squad-room?`, which puts that unit first in its pool; for places 0 to 2 a guard of that weapon, `bf-squad-pick-guard`, `bf-guard-grenadier?`). With none fillable, a squad that has a unit waits up to 3 s from its making for room (`BF_SQUAD_FORM_TIME`; its side brings no unit meanwhile; 10 s until round 80), then is complete. A side at its caps brings a unit each time one falls: drawn among the kinds with room alone and closed at once, its squads had one unit (Spargus's 30 a side, scenario 229's first run). |
| Joining | Every spawn path (a ship's `drop-unit`, `bf-city-spawn-near`, `bf-city-edge-spawn`) calls `bf-squad-join!` once the unit is awake: the place of its kind and weapon, else of its kind, else one more unit. A unit brought more than 30 m (`BF_SQUAD_GATHER`) from the squad's first unit starts a new squad. At a control point the squad's next units come down within 16 m of its first (`BF_SQUAD_SPAWN_REACH`). |
| Leader, anchor, pace | Twice a second `bf-squad-update` (in `bf-city-steer`): the leader is the unit awake of the lowest place, a jetpack guard last (it flies ahead: squads led by one came 200 to 750 m apart); the anchor is a unit of the squad in a fight (`bf-city-engaged?`), else the leader; the pace is the slowest unit's run, the leader's walk while a unit out of a fight lags 35 to 120 m behind it (`BF_SQUAD_WAIT`, `BF_SQUAD_LOST`; 14 to 80 m until round 80). |
| The march | `bf-march-plan`: the leader marches to its point as a lone unit does (2.7), its run capped by the pace (`*bf-march*` speed), and sets the squad's point; on a long leg it detours across the mesh's width (`bf-squad-via`, 2.7). In its point's zone with no foe there, it heads for a spot of its own up to 45 m from the point (`bf-squad-aim`, `BF_SQUAD_SPREAD`), drawn again within 14 m of it or after 25 s, walking within the zone's 60 m. Every other unit follows the anchor (`bf-squad-follow`) to its own place round it, 7 m, odd places 3 m farther (`BF_SQUAD_RING`, `BF_SQUAD_RING_STEP`), a sixth of a turn by its place: straight there on the anchor's nav mesh, else by the ways to the squad's point. Within 4 m of it (`BF_SQUAD_HOLD`) it walks its lanes while the squad walks; its speed rises from the squad's pace 12 m away to its run 40 m away (`BF_SQUAD_EASE`, `BF_SQUAD_CATCH`; a robotguard unrolled). Round 80 (the author's report: units sped up and teleported): a ring of 4 m and a run from 8 m out made the units sprint and stop in turn, 8143 sprinting unit-frames in 4 minutes at 400 units, 2740 after. |
| Cut off | A unit with no way from its mesh to the squad's point runs its lanes there: `bf-city-unit-goal` gives a squad's units other than its leader the squad's point, which `bf-city-choose-branch` follows. Before, such units walked their lanes at random and ended 200 to 600 m from their squad. |
| Spargus | The Freedom League's squads defend the Oracle in place of hunting (2.8b): the leader's point is the artifact's and its place `bf-squad-defend-spot`, on a ring round the Oracle, 12 m plus 0 to 3 times 4 m (`BF_DEFEND_RING`, `BF_DEFEND_RING_STEP`), the golden angle apart by squad; round the Krimzon Guard unit nearest it while it is under attack (`*bf-defend*`). The Krimzon Guard's squads march on it as its lone units did. |

`bf-city-sleep-all` empties the table at a battle's end (`bf-squad-reset!`). The test helpers
`bf-squad-report`, `bf-squad-members`, `bf-squad-far`, `bf-squad-pick`, `bf-squad-lead` and
`bf-squad-point` sit in `battlefront-city.gc`, as `smoke-test.gc` (GAME) cannot see its types.

Scenario 228 counts the squads in Jak 2's city at 30, 50 and 70 s: in run r79-228d, 67 squads of 2
or more at 70 s, all 200 units awake in a squad, none in a place of another kind, 14 guards in a
place of the other weapon (one weapon short), 63 of the 67 within 20 m of their leader. The 4
others had 1 to 3 units cut off on another nav mesh, 60 to 630 m away. The first run, with a
jetpack guard leading, had 47 of 58 together.

### 2.8 The war zone: Jak 2's Haven City

**A Jak 3 level made at install.** The level port manifest
`custom_assets/jak3/ports/battlefront-havenj2/port.jsonc` tells `scripts/level_port` (copied from
the mod Haven City: New Dawn) how to merge Jak 2's city and its 15 districts into one Jak 3 level,
`bf-havenj2` (DGO `BFH`): background, collision, props, water, and the traffic's navigation (26 nav
meshes). Its code is Jak 3's city code, so the traffic engine, squads and attack controller come
with it. Jak 2's doors to the interiors are background in their closed pose, with a collision box.

**Nothing of Jak 2 is in git.** `task level-port` writes the level from the player's own Jak 2 and
Jak 3 extractions; a launcher install runs it. Without Jak 2 the port is skipped, `*bfh-built*` is
`#f` and the war zone page greys the zone.

**The units' levels.** The unit art lives in two borrowed levels, `ctypesa` (guards) and `ctypesc`
(jetpacks and robots). They borrow from their master level only, so `bf-zone-select!` makes
`bf-havenj2` their master for a battle and gives `ctywide` back at its end.

**The Jak 2 models.** `custom_assets/jak3/models/models.jsonc` tells master-dev's `mod_models` how
to build the red guard, the jetpack guards and the transports from the player's discs
([guide](../guides/models_from_the_discs.md)); `game.gp` builds their art groups with
`build-actor`, and `task extract` bakes them into `ctypesa` and `ctypesc`. The red guard plays the
blue guard's clips (`bf-guard-clips`), so the stock guard code drives it unchanged.

**An open East Market.** The level's `hide_prototypes` (`port.jsonc`) hides the East Market's
(`ctymarkb`) raised hover-vehicle road, with its pillars, rails, glass, car blockers and red lamps
(`city-mark-highway-*`, `city-mark-redlight-bulb*`), and its parasols (`city-mark-umbrella`)
(round 81, the author's wish); the shop fronts' awnings stay. No other district uses these
prototypes, and the market's nav meshes lie on the ground under them. The road's collision goes
three ways (`goalc/build_level/common/fr3_import.cpp`, `Merger::merge`):

- **Tagged collision.** A hidden prototype's own collision goes with it where the source fr3 tags
  its collision with its prototype, which this repository's decompiler does
  (`extract_collide_frags.cpp`).
- **`hide_level_collision`.** Jak 2 keeps most of the road's collision in the market's own mesh,
  untagged: the deck 2 m under its glass, walls for vehicles only up to 60 m high along its sides,
  slopes at its ends. The level's collision lying on the hidden prototypes' triangles within
  `reach_y` (2.5 m) up or down goes, then, within `invisible_reach` (4 m) of them, the collision
  that nothing still drawn backs (at most 2 of its corners, edge middles and middle within about
  half a meter of a kept TIE or tfrag triangle) and the walls only vehicles collide with (pat
  `nojak` set, `nopilot` clear: Jak walks through them, shots and probes stop on them). Both take
  only triangles whose middle lies above `min_y` (9.5 m): the ground stays. The same rule takes
  the stains and blotches stuck on the road (Jak 2 draws them as shrubs, one strip each): a strip
  with half its corners or more on the hidden prototypes' triangles and less than half on what
  stays drawn would float, so its indices become strip restarts (498 triangles).
- **`clear_boxes`.** A box takes the tfrag triangles and the level's own collision lying in it: the
  middle within it across, the highest corner within it in height, so the ground under a box's
  bottom stays and a wall reaching down into it goes. TIE and its tagged collision stay. Two boxes
  take the two narrow stone ramps (4.5 m wide) up to the road from the market's ground, by its
  north corner and by its south leg; a third takes the slope the road's east end runs down into
  the ground on (its middle under 9.5 m, half backed by the ground). The two wide ramps up to the
  palace's landing, at the road's west end, stay (the author's wish).

The build log counts each (`fr3 import: hidden prototypes`, `fr3 import: clear boxes`).
`tools/fr3_check --dump <prefix> <box>` writes the collision, TIE, tfrag and shrub triangles of a
box to text files, in meters: the up-facing collision whose top lies under 9.6 m covers 23,941 m2 near the
road, as in Jak 2's. The ground's lighting is baked with the road's shadow: the lanes where it ran
look dark from above. Scenario 238 films the market, scenario 239 probes where the road stood.

**The map.** The level port's `citymap` step lays Jak 2's minimap textures out into one picture
(`bf-havenj2-map.gc`, generated), drawn on the menus and on L3; the HUD's minimap shows Jak 2's
textures through a minimap page the level registers when it loads.

Jak 3's own city is still in the code (zone 0, its six street sections loaded at once), but the
war zone page no longer offers it.

### 2.8b The war zone: Spargus

**A level made at install, from Jak 3 alone.** `custom_assets/jak3/ports/battlefront-spargus/port.jsonc`
ports Jak 3's own Spargus (`wascitya`, `wascityb` and `waswide`) into one level, `bf-spargus` (DGO
`BFS`), the way the Jak 2 city is made: `scripts/level_port` takes Jak 3 as a source game too
(`games/jak3.py`, `convert/jak3_jak3.py`). Spargus's own code (`WWD`, `WASALL`) defines the traffic
engine again, so Haven City's city code can't run beside Spargus's levels: the port carries the
city code in its own DGO and loads none of Spargus's.

**Respawn at the camps only** (round 69, the author's wish). In Spargus each side's camp (its base
point) is its one respawn point, all battle long, its ships gone or not, and the Oracle's point is
none (`bf-point-spawn-ok?`, which only the player's respawn page asks). Scenario 180: the Oracle's
point given to the Freedom League, then its ships gone: the camp alone, before and after; the
respawn page's Right never left the camp; the fall from the sky came down at the camp (within
`BF_RESPAWN_REACH` 90 m of it). Since round 71 (the author's report: a respawn beyond the force
field) the player's fall keeps to the battle's side of the field as the units' drops do
(`bf-spargus-battle-side?` in `bf-city-spawn-spot`): the Krimzon Guard's camp stands 43 m from the
field, and the 90 m around it reached the pass's lane beyond it. Scenario 189: 40 spots drawn there,
none beyond the field.

**Nothing of Spargus's actors comes along.** No Wastelander, animal, ladder, turret or elevator. Its
props are background (`mesh.props`, with `RIP_NAMES` for the classes whose rip has another name),
and the doors to the places the zone leaves out stand closed with a collision box: the garage's
(`wascity-airlock-small`), the arena's and the palace elevator's.

**Its lanes are Haven City's territory.** Spargus's lanes belong to territory 128, which Haven City's
faction manager doesn't know: each unit put on one went to sleep ("Going inactive", citizen.gc
`enemy-common-post`). The nav step's `clock` gives every lane territory 0 and clock-mask 1, as Jak 2's
city has them.

**Few lanes.** Spargus has 233 lane segments (Jak 2's city 8955), and a unit out of a ship could
stand on none. Two stock paths read the lane all the same and crashed the game: the lane picker
(`bf-city-choose-branch`) and a guard's flight (flee-info method 13). Both give up on a unit on no
lane, and `bf-city-give-lane!` puts a battle unit on no lane onto the lane nearest it within 150 m.

**Two districts, a force field between them** (round 57, the author's wish: the pass was too narrow
a choke). Spargus's nav meshes of `wascitya` and `wascityb` stop 17 to 19 m apart at the pass
between them, with no link: its people never cross it. Rounds 51 to 56 linked them (the port's nav
`links`, `level_port/steps/nav.py` `link_meshes`, a strip of polys across the gap); since round 57
the port links nothing, and a force field walls the pass: Jak 3's security wall, the blue one
between the slums and the ruins, across x 1960 to 2012 m at z -316 m from 33 m up, 40 m tall
(`*bf-field-ends*`, `bf-city-fields-up`, `bf-spargus-field` in `bf-spargus-obs.gc`). Until round
70 it spanned x 1976 to 2003 m, the strip between the nav meshes, and the player slipped past both
ends (the author's report): the levels' collision (`collide-WCA.DGO-5-collide.obj`) has the ground
run from the west rock's slanted face (x 1964.6 m at that z) to the east cliff (2006.5 m); scenario
189 pushed Jak against each end 3 s: held at z -316.57 by the east cliff and at -316.70 by the west
rock, 26 m from the wall's middle either way. The port
carries its code (`ctywide-obs.o`, no longer skipped), its art group (`security-wall-ag` in
`traffic.art`, its textures baked with it) and its textures' shimmer (ctywide's level callback 6,
`*security-texture-anim-array*`); its texture showed white there whatever color the wall gave it,
so its model's emissive color makes it light blue (0.3, 0.6, 1). It is a wall, nothing more (round
61, the author's wish: it killed). The stock wall shocks Jak (2 points as a grenade's blast,
`attack-invinc`) once his place crosses its plane (`ctywide-obs.gc` `security-wall-method-24`), and
the probes of the classes that move themselves (Ashelin, the Baron) go through its mesh: until round
60 that shock was what threw them back, and on the battle's scale it killed. Now `target-attacked`
takes the shock without harm (it answers #t, or the wall sends it again every frame) and puts Jak
back on his side (`bf-field-keep-out!`, from where he stood the frame before), and `bf-baron-step`
holds those classes 0.5 m off each field's plane along its stretch as they move (the director's
`security-wall-child` children: the plane is the wall's forward axis through its middle, its
length its scale across). The units never reach it. `wascityb`, with the anti-aircraft turret, stays loaded
and empty.

**More than 16 guards on one foe.** `ff-squad-control` method 16 lists the Freedom League guards
aiming at one foe in two 16-entry stack arrays; in a battle more than 16 did, and the 17th wrote
past them (a crash as Spargus's fight began). It lists 16 at most (a MOD line in
`city/common/ff-squad-control.gc`).

**The destruction of an objective** (round 54, the author's wish; `battlefront-artifact.gc`,
`bf-objective?`). The objective (the Oracle since round 63, a precursor artifact until then) stands in place of Spargus's white eco fountain in the middle
of `wascitya` (2347.4, 5.6, -93.8 m, round 61, the author's wish: the troops spread wider around
it; Jak 3's `light-eco-vent-27`, an actor the port leaves out). Rounds 59 and 60 had it by the force
field at the pass (1989, 37.3, -338 m), rounds 57 and 58 at the foot of the arena's stairs (2326,
9.2, -268 m), rounds 54 to 56 by the precursor game's door in `wascityb`. Its point is not moved
onto open ground as the camps' are (`bf-city-transports`: it went 20 m off there). The Freedom
League defends it, the Krimzon Guard comes to destroy it. Each side has 30 units at once (round 61:
always, the setup's units at once row hidden; at most 30 in rounds 59 and 60, `BF_SPARGUS_AT_ONCE`,
`bf-start-battle!`), and its
camps have no troop transport (`bf-city-transports`: its units all come down from the sky, and its
ships brought none):

- **Restart the battle stands it again** (round 71, the author's report: the Oracle was gone after a
  restart): `bf-start-battle!` calls `bf-artifact-reset!`, which takes the last one away and clears
  `*bf-artifact*` done, set at its spawn and cleared until then only out of a battle, which a
  restart never leaves. Scenario 189: a new Oracle, 4800 points, after START > Restart the battle.
- **The Oracle** (round 63, the author's wish: an oracle statue rather than a precursor artifact;
  the code keeps the artifact's names) is Jak 2's oracle statue: one piece of the oracle level's
  background, the TIE `whole-oracle` (`ORACLE.DGO`), made into a model at install by `mod_models.py`
  (`bf-oracle` in `models.jsonc`, its `background` key: no skeleton, its feet's middle at the origin,
  smooth normals made, its vertex colors a ripped merc model's gray, 0.43: white looked overexposed)
  and baked into `BFS` by the port (`custom_models` in `port.jsonc`, built with no collide mesh: a
  collide mesh takes 255 vertices at most). Jak 1's oracle comes out of the extraction with no
  mesh, and Jak 3's oracles are eyes on a wall. It stands at its full size since round 72 (the
  author's wish: a larger Oracle and shield; 0.7 of it, 7.6 m tall, until then), 10.8 m tall, facing
  the Krimzon Guard's camp (`bf-artifact`, a process-focusable: a group sphere of `BF_ARTIFACT_OUTER`
  8.6 m around its middle, `BF_ARTIFACT_MIDDLE` 5.4 m up, where the units aim; 4800 points of health,
  the player's hits twice as hard). Rounds 54 to 62 had Jak 3's precursor generator C there, with 800, then 2400
  points. Since round 62 (the author's wish) the Dark Makers' shield sphere stands around it
  (`bf-artifact-shield`, the `dp-bipedal` troopers' and the robotguard's, in its own colors, 8.9 m (6.2 until round 71)
  around its middle, from CTYPESA): a quarter of its health, 1200 points, which every hit takes
  first, the shield heating red at each; at none left it bursts into its shards and the Oracle
  takes the hits, flashing red for 0.3 s at each (`bf-artifact-post`, its emissive color). The bar
  under the units alive shows the shield's percent in black while it holds (`Shield 80 %`), then the
  Oracle's in blue (`62 %`). The capture icon at its point is a blue disc with no letter
  (`bf-draw-capture-icon`): no point is taken there. It is a Freedom League rifle guard in the attack
  controller (`bf-city-artifact-attacker!`): the Krimzon Guard's units hate it. Its small bar shows
  top left under the units alive (`bf-draw-artifact-bar`, 100 units wide, its percent written in
  it). Destroyed, it sinks 9 m into the ground over 4 s (`BF_ARTIFACT_SINK`), tilting back and
  shaking, in the Krimzon Guard's explosion and four more on the ground around its foot
  (`BF_ARTIFACT_BLASTS`), and the result page comes 10 s after (`BF_ARTIFACT_END_WAIT`; 7 s until
  round 78, 4 s until round 73, and round 59: it came the frame it fell, over its explosion). Round 78
  (the author's wish: the music cut, then a victory music, Jak 3's ending): the `die` state's enter sets
  `'music-volume` to 0, and its code, as it ends the battle, sets `'music` to `'mcredits` (the credits'
  music, `title-obs.gc` `target-credits`, after the game's last scenes) with the player's own music
  volume and no `'sound-excitement`; the battle's exit takes them off. Scenario 222.
- **A solid statue** (round 76, the author's wish: collision with the Oracle for every unit and
  champion; until then all but Jak walked through it). Each mover gets it its own way:

  | Who | How | Where it stops (scenario 211) |
  |---|---|---|
  | Jak | Its shape: two solid civilian spheres fitted to the statue, its base's (`BF_ARTIFACT_LOW_*`, 6.2 m, 3.1 m up) and its top's (`BF_ARTIFACT_HIGH_*`, 5.5 m, 6.5 m up), which Jak's collide-with holds. Until then one sphere of 6.4 m around its middle, 3.4 m across at its feet | 6.86 m from its axis |
  | Guards, robotguards, spider robots, flying turrets | Its base a sphere of the nav mesh under it (`bf-artifact-nav-join`: a user of the mesh's user-list with no nav control, `has-root-sphere`, `BF_ARTIFACT_NAV` 6.2 m), flagged civilian and obstacle by its `backup-collide-as`, so every unit's sphere mask holds it; and each frame of its post the nav-enemies still inside are pushed out (`bf-artifact-push-units`) | 6.39 m, none inside in 80 samples over 20 s, 55 hits taken |
  | Special characters, player's or champions | `bf-baron-step` calls `bf-artifact-keep-out!` after the foes' push: their feet out to 6.2 m plus 0.5 m, from 1 m under its feet to its crown (`BF_ARTIFACT_TOP` 10 m) | 6.70 m (the Baron) |
  | Krew's clones | `bf-krew-clone-move` calls it with 0.6 m | 6.80 m |

  Their own probes meet the scenery and the props (backgnd, obstacle), not its civilian shape; its
  prims stay civilian alone so that no sight line toward it stops at it. The nav sphere steered the
  guards round it, but the first run found blue robotguards and spider robots 3.6 to 5.6 m from its
  axis and a red flying turret 1.2 m off, 8 m up: the push holds them. The die state clears
  `has-root-sphere` as it sinks; its process's end takes it off the mesh (process-disconnect).
- **The Oracle's blast** (round 73, the author's wish: a very big nuclear explosion, the camera far
  off, every unit dead). Its die state sets `*bf-nuke*` (where and when; `bf-nuke-on?` while it
  runs) and draws the Super Nova's cloud `BF_NUKE_DOME` (6) times as big (`bf-nuke-cloud`). The cloud
  (round 75, the author's wish: the dark gun 3's mushroom, much bigger and more imposing, its explosion
  sound) is the stock blast's three pieces: the warp sphere `gun-dark-3-sphere` (the dome, see-through
  alone), the mushroom picture the stock draws on a camera-facing quad (a `prim-strip` of texture page
  5 index `#x1f`, gray, as big as the dome, at its top), and the stalk. The stock stalk
  (`group-gun-dark3-stalk`, 1 m puffs and a 30 m glow) vanished 180 m off and left the dome floating
  over nothing, so the Oracle's is `group-bf-nuke-stalk` (group 1606, parts 5256 to 5259 in
  battlefront-player.gc): parts 375 to 378 with sizes, offsets, speeds and growth times 4 and twice the
  puffs, spawned again every 0.8 s at a random height under the rising dome. The spider's blast keeps
  the stock stalk. Its wave
  goes out `BF_NUKE_SPEED` (250 m a second) to `BF_NUKE_REACH` (1000 m: the whole war zone, the Krimzon
  Guard's camp 420 m away), every 0.1 s striking each unit it reached, either side's, and since
  round 74 (the author's wish) the player too, for `BF_NUKE_DMG` from the Oracle (`bf-artifact-wave`, `'explode` mode: each dies its own
  death); three of the Super Nova's shock rings (`group-gun-dark3-ring`) mark its front out to
  `BF_NUKE_SHOW` (130 m, `bf-artifact-wave-look`: the cloud alone looked small from the camera). While
  it runs no unit comes down (the director skips `bf-city-call` `BF_CITY_UPDATE`) and no loss counts
  (`bf-count-loss`). The player's camera pulls back to
  `BF_NUKE_CAM_DIST` (180 m), `BF_NUKE_CAM_HEIGHT` (45 m) up, pitched `BF_NUKE_CAM_PITCH` (-8
  degrees: the cloud seen from its side), over `BF_NUKE_CAM_TIME` (1.2 s), as for the spider's blast
  (`bf-cam-rig-update`). The camera's probe stopped it 100 m off in Spargus's houses, inside the
  cloud, the screen all yellow: at the blast's start `bf-nuke-view-yaw` probes 8 headings 45 degrees
  apart as the camera's probe does and turns the view to the clearest (scenario 210: heading -45
  degrees, 180 m free). At 260 m and -15 degrees the cloud looked small and flat.
  Scenario 193: 52 units before, none standing 4 s after, the camera 163 m off. At 150 m a second
  (its first run) the wave was 630 m out 4 s in, and red guards farther still stood. Round 77 (the
  author's report: the game crashed in the blast of a won battle): the wave struck the units asleep
  in the city's pools too, and their hit reaction drew a body never set up; it takes only units awake
  and alive since (focus not `inactive`, `disable` or `dead`, as `bf-artifact-push-units`). Scenarios
  212 and 213 (the author's battle as its log told it) ran to the result page and past it.
  The player is struck as a unit is (`bf-boss-send-attack` on `*target*`): the `target-attacked`
  override lets the Oracle's hit through the side check and the shield (`nuke?`). The camera rig
  (`bf-cam-rig`, a child of the target) comes and goes with the class model, so a death ended the far
  view: `bf-artifact-update` spawns it while the blast runs, whatever the class, and kills it after
  when no class model holds it. Scenario 201 (a blue guard: the Jak class is on no class page): the
  player dead at frame 79, the camera 102.5 m from the Oracle 4.7 s in.
- **The market is clear** (round 63, the author's wish): Spargus's crates, sacks, baskets and fruit
  stands (`wascity-market-crate`, `-sack-a/b`, `-basket-a/b`, `wascity-fruit-stand`) are no longer
  among the props the port bakes into the background (`port.jsonc` `mesh.props`), nor their
  collision boxes: 87 props of 16 kinds are left. Round 70 (the author's wish): the well and the
  crates beside the Oracle go too, `mesh.clear` in `port.jsonc` (`[{"at": [x, y, z], "radius": m}]`,
  a `scripts/level_port/steps/mesh.py` option: every prop within the radius of the point dropped),
  15 m around the Oracle; scenario 184: open ground around it. Round 72 (the author's wish: no cactus
  on the map): the 17 cactus props (`wascity-cactus`, Jak 3's `des-cactus-a`) are no longer among
  `mesh.props` (67 props of 14 kinds left), and the flowering cacti of the background, the TIE
  prototype `wascity-cactus-flowers-01.mb` (5700 triangles), are hidden by the level's
  `hide_prototypes` (`port.jsonc`, a `scripts/level_port/steps/levels.py` key added in round 72 for
  the builder's own `import_fr3` `hide_prototypes`, Jak 2's story prototypes used until then); the
  builder keeps their collision, the source fr3s having no prototype tags on it. Scenario 191: a
  picture where one stood.
- **No point is taken.** Spargus's points are the two camps and the objective's, the Freedom
  League's from the start; `bf-update-points` counts the units at it but never captures it, and the
  victory by holding every point is off. The objective destroyed, the Krimzon Guard wins; the time
  up, or the Krimzon Guard out of units, the Freedom League. The Freedom League has no tickets
  (`bf-no-tickets?`, round 60, the author's wish: the defense; the top meter keeps its bar full, no
  count): it loses only with its objective. The setup's units per side are the Krimzon Guard's
  tickets, Unlimited included (round 72, the author's report: the setting had no effect there:
  rounds 59 to 71 capped it at 500, the setup's default, so any value from 500 up and Unlimited gave
  500), and its victory and units at once rows are hidden (`bf-config-hidden?`: the cursor passes
  over them). Scenario 191: the setup's 100 units, 100 tickets, one loss taking one off.
- **Each side on its side of `wascitya`.** Every unit comes down from the sky east of the pass (x
  over 2000 m, or in the pass's lane north of the field: x over 1970 m and z under -316 m, round
  59): the Freedom League's 40 to 150 m from the objective (`BF_SPARGUS_FF_MIN`, round 60, the
  author's wish: not on it, the fight over the whole district; within 90 m until round 59), the
  Krimzon Guard's everywhere else, farther than 150 m from it (round 61; 170 m before).
  `bf-city-spawn-tick` sets `*bf-spawn-area*`, which `bf-city-spawn-spot` keeps to when it draws a
  poly anywhere. Since round 61 the Freedom League's camp is the port's `bfs-ff-camp` on the east
  terrace above the objective (128 m away; its name of rounds 50 to 53) and the Krimzon Guard's
  `bfs-stairs-camp` where the pass's lane meets the district (433 m away); rounds 57 to 60 had them
  the other way, the objective by the Freedom League's camp. Rounds 54 to 56 put the Freedom
  League in `wascityb` and the Krimzon Guard in `wascitya`. A jetpack guard comes down anywhere
  there, an upper deck too (round 59): the lane by the objective stands above its mesh's deck height,
  and the Freedom League, wanting a jetpack guard first, brought almost no unit (25 in 2 minutes,
  5 to 7 awake of 30).
- **The attackers go for it.** Every Krimzon Guard unit has the objective as its foe, wherever it
  stands (`bf-city-artifact-pull!`, after the other hatreds), unless the foe it sees best stands
  within 25 m (`BF_ARTIFACT_KEEP`): it fights that one first (round 59, the author's wish: the blue
  units fought too; round 58 left them alone, the author having found them fighting on their way).
  In scenario 146, 9 to 27 of 23 to 30 had the objective as their foe. Until round 57 they turned onto
  it within 80 m of it (over the pass until round 56) unless their foe stood within 10 m.
- **A unit's place waits.** A side's fallen unit is replaced 5 s after its death counts
  (`BF_UNIT_RESPAWN`, `*bf-fallen*`), which is once its death clip has played (the traffic's
  `set-process-to-killed`): scenario 146 killed 3 guards at their cap, counted fallen within 5.5 s,
  and no guard of their side came down within 5 s. Since round 59 a side's 30 units make that wait
  show; at 100 a side the caps were rarely reached.
- **The defenders' squads hold round it** (round 79, the author's wish: squads defend or attack
  the Oracle and clear the foes in their way). Each Freedom League squad's leader marches to its
  squad's own place on the ring round the Oracle (`bf-squad-defend-spot`, 2.7b) and its units keep
  round it; any unit fights a foe within 40 m on the way. A unit in no squad still hunts (round 55):
  it marches at the Krimzon Guard unit nearest it, wherever it stands (`bf-city-hunt`, in place of
  the points' goals), the march routing by the point nearer that foe, the Oracle's or the Krimzon
  Guard's camp.
- **The defenders defend it under attack** (round 63, the author's report: robotguards struck the
  objective at its foot and the defenders, hunting elsewhere, hardly fired at them). While it is
  under attack (a hit on it or its shield in the last 6 s, `*bf-artifact*` attacked, or a Krimzon
  Guard unit within 40 m of it), half the Freedom League's units (by process id,
  `bf-city-defender?`; three in four until round 71) take as their foe the Krimzon Guard unit nearest
  it (within 90 m once it was hit, `bf-city-defend-update`, once a look), unless their own stands
  within 12 m of them (`bf-city-defend-pull!`), and march at that unit (`bf-city-hunt`), since round
  72 (the author's report: they piled up round the objective) each to its own place on a ring round
  it, `BF_DEFEND_RING` (12 m) plus 0 to 3 `BF_DEFEND_RING_STEP` (4 m), the golden angle apart by
  process id. Scenario 191, the Oracle hit each second for 20 s: 1 to 4 blue units within 40 m of the
  defended point, 16 to 36 m from it on average, none within 6 m once spread. Scenario 157 counted, each
  second, the Freedom League units whose foe stood within 40 m of the Oracle, the player striking it,
  in blocks of 10 s with the defense off and on (`*bf-defend-test-off*`): 314 off and 433 on over
  20 s each (258 to 380 off, 335 to 482 on in five runs). Since round 79 every Freedom League squad's
  place moves to that ring round the foe (`bf-squad-defend-spot` reads `*bf-defend*`); the half by
  process id holds for the units in no squad.
- In scenario 146 (round 59), 125 Freedom League units came down within 90 m of the objective and
  121 Krimzon Guard units farther than 170 m from it in 120 s, none west of the field, each side 30
  awake at most; 17 to 26 Freedom League units hunted over 60 m from the objective, and the Krimzon
  Guard never reached it (its 800 points kept). Scenario 143's numbers (round 57) are the stairs
  layout's, scenario 140's (rounds 54 and 55) the pass layout's.

Until round 53 Spargus had four control points (Market and Western Heights in `wascityb`, the Pass
and the Square in `wascitya`), and round 52 dropped every unit anywhere on the map (scenario 138). The
menus' map is the START menu's map of Spargus (`make_minimaps.py`, bigmap id 23). The HUD's corner
minimap shows Spargus's map (round 73, the author's wish; nothing until then): `minimap.gc`'s level
table has an entry for `bf-spargus` at Spargus's own corner, with waswide's `map-wascity`, and the
level's code made by the port (`port.jsonc` `"particles"`, `bf-spargus-part.gc`) registers its texture
page for it through `bfs-sprite-page-new` and `bfs-sprite-page-register`
(`battlefront-spargus-info.gc`), as the Jak 2 war zone does. Scenario 193: `map-wascity`, its texture
found. Since round 58 the maps of Spargus (menus and L3) and the minimap
mark the objective alone, no camp (`bf-draw-map-marks`, `bf-point-icons`), a camp only while the
class page picks it as the respawn point.

### 2.9 Menus are pages of the START menu

Every battle page (title menu, war zone, setup, class, respawn, pause, result) is a page of the
game's START menu, the progress state `'battlefront`. Its one option (`menu-bf-page-option`) hands
the pad to the director (`bf-menu-input`), which draws the page inside the menu's ring
(`bf-menu-draw`). The war zone page shows each zone's game mode in a sentence over its
description (round 58, `bf-zone` mode). The title menu's options are replaced (`set-menu-options` wrapper), and START in
a battle opens the battle's pause page (an `activate-progress` wrapper).

**START pauses the battle.** The START menu (the pause page and its Controls page of every class's
buttons) pauses the fight as the stock game does, the game's still copy of the screen behind it
(`*bf-start-paused?*`). The pause page has no Options entry (round 45, the author's wish): the
game's own menu does not open in a battle, but for its Sound page. Under the pages after a death the game keeps running
(`bf-live-update`): the menu's process mask is undone and pad 0 is hidden from the world
(`bf-input`) while the menus read it.

**Change side** (round 68, the author's wish). The pause page's fourth entry (`BF_PAUSE_SWITCH`,
open when Redeploy is) hands the director `BF_REQ_SWITCH`: `bf-switch-side!` puts `*bf*` team on the
other side, the class on the same row of its class page (a guard stays a guard, the Baron becomes
Ashelin, Krew Sig and Sig Krew, both on row 5), the respawn point its headquarters, and the free redeploy's
death (`'bf-redeploy`: no wait, no loss). Everything that tells the sides apart reads `*bf*` team each
time, so the units take him as theirs or as a foe from that frame on. Scenario 174: a red guard
became a blue guard at the Freedom League's headquarters, alive, no unit lost; back as Ashelin, the
Baron.

**Sound** (round 75, the author's wish: the sound set from the battle's menu). The pause page's last
entry (`BF_PAUSE_SOUND`) pushes the START menu's state and opens its own `'sound-options` page;
its Back (Triangle) pops back to the pause page, which stays open meanwhile (`bf-sound-page-on?`).
The X that chose it is cleared from the pad (`button0-abs`, `button0-rel`): the Sound page saw it
too and opened with its first slider being set, where Triangle only ended the setting. Scenario 206:
no slider set on opening, Triangle back to the pause page.

**The pages open and close at once** (round 74, the author's report: no control after the first
spawn in Spargus, the START menu opening). A page opened on `'battlefront` waited for the menu's
slide: the stock `come-in` state eases `pos-transition` from 1.0 to 0.2 only once `hud-hidden?` holds,
and takes no key meanwhile; `go-away` slides it back before `'gone`. `bf-progress-spawn!` sets
`anim-frame` to 1.0, `bf-fast-close-update` (every frame) sets `pos-transition` to 0.2 from the second
frame of `come-in` (`lock-tick-count` over 1), and on a close (`bf-close-page` sets `*bf-fast-close*`)
jumps `go-away` to its end. A page now takes keys about 0.5 s after it opens (2.25 s before) and goes
the frame it is left. The report itself came from the smoke test: scenario 200 was left installed in
the build, and its pad hook drove pad 0 at every boot (the sticks held still, START and X pressed by
the scenario); scenarios 196 to 198 found the controls working. Remove it before playing (§6).

**The result's title** (round 79, the author's wish). The result page writes Victory or Defeat
(Victoire or Défaite in French) in the Ottselesque font (`third-party/font/Ottselesque-Regular.otf`),
which the game's font cannot draw: `make_title_words.py` renders the four words, green or red with a
dark outline, into 512 x 128 palette pictures (`battlefront-titles.gc`), and `bf-draw-result-title`
draws the one for the winner and the language as a class portrait is drawn (`bf-draw-texture`). The
font has no accented letter: the acute accent is its apostrophe, put over the e. Scenario 224:
pictures of the four words on the page.

**Outside the campaign.** During a battle no mission starts (`exclusive-task` none), no vehicle can
be taken (`pilot` off), and Save, Load Game and Secrets are greyed and refused. A load or a new
game ends the battle first (`game-info` `initialize!` wrapper, `bf-stop-now!`).

## 3. How a battle runs

1. **Title.** START on the title screen opens the battle's title menu: Start a battle, Options,
   Quit.
2. **Setup.** The war zone, then the battle setup (`*bf-config*`): time limit, units per side,
   units at once and victory condition (neither in Spargus), special characters (Yes or No, Yes by
   default: the Baron and Ashelin on the class page), AI champions (Yes or No, Yes by default, round
   62: each side's champion coming once it lost a tenth of its units, `bf-boss-update`), side. Next
   starts a new game
   at the zone's continue point.
3. **Class and deployment.** The class page opens while the zone loads under it (phase `deploy`).
   `bf-caps-set!` sets the caps, the stock faction settings bring both armies, and Jak is respawned
   the way a death does (`initialize!` `'life`), so every pool spawns again with the battle's looks.
   The war music is set then, in place of each district's: one of `*bf-battle-musics*` at random
   (`bf-battle-music`, round 74, the author's wish: the port's assault alone before), the game's
   fight musics `portattk`, `ruinsatk`, `wasdefnd`, `cityfi` and `hijack`. Round 75 (the author's
   report: the music too loud, the effects too quiet): the `'music-volume` and `'sfx-volume` settings
   in `'rel` mode, `BF_MUSIC_MIX` (0.6) and `BF_SFX_MIX` (1.6) of the player's volumes; the engine caps
   a group's volume at full (989snd `player.cpp` `SetMasterVolume`). The battle's end removes them.
   Round 77 (the author's wish: fight music alone): each music has four levels the game picks from the
   `'sound-excitement` setting, a quarter each (settings.gc), which only Jak's own fights raise
   (logic-target.gc), so a class or a champion left it on its calm level; the battle holds it at
   `BF_MUSIC_EXCITEMENT` (0.8, the fiercest) until its end. Scenario 215: 0.8 in a fight.
4. **Fight.** Start the battle puts the player in as his class, with a 3 s spawn shield. Every
   frame the director runs the city side (hatred, marches, drops), the class model, the points and
   the HUD.
5. **Death.** During a fight the code of Jak's `target-death` state is `bf-target-death`: his class
   dies its own way, the camera follows a living ally, then X respawns him at his respawn point and
   Triangle opens the Respawn page. The Baron's and Ashelin's pad (`bf-pad-lock!`, which takes pad
   0's buttons from Jak for them) lets Jak have it back once he is dead: until round 58 X and
   Triangle never reached the death screen as either. He comes down from the sky (`bf-sky-drop!`), his controls back
   once he lands.
6. **Redeploy.** START > Redeploy opens the same page: free after 30 s out of combat
   (`BF_REDEPLOY_CALM`), one unit of his side otherwise.
7. **End.** The result page; X (or Quit the battle) calls `bf-to-title!`: a new game at the title's
   continue point, as the stock demo's return to the title does, so the whole game is reset.

## 4. Files

| File | Role |
|---|---|
| `goal_src/jak3/pc/features/battlefront/battlefront-h.gc` | `*bf*`, the tables (zones, points, classes, caps, texts in English and French) and every function the stock code calls into |
| `.../battlefront/battlefront-player.gc` | The class model (`bf-avatar`), its moves and weapons, the camera rig, the shield |
| `.../battlefront/battlefront-baron.gc` | Baron Praxis: his controls, movement, sword, green shot, plant shockwave and shield; the champions of both sides |
| `.../battlefront/battlefront-ashelin.gc` | Ashelin: her controls, jumps, side flips, kneel, kick, pistols and magazine, thrown grenade, and her thinking as the Freedom League's champion |
| `.../battlefront/battlefront-krew.gc` | Krew: his controls, shots, clone call, and his clones (round 64) |
| `.../battlefront/battlefront-sig.gc` | Sig: his controls, scatter shot and its cone, charged blast, grenades, gun blow and gun swing (rounds 70 and 71) |
| `.../battlefront/battlefront-artifact.gc` | Spargus's objective, the Oracle, its shield, its defense's state, and the destruction of an objective |
| `.../battlefront/battlefront.gc` | The director: phases, menus, points, HUD, deaths, respawns, the stock wrappers |
| `.../battlefront/battlefront-havenj2-info.gc` | Reads the generated Jak 2 level's load info and map at compile time |
| `.../battlefront/battlefront-spargus-info.gc` | Reads the generated Spargus level's load info at compile time |
| `.../battlefront/battlefront-icons.gc`, `-minimaps.gc`, `-portraits.gc`, `-titles.gc` | Generated pictures: HUD icons, Jak 3's city map, class portraits (round 62: one 270 x 360 picture with its own palette a slot of the class page, from smoke scenario 151's 1920 x 1440 shots, `make_portraits.py`), the result page's Victory and Defeat in the Ottselesque font (round 79, `make_title_words.py`) |
| `goal_src/jak3/levels/city/battlefront/battlefront-city.gc` | The city side (CWI): hatred, goals, marches, drops, posts, NaN sweep |
| `goal_src/jak3/levels/city/battlefront/bf-transport.gc` | The troop transport (CWI) |
| `goal_src/jak3/levels/bf-havenj2/` | The Jak 2 city level's code; the rest of the folder is generated by `task level-port` |
| `goal_src/jak3/levels/bf-spargus/bf-spargus-obs.gc` | The Spargus level's mood; the rest of the folder is generated by `task level-port` |
| Stock files marked `;; MOD battlefront` | One-line hooks into the traffic, guards, turrets, HUD, minimap, loading, and the raised limits of §5 |
| `custom_assets/jak3/models/models.jsonc` | The Jak 2 models' recipe, and the sounds of other banks (`"sounds"`) |
| `custom_assets/jak3/ports/battlefront-havenj2/port.jsonc` | The Jak 2 city's level port manifest |
| `custom_assets/jak3/ports/battlefront-spargus/port.jsonc` | Spargus's level port manifest |
| `scripts/battlefront/` | The generators of the icons, maps and portraits, and of the Baron's and Ashelin's clips (`bf-baron-clips.glb`, `bf-ashelin-clips.glb`) |
| `docs/classes/` | The players' page of each class: weapons, buttons, tips |
| `docs/modding/current_mod/battlefront_classes.md` | Each class's exact numbers, timings, reaches and animation clips |
| `docs/changelogs/<version>/` | The players' changelog of each release, with its pictures |
| `docs/thumbnails/` | The thumbnail of each release's video, `v<version>.png` |
| `docs/img/mod/mod_cover_opengoal.png`, `mod_cover_youtube.png` | The mod's two covers (AGENTS.md rule 9): the launcher's card in 4:5, the YouTube thumbnail and the launcher's mod page in 16:9. Both are a frame of the 1.1.0 teaser's Spargus capture (run r80-237a, `teaser3-sp-fps-a` 10225) with the title in Ottselesque |
| `scripts/modding/mod_models.py` | The models and sounds made from the player's discs at install (the mod's copy: its `extra`, `blades`, `made_clips`, `background`, `opaque` and `steady` keys, and `sounds`' lists of sources and capitalized names, are the mod's own) |
| `scripts/level_port/`, `decompiler/level_extractor/`, `goalc/build_level/`, `tools/fr3_check.cpp` | The level port tooling of the mod Haven City: New Dawn, which builds Jak 2's city as a Jak 3 level; the merc draws keyed by material and primitive (round 70, with `goalc/build_actor/common/MercExtract.cpp`); a level's `hide_prototypes` (round 72, `steps/levels.py`) |
| `game/graphics/opengl_renderer/foreground/Shadow2.cpp` | A shadow that no longer fits the buffers is dropped instead of stopping the game |

`battlefront-city.gc` and `bf-transport.gc` are level code: they need Haven City's types, which only
CWI knows. The GAME files must work whatever level is loaded, so `battlefront-h.gc` defines every
function the level code calls, answering like the stock game outside a battle.

> [!WARNING]
> **Art-group order in `ctypesa.gd` and `ctypesc.gd` matters.** Keep each block sorted by
> decreasing size (sizes are in the comments). Out of order, loading Haven City prints
> `dgo file header ... has overrun heap`.

## 5. Engine limits

A battle of 400 units (200 a side) goes past several fixed sizes of the engine. The mod raises them:

| Limit | Stock | Mod | File | What overflowed |
|---|---|---|---|---|
| Frame's global DMA buffer | 1280 KB | 2560 KB | `engine/gfx/hw/display.gc` | Each drawn unit writes about 6.5 KB there, unchecked; 200 units in view filled 1.3 MB and corrupted the memory after it |
| Default nav mesh users | 128 | 255 | `engine/nav/nav-mesh.gc` | Every new pool unit holds one until it is first woken |
| Traffic tracker's awake list | 126 | 448, its count a uint16 | `levels/city/traffic/traffic-engine-h.gc` | 200 units a side |
| A traffic type's counts | int8 | uint8 | `levels/city/traffic/traffic-engine-h.gc` | 224 guards wrapped past 127 |
| A Jak 2 city nav mesh's users | 64 | 200 | `engine/nav/nav-mesh.gc` (`bf-nav-max-users`) | A headquarters' mesh after a redeploy's reset |
| Animated processes a frame | 384 | 1024 | `engine/engine/engines.gc` | 340 units: its `break!` ended the game |
| Process heap | 4960 KB | 8032 KB | `kernel/gkernel-h.gc` | A unit takes about 9.4 KB; at 400 units its free memory falls from 4.8 MB to a floor of 1.6 to 1.9 MB after 8 minutes, then holds (scenario 234, 12 minutes) |
| Sleeping units per pool | 20 | 256 guards, 128 turrets, 64 robotguards and spiders | `levels/city/traffic/traffic-engine.gc` | A pool spawned a new unit every frame past 20 |
| Attack controller's attackers | 64 | 512 | `levels/wascity/cty-attack-controller.gc` | Units without one corrupted memory |
| Lightning controls | 64 | 512 | `engine/engine/engines.gc` | Every crimson guard keeps one for its tazer (`guard.gc`): a battle's guards filled the engine, and the lightning made after them (Krew's clones', a guard's tazer) never showed; 90 in use in scenario 163 |
| Touching-prims records | 64 | 256 | `engine/collide/collide-touch-h.gc` | Crowds at the ships |
| Background trees per kind | 11 | 32 | `engine/gfx/background/background-h.gc` | Jak 3's whole city loaded at once |

During a fight a pool keeps only 24 units asleep above its units awake (`bf-pool-size`): every
unit a pool spawns holds one of the default nav mesh's 255 nav-controls until first woken. Past 240
units the farthest from the camera are not drawn (`bf-city-draw-cap`), so the DMA buffer below
holds. A unit's sounds beyond 60 m are not sent, and a budget holds those from 20 to 60 m
(`bf-sound-allowed?`): the sound player takes 128 commands a frame. The player's own blasts pass
(round 71, the author's report: the grenades' and missiles' blasts unheard): `bf-blast-sound`
(battlefront-h.gc) plays them with the stock player and a fall-off of 20 to 100 m, where a placed
sound fades out at 30 m unless its bank says otherwise (`game/overlord/jak3/srpc.cpp`): the rockets'
`red3-blast` (`bf-rocket-burst`: the jetpack's rockets, the robotguard's and Ashelin's and Sig's
grenades, Krew's rockets and missiles) and Sig's dark blast.

**Sounds from other banks** (rounds 68 and 71). At install `mod_models.py` (`models.jsonc`
`"sounds"`, a list of sources per folder) runs the standalone `extract_sbk` on banks of the player's
discs and keeps the sounds named, under the mod's names, in `custom_assets/jak3/sounds/sfx/BFSOUNDS`
(git-ignored); `game.gp` appends them to Jak 3's COMMON (`append-sbk`, added to
`goal_src/jak3/lib/project-lib.gp`) when that folder is there, else copies the disc's. The mod's
names keep every stock sound as it was. The release ships `extract_sbk` beside `mod_models`. In a
worktree the appended COMMON.SBK lands in the shared `out/jak3/iso`.

A sound can start another as a child (a STARTCHILDSOUND or BRANCH grain, its target named): the
copied one keeps its target only if the target is copied too, under its stock name. `append-sbk`
(`goalc/build_sbk/build_sbk.cpp`) resolves the name among the copied sounds and shifts the index
past the bank's own sounds (round 81). Before, the Krimzon Guard's walk (`crimson-g-walk`) pointed
at nothing, and the sound player (989snd `sfxgrain.cpp`) printed "indirect createchildsound" at
each step heard; its armor's clink, `cg-armor-step`, is now copied beside it.

| Sounds | From | Why |
|---|---|---|
| `bf-get-green`, `bf-get-red`, `bf-green-idle`, `bf-red-idle`, `bf-get-blue`, `bf-blue-idle`, `bf-blue-jak` | Jak 1's COMMON, when Jak 1 is installed (`optional_games`; `bf-jak1-sounds?`, a macro decided as the code compiles, picks Jak 1's or Jak 3's) | Green and red eco as in Jak 1 (round 68), blue eco too (round 73) |
| `bf-red-fire`, `bf-red2-shot`, `bf-red3-fire`, `bf-pmkr-charge`, `bf-pmkr-fire`, `bf-purple-shot`, `bf-yellow-fire`, `bf-shield-hit` | Jak 3's mode banks MODEGUR1 to 3, MODEGUD1 and 3, MODEGUY1, MODELIT | A gun's sounds live in its mode bank, loaded only while Jak holds that gun (Lisp wiki jak3 4.46): Sig's shot and charge, the Baron's green shot and plant, the round grenades' launch (the red gun 3's), the rockets' (the dark gun 3's, `bf-purple-shot` since round 72, the author's wish: the red gun 3's until then), the force field's and shields' hits sounded only when Jak's own gun matched |
| `bf-j1-ylw-fire`, `bf-j1-ylw-hit` | Jak 1's SWAMP (`yellow-fire`, `yellow-explode`), when Jak 1 is installed | The Baron's green shot's launch and burst as Jak 1's yellow eco shot (round 75, the author's wish: it sounded as the blaster). Jak 1 keeps them in level banks only, not in COMMON. Scenario 207's sound log: both played |
| `bf-krew-spawn`, `bf-krew-travel` | Jak 2's CASBOSS1 | Krew's clones appearing (round 71) and travelling (round 73) |
| `f-turret-engine`, `fly-turret-jets`, `crimson-g-walk`, `cg-armor-step` (stock names) | Jak 3's CITYKGF and CITYFFH | The city units' own sounds (round 74): the jetpack guards' engines and jets, the Krimzon Guard's walk and its armor's clink, a child of the walk (round 81). They live in city banks, which Spargus does not load: the sound log found them MISSING there |
| `transport`, `tran-door-open` (stock names) | Jak 2's CTYWIDE3 | The troop transport's engine loop and door (round 74, `bf-transport.gc`): no Jak 3 bank holds them, and the transports were silent |

The bank stores each name as the game looks it up, in capitals with `-` as `_` (`BF_RED_FIRE`):
the overlord converts the played name and matches the bank's as stored. Round 68 stored the Jak 1
names as written (`bf-get-green`), which the game never found: those four never played until round
71. The built COMMON.SBK holds 283 sounds (round 74) (`extract_sbk` reads them back with the game loader's walk
of its name table); whether each plays is the player's ear's to say, no test reading audio.

**Which sounds play** (round 74, the author's leave: a debug line in the console). With the
`OG_SOUND_LOG` environment variable set when gk starts (`OG_SOUND_LOG=1` before the smoke runner's
command), the overlord prints one line per sound the game starts by name, `[SOUND] played <NAME>`
when a voice took it, `[SOUND] unvoiced <NAME>` when a loaded bank holds it but no voice started (too
many at once), `[SOUND] MISSING <NAME>` when no loaded bank holds it (`srpc.cpp` `RPC_Player`, through
`snd_GetSoundUserData`), and `[SOUND] music <name>` when the music stream changes (`iso.cpp`
`ProcessMusic`). Unset, nothing is printed. The census of scenarios 196 to 201 found MISSING only the
five sounds the table's last two rows now copy, and `GUARD_HIT` and `GUARD_DIE`, which no Jak 2 or
Jak 3 bank holds (stock); every other name played, at times unvoiced in a crowd.

**The log of a big battle.** Three stock lines repeated by the hundred in a battle of 200 a side
(round 45's census, scenario 129) are no longer printed, the game doing what it did:

| Line | Cause | Now |
|---|---|---|
| `enemy::move-to-ground: failed to locate ground` | Units woken in the sky or in a ship's hatch, over 10 m above the ground they fall to | Not printed for a battle's unit (`move-to-ground` wrapper, battlefront-h.gc) |
| `could not do (ja-channel-push! 2) because it has 4/6 channels`, with `invalid type ptr` and `call_method_of_type failed` | A unit switching clips while its last two blends run; its type sits in a level heap above 128 MB, which the kernel's printing refuses | The same switch without a blend, unprinted during a fight (`ja-channel-push!` wrapper, battlefront.gc) |
| `Exceeded max number of collide-cache prims!` | A guard's collision in a crowd: the cache keeps 100 prims and skips the rest | Not printed (`game/mips2c/jak3_functions/collide_cache.cpp`, a line a prim skipped) |

**Stuck units.** Robotguards and spiders falling from the sky or a ship's hatch go through
everything until 3 m over the floor they land on. That floor was a nav poly's middle, which lies
under the floor (meters on a stair); at the Palace HQ they went through it and, 6 km under the city,
kept their side's places (12 spiders at one census). Now:

- The fall ends on the floor a probe finds within 4 m of the poly's middle (`bf-city-floor`), and
  a unit that passes that floor with no collision to stop it (the ported city has nav meshes where
  its scenery's collision is missing) is put on it and walks (`bf-city-land!`): its fall
  (`exit-transport`) ends only on touching ground. The falls followed are 64 at once (16 before).
- Out of a hatch, the poly is the one under the hatch's end, or none drops there
  (`bf-transport-hatch-ground`).
- A unit lower than 100 m under the city goes back to its pool (`bf-city-nan-sweep`), or onto its
  mesh's floor while it is still on its way out (`bf-city-rescue!`): no sleep takes such a unit out
  of the awake list, and one robotguard was put to sleep 7368 times in a run.
- A spider idle in its wait for a foe (`'wait-for-vulnerable`) with none left walks again
  (`bf-city-robot-free`).

Two constraints bound the memory:

- **The level heap must end below 256 MB** (above it, adgif shader links break). The DMA buffers and
  the process heap are allocated before it, so they can only grow a little: with the DMA buffers at
  2560 KB and 3 MB more process heap, the level heap ends at `#xfa2c2c0`.
- **Several counts are bytes.** The default nav mesh holds 255 users at most (`max-nav-control-count`
  is a uint8), and so does each of the city's meshes.

The Lisp wiki records how to measure the DMA buffer's use from a process
([jak3.md, Memory](../../../.agents/skills/goal-lisp/wiki/jak3.md)).

**One city level after another.** Jak 2's city and Spargus are two levels, each with Jak 3's city
code, loaded in turn in the same heap. Jak 3's borrow manager keeps two settings alive 1000 s after
the city goes (`persist-with-delay`: `city-sound`, which names `*faction-sound-list*`, and
`borrow-hold`, which names `*cty-borrow-manager-list*`, keyed by the manager itself), both lists in
the level's heap. Jak 3 always reloads its own city at the same place, so they name the same data
again; here the next city's sound update read the other level's data and crashed (a battle of
Spargus after one of Jak 2's city, in `city-sound-expand-want-list`, then in the borrow manager's
method 16). `ctywide-logout` (a MOD line) kills, for the Battlefront's levels, every persisted
setting whose key or value lies in the level's heap. Scenario 156 (Jak 2's city, then Spargus) and
158 (the other way) run. A collision query at NaN or kilometers off gets an empty cache instead of
the stock fill (`bf-fill-for`), which read far outside the game's memory once in round 63's tests.

## 6. Build and test

| Step | Command |
|---|---|
| Select the game | `task set-game-jak3` |
| Build every binary: the renderer, the level builder and the decompiler changed | `task build-release` |
| Build the Jak 2 models from the discs (`iso_data/jak2`, `iso_data/jak3`) | `task modding-models` |
| Bake them into the unit levels | `task extract` |
| Build the Jak 2 city level | `task level-port -- custom_assets/jak3/ports/battlefront-havenj2/port.jsonc` |
| Compile (the first time in a worktree: `(make-group "iso" :force #t)`) | `task compile-check` |
| Boot as a player does, through the title | `task boot-game-retail` |

After a first `task level-port`, compile `battlefront-havenj2-info.gc` again: the build does not
see the generated file as its input.

The smoke tests drive the real menus with the pad in a retail boot:
[`battlefront_tests.md`](battlefront_tests.md) lists them and how to run one.
An installed scenario runs at every boot and takes over pad 0: run
`python scripts/modding/smoke_test.py remove jak3` and compile again before playing.

| Symptom | Cause |
|---|---|
| A red guard, a jetpack guard or a blue robot or spider is invisible or untextured | `task extract` not run since the models changed, or another mod's extraction since: `out/jak3` is shared between the worktrees, and theirs bakes `ctypesa.fr3` and `ctypesc.fr3` without this mod's models (round 66: every smoke picture lost them) |
| `multiple ways to make output out/jak3/obj/bf-...-ag.go` | The art groups' pre-marks in `game.gp` are missing |
| `dgo file header ... has overrun heap` while loading Haven City | `ctypesa.gd` or `ctypesc.gd` no longer sorted by decreasing size |
| The war zone is greyed | Jak 2 not extracted, or `battlefront-havenj2-info.gc` (`battlefront-spargus-info.gc` for Spargus) not compiled again after `task level-port` |
| A change of a port's navigation (`*-nav.json`) has no effect | The level's build doesn't follow its `nav_data`: touch its `.jsonc` (generated) to rebuild it |
| A native crash (`0xC0000005`) with no GOAL message | Often an engine buffer overflowed (§5); a temporary vectored exception handler in the runtime names the function (`smoke-tests` skill, `game-control.md`) |

## 7. Known limits

- **200 units at once in the city** (100 a side) is the setup's maximum since round 45; the engine
  limits of §5 hold 200 a side (scenario 125, round 44). The count dips under it in heavy fights,
  since a fallen unit's replacement comes on a later drop.
- **The class is Jak underneath:** hits, health and death are Jak's, and the robotguard's roll or the
  spider's leap are Jak's physics with another speed.
- **No aim assist** but the tazer's lock.
- **Baron Praxis's** blade is a plain steel diamond made by `mod_models.py`, and his
  eye looks straight ahead (no blinking: Jak 2 animates eyes at run time).
- **Jak 1's blue eco arcs** are drawn with Jak 3's lightning frames: Jak 1's own zigzag textures are
  on the Jak 1 disc, which the mod does not ask for.
- **The START menu's still picture** shows Jak in place of the class model.
- **Sounds:** the red guards shout no lines (Jak 2's are streamed audio, which Jak 3 cannot add yet),
  and the robotguard's shield may be silent. The game asks for `GUARD_HIT` and `GUARD_DIE`, which no
  Jak 2 or Jak 3 bank holds: nothing plays (stock, the sound log of § Sounds from other banks).
- **The red guards' death** is a burst of sparks: their models cannot take the stock dissolve. Since
  round 60 it lasts the stock dissolve's 0.25 s (1.25 s before), and a red guard killed on the
  ground dies there (`'death-start`, battlefront-h.gc `do-effect`): before, it got up into its
  standing death clip. Its timing against the blue guards' was read in the stock code, not measured
  in game.
- **Jetpack guards are flying turrets:** they explode into robot debris.
- **A guard drawn with its legs only** was seen once; its cause is not found.
- **Quit the battle froze the game once** while the title loaded, after a long battle in Jak 2's
  city (a smoke run, 2026-11-16: no crash report, nothing printed after "Opening TITLE DGO"); not
  investigated.
- **The Baron's green shot sounds like Jak 3's yellow gun** without Jak 1 installed (Jak 1's yellow
  eco shot with it).
- **A pickup taken from far off in the air** (the author's report, round 75) never showed in a test
  (scenarios 202 to 204); the fix turns every pickup off while the player is up in the air.
- **Jak 1's green and red eco sounds** need Jak 1 installed (§ Sounds from other banks); without it
  Jak 3's play. Jak 3's health pickup plays the stock names `green-eco-idle` and `g-eco-pickup`,
  which no Jak 3 bank holds.
- **Sig's red gun 1 cone keeps its pale red**, its flash and beam purple: the cone is drawn unlit
  from its vertex colors, which no model color reaches; a purple one would take a recolored copy of
  the model.
- **Haven City has no crates nor fruit stands** to remove: Jak 2's (`crate`, `cty-fruit-stand`) are
  actors, which the port leaves out. Scenario 158 counted every process of a battle there (none of
  either) and looked at three of Jak 2's fruit stand places: only the shops' shelves stand, part
  of the scenery (the parasols are hidden since round 81, §2.8).
- **The East Market's lanes stay dark** where its raised road stood: the ground's baked lighting
  keeps the road's shadow (§2.8).
- **About 10 units go NaN** in the first minute of a battle and are put back to sleep; the cause is
  not found.
- **Nothing is saved:** a battle ends with the session, and the ammo it uses is Jak's.
- **No Naughty Dog asset in git:** the Jak 2 models and city are made from the player's discs at
  install.
