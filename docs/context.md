# Context: facts already settled

Read this before asking Vijay. Where a fact comes from a file, the file is named; dates are when it was recorded, where that can be told.

## Why we left Rayforge (and generic laser tools)

Before the 1.2.0 public release (21 Sep 2026), engraving ran through Rayforge / LightBurn-style tools. On the Falcon they went wrong in ways this app fixes (README "Why it works better", `emboss/artwork.py`):

- Size ambiguity on import (px vs viewBox vs mm). We ignore the file's own size and scale the ink to the width or height asked for.
- Canvas offset: the wordmark landed about 20 mm off because the SVG canvas was placed, not the ink. We crop to the ink.
- Fill-only SVGs were traced as outlines. We always raster; there is no contour mode.
- Power % was fiction (Max Power 200 vs the controller's `$30`). We read `$30` and scale S to it, so 100 % is the real 5 W.
- Dark bands at letter edges and tone shifts inside a row. We use M4 dynamic power, overscan from `$120`, and cross gaps with `G1 S0` at constant feed, never `G0`.
- The board stalls on `?` status polling. We never poll during a job.
- No aiming dot at low power (the firmware fires only while moving). The dot is a 0.05 mm wiggle job.
- Only one program can own the USB port: close Rayforge / LightBurn before running this.

## The machine

Creality CR-Laser Falcon 5W, 455 nm blue diode, ESP32 board over USB at 115200 baud, GRBL 1.1, no air assist (yet). It has limit switches: `$H` homes cleanly (checked by Vijay on 10 Dec 2026; `$22=1`). The app asks to home on every connect; a burn started after homing can continue after a power cut (`emboss/resume.py`). Without homing it works from wherever the head is at power-up.

Controller settings, read with `$$` on 21 Sep 2026 00:57 (`machine.json`, port `/dev/cu.usbmodem1234561`, a Mac):

| Setting | Value | Used for |
|---|---|---|
| `$30` | 1000 | max S: power is scaled to it |
| `$32` | 1 | laser mode (the app sets it to 1 on connect if off) |
| `$110` / `$111` | 10000 mm/min | max speed X / Y, the app's speed cap |
| `$120` / `$121` | 500 mm/s² | acceleration X / Y, sizes the overscan |
| `$130` / `$131` | 400 / 415 mm | travel X / Y; job width capped at `$130` − 20 mm |

Behaviour that shapes the code:
- Opening the USB port resets the board, so the window opens it once and keeps it: aim, outline and burn share one origin. The CLI opens it per command and does not have that guarantee.
- Power-cycling resets the head position to 0,0. The app reconnects and tells the user to re-aim.
- macOS "device reports readiness to read but returned no data" is the ESP32 USB-modem quirk and is harmless.
- Rules the app enforces: speed ≤ `$110`, width ≤ `$130` − 20 mm, power 1–100 %, lines/mm 4–20, passes 1–5. Leave 8 mm of free travel left of the anchor for run-up.

`machine.json` is per machine and is never committed.

## Workshop platforms

1. The Linux laser PC, running Zorin. Uses the AppImage (Qt WebEngine window, host GTK/WebKit not used because it clashed on Zorin; host libstdc++/GL/glib, software rendering under xcb).
2. Apple Silicon Macs. `.dmg`, not notarised. No Intel build.
3. Windows 10/11. Inno Setup installer (plus a plain `.zip`). Older Falcons need the CH340 driver.

All three are built by `.github/workflows/release.yml` on a `v*` tag and published as a GitHub Release. The app checks GitHub for a newer release on start.

## Leathers and colour groups

From `emboss/materials.py`:

- Leather types: `veg-tan`, `coated`, `suede`.
- Colours are grouped by how much of the 455 nm beam they absorb, so one calibration covers a group:
  - **light**: natural, natural-brown, tan, white, cream
  - **mid**: brown, cherry, dark-olive, olive, green, grey/gray, purple, navy, red
  - **dark**: black
- A look is saved per leather and colour group, e.g. `veg-tan/mid`.

## Calibration findings (README, veg-tan at 12 lines/mm)

A starting point, not a rule:
- Energy per pass = power × lines/mm ÷ speed.
- Below about 0.03: marks the finish only.
- 0.06 to 0.11: brown.
- About 0.16: near black.
- On dark leathers a pale, clean mark comes from high power at high speed (100 % at 8000–10000 mm/min, one pass). A second pass adds little.
- Focus matters more than any number: set it with the stepped tool every time the material thickness changes.

Looks saved so far (`calibration.json` in the repo folder, which is the data folder when running from source; committed in git):

| `veg-tan/mid` | Power | Speed mm/min | Lines/mm | Passes |
|---|---|---|---|---|
| Light | 10 % | 5000 | 12 | 1 |
| **Standard** (default) | 100 % | 8000 | 12 | 1 |
| Deep | 20 % | 4000 | 12 | 2 |
| Darkest | 30 % | 4000 | 12 | 2 |
| Max | 100 % | 10000 | 12 | 1 |
| Max 2-pass | 100 % | 10000 | 12 | 2 |

No other leather or colour group has a saved look in this folder. The packaged app's data folder on this Mac has no `calibration.json` (checked 10 Dec 2026). What the Linux laser PC holds is not known here.

## Where user data lives

Outside the app, so updates never touch it (`emboss/paths.py`):
- macOS: `~/Library/Application Support/Jeengar Emboss`
- Windows: `%APPDATA%\Jeengar Emboss`
- Linux: `~/.local/share/jeengar-emboss` (or `$XDG_DATA_HOME/jeengar-emboss`)
- Running from source: the repo folder itself.
- `JEENGAR_EMBOSS_HOME=/some/folder` overrides all of these (e.g. a USB stick shared between laptops).

It holds `calibration.json` (looks), `machine.json`, `fonts/` (My fonts), `out/uploads/` (artwork), `out/` (G-code), `out/emboss.log`, and while a burn is unfinished `unfinished-job.json` and `unfinished-job.gcode`. On first run an old side-by-side layout is copied over once (`.migrated` marker).

## Planned

- **Air assist**, later: a pump switched by M8 / M9 once the nozzle is fitted. Not started; no date set. When it lands, the "no air assist" assumptions in `emboss/materials.py` and the looks need a re-test with a grid.

## Releases so far

1.2.0 public release 21 Sep 2026; 1.3.0 installers and in-app update 21 Sep; 1.3.1 to 1.5.1 on 24 Sep (Linux Qt window, AppImage host libs, apps-menu install, symbol fonts, restart after update); 1.6.0 size by width or height, 27 Sep 2026.
