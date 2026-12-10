"""
The one burn that has not finished, so it can continue after a power cut.

Only a job burned after homing ($H) is saved: homing puts the machine back in
the same coordinates after the power returns, so the saved G-code lands on the
same spot. Two files in the data folder, written atomically:

  unfinished-job.gcode  the exact lines that were streamed (grbl.clean_lines)
  unfinished-job.json   what it was (design, leather, look, preview), where
                        each raster row starts, the G54 offset at the start,
                        and how many lines the controller had acknowledged

Both are deleted when the burn completes, when the user presses Stop, or when
the user discards the job. There is never more than one.

Acknowledged is not burned: GRBL answers ok when a line enters its planner,
up to PLANNER_LAG moves ahead of the head. The suggested restart row is the
row holding the line that many back; the user adjusts it by looking at the
leather.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from . import paths
from .grbl import clean_lines

PLANNER_LAG = 16      # moves GRBL may hold in its planner after answering ok (estimate)
WRITE_EVERY_S = 1.0

current: dict | None = None   # the saved job, as in unfinished-job.json
_last_write = 0.0


def _write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _save() -> None:
    global _last_write
    if current is not None:
        _write(paths.JOB, json.dumps(current))
        _last_write = time.time()


def start(lines: list[str], row_starts: list[tuple[int, int, int]], meta: dict) -> None:
    """Save a job as it starts. `lines` and `row_starts` are the Job's own
    (row_starts index into lines); both are converted to the streamed lines."""
    global current
    sent = clean_lines(lines)
    # index into the streamed list = number of streamed lines before it
    before, n = [], 0
    for l in lines:
        before.append(n)
        if l.strip() and not l.strip().startswith(";"):
            n += 1
    rows = [[before[i], p, r] for i, p, r in row_starts]
    paths.DATA.mkdir(parents=True, exist_ok=True)
    _write(paths.JOB_GCODE, "\n".join(sent) + "\n")
    current = {**meta, "total": len(sent), "rows": rows, "acked": 0, "started": time.strftime("%Y-%m-%d %H:%M")}
    _save()


def progress(acked: int, force: bool = False) -> None:
    """`acked` counts lines of the saved G-code. Written at most once a second."""
    if current is None:
        return
    current["acked"] = max(0, min(int(acked), current["total"]))
    if force or time.time() - _last_write >= WRITE_EVERY_S:
        _save()


def flush() -> None:
    if current is not None:
        _save()


def load() -> dict | None:
    """Read a saved job at start-up. A half-saved pair is removed."""
    global current
    current = None
    if paths.JOB.exists() and paths.JOB_GCODE.exists():
        try:
            current = json.loads(paths.JOB.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            current = None
    if current is None:
        clear()
    return current


def clear() -> None:
    global current
    current = None
    for p in (paths.JOB, paths.JOB_GCODE, paths.JOB.with_suffix(".json.tmp"), paths.JOB_GCODE.with_suffix(".gcode.tmp")):
        try:
            p.unlink()
        except FileNotFoundError:
            pass


def suggested_row() -> int:
    """Index into rows of the row the head was most likely burning when it stopped."""
    if not current or not current["rows"]:
        return 0
    burned_to = current["acked"] - PLANNER_LAG
    k = 0
    for i, (line, _p, _r) in enumerate(current["rows"]):
        if line <= burned_to:
            k = i
    return k


def lines_from(row: int | None) -> tuple[list[str], int, int]:
    """(lines to stream, base, start): line i of the stream is line base + i of the
    saved G-code, and the stream joins it at line `start`.
    row=None: the whole job from its first line (Start over)."""
    sent = [l for l in paths.JOB_GCODE.read_text(encoding="utf-8").split("\n") if l]
    if row is None:
        return sent, 0, 0
    row = max(0, min(int(row), len(current["rows"]) - 1))
    start = current["rows"][row][0]
    # mid-job entry: units, absolute, laser off, then the raster's own dynamic-power mode and feed
    lead = ["G21", "G90", "G94", "M5", "M4 S0", f"F{current['speed']:g}"]
    return lead + sent[start:], start - len(lead), start
