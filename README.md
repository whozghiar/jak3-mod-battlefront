# Battlefront — Jak 3

<p align="center">
  <img src="https://img.shields.io/badge/OpenGOAL-Mod-blue.svg" alt="OpenGOAL Mod">
  <img src="https://img.shields.io/badge/Game-Jak%203-orange.svg" alt="Target Game">
  <img src="https://img.shields.io/badge/AI--assisted-Modding-purple.svg" alt="AI Assisted">
</p>

> **Contents:** [Overview](#overview) · [Game modes and maps](#game-modes-and-maps) · [Classes](#classes) · [Health, armor and damage](#health-armor-and-damage) · [Battle setup](#battle-setup) · [Menus](#menus) · [Controls](#controls-for-every-class) · [Changelog](#changelog) · [Download & Play](#download--play-via-opengoal-launcher-players) · [Developer Setup](#developer-setup--local-compilation) · [Technical Documentation](#technical-documentation)

---

## Overview
A Star Wars Battlefront mode for Jak 3. The Freedom League and the Krimzon Guard fight over Jak 2's
Haven City or Spargus, up to 400 units at once, and you play a soldier of either army.

<p align="center">
  <img src="docs/img/mod/battle.gif" width="640" alt="A guard fighting in Jak 2's Haven City among both armies">
</p>

- **Target Game:** Jak 3, with Jak 2 installed too: the city battlefield, Jak 2's red guards and Spargus's Oracle
  are built from it. With Jak 1 installed too, green, red and blue eco make Jak 1's sounds (else Jak 3's).
- **Repository:** [`whozghiar/jak3-mod-battlefront`](https://github.com/whozghiar/jak3-mod-battlefront), created from the modding base [`whozghiar/jak-project`](https://github.com/whozghiar/jak-project)
- **Two armies:** the Freedom League (blue guards, jetpack guards, blue robotguards and spider robots, Ashelin and Sig)
  against the Krimzon Guard (Jak 2's red guards, jetpack guards, robotguards, spider robots, Baron Praxis and Krew).
  A unit on its way fights the enemies it meets, then goes on; each side's shots are its color.
- **Squads:** both armies come onto the field and march in squads of 2 to 6 units: two riflemen, a grenadier, a
  jetpack guard, a spider robot and a robotguard at most. A squad comes down together and keeps together on its way
  to its objective, each unit 7 to 10 m from its leader (a unit on foot), the leader slowing to a walk while one of
  them falls 35 to 120 m behind. A unit that falls behind catches up gradually, faster the farther it is. When one of
  them meets an enemy, the others gather round that one and fight. Squads are not shown, and you are in none.
- **The whole width of the city:** each squad crosses a district by a spot of its own, drawn across its width, and
  roams its objective's zone up to 45 m from the point. The fights spread over the squares and streets instead of
  lining up along one route.

<p align="center">
  <img src="docs/img/mod/squad-haven.gif" width="480" alt="A Freedom League squad of guards, spider robots and robotguards marching together across a square of Haven City">
  <img src="docs/img/mod/battle-400.gif" width="480" alt="Seen from above, the two armies fighting across the whole width of a Haven City district, 400 units at once">
</p>
- **A game of its own:** a title menu, a battle setup, class, respawn and result pages in the look of the game's
  menus, in English and French. Missions, vehicles and saving are off during a battle. Nothing is saved: a battle
  ends with the session.
- **Battle music:** each battle plays one of five of the game's fight musics, drawn at random: the Krimzon Guard's
  assault on the port, the attack in the ruins, Spargus's defense, the city's last fights and the eco tank's hijack.
  It always plays at its fighting level, never its calm parts.
- **Sound mix:** in a battle the music plays at 0.6 times your Music volume and the effects at 1.6 times your Sfx
  volume (full volume at most). The battle menu's **Sound** opens the game's own Sound page; Triangle goes back to the battle menu.

## Game modes and maps

Each map has its own game mode. Pick it on the war zone page.

| Map | Mode | Goal |
|---|---|---|
| [Jak 2's Haven City](#conquest-jak-2s-haven-city) | Conquest | Take and hold the city's 13 control points, or wipe out the enemy's units |
| [Spargus](#destruction-spargus) | Destruction | The Krimzon Guard destroys the Oracle; the Freedom League holds out |

### Conquest: Jak 2's Haven City

<p align="center">
  <img src="docs/img/mod/hud.png" width="480" alt="A red guard at control point M: its icon under the reserves fills in red as he takes it">
</p>

The whole of Jak 2's city, built at install from your Jak 2 and Jak 3 discs. Its doors stay closed: the war is in
the streets. The East Market is open ground: its raised hover-vehicle road, the two ramps up to it and its parasols are gone.

<p align="center">
  <img src="docs/img/mod/east-market.jpg" width="480" alt="The East Market seen from above: its squares between the shop roofs, with no raised road and no parasols">
</p>

- **Points:** each side has two headquarters, held for good, and each of the 13 other districts has a control
  point, lettered A to M from the palace to the slums.
- **Capturing a point:** bring more units than the enemy within 50 m of it. In 20 s an enemy point turns neutral,
  and in 15 s a neutral point is yours.
  - While you stand at a point, its icon shows under the reserves, its letter in the middle. It fills clockwise in
    the taking side's color, and blinks while both sides are even there.
  - Each point shows a beam of light in its holder's color.
- **Reinforcements:**
  - A troop transport over each headquarters drops 100 units, then rises into the sky for good.
  - Units fall from the sky at the points your side holds, first at the one nearest a point under attack: up to six
    at once, a whole squad, its units within 16 m of each other.
  - You respawn at any of these points.
- **Victory:** hold every control point for 20 s (the **Control points** condition), or wipe out the enemy's
  units. When the time limit runs out, the side holding more points wins, then the side with more units.

### Destruction: Spargus

<p align="center">
  <img src="docs/img/mod/spargus.jpg" width="400" alt="The Oracle in its Dark Makers' shield, its eyes lit, facing the Krimzon Guard's camp; top left the shield's bar at 100 %">
  <img src="docs/img/mod/oracle-fall.gif" width="400" alt="The Oracle destroyed: it sinks into the ground amid explosions, then the Krimzon Guard's victory">
  <img src="docs/img/mod/squad-spargus.gif" width="400" alt="The Freedom League's squads round the Oracle in its shield, fighting the Krimzon Guard's">
</p>

The desert city, built at install from your Jak 3. Its people are gone, its doors to the garage, the arena and the
palace are closed, and its market has no crates, sacks, baskets or fruit stands in the way. The well and the crates
beside the Oracle are gone too: open ground all around it. No cactus stands anywhere.

- **The objective:** the Oracle, the statue of Jak 2's oracle at its full size (10.8 m tall), standing in place of
  the white eco fountain in the middle of the east district and facing the Krimzon Guard's camp.
  - The Freedom League defends it and comes down from the sky around it. Each of its squads holds its own spot
    12 to 24 m from the Oracle, so they spread out round it instead of piling up.
  - While the Oracle is under attack (hit in the last 6 s, or an enemy within 40 m of it), the squads' spots move
    round the enemy nearest it: the squads run there and fight it.
  - The Krimzon Guard comes down everywhere else, and its squads march on the Oracle to destroy it, fighting the
    blue units in their way.
- **The Oracle's shield:** a Dark Makers' shield, 8.9 m wide around its middle, surrounds it, with a quarter of its
  health (1200 points). It takes
  every hit first and glows red as it is hit; at none left it bursts into shards.
- **The Oracle itself:** once the shield is gone, its 4800 points take the hits, and it flashes red at each one.
  The bar top left shows the shield's percent in black, then the Oracle's in blue. At the Oracle's point, the
  icon under the reserves is a plain blue disc.
- **A solid statue:** nobody walks through the Oracle. You, the units of both sides, the champions and Krew's
  clones stop against its base, about 6.2 m from its middle, and go round it; flying turrets too, up to its crown.
- **The force field:** a blue force field walls off the west district at the pass, from one rock face to the
  other. It is a wall: it harms nobody.
- **Respawn:** each side respawns at its own camp only, all battle long, always on the battle's side of the force
  field; the Oracle's point is no respawn point. The respawn page offers the camp alone.
- **Units:** always 50 a side at once (100 in all); the setup has no row for it.
  - The Freedom League has no tickets.
  - The Krimzon Guard has the setup's units, Unlimited included. A fallen unit's place waits 5 s.
- **The minimap:** the HUD's minimap shows Spargus's map.
- **The Oracle's end:** destroyed, it blows up as the dark gun 3's Super Nova, its mushroom cloud four times as big,
  with the same explosion sound: a column of fire and smoke under a glowing dome that rises, and shock rings on
  the ground. The camera pulls back 180 m, on the side the scenery leaves clearest, whatever your class, and stays
  there to the blast's end; the blast's wave goes out 1000 m in 4 s and kills every unit of both sides on its way,
  you included, while the Oracle sinks into the ground amid explosions. The music stops at the blast; 10 s later
  the result page comes, with Jak 3's ending music. Only Spargus has this blast.
- **Victory:** if the Oracle is destroyed, the
  Krimzon Guard wins. If the time runs out, or the Krimzon Guard runs out of units, the Freedom League wins.
  **Restart the battle** stands a whole Oracle again.

<p align="center">
  <img src="docs/img/mod/spargus-battle.jpg" width="480" alt="The Oracle under attack, its shield red with the hits, the Freedom League's units fighting the attackers around it">
  <img src="docs/img/mod/spargus-ground.jpg" width="320" alt="The Oracle in its shield on open ground: no well or crates beside it">
  <img src="docs/img/mod/spargus-respawn.jpg" width="320" alt="The respawn page in Spargus: the Freedom League camp, the only respawn point">
  <img src="docs/img/mod/spargus-field.jpg" width="320" alt="The blue force field at the pass running into the east cliff, a guard pushed against it">
  <img src="docs/img/mod/spargus-oracle-big.jpg" width="320" alt="The Oracle at its full size in its wide shield, Baron Praxis before it">
  <img src="docs/img/mod/oracle-solid-baron.gif" width="400" alt="Baron Praxis walking into the Oracle stops against its base">
  <img src="docs/img/mod/oracle-solid-units.gif" width="400" alt="Units of both sides fighting round the Oracle in its red shield, none inside the statue">
  <img src="docs/img/mod/spargus-minimap.jpg" width="320" alt="Krew in Spargus, the HUD's minimap bottom right showing Spargus's map">
  <img src="docs/img/mod/oracle-blast.gif" width="400" alt="The Oracle's blast: a flash where it stood, then the camera far off, a column of fire rising under a wide glowing dome over the east district">
  <img src="docs/img/mod/oracle-mushroom.jpg" width="400" alt="The Oracle's mushroom cloud from 180 m: a column of fire under a wide yellow dome, taller than the houses around">
</p>

### Champions

Once a side has lost a tenth of its units, its champion comes to fight for it, once a battle: Baron Praxis for
the Krimzon Guard, Ashelin for the Freedom League. Within 60 m of you, a small bar at the bottom of the screen
shows a champion's name and health. On the L3 map a champion shows as a big disc of his side's color in a white
ring. The setup's **AI champions** turns them off.

- **Champion against champion:** each goes after the other side's champion as after any unit, and their blows and
  shots hurt each other. Playing a champion, your blows hurt the other side's champion too, and the AI champion's
  blows hurt yours.
- **Ashelin** keeps 10 to 24 m from her foe and fires her pistols; within 5 m she holds her ground, and a foe within
  3 m of her takes her spinning kick.
- **Baron Praxis** runs at his foe and strikes it with his sword, his spin and his planted sword.
- **Knocked down:** an enemy explosion (a grenade, a rocket, the Baron's shot) throws Ashelin, Sig or Baron
  Praxis to the ground, whether you or the AI plays them: thrown back from the blast, on the ground, then up again,
  about 2.5 s in all (2.6 s for the Baron), during which only another champion's blow hurts them. A hit reaction
  under fire does not stop it. Krew is never knocked down, and the Baron in his guard is only thrown back.
- **Grenades sent back:** a close blow (the Baron's, Ashelin's, Sig's, or a guard's rifle butt) that meets an
  enemy grenade, in flight or on the ground, sends it back at its thrower: a guard's grenade, a robotguard's or
  Ashelin's. It bursts as the striker's own and hurts the thrower's side. Sig's grenades, the jetpacks' rockets
  and Krew's missiles cannot be sent back.
- A champion dies as the other units do: its death clip, then purple sparks.

<p align="center">
  <img src="docs/img/mod/ashelin-champion.gif" width="320" alt="The Freedom League's champion Ashelin kicking Baron Praxis from 2 m, then killed: her death clip and the purple sparks">
  <img src="docs/img/mod/champions-fight.jpg" width="320" alt="Ashelin and Baron Praxis fighting each other, his green shot bursting on her; their two small bars at the bottom of the screen">
  <img src="docs/img/mod/sig-knockdown.gif" width="320" alt="Sig knocked down: thrown back onto his back, lying a moment, then rising through a crouch to his feet">
  <img src="docs/img/mod/baron-knockdown.gif" width="320" alt="Baron Praxis knocked down by a grenade: thrown onto his back, lying a moment, then getting up, his sword in hand">
  <img src="docs/img/mod/ashelin-knockdown.gif" width="320" alt="Ashelin knocked down: thrown onto her back, legs up, then a back roll onto her feet">
  <img src="docs/img/mod/grenade-return.gif" width="320" alt="Sig's gun blow meets a red guard's grenade before him and sends it back at the guard, where it bursts">
</p>

## Classes

Each side has a guard, a jetpack guard, a robotguard and a spider robot, and its special characters: Ashelin and
Sig for the Freedom League, Baron Praxis and Krew for the Krimzon Guard. Each has its own model, moves, weapons, health
and armor. Pick one on the class page before the battle, after a death, or through the battle menu's Redeploy.

Each class has a page of its own, in [docs/classes](docs/classes/README.md): its weapons, its buttons and what to
know to play it.

| Class | Side | Health | Armor | In a line |
|---|---|---|---|---|
| [Guard](docs/classes/guard.md) | Both, blue or red | 30 | 2 | Rifle, grenade launcher and an electrocuting tazer, each fired once it points at the target; fires on the move, turns about as Jak; a rifle butt, standing or running |
| [Jetpack guard](docs/classes/jetpack-guard.md) | Both | 20 | 1 | Flies; twin shots, rockets, a boost on dark eco |
| [Robotguard](docs/classes/robotguard.md) | Both | 35 | 3 | Twin shots, grenades, a punch standing or walking (never as a ball), a red shield; rolls as a ball |
| [Spider robot](docs/classes/spider-robot.md) | Both | 15 | 0 | Leaps; a shock headbutt, a sprint, a blast that kills all around; the Freedom League's has a blue eye |
| [Baron Praxis](docs/classes/baron-praxis.md) | Krimzon Guard | 80 | 3 | Four chained sword strokes, spins, a green precursor shot, a sword planted in the ground that bursts in a red shockwave, a guard that sends shots back |
| [Ashelin](docs/classes/ashelin.md) | Freedom League | 60 | 2 | A pistol in each hand, Jak's punch and kicks (standing or running), Jak's roll, grenades, flips |
| [Krew](docs/classes/krew.md) | Krimzon Guard | 70 | 2 | Floats up to 8 m on his chair, fires its lamp, five rockets from the sky a life, three clones he leads with R2, and five missiles from the sky on dark eco |
| [Sig](docs/classes/sig.md) | Freedom League | 100 | 3 | The red gun 1's scatter shot from a 10-round magazine, a charged blast that strikes up to 10 foes, three grenades lobbed high in a fan, gun blows ahead and all around that knock foes away; jumps the highest |

Baron Praxis, Ashelin, Krew and Sig are the special characters: on the class page when the setup's **Special
characters** is Yes (the default).

<p align="center">
  <img src="docs/img/mod/guard-turns.gif" width="320" alt="A red guard turning about as the stick is pulled back, turning round to fire while running toward the camera, then throwing a grenade while walking">
  <img src="docs/img/mod/guard-butt.gif" width="320" alt="A red guard's rifle butt standing, his whole body in the blow and his feet in place, then on the run: his arms strike, his legs run on">
  <img src="docs/img/mod/guard-butt-strike.gif" width="320" alt="A blue guard's rifle butt on a red spider robot before him: the blow lands with a flash as the rifle reaches it">
  <img src="docs/img/mod/guard-hud-gauge.jpg" width="320" alt="A blue guard's HUD with the rifle, the grenade launcher and the tazer in hand: no blue bar with the rifle or the launcher, the blue tazer bar half full under the tazer's icon">
  <img src="docs/img/mod/robotguard-punch.gif" width="320" alt="A robotguard punching three times while walking, its legs walking on">
  <img src="docs/img/mod/spider-jump.gif" width="320" alt="A spider robot crouching, leaping and landing, with no headbutt">
  <img src="docs/img/mod/spider-blue-eye.jpg" width="320" alt="A Freedom League spider robot from behind, its eye lit blue">
  <img src="docs/img/mod/baron.gif" width="320" alt="Baron Praxis chaining four sword strokes, then planting his sword in the ground in a red shockwave, then firing a green precursor shot">
  <img src="docs/img/mod/baron-plant.gif" width="320" alt="Baron Praxis jumping and planting his sword before a blue guard: the red shockwave strikes the guard and throws it back">
  <img src="docs/img/mod/baron-run.gif" width="320" alt="Baron Praxis striking with his sword while running, his legs running on, then planting his sword: hit meanwhile, he goes on to the end">
  <img src="docs/img/mod/baron-guard.gif" width="320" alt="Baron Praxis raising his sword across himself in his guard, then lowering it as the guard runs out">
  <img src="docs/img/mod/baron-parry.gif" width="320" alt="Baron Praxis in his guard: a blue guard's shots strike it and fly back at the shooter">
  <img src="docs/img/mod/baron-guard-blast.gif" width="320" alt="Baron Praxis in his guard: a grenade bursts at his feet and throws him back a few meters, his guard kept">
  <img src="docs/img/mod/krew.gif" width="320" alt="Krew's rocket falling from the sky on a small purple target, five red targets and the missiles falling onto them, then his clones gliding to the enemy and sent away">
  <img src="docs/img/mod/ashelin-moves.gif" width="320" alt="Ashelin raising her pistol then firing from its muzzle, a side flip and its landing, her rolling flip and its landing, a grenade thrown in a jump">
  <img src="docs/img/mod/ashelin-roll.gif" width="320" alt="Ashelin rolling as Jak does, then hit in the air and falling on, then blending back into her run">
  <img src="docs/img/mod/ashelin-spin-kick.gif" width="320" alt="Ashelin's spinning kick, Jak's own at his pace, then back to her idle">
  <img src="docs/img/mod/ashelin-punch.gif" width="320" alt="Ashelin's punch, Jak's own at his pace, lunging ahead, then back to her idle">
  <img src="docs/img/mod/ashelin-run-punch.gif" width="320" alt="Ashelin running, punching as Jak does, then running on">
  <img src="docs/img/mod/ashelin-dive.gif" width="320" alt="Ashelin jumping, then diving to the ground as Jak's flop, landing crouched and standing up again">
  <img src="docs/img/mod/ashelin-dive-run.gif" width="320" alt="Ashelin running, jumping, diving to the ground, then running on after the landing">
  <img src="docs/img/mod/ashelin-roll-run.gif" width="320" alt="Ashelin rolling with the stick held, then running on at once">
  <img src="docs/img/mod/ashelin-jumpkick.gif" width="320" alt="Ashelin's jump kick, as quick as her kick on the ground">
  <img src="docs/img/mod/sig.gif" width="320" alt="Sig firing the red gun 1's scatter shots, throwing three grenades in a fan, swinging his gun around him in a full turn, then lunging into a gun blow">
  <img src="docs/img/mod/sig-airspin.gif" width="320" alt="Sig jumping and swinging his gun around him in the air, a red guard knocked away">
  <img src="docs/img/mod/sig-hud.jpg" width="320" alt="Sig's HUD: top right a red grenade and 18/18, under it the red gun 1 and its rounds 10/50 in red, two rows of red pips, and his purple blast bar full">
  <img src="docs/img/mod/sig-hud-charging.jpg" width="320" alt="Sig's HUD while he charges his blast: the purple bar half drained">
  <img src="docs/img/mod/sig-volley-held.gif" width="320" alt="Sig holding L2 then letting go: his three grenades land 30 m ahead">
  <img src="docs/img/mod/sig-blow-run.gif" width="320" alt="Sig running to the right and striking with his gun the way he runs">
  <img src="docs/img/mod/sig-r2-walk.gif" width="320" alt="Sig walking ahead while R2 charges his blast">
  <img src="docs/img/mod/sig-l2-glow.gif" width="320" alt="Sig holding L2 seen from the side: the red gun 2's red charge glow on his muzzle, then walking on with it">
  <img src="docs/img/mod/sig-reload.gif" width="320" alt="Sig reloading standing, then running: he lowers his gun, looks at it, slaps the magazine in and raises it again">
  <img src="docs/img/mod/sig-blast.gif" width="320" alt="Sig's charged blast: a white flash, then the Peace Maker's lightning reaching a red guard 6 m away">
  <img src="docs/img/mod/ashelin-hit.gif" width="320" alt="Ashelin hit by a spider robot: a hit reaction at the pace of Jak's, knocked back a meter, then back to her idle">
  <img src="docs/img/mod/ashelin-hud.jpg" width="320" alt="Ashelin's HUD: top right a purple grenade and 5/10 in purple, under it a red pistol and its rounds 10/150 in red, and two rows of red pips">
  <img src="docs/img/mod/ashelin-blow-run.gif" width="320" alt="Ashelin running to the right and punching the way she runs">
  <img src="docs/img/mod/krew-clones-go.gif" width="320" alt="Krew's clone sent away goes in a small explosion">
  <img src="docs/img/mod/krew-death.gif" width="320" alt="Krew killed: he falls from his chair, then dissolves in purple sparks behind the respawn box">
</p>

- **Close attacks on the move:** every class with a close attack strikes standing, walking or running. Standing,
  the blow takes the whole body, feet in place; on the move, the arms strike while the legs walk or run on. A
  guard's close attack is a rifle butt; the robotguard punches only on its legs, never rolled up as a ball.
  Ashelin's and Sig's blows strike the way the left stick points; with the stick let go, Sig strikes the camera's
  way and Ashelin the way she faces.
- **Baron Praxis:** taller than a guard (his model 1.2 times its size). His sword strokes play on his arms while he
  runs. Jump then Square plants his sword in the ground, and a red shockwave (the red gun 2's) 10 m wide bursts
  where it lands with the sound of an explosion: it strikes every foe within 8 m of him for 25 and throws them back
  a little. Nothing interrupts the plant, a hit included. The camera pulls back meanwhile, then returns. R2 fires
  the precursor robot's shot, in green, with Jak 1's yellow eco shot's sounds when Jak 1 is installed (else Jak 3's
  yellow gun's). L2 held raises his guard, his sword across, for 6 s at most (empty, it fills again in 20 s; the
  third segment of his ring shows it): no hit hurts him; a blow pushes him back a little, a blast throws him back
  without knocking him down, and a shot flies back at its shooter as his own.
- **Ashelin:** a pistol in each hand, and Jak's own roll. Her punch and her spinning kick are Jak's, at his pace
  and with his blends into her other moves, standing or running; on the run, she runs on after them. Square in the
  air dives to the ground as Jak's flop: it strikes every foe within 2.6 m of her landing for 22, and with the
  stick held she runs on after it. Hit, she plays a hit reaction at the pace of Jak's (about 0.5 s) and is knocked
  back about a meter; hit in the air, she falls on; a hit blends back into her idle, walk or run. Her HUD shows at the top right a
  purple grenade with her grenades' count in purple (10/10), under it a red pistol with her rounds in red, and two
  rows of small red pips, one for each round in her magazine.
- **Krew:** his HUD shows the jetpack's rocket, small as the HUD's grenade and pistol. His missiles from the sky run
  on dark eco, their gauge purple. His clones appear and travel with Jak 2's sounds, and each goes in a small
  explosion.
- **Sig:** a colossus, his model 1.3 times its size. R1 fires the red gun 1's scatter shot, with its cone and sound,
  its flash in purple, one shot every 1.2 s, from a magazine of 10 rounds. Triangle, or R1 on an empty magazine,
  reloads it from his red ammo (50 rounds a life, refilled by red ammo pickups), walking or running, in 1.25 s: he
  lowers his gun, looks at it, slaps the magazine in (full at 0.85 s) and raises it again.
  - **Blast:** his blast gauge is the purple bar at the top right. Only purple ammo pickups fill it, a third each
    (three fill it). Full, R2 held charges his gun as the dark gun 1 does, with its sound, the bar draining as the
    charge grows; he can walk meanwhile; let go, the blast bursts with the Peace Maker's sound and strikes up to 10 foes around its burst
    at full charge, each crackling with the Peace Maker's lightning, and the bar is empty.
  - **Grenades:** L2 lobs three grenades side by side, 7 m apart, straight ahead. Tapped, they land 10 m away; held,
    farther, up to 30 m after 1.5 s; they leave as L2 is let go. While L2 is held he can walk, and his gun glows
    with the red gun 2's charge and its sound. 18 grenades a life, 3 a volley.
  - **Blows:** Square is a gun blow that lunges as Jak punches, standing, walking or running; Circle swings his gun
    around him in a full turn, on the ground or in the air (jump then Circle, or both at once, his fall slowed). His
    blows reach as far as Jak's and strike all along their swing, with the sound of Jak's punch landing.
  - He jumps 7.5 m, the highest of all. His HUD shows at the top right a red grenade with his grenades' count in red
    (18/18), under it the red gun 1 with his rounds in red, two rows of small red pips (his magazine), and his
    purple blast bar.
- **Spider robot:** a jump plays its leap, never its headbutt. The Freedom League's spiders have a blue eye.
- **Ammo colors:** the HUD's ammo count takes the color of the weapon in hand: the rifle yellow, the tazer blue, the
  rockets and the robotguard's grenades pink, the grenade launcher, Ashelin's pistols and Sig's gun red.
- **Your blasts:** your rockets launch with the dark gun 3's sound, the round grenades with the red gun 3's; the
  explosions of your rockets, grenades and missiles are heard as far as 100 m.

## Health, armor and damage

- **Health and armor:** every unit, yours or the game's, has the health and armor of its class (table above). A hit
  takes its damage less the armor of the one it hits, 1 point at least. A rifle shot of 10 takes 8 from a guard,
  7 from the Baron, and nothing from him in his guard.
- **The health ring:** it always starts full, with all its 16 green dots, whatever your class. It loses them in the
  share of your health a hit takes. A spider of 15 points and a guard of 30 both see a full ring, and a hit of
  half their health turns half the dots red.
- **Your own hits:** your shots and blows deal twice a unit's damage to the game's units and to the Oracle, but
  not to the champions.
- **Health packs:** a pack gives back 4 points, at once.
- **Deaths:** a guard, Ashelin, Sig, Krew and Baron Praxis play their death clip, then dissolve in purple sparks;
  so do the AI champions.
- **Spawning:** you come down from the sky with a 3 s shield.

<p align="center">
  <img src="docs/img/mod/sig-death.gif" width="320" alt="Sig killed: his death clip, then he dissolves in purple sparks behind the respawn box">
</p>

## Pickups

Six units in ten that you kill leave a pickup, which goes after 10 s; units others kill leave none. A pickup within
8 m of you flies to you. Playing a jetpack guard or Krew, every pickup your kills leave flies to you 0.4 s after it
appears, wherever you are, in the air too. Any other class more than 3 m above the ground takes no pickup at all;
they wait for it to come down. What it holds depends on the class you play: ammo only for a class that carries ammo, eco
only for one that needs it, health packs only while you are hurt.

| You play | Units you kill leave |
|---|---|
| A guard | Rifle rounds, grenades, a tazer recharge, health packs |
| A jetpack guard | Dark eco (its boost), health packs; one fallen jetpack guard or robotguard in ten leaves 5 rockets |
| A robotguard | Health packs; one fallen jetpack guard or robotguard in ten leaves 5 grenades |
| A spider robot | Blue eco (its sprint), health packs |
| Baron Praxis | Green eco (a quarter of his gauge each), health packs |
| Ashelin | Pistol rounds, health packs; one fallen jetpack guard or robotguard in ten leaves 5 grenades |
| Sig | Red ammo (his shots), purple ammo (6 grenades and a third of his blast gauge each), health packs; one fallen jetpack guard or robotguard in ten leaves purple ammo too |
| Krew | Dark eco (a third of his missiles' gauge each), health packs; one fallen jetpack guard or robotguard in ten leaves 5 rockets (purple dark ammo, his rockets from the sky) |

Dark eco shows only for the jetpack guard and Krew. Green, red and blue eco look as in Jak 1, green a little
dimmer, and with Jak 1 installed green, red and blue eco sound as in Jak 1.

<p align="center">
  <img src="docs/img/mod/eco.gif" width="400" alt="A green eco pickup by Baron Praxis, then a red eco pickup by Krew, both as in Jak 1">
  <img src="docs/img/mod/magnet.gif" width="320" alt="A dark eco pickup flying to Krew from a few meters away">
  <img src="docs/img/mod/jetpack-loot.gif" width="320" alt="A blue jetpack guard: three dark eco pills 20 m away fly to him">
</p>

## Battle setup

<p align="center">
  <img src="docs/img/mod/setup.png" width="480" alt="The battle setup: its six settings, the sides, the map and Next">
</p>

Left and Right change a setting; the choices stay from one battle to the next.

| Setting | Choices | Default |
|---|---|---|
| Time limit | None, 5, 10, 15, 20 or 30 min | None |
| Units per side (Spargus: Krimzon Guard units) | 50 to 1000 by 50, or Unlimited | 500 |
| Units at once in the city | 100 to 400 by 20, both sides together (not in Spargus: always 50 a side) | 400 |
| Victory | Control points, or Units wiped out (not in Spargus) | Control points |
| Special characters | Yes: Baron Praxis, Krew, Ashelin and Sig on the class page | Yes |
| AI champions | Yes: each side's champion comes to fight once it has lost a tenth of its units | Yes |
| Your side, The enemy | Freedom League or Krimzon Guard | Krimzon Guard, Freedom League |

## Menus

| Menu | What it does |
|---|---|
| Title menu | START on the title screen: **Start a battle**, Options, Quit |
| War zone | Haven City (Jak 2) or Spargus, each with its game mode and map. A war zone whose game was not extracted is greyed |
| Battle setup | The settings above and the sides; Next opens the class page |
| Class page | The side's classes, the picked class's picture and buttons, the objective and the map; **Start the battle** |
| Respawn | After a death, X respawns you at your point as your class; Triangle opens this page: class and respawn point on the map, Spawn |
| Battle menu | START in a battle pauses it: Resume, New battle, Redeploy (change class or respawn point; it costs a unit unless you were out of combat for 30 s), Change side (you go over to the other side at once, as the class in the same row of its class page, at its headquarters; no unit lost), Restart the battle, Quit the battle, Controls |
| Controls | Every class's buttons, Left and Right for another class |
| L3 map | In a fight, L3 shows your kills and deaths, each side's units alive and the live map of the battle with both armies |
| Result | Victory or Defeat in large letters in the Ottselesque font (green for a victory, red for a defeat; Victoire or Défaite in French), the winning side and each side's losses; X leaves the battle for the title menu |

<p align="center">
  <img src="docs/img/mod/title.jpg" width="320" alt="The title menu: Start a battle, Options, Quit">
  <img src="docs/img/mod/zone.jpg" width="320" alt="The war zone page: Haven City (Jak 2) and Spargus, each with its game mode and map">
  <img src="docs/img/mod/class-page.png" width="320" alt="The class page: the Freedom League's classes, Ashelin picked, her buttons, the objective and the map">
  <img src="docs/img/mod/respawn.png" width="320" alt="The respawn page: Baron Praxis picked, the respawn point and the map">
  <img src="docs/img/mod/pause.jpg" width="320" alt="The battle menu: Resume, New battle, Redeploy, Change side, Restart the battle, Quit the battle, Controls">
  <img src="docs/img/mod/controls.jpg" width="320" alt="The Controls page: every class's buttons">
  <img src="docs/img/mod/map.png" width="320" alt="L3: kills, deaths and the live map with both armies">
  <img src="docs/img/mod/spargus-l3.jpg" width="320" alt="L3 in Spargus: each side's units alive top left, kills and deaths, the live map">
  <img src="docs/img/mod/victory.png" width="320" alt="The result page of a won battle: Victory in green in the Ottselesque font">
  <img src="docs/img/mod/defeat-fr.png" width="320" alt="The result page of a lost battle in French: Défaite in red in the Ottselesque font">
</p>

## Controls for every class

| Button | Action |
|---|---|
| Left stick | Move |
| Right stick | Aim |
| L3 | Your kills and deaths, each side's units alive, and the live map of the battle |
| R3 held + left stick | Forward: the camera closer; back: farther (you stand still meanwhile) |
| START | The battle menu, the battle paused |

*Recorded in game, in English or French.*

## Changelog

What changed in each version: [1.1.0](docs/changelogs/v1.1.0/README.md). The first version, 1.0.0, is described on
its [release page](https://github.com/whozghiar/jak3-mod-battlefront/releases/tag/battlefront-v1.0.0). The
thumbnail of each version's video is in [docs/thumbnails](docs/thumbnails).

## Download & Play via OpenGOAL Launcher (Players)

> [!TIP]
> **No developer environment required!** Players can install and play this mod directly using the official OpenGOAL Launcher:

> [!IMPORTANT]
> Install Jak 2 in the launcher first: the mod builds its battlefield from your Jak 2. Without it,
> the war zone stays greyed.

### Option A — Add Custom Mod Source (Recommended)
1. In the **OpenGOAL Launcher**, navigate to **Settings ▸ Mods ▸ Add Custom Mod Source**.
2. Paste this catalog URL:
   ```text
   https://raw.githubusercontent.com/whozghiar/jak3-mod-battlefront/main/index.json
   ```
3. Go to the **Mods** tab, locate **Battlefront**, and click **Install**.
4. Select your clean PS2 game ISO when prompted. The launcher will automatically extract assets and launch the game!

### Option B — Manual Installation from GitHub Releases
1. Download the pre-built package for your operating system from the [Releases](https://github.com/whozghiar/jak3-mod-battlefront/releases) tab (`windows-v*.zip` or `linux-v*.zip`).
2. Extract the archive into your OpenGOAL Launcher features directory:
   - **Windows:** `%APPDATA%\OpenGOAL-Launcher\features\jak3\mods\_local\battlefront\`
   - **Linux:** `~/.config/OpenGOAL-Launcher/features/jak3/mods/_local/battlefront/`
3. Launch the game from the OpenGOAL Launcher.

Once in the game, skip the opening scenes and press START on the title screen: **Start a battle**.

---

## Developer Setup & Local Compilation

If you want to modify or compile this mod locally from source:

### 0. Get the Source
Already working in a clone of [`whozghiar/jak-project`](https://github.com/whozghiar/jak-project)? Switch to this mod there, keeping your extracted game data:
```bash
task modding-switch -- jak3-mod-battlefront
```
Otherwise clone it on its own; the knowledge base used by AI agents is a submodule, so clone with it:
```bash
git clone --recurse-submodules https://github.com/whozghiar/jak3-mod-battlefront.git
```
To pull the latest modding base into this mod later, run `task modding-sync-branch`.

### 1. Select the Active Game
Make sure your environment is targeting Jak 3:
```bash
task set-game-jak3
```

### 2. Binary Compilation
- **Status:** Required: build everything with `task build-release`.
- **Details:** The mod changes the renderer (`Shadow2.cpp`: a battle full of shadows must not stop the game), and brings the level port tooling of the mod Haven City: New Dawn, which changes the compiler's level builder and the decompiler.
```bash
task build-release
```

### 3. Asset Extraction
- **Status:** Required, with your Jak 2 and Jak 3 disc files in `iso_data/jak2` and `iso_data/jak3`.
- **Details:** No Naughty Dog asset is in the repository. `task modding-models` builds the Jak 2 models from your discs (`custom_assets/jak3/models/models.jsonc`), `task extract` bakes them into Haven City's unit levels, and `task level-port` builds Jak 2's city as a Jak 3 level (`custom_assets/jak3/ports/battlefront-havenj2/port.jsonc`). A launcher install does all of it by itself.
```bash
task modding-models
task extract
task level-port -- custom_assets/jak3/ports/battlefront-havenj2/port.jsonc
```

### 4. Launch the Game
Run the game natively:
```bash
task boot-game
```
This debug boot skips the title: the battle's title menu opens once Jak stands in the city. `task boot-game-retail` goes through the opening scenes and the title screen, as a player's game does.
*(Or launch via the OpenGOAL REPL using `task repl`, then compile and run with `(mi)` and `(r)`).*

## Teaser Video
[![TEASER Video](https://img.youtube.com/vi/0bK9VnEgkxU/maxresdefault.jpg)](https://youtu.be/0bK9VnEgkxU)

## Demonstration Video

[![Demonstration Video](https://img.youtube.com/vi/{VIDEO_ID}/maxresdefault.jpg)](https://youtu.be/{VIDEO_ID})


## Technical Documentation
For how the mod works, its engine limits and how to test it, refer to:
- [`docs/modding/current_mod/battlefront_readme.md`](docs/modding/current_mod/battlefront_readme.md): the developer guide
- [`docs/modding/current_mod/battlefront_tests.md`](docs/modding/current_mod/battlefront_tests.md): the smoke tests

---
*(AI-assisted)*
