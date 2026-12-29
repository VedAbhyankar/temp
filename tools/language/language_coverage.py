"""How much of the presets the scene language can say: each preset's program, checked by the compiler (M16).

    python tools/language/language_coverage.py [--only GLOB]

For each preset in simulation.presets.ALL, the program of the preset is the file in
worlds/tierN/KEY.scene (for cut-over tiers 0 to 7) or tests/language/corpus/tierN/KEY.scene
(the corpus of the migration, M2 to M5), and the compiler of
simulation/language checks it. The state of a preset is

    whole           the program has no "# not yet:" line and the checker finds no error
    partly          the program has "# not yet:" lines (each the Scene call the language cannot say yet), and no error
    does not check  the checker finds an error: the first is listed
    no program      the corpus holds no file for the preset's key

Nothing is run to its stop: the round trip of the calls and the readings is tools/language/language_parity.py's.

Writes docs/lab/language_coverage.md (the counts by state and by tier, the twenty most common missing calls and the
most common errors) and docs/lab/language_coverage.tsv (key, tier, state, not-yet count, the first error), the run of
record. Standard library and the project's modules.
"""

import argparse
import fnmatch
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

WORLDS = ROOT / "worlds"
CORPUS = ROOT / "tests" / "language" / "corpus"
ORDER = ["whole", "partly", "does not check", "no program"]


def program_file(key):
    """The program file of the preset `key` (worlds/tier*/ first, then tests/language/corpus/tier*/), or None."""
    for folder in (WORLDS, CORPUS):
        found = sorted(folder.glob(f"tier*/{key}.scene"))
        if found:
            return found[0]
    return None


def state_of(key):
    """(state, the calls the program lists as not yet said, the first error's line)."""
    from simulation.language import pipeline

    path = program_file(key)
    if path is None:
        return "no program", [], ""
    text = path.read_text(encoding="utf-8")
    missing = [line.split("# not yet:", 1)[1].strip().split("(")[0].split()[0]
               for line in text.splitlines() if "# not yet:" in line]
    checked = pipeline.check(text, file=str(path), folder=path.parent)
    if checked.errors:
        first = checked.errors[0]
        return "does not check", missing, f"{first.code}: {first.message[:100]}"
    return ("partly" if missing else "whole"), missing, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="*")
    args = ap.parse_args()
    from simulation.presets import ALL  # noqa: E402
    from simulation.epistemic.tiers import position  # noqa: E402  (the tiers' one order)

    presets = ALL.values() if isinstance(ALL, dict) else ALL
    tiers = {p.key: str(p.tier) for p in presets if fnmatch.fnmatch(p.key, args.only)}
    results = {key: state_of(key) for key in sorted(tiers)}

    states = Counter(r[0] for r in results.values())
    missing = Counter(call for r in results.values() for call in set(r[1]))
    by_tier = {}
    for key, r in results.items():
        by_tier.setdefault(tiers[key], Counter())[r[0]] += 1
    rows = [f"{key}\t{tiers[key]}\t{r[0]}\t{len(r[1])}\t{r[2]}" for key, r in sorted(results.items())]
    md = [f"# The scene language's coverage of the presets, {time.strftime('%Y-%m-%d')}", "",
          f"{len(results)} presets: " + ", ".join(f"{states.get(s, 0)} {s}" for s in ORDER) + ".", "",
          "## By tier", "", "| tier | " + " | ".join(ORDER) + " |", "| --- |" + " --- |" * len(ORDER)]
    for tier in sorted(by_tier, key=position):
        md.append(f"| {tier} | " + " | ".join(str(by_tier[tier].get(s, 0)) for s in ORDER) + " |")
    md += ["", "## The calls the language cannot say yet, by the presets that make them", ""]
    md += [f"- `{call}`: {n}" for call, n in missing.most_common(20)]
    errors = Counter(r[2] for r in results.values() if r[2])
    md += ["", "## The most common errors", ""] + [f"- {n} x {e}" for e, n in errors.most_common(15)]
    (ROOT / "docs" / "lab" / "language_coverage.md").write_text("\n".join(md) + "\n")  # the run of record
    (ROOT / "docs" / "lab" / "language_coverage.tsv").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
