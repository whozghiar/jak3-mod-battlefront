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
| [#1](https://github.com/whozghiar/jak3-mod-battlefront/issues/1) | "Failed reading stdout: stream did not contain valid UTF-8" | 2026-12-05, v1.0.0, launcher | fixed in v1.1.2 | `mod_models` writes a non-ASCII install path in the Windows code page, which the launcher cannot read; then `extract_sbk` cannot open a non-ASCII path | v1.1.1: `mod_models` and `level_port` write UTF-8; v1.1.2: `extract_sbk` reads its arguments as UTF-8, `mod_models` errors go to stdout |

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

## #1, second failure (v1.1.1): exit code 4061

**Report.** With v1.1.1 the install goes further and stops at the same step. The log lists
every model (`bf-red-guard` ... `bf-transport-blue`), then the extractor's
`[error] Making the mod's models failed (exit code 1), see the lines above`, and the launcher
shows `Unexpected error occurred with code 4061 (0x00000FDD)`. No line above says why.

**Cause.**

1. After the models, `mod_models` makes the mod's sounds (`make_sounds`): it runs the release's
   `extract_sbk` on each sound bank of a disc (`jak1/SBK/COMMON.SBK` first), with the bank's
   path and a temporary folder, both under `C:\Users\Grégoire`.
2. `extract_sbk` (`decompiler/sbk_tool/main.cpp`) takes its arguments as Windows gives them, in
   the code page (`é` is `0xE9`), then reads them as UTF-8: the path becomes `Gr\uFFFDoire`,
   it prints `input path ... does not exist` and exits with 1. The extractor, `goalc` and `gk`
   convert their arguments with `ArgumentGuard`; `extract_sbk` did not.
3. `make_sounds` captures `extract_sbk`'s output, so its message never reaches the log, and the
   Python traceback goes to stderr. The launcher stops reading stderr as soon as the extractor
   ends (`watch_process` returns on `child.wait()`), so that traceback was lost too.
4. The extractor reports the failure as code 4061 (`LEVEL_PORT_FAILED`, which `run_mod_models`
   also returns).

**Evidence.** On this machine, with the v1.1.1 release's `extract_sbk.exe`, called the way
`make_sounds` calls it:

| Bank path | Temporary folder | Result |
| --- | --- | --- |
| ASCII | ASCII | 461 sounds extracted |
| under `Grégoire` | ASCII | exit 1, `input path ...Gr\uFFFDoire\SBK\COMMON.SBK does not exist` |
| ASCII | under `Grégoire` | exit 0, but the sounds are written to a `Gr\uFFFDoire` folder, so none is found |

The full step (`mod_models.py` with its root, the Jak 1 disc and `TEMP` under `Grégoire`) exits
with 1 on the v1.1.1 `extract_sbk` and writes the sounds with the fixed one.

**Fix (v1.1.2).**

- `extract_sbk` converts its arguments with `ArgumentGuard`, like the extractor (master-dev
  `ea67c438a`). The table's runs then extract the 461 sounds into the right folder.
- `mod_models` writes its errors on stdout, so the next failure, if any, shows its reason in
  the launcher's log before the extractor's `[error]` line.

`level_port`, which runs after the models, passes `fr3_check` only paths relative to the mod's
folder, and the extractor it runs converts its arguments: no other tool of the install takes a
path with an accent.
