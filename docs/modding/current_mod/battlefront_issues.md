# Battlefront: issue inventory

Every issue opened on the mod's repository (`jak3-mod-battlefront`), its study and its resolution.
An issue is studied before anything is changed: its cause is found and written down here, then the
fix is agreed on, made, and recorded with the release that ships it.

| Status | Meaning |
| --- | --- |
| new | Listed, not studied yet |
| studied | Cause found, no change made |
| fixing | Fix agreed on and in progress |
| fixed in vX.Y.Z | Fix shipped in that release |
| closed | Closed without a code change (not a bug, duplicate, no answer) |

## Inventory

| Issue | Title | Reported | Status | Cause | Resolution |
| --- | --- | --- | --- | --- | --- |
| [#1](https://github.com/whozghiar/jak3-mod-battlefront/issues/1) | "Failed reading stdout: stream did not contain valid UTF-8" | 2026-12-05, v1.0.0, launcher | fixed in v1.1.1 | `mod_models` writes a non-ASCII install path in the Windows code page, which the launcher cannot read | `mod_models` and `level_port` write UTF-8 (v1.1.0 still fails) |

## #1: install fails with "stream did not contain valid UTF-8"

**Report.** The launcher install stops at the decompile step. The log's last line is
`jak2: ripping DG1.DGO, DRILLMTN.DGO, FOB.DGO`; the install folder is under
`C:\Users\Grégoire\...`.

**Cause.**

1. The extractor runs `mod_models` (the release's one-file build of
   `scripts/modding/mod_models.py`) with the launcher's stdout pipe
   (`run_program`, `decompiler/extractor/main.cpp`).
2. Right after the `ripping` line, `Context.extract` prints `  running: <command>`, and the command
   holds the extractor's path, so the line contains `Grégoire`.
3. Python writes to a pipe in the locale's encoding, `cp1252` on a Western-European Windows, so
   `é` becomes the single byte `0xE9`, which is not valid UTF-8.
4. The launcher reads the extractor's output line by line as UTF-8
   (`next_line().context("Failed reading stdout")` in `src-tauri/src/util/process.rs` of
   `open-goal/launcher`); the invalid byte aborts the install.

The extractor's own lines are UTF-8, which is why the earlier lines with `Grégoire` show. Only the
Python tools are exposed, and only when a path they print holds a character outside ASCII.

**Evidence.**

- The log stops exactly before the `running:` line.
- On this machine, `python -c "print('Gr\u00e9goire')" | od -An -tx1` writes `47 72 e9 ...`,
  and decoding it as UTF-8 raises `invalid continuation byte`. With `PYTHONUTF8=1` it writes
  `c3 a9`.
- v1.1.0 (`battlefront-v1.1.0`) prints the same line and builds `mod_models` with the same
  Python 3.11 and no UTF-8 setting (`release.yml`), so it fails the same way.

**Fix.** Both Python tools the extractor runs reconfigure their stdout and stderr to UTF-8 first
thing in `main()`: `scripts/modding/mod_models.py` (also on master-dev, which the other mods take it
from) and `scripts/level_port/__main__.py`. Checked with an extractor path under a `Grégoire`
folder, its output piped and read line by line as strict UTF-8:

| Run | Result |
| --- | --- |
| v1.1.0's `mod_models.py` | Line 3 (`running: ...Gr\xe9goire...`) is invalid: the launcher would stop there |
| Fixed `mod_models.py`, and its PyInstaller one-file build as the release makes it | Every line valid, the Windows error message on stderr (`spécifié`) included |
| `level_port` `main()` before / after | `cp1252` / `utf-8` on both streams |

**Workaround for the reporter (untested).** Every path the tool prints lies under the launcher's
installation folder (the mod's extractor, the games' `iso_data` found by `find_game_iso`, the mod's
data folder). Moving that folder to a path without accents (for example `C:\OpenGOAL`) in the
launcher's settings, then installing Jak 2, Jak 3 and the mod again, should avoid the error. Jak 1
is optional: without it, the mod leaves out the parts it takes from Jak 1.
