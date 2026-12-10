# Jeengar Emboss working rules

## What it is

Our own laser-engraving app for the Creality Falcon 5W. We use it in the workshop to personalise Jeengar bags: names, monograms, the Jeengar logo. It is also shared publicly under MIT (github.com/vijayrathore8492/jeengar-emboss).

Goals, in this order:
1. Ease of use at the bench.
2. The best result on leather.

Facts already settled (machine, leathers, calibration, data folders, plans) are in `docs/context.md`. Read it before asking. Every decision Vijay makes goes as a dated line in `docs/decisions.md`.

## Platforms and releases

- Must work on all three: the Linux laser PC (Zorin), Apple Silicon Macs (no Intel build) and Windows.
- Delivered only through GitHub Releases, built by `.github/workflows/release.yml` on a `v*` tag. No other channel.
- Never tag, release or push without Vijay saying so. Vijay pushes.

## Position

- Position defaults to where the laser head is. Never ask the user to type coordinates. (`--x --y` stay a CLI override, not a default.)

## The look on leather

- Pale mark on dark leather, dark mark on light leather. Never brown everywhere.
- High power at high speed; extra passes if more depth is needed, not slower speed.
- Several named looks per leather: Light, Standard (default), Deep, Darkest.
- Looks stay plain files (`calibration.json`) in the user data folder. No database, no job history with photos.

## Burn changes

- Anything touching `emboss/gcode.py`, `emboss/grbl.py` or power scaling says which machine and which leather it was tested on.
- Real changes are tested with a test grid on an offcut, and Vijay sends a photo of the burn.
- Never claim a burn setting works from reasoning. Until the photo, it is untested; say so.

## Fonts

- Only OFL or other open-licence files go in `assets/fonts`. Anything else belongs in the user's *My fonts* folder, never in the repo.

## Ways of working

- Show options before applying. One change per commit. No unrequested code changes or commits.
- Verify against the code or the controller's `$$` output, not against what seems true.
- Code and docs describe the app as it actually is. No old code kept "just in case".
- Before adding a new name (setting key, file, env var, route), grep the repo for it first: `grep -rn "the_name" .`

## Exchange with other projects

Jeengar.com and Manufacturing ask things here (a new leather needs a look, a font for a customer's engraving, a bug at the bench). See `exchange/README.md`. `exchange/status.md` is the current picture.

## Parent folder

This repo sits inside the Jeengar.com project folder, so `../CLAUDE.md` also loads. Its brand, copy and marketing rules do NOT apply here, except:
- Never write "Genuine Leather".
- The Jeengar name, wordmark and icon stay trademarks of Jeengar Industries LLP (as `LICENSE` says).

Never edit files outside this folder.
