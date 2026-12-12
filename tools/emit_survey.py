"""Which programs the emit stage holds (docs/project/plans/action_language.md, section 9.8).

    python tools/emit_survey.py [--tiers] [FOLDER_OR_FILE...]

For each program under the folders (worlds/ by default): checks it, lowers it through the action form, and emits it.
Prints one line a program, `emitted METHOD` or the reason it is not emitted, then the count of each reason.
"""

from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation.language import emit, pipeline  # noqa: E402


def programs(paths):
    for p in paths:
        p = Path(p)
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*.scene") if "parts" not in x.parts)
        else:
            yield p


def survey(path):
    """('emitted', method) or (kind, reason)."""
    text = path.read_text(encoding="utf-8")
    try:
        checked = pipeline.check(text, file=str(path), folder=path.parent)
    except Exception as failure:  # noqa: BLE001 - a survey records every failure
        return "check", f"{type(failure).__name__}: {failure}"
    if checked.errors or checked.form is None:
        return "check", "the program does not check"
    try:
        made = emit.emit_form(checked.form, path.stem)
    except emit.NotEmitted as waiting:
        return "waiting", str(waiting)
    except Exception as failure:  # noqa: BLE001
        return "error", f"{type(failure).__name__}: {failure}"
    return "emitted", made.method


def tier_of(path):
    m = re.search(r"^tier\s+(\S+)", path.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "-"


def short(reason):
    return re.sub(r"\d+(\.\d+)?", "N", reason)[:110]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="*", default=[str(ROOT / "worlds")])
    args = parser.parse_args(argv)
    counts, by_tier = collections.Counter(), collections.defaultdict(collections.Counter)
    for path in programs(args.paths):
        kind, reason = survey(path)
        tier = tier_of(path)
        by_tier[tier][kind] += 1
        counts[(kind, short(reason) if kind != "emitted" else reason)] += 1
        print(f"{path.relative_to(ROOT) if path.is_absolute() else path}  tier {tier}  {kind}  {reason[:160]}")
    print()
    for (kind, reason), n in counts.most_common():
        print(f"{n:4d}  {kind}  {reason}")
    print()
    for tier in sorted(by_tier, key=lambda t: (len(t), t)):
        print(f"tier {tier}: " + ", ".join(f"{k} {n}" for k, n in sorted(by_tier[tier].items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
