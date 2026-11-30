"""How much of the presets the scene language can say: every preset written as a program and compiled back.

    nohup caffeinate -i /opt/anaconda3/envs/physics-engine/bin/python tools/language_coverage.py > /dev/null 2>&1 & disown

For each preset in simulation.presets.ALL: the writer makes its program (program_of), the "# not yet"
lines are counted by the Scene call they name, and the program is compiled. A preset is "whole" when the
writer raises nothing, leaves no "# not yet" line, and the program compiles, unless the program is a placeholder:
"outside the Scene" when every body it writes is at rest at the origin, with no acceleration, and no line beyond
the settings and the stop acts on it (no force, field, planet, gravitation, watch, bend or model error). Such a
preset does its physics outside the Scene's calls (its evidence rows, its compare or saved runs) and the program
says none of it (BALMER_1885). Nothing is run to its stop:
the round trip of readings is tests/test_language.py's, on the presets it names. Each preset gets
`--limit` seconds (default 120) in a process of its own, 8 at a time.

Writes logs/language_coverage_<stamp>/: coverage.tsv (key, tier, state, not-yet count, the first error),
missing.tsv (each call the language cannot say, with the number of presets that make it, most common
first), summary.md (the counts by state and by tier, the twenty most common missing calls), DONE.
`--only GLOB` takes a subset of keys.
"""

import argparse
import fnmatch
import json
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ONE = """
import json, re, sys
sys.path.insert(0, {root!r})
from simulation.presets import find_preset
from simulation.language.program import program_of, unlowered
from simulation.language.compile import compile_program
SETTINGS = ("scene ", "axes ", "tier ", "step ", "stop at ", "integrator ", "collisions ", "metric ", "body ",
            "  mass ", "  radius ", "#")
AT_REST = re.compile(r"^  (x|v|a) \(?-?0\.0( *, *-?0\.0)*\)? *[A-Za-z/^0-9]*$")


def placeholder(text):
    lines = [line for line in text.splitlines() if line.strip()]
    if not any(line.startswith("body ") for line in lines):
        return False
    return all(line.startswith(SETTINGS) or AT_REST.match(line) for line in lines)


key = sys.argv[1]
out = {{"state": "whole", "missing": [], "error": ""}}
try:
    text = program_of(key)
except Exception as failure:  # the writer could not record or write the preset
    out.update(state="writer fails", error=type(failure).__name__ + ": " + str(failure)[:160])
else:
    out["missing"] = [line[len("# not yet:"):].strip().split("(")[0].split()[0] for line in unlowered(text)]
    try:
        compile_program(text, path=key)
    except Exception as failure:
        out.update(state="does not compile", error=type(failure).__name__ + ": " + str(failure)[:160])
    else:
        if out["missing"]:
            out["state"] = "partly"
        elif placeholder(text):
            preset = find_preset(key)
            held = [name for name in ("evidence", "compare", "saved") if getattr(preset, name, None)]
            out.update(state="outside the Scene",
                       error="placeholder: a body at rest; the preset's physics is in " + (", ".join(held) or "its build"))
print("RESULT " + json.dumps(out))
"""


def one(key, limit):
    try:
        done = subprocess.run([sys.executable, "-c", ONE.format(root=str(ROOT)), key], cwd=ROOT,
                              capture_output=True, text=True, timeout=limit,
                              env={"QT_QPA_PLATFORM": "offscreen", "PYTHONDONTWRITEBYTECODE": "1",
                                   "PATH": "/opt/homebrew/bin:/usr/bin:/bin"})
    except subprocess.TimeoutExpired:
        return key, {"state": "timeout", "missing": [], "error": f"past {limit} s"}
    for line in done.stdout.splitlines():
        if line.startswith("RESULT "):
            return key, json.loads(line[7:])
    return key, {"state": "writer fails", "missing": [], "error": (done.stderr.strip().splitlines() or ["no output"])[-1][:160]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="*")
    ap.add_argument("--limit", type=float, default=120.0)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    sys.path.insert(0, str(ROOT))
    from simulation.presets import ALL  # noqa: E402

    presets = ALL.values() if isinstance(ALL, dict) else ALL
    tiers = {p.key: str(p.tier) for p in presets if fnmatch.fnmatch(p.key, args.only)}
    # mkdir takes the name: two runs in the same second get _2, _3 and so on, each with its own directory
    base = ROOT / "logs" / f"language_coverage_{time.strftime('%Y%m%d_%H%M%S')}"
    out, count = base, 1
    while True:
        try:
            out.mkdir(parents=True)
            break
        except FileExistsError:
            count += 1
            out = base.with_name(f"{base.name}_{count}")
    with ThreadPoolExecutor(args.workers) as pool:
        results = dict(pool.map(lambda key: one(key, args.limit), sorted(tiers)))

    states = Counter(r["state"] for r in results.values())
    missing = Counter(call for r in results.values() for call in set(r["missing"]))
    by_tier = {}
    for key, r in results.items():
        by_tier.setdefault(tiers[key], Counter())[r["state"]] += 1
    with open(out / "coverage.tsv", "w") as fh:
        for key in sorted(results):
            r = results[key]
            fh.write(f"{key}\t{tiers[key]}\t{r['state']}\t{len(r['missing'])}\t{r['error']}\n")
    with open(out / "missing.tsv", "w") as fh:
        for call, n in missing.most_common():
            fh.write(f"{call}\t{n}\n")
    order = ["whole", "partly", "outside the Scene", "does not compile", "writer fails", "timeout"]
    md = [f"# The scene language's coverage of the presets, {time.strftime('%Y-%m-%d')}", "",
          f"{len(results)} presets: " + ", ".join(f"{states.get(s, 0)} {s}" for s in order) + ".", "",
          "## By tier", "", "| tier | " + " | ".join(order) + " |", "| --- |" + " --- |" * len(order)]
    from simulation.tiers import position  # noqa: E402  (the tiers' one order)

    for tier in sorted(by_tier, key=position):
        md.append(f"| {tier} | " + " | ".join(str(by_tier[tier].get(s, 0)) for s in order) + " |")
    md += ["", "## The calls the language cannot say yet, by the presets that make them", ""]
    md += [f"- `{call}`: {n}" for call, n in missing.most_common(20)]
    errors = Counter(r["error"].split(":")[0] + ": " + r["error"].split(":", 1)[-1].strip()[:70]
                     for r in results.values() if r["error"])
    md += ["", "## The most common errors", ""] + [f"- {n} x {e}" for e, n in errors.most_common(15)]
    (out / "summary.md").write_text("\n".join(md) + "\n")
    (ROOT / "docs" / "lab" / "language_coverage.md").write_text("\n".join(md) + "\n")  # the run of record
    (ROOT / "docs" / "lab" / "language_coverage.tsv").write_text((out / "coverage.tsv").read_text())
    (out / "DONE").write_text("done\n")


if __name__ == "__main__":
    main()
