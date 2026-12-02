# Battlefront — Jak 3

<p align="center">
  <img src="https://img.shields.io/badge/OpenGOAL-Mod-blue.svg" alt="OpenGOAL Mod">
  <img src="https://img.shields.io/badge/Game-Jak%203-orange.svg" alt="Target Game">
  <img src="https://img.shields.io/badge/AI--assisted-Modding-purple.svg" alt="AI Assisted">
</p>

> **Contents:** [Overview](#overview) · [Game modes and maps](#game-modes-and-maps) · [Classes](#classes) · [Health, armor and damage](#health-armor-and-damage) · [Battle setup](#battle-setup) · [Menus](#menus) · [Controls](#controls-for-every-class) · [Download & Play](#download--play-via-opengoal-launcher-players) · [Developer Setup](#developer-setup--local-compilation) · [Technical Documentation](#technical-documentation)

---

## Overview
A Star Wars Battlefront mode for Jak 3. The Freedom League and the Krimzon Guard fight over Jak 2's
Haven City or Spargus, up to 200 units at once, and you play a soldier of either army.

<p align="center">
  <img src="docs/img/mod/battle.gif" width="640" alt="A guard fighting in Jak 2's Haven City among both armies">
</p>

- **Target Game:** Jak 3, with Jak 2 installed too: the city battlefield, Jak 2's red guards and Spargus's Oracle
  are built from it.
- **Repository:** [`whozghiar/jak3-mod-battlefront`](https://github.com/whozghiar/jak3-mod-battlefront), created from the modding base [`whozghiar/jak-project`](https://github.com/whozghiar/jak-project)
- **Two armies:** the Freedom League (blue guards, jetpack guards, blue robotguards and spider robots, and Ashelin)
  against the Krimzon Guard (Jak 2's red guards, jetpack guards, robotguards, spider robots, and Baron Praxis).
  A unit on its way fights the enemies it meets, then goes on; each side's shots are its color.
- **A game of its own:** a title menu, a battle setup, class, respawn and result pages in the look of the game's
  menus, in English and French. Missions, vehicles and saving are off during a battle. Nothing is saved: a battle
  ends with the session.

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
the streets.

- **Points:** each side has two headquarters, held for good, and each of the 13 other districts has a control
  point, lettered A to M from the palace to the slums.
- **Capturing a point:** bring more units than the enemy within 50 m of it. In 20 s an enemy point turns neutral,
  and in 15 s a neutral point is yours.
  - While you stand at a point, its icon shows under the reserves, its letter in the middle. It fills clockwise in
    the taking side's color, and blinks while both sides are even there.
  - Each point shows a beam of light in its holder's color.
- **Reinforcements:**
  - A troop transport over each headquarters drops 100 units, then rises into the sky for good.
  - Units fall from the sky at the points your side holds, first at the one nearest a point under attack.
  - You respawn at any of these points.
- **Victory:** hold every control point for 20 s (the **Control points** condition), or wipe out the enemy's
  units. When the time limit runs out, the side holding more points wins, then the side with more units.

### Destruction: Spargus

<p align="center">
  <img src="docs/img/mod/spargus.jpg" width="400" alt="The Oracle in its Dark Makers' shield, its eyes lit, facing the Krimzon Guard's camp; top left the shield's bar at 100 %">
  <img src="docs/img/mod/oracle-fall.gif" width="400" alt="The Oracle destroyed: it sinks into the ground amid explosions, then the Krimzon Guard's victory">
</p>

The desert city, built at install from your Jak 3. Its people are gone, its doors to the garage, the arena and the
palace are closed, and its market has no crates, sacks, baskets or fruit stands in the way.

- **The objective:** the Oracle, the statue of Jak 2's oracle, standing in place of the white eco fountain in the
  middle of the east district and facing the Krimzon Guard's camp.
  - The Freedom League defends it and comes down from the sky around it; its units also hunt the Krimzon Guard's
    all over the district.
  - While the Oracle is under attack (hit in the last 6 s, or an enemy within 40 m of it), three Freedom League
    units in four turn on the enemy nearest it and run there.
  - The Krimzon Guard comes down everywhere else to destroy it, fighting the blue units that come near.
- **The Oracle's shield:** a Dark Makers' shield surrounds it, with a quarter of its health (1200 points). It takes
  every hit first and glows red as it is hit; at none left it bursts into shards.
- **The Oracle itself:** once the shield is gone, its 4800 points take the hits, and it flashes red at each one.
  The bar top left shows the shield's percent in black, then the Oracle's in blue. At the Oracle's point, the
  icon under the reserves is a plain blue disc.
- **The force field:** a blue force field walls off the west district at the pass. It is a wall: it harms nobody.
- **Units:** always 30 a side at once.
  - The Freedom League has no tickets.
  - The Krimzon Guard has the setup's units, 500 at most. A fallen unit's place waits 5 s.
- **Victory:** if the Oracle is destroyed (it sinks into the ground amid explosions, then the result), the
  Krimzon Guard wins. If the time runs out, or the Krimzon Guard runs out of units, the Freedom League wins.

<p align="center">
  <img src="docs/img/mod/spargus-battle.jpg" width="480" alt="The Oracle under attack, its shield red with the hits, the Freedom League's units fighting the attackers around it">
</p>

### Champions

Once a side has lost a tenth of its units, its champion comes to fight for it, once a battle: Baron Praxis for
the Krimzon Guard, Ashelin for the Freedom League. A health bar shows when you are near them. The setup's **AI
champions** turns them off.

## Classes

Each side has a guard, a jetpack guard, a robotguard and a spider robot, and its special characters: Ashelin for
the Freedom League, Baron Praxis and Krew for the Krimzon Guard. Each has its own model, moves, weapons, health
and armor. Pick one on the class page before the battle, after a death, or through the battle menu's Redeploy.

Each class has a page of its own, in [docs/classes](docs/classes/README.md): read it for its weapons and their
damage, its controls and every animation it plays.

| Class | Side | Health | Armor | In a line |
|---|---|---|---|---|
| [Guard](docs/classes/guard.md) | Both, blue or red | 30 | 2 | Rifle, grenade launcher and tazer; fires and reloads on the move |
| [Jetpack guard](docs/classes/jetpack-guard.md) | Both | 20 | 1 | Flies; twin shots, rockets, a boost on dark eco |
| [Robotguard](docs/classes/robotguard.md) | Both | 35 | 3 | Twin shots, grenades, a punch, a red shield; rolls as a ball |
| [Spider robot](docs/classes/spider-robot.md) | Both | 15 | 0 | Leaps; a shock headbutt, a sprint, a blast that kills all around |
| [Baron Praxis](docs/classes/baron-praxis.md) | Krimzon Guard | 80 | 3 | A sword thrust and spins, a yellow eco ball, a white barrier |
| [Ashelin](docs/classes/ashelin.md) | Freedom League | 60 | 2 | Two pistols, Jak's punch and kicks, grenades, flips |
| [Krew](docs/classes/krew.md) | Krimzon Guard | 70 | 2 | Floats on his chair, fires its lamp, calls three clones |

Baron Praxis, Ashelin and Krew are the special characters: on the class page when the setup's **Special
characters** is Yes (the default).

<p align="center">
  <img src="docs/img/mod/guard-transitions.gif" width="320" alt="A red guard firing while walking, then while running, stopping from a run, then reloading on the run">
  <img src="docs/img/mod/krew.gif" width="320" alt="Krew firing from his hover chair's lamp, then calling three clones">
</p>

## Health, armor and damage

- **Health and armor:** every unit, yours or the game's, has the health and armor of its class (table above). A hit
  takes its damage less the armor of the one it hits, 1 point at least. A rifle shot of 10 takes 8 from a guard,
  7 from the Baron, and 6 from him behind his barrier.
- **The health ring:** it always starts full, with all its 16 green dots, whatever your class. It loses them in the
  share of your health a hit takes. A spider of 15 points and a guard of 30 both see a full ring, and a hit of
  half their health turns half the dots red.
- **Your own hits:** your shots and blows deal twice a unit's damage to the game's units and to the Oracle, but
  not to the champions.
- **Health packs:** a pack gives back 4 points.
- **Spawning:** you come down from the sky with a 3 s shield.

## Battle setup

<p align="center">
  <img src="docs/img/mod/setup.png" width="480" alt="The battle setup: its six settings, the sides, the map and Next">
</p>

Left and Right change a setting; the choices stay from one battle to the next.

| Setting | Choices | Default |
|---|---|---|
| Time limit | None, 5, 10, 15, 20 or 30 min | None |
| Units per side (Spargus: Krimzon Guard units) | 50 to 1000 by 50, or Unlimited | 500 |
| Units at once in the city | 60 to 200 by 20, both sides together (not in Spargus: 30 a side) | 200 |
| Victory | Control points, or Units wiped out (not in Spargus) | Control points |
| Special characters | Yes: Baron Praxis and Ashelin on the class page | Yes |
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
| Battle menu | START in a battle pauses it: Resume, New battle, Redeploy (change class or respawn point; it costs a unit unless you were out of combat for 30 s), Restart the battle, Quit the battle, Controls |
| Controls | Every class's buttons, Left and Right for another class |
| L3 map | In a fight, L3 shows your kills and deaths and the live map of the battle with both armies |
| Result | Victory or defeat, the winning side and each side's losses; X leaves the battle for the title menu |

<p align="center">
  <img src="docs/img/mod/title.jpg" width="320" alt="The title menu: Start a battle, Options, Quit">
  <img src="docs/img/mod/zone.jpg" width="320" alt="The war zone page: Haven City (Jak 2) and Spargus, each with its game mode and map">
  <img src="docs/img/mod/class-page.png" width="320" alt="The class page: the Freedom League's classes, Ashelin picked, her buttons, the objective and the map">
  <img src="docs/img/mod/respawn.png" width="320" alt="The respawn page: Baron Praxis picked, the respawn point and the map">
  <img src="docs/img/mod/pause.jpg" width="320" alt="The battle menu: Resume, New battle, Redeploy, Restart the battle, Quit the battle, Controls">
  <img src="docs/img/mod/controls.jpg" width="320" alt="The Controls page: every class's buttons">
  <img src="docs/img/mod/map.png" width="320" alt="L3: kills, deaths and the live map with both armies">
  <img src="docs/img/mod/victory.png" width="320" alt="The result page at the end of a battle">
</p>

## Controls for every class

| Button | Action |
|---|---|
| Left stick | Move |
| Right stick | Aim |
| L3 | Your kills and deaths, and the live map of the battle |
| R3 held + left stick | Forward: the camera closer; back: farther (you stand still meanwhile) |
| START | The battle menu, the battle paused |

*Recorded in game, in English or French.*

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
