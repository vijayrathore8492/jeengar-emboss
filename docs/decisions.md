# Decisions

One dated line per decision Vijay makes, newest at the bottom. Say what was decided, not the discussion.

- 2026-09-21: Released publicly under MIT. The Jeengar name, wordmark and icon are excluded and stay trademarks of Jeengar Industries LLP (`LICENSE`).
- 2026-09-24: Linux window uses bundled Qt WebEngine, not the host's WebKitGTK (clashed on Zorin) (v1.3.1).
- 2026-12-10: Jeengar Emboss is its own Claude Code project, with its own CLAUDE.md, docs and exchange.
- 2026-12-10: Goals in order: ease of use, then best result on leather.
- 2026-12-10: Supported platforms: the Linux laser PC (Zorin), Apple Silicon Macs (no Intel build), Windows.
- 2026-12-10: Delivered only through GitHub Releases built by the workflow on a `v*` tag. No tag, release or push without Vijay; Vijay pushes.
- 2026-12-10: Position defaults to the laser head, never typed coordinates.
- 2026-12-10: The look: pale mark on dark leather, dark mark on light leather, never brown everywhere. High power at high speed, extra passes if needed.
- 2026-12-10: Named looks per leather: Light, Standard (default), Deep, Darkest. Looks stay plain files in the user data folder; no database, no job history with photos.
- 2026-12-10: Changes to `gcode.py`, `grbl.py` or power scaling name the machine and leather tested on, and are proven with a test grid on an offcut and a photo from Vijay.
- 2026-12-10: Only OFL / open-licence fonts in `assets/fonts`.
- 2026-12-10: `exchange/` stays out of the public repo (in `.gitignore`); it lives only on this Mac.
- 2026-12-10: After a power cut, a job resumes by homing (`$H`) and continuing at the same coordinates (option A). Homing verified on the Falcon.
- 2026-12-10: The app asks to home on every connect (one click, path cleared first), not automatically and not per job.
