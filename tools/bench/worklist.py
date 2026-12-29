#!/usr/bin/env python3
"""The worklist of a stop: what a tier's work holds, printed from the files and the logs.

For each tier label given (0, 1, 11a, 11b, ...; the order is that of physics/tiers.py) it lists:

1. the bare `math` calls of the tier's physics and simulation modules, each sorted into "inside a proven bound"
   (its function's name or docstring names outward rounding, an enclosure or a radius, or its result feeds a
   helper of mathematics/core/rounding.py) and "a plain float" (everything else), with the function that holds it;
2. the docstrings past six lines in those modules;
3. the tier's presets: an explainer missing a template section, no moment line (`*t = `), a literal 9.8 or 9.81
   in the preset's build, and no link `](preset:KEY)` from the lesson;
4. the lesson's passages with a displayed equation or the words Example or experiment and no figure within five
   lines (a heuristic: it reads the lesson text and does not render the page);
5. the rigour backlog items of docs/project/plans/rigor_sweep.md, section 8, that name the tier;
6. the failing tests known for the tier, from the newest logs/night_*/summary.md;
7. the scene language's coverage of the tier's presets, from the newest logs/language_coverage_*/coverage.tsv.

    tools/bench/worklist.py 0 1               Markdown to stdout
    tools/bench/worklist.py 11a 11b --json    the same as data, JSON to stdout

The engine's modules are read with ast; they are not imported. The presets are imported (simulation.presets.ALL) but
not built. Standard library, plus simulation/ for the presets.
"""

import argparse
import ast
import inspect
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPLAINERS = ROOT / "simulation/presets/explainers"
NOTES = ROOT / "docs/notes/tier_notes"
BACKLOG = ROOT / "docs/project/plans/rigor_sweep.md"
ROUNDING = ROOT / "mathematics/core/rounding.py"
TEMPLATE = (
    "The question",
    "The calculator's answer",
    "In the scene",
    "What it shows",
    "Try",
    "Build it yourself",
    "Sources",
)
STATES = ("whole", "partly", "does not compile", "writer fails")
BOUND_WORDS = re.compile(r"outward|enclos|radius", re.I)
FIGURE = re.compile(r"^:{4} figure\b|\{\{svg:|\{\{applet:|!\[|<img\b|<figure\b")
DISPLAYED = re.compile(r"^\s*\$\$|\{#eq:")
EXAMPLE = re.compile(r"\bexamples?\b|\bexperiments?\b", re.I)
LITERAL_G = re.compile(r"(?<![\w.])9\.81?(?!\d)")
MOMENT = re.compile(r"^\s*(\*t = |At t = )", re.M)  # the explainers' moment lines
TIER_NAME = re.compile(r"^tier(\d+)([a-e]?)(?=[_.]|$)")
TEST_TIER = re.compile(r"^test_tier(\d+)([a-e]?)(?=[_.]|$)")


def norm(label):
    """A tier label as the text that names it: 7 and "7" give "7", "11A" gives "11a"."""
    return str(label).strip().lower()


def roots():
    """This checkout, and the main checkout when this is a worktree (logs are untracked and live there)."""
    found = [ROOT]
    try:
        common = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--git-common-dir"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        main = (ROOT / common).resolve().parent
        if main != ROOT and (main / "logs").is_dir():
            found.append(main)
    except (OSError, subprocess.CalledProcessError):
        pass
    return found


def load_tiers():
    """The tiers as (label, title), in the order of physics/tiers.py, read with ast."""
    tree = ast.parse((ROOT / "physics/tiers.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "TIERS" for t in node.targets
        ):
            return [(str(e.elts[0].value), str(e.elts[1].value)) for e in node.value.elts]
    raise SystemExit("physics/tiers.py has no TIERS")


def declared_tier(tree):
    """The label of a module's TIER = (n, "letter"), TIER = n or TIER = "11c"; None when it declares none."""
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "TIER" for t in node.targets
        ):
            value = node.value
            if isinstance(value, ast.Tuple) and len(value.elts) == 2:
                return f"{value.elts[0].value}{value.elts[1].value}"
            if isinstance(value, ast.Constant):
                return str(value.value)
    return None


def scan_modules():
    """(relative path, tree, label) of every physics module with a TIER, and every simulation module with a
    TIER or a tier-numbered file name (tier11c_look_back.py)."""
    found = []
    for folder in ("physics", "simulation"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.name == "tiers.py" or "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            label = declared_tier(tree)
            if label is None and folder == "simulation":
                match = TIER_NAME.match(path.stem)
                if match:
                    label = match.group(1) + match.group(2)
            if label is not None:
                found.append((path.relative_to(ROOT).as_posix(), tree, norm(label)))
    return found


def rounding_helpers():
    """The names of the functions of mathematics/core/rounding.py: the project's rounding helpers."""
    tree = ast.parse(ROUNDING.read_text(encoding="utf-8"))
    return {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}


def callee(call):
    """The name a call calls: f for f(x), and g for obj.g(x)."""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def enclosing_functions(node, parents):
    """The function definitions around a node, innermost first."""
    chain, current = [], parents.get(node)
    while current is not None:
        if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef)):
            chain.append(current)
        current = parents.get(current)
    return chain


def feeds_helper(call, parents, helpers, tree):
    """True when the call's result is an argument of a rounding helper, directly or through one name."""
    child, current = call, parents.get(call)
    while current is not None and not isinstance(current, ast.stmt):
        if isinstance(current, ast.Call) and callee(current) in helpers and child is not current.func:
            return True
        child, current = current, parents.get(current)
    if isinstance(current, (ast.Assign, ast.AnnAssign)):
        targets = current.targets if isinstance(current, ast.Assign) else [current.target]
        names = {t.id for t in targets if isinstance(t, ast.Name)}
        chain = enclosing_functions(current, parents)
        scope = chain[0] if chain else tree
        for node in ast.walk(scope):
            if isinstance(node, ast.Call) and callee(node) in helpers:
                if any(isinstance(a, ast.Name) and a.id in names for a in node.args):
                    return True
    return False


def bare_math(rel, tree, helpers):
    """Each bare math call of a module, with its function and whether a proven bound holds it."""
    names = {
        alias.asname or alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "math"
        for alias in node.names
    }
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id == "math":
            name = f"math.{func.attr}"
        elif isinstance(func, ast.Name) and func.id in names:
            name = func.id
        else:
            continue
        chain = enclosing_functions(node, parents)
        bound = any(
            BOUND_WORDS.search(f.name) or BOUND_WORDS.search(ast.get_docstring(f) or "") for f in chain
        )
        bound = bound or feeds_helper(node, parents, helpers, tree)
        found.append(
            {
                "where": f"{rel}:{node.lineno}",
                "call": name,
                "function": chain[0].name if chain else "<module>",
                "bound": bound,
            }
        )
    return sorted(found, key=lambda item: item["where"])


def long_docstrings(rel, tree):
    """Docstrings of the module, classes and functions that run past six lines."""
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = node.body[0] if node.body else None
        if not (
            isinstance(body, ast.Expr)
            and isinstance(body.value, ast.Constant)
            and isinstance(body.value.value, str)
        ):
            continue
        lines = body.end_lineno - body.lineno + 1
        if lines > 6:
            found.append(
                {
                    "where": f"{rel}:{body.lineno}",
                    "name": getattr(node, "name", "<module>"),
                    "lines": lines,
                }
            )
    return found


def load_presets():
    """simulation.presets.ALL, imported and not built."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from simulation.presets import ALL

    return ALL


def preset_checks(label, presets, lesson_text):
    """The tier's presets with each check of section 3 failing."""
    own = [p for p in presets if norm(p.tier) == label]
    out = {"count": len(own), "explainer": [], "moment": [], "literal_g": [], "unlinked": []}
    for preset in own:
        path = EXPLAINERS / f"{preset.key}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else None
        if text is None:
            out["explainer"].append({"key": preset.key, "missing": list(TEMPLATE)})
        else:
            heads = {
                h.strip().replace("’", "'") for h in re.findall(r"^###\s+(.+?)\s*$", text, re.M)
            }
            missing = [s for s in TEMPLATE if s not in heads]
            if missing:
                out["explainer"].append({"key": preset.key, "missing": missing})
        if text is None or not MOMENT.search(text):
            out["moment"].append(preset.key)
        try:
            source = inspect.getsource(preset.build)
        except (OSError, TypeError):
            source = ""
        if LITERAL_G.search(source):
            out["literal_g"].append(preset.key)
        if f"](preset:{preset.key})" not in lesson_text:
            out["unlinked"].append(preset.key)
    return out


def passages_without_figure(label):
    """Lesson paragraphs with a displayed equation or Example/experiment and no figure in five lines (heuristic)."""
    path = NOTES / f"tier{label}.md"
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    paragraphs, start = [], None
    for i, line in enumerate(lines):
        if line.strip():
            start = i if start is None else start
        elif start is not None:
            paragraphs.append((start, i - 1))
            start = None
    if start is not None:
        paragraphs.append((start, len(lines) - 1))
    found = []
    for first, last in paragraphs:
        block = lines[first : last + 1]
        if block[0].lstrip().startswith("#"):
            continue
        text = "\n".join(block)
        if not (any(DISPLAYED.search(line) for line in block) or EXAMPLE.search(text)):
            continue
        if any(FIGURE.search(line) for line in block + lines[last + 1 : last + 6]):
            continue
        found.append({"where": f"tier{label}.md:{first + 1}", "text": " ".join(text.split())[:160]})
    return found


def backlog_items():
    """The bullets of docs/project/plans/rigor_sweep.md, section 8, as (text, tiers the text names)."""
    text = BACKLOG.read_text(encoding="utf-8")
    match = re.search(r"^## 8\. .*?$\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not match:
        return []
    items, current = [], None
    for line in match.group(1).splitlines():
        if line.startswith("- "):
            current = [line[2:].strip()]
            items.append(current)
        elif line.strip() and current is not None:
            current.append(line.strip())
    out = []
    for parts in items:
        body = " ".join(parts)
        labels = set()
        for m in re.finditer(r"\btier\s+(\d{1,2}[a-e]?)\b", body, re.I):
            labels.add(norm(m.group(1)))
        for m in re.finditer(r"\b(\d{1,2}[a-e])\.\d", body):
            labels.add(norm(m.group(1)))
        for m in re.finditer(r"tier(\d{1,2}[a-e]?)(?=[_.\s]|$)", body, re.I):
            labels.add(norm(m.group(1)))
        out.append((body, labels))
    return out


def stamp_date(name):
    """YYYY-MM-DD from a log folder's stamp such as night_20261025_211035."""
    digits = re.search(r"(\d{4})(\d{2})(\d{2})", name)
    return "-".join(digits.groups()) if digits else ""


def read_night(path):
    """One night suite's summary: its folder, the files run, the failing files and the CPU hours."""
    text = path.read_text(encoding="utf-8")
    head = re.search(r"(\d+) files in .*?(\d+) not passing", text)
    section = re.search(r"^## Not passing\s*$\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    failing = []
    if section:
        for m in re.finditer(r"^- ([\w./-]+\.py):\s*(.*)$", section.group(1), re.M):
            failing.append((m.group(1), m.group(2).strip()))
    durations = path.parent / "durations.json"
    hours = None
    if durations.exists():
        hours = sum(json.loads(durations.read_text(encoding="utf-8")).values()) / 3600
    return {
        "dir": path.parent.name,
        "date": stamp_date(path.parent.name),
        "files": int(head.group(1)) if head else None,
        "not_passing": int(head.group(2)) if head else len(failing),
        "failing": failing,
        "cpu_hours": hours,
    }


def night_summary():
    """The newest night suite that ran at least half the test files, so a one-file trial is passed over.

    The newest summary of all may be a trial of one file; the suite's record is the newest full run.
    """
    candidates = [p for r in roots() for p in r.glob("logs/night_*/summary.md")]
    runs = [read_night(p) for p in candidates]
    tests = len(list((ROOT / "tests").glob("test_*.py")))
    full = [n for n in runs if n["files"] and n["files"] >= tests / 2]
    return max(full, key=lambda n: n["dir"]) if full else None


def coverage_rows():
    """The newest language coverage run: (key, tier, state) per preset, and its folder."""
    committed = ROOT / "docs" / "lab" / "language_coverage.tsv"  # the run of record, kept in git
    if committed.exists():
        path = committed
    else:
        candidates = [p for r in roots() for p in r.glob("logs/language_coverage_*/coverage.tsv")]
        if not candidates:
            return None
        path = max(candidates, key=lambda p: p.parent.name)
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 3:
            rows.append((fields[0], norm(fields[1]), fields[2]))
    if path == committed:
        first = (ROOT / "docs" / "lab" / "language_coverage.md").read_text(encoding="utf-8").splitlines()[0]
        return {"dir": "docs/lab/language_coverage.tsv", "date": first.rsplit(", ", 1)[-1], "rows": rows}
    return {"dir": path.parent.name, "date": stamp_date(path.parent.name), "rows": rows}


def tier_of_test(name):
    """The tier label a test file names (test_tier11d_bench_presets.py gives 11d), or None."""
    match = TEST_TIER.match(Path(name).stem)
    return norm(match.group(1) + match.group(2)) if match else None


def collect(labels, titles):
    """Every section's data for the tiers given: a dict of tiers, the sources read, and the totals' parts."""
    modules = scan_modules()
    helpers = rounding_helpers()
    presets = load_presets()
    lesson_cache = {}
    backlog = backlog_items()
    night = night_summary()
    coverage = coverage_rows()
    out = {
        "labels": labels,
        "sources": {
            "presets": len(presets),
            "night": night["dir"] if night else None,
            "coverage": coverage["dir"] if coverage else None,
        },
        "tiers": {},
    }
    for label in labels:
        math_calls, docstrings = [], []
        for rel, tree, tier in modules:
            if tier != label:
                continue
            math_calls += bare_math(rel, tree, helpers)
            docstrings += long_docstrings(rel, tree)
        notes = NOTES / f"tier{label}.md"
        if label not in lesson_cache:
            lesson_cache[label] = notes.read_text(encoding="utf-8") if notes.exists() else ""
        block = {
            "title": titles.get(label, ""),
            "math": {
                "bound": [c for c in math_calls if c["bound"]],
                "plain": [c for c in math_calls if not c["bound"]],
            },
            "long_docstrings": docstrings,
            "presets": preset_checks(label, presets, lesson_cache[label]),
            "no_figure": passages_without_figure(label),
            "backlog": [text for text, names in backlog if label in names],
            "failing": [],
            "coverage": None,
        }
        if night:
            block["failing"] = [
                {"file": f, "outcome": o, "night": night["dir"]}
                for f, o in night["failing"]
                if tier_of_test(f) == label
            ]
        if coverage:
            counts = Counter(state for _, tier, state in coverage["rows"] if tier == label)
            block["coverage"] = {
                "total": sum(counts.values()),
                "states": {s: counts.get(s, 0) for s in STATES},
                "other": {s: n for s, n in counts.items() if s not in STATES},
            }
        out["tiers"][label] = block
    out["night"] = night
    out["coverage"] = coverage
    out["unmapped_failing"] = (
        [f for f, _ in night["failing"] if tier_of_test(f) is None] if night else []
    )
    return out


def render(data):
    """The worklist as Markdown: a count, then the items, for each section of each tier."""
    src = data["sources"]
    lines = [
        f"# Worklist: tiers {', '.join(data['labels'])}",
        "",
        f"Presets in the engine: {src['presets']}. Night log: {src['night'] or 'none found'}. "
        f"Language coverage: {src['coverage'] or 'none found'}.",
        "Section 4 is a heuristic: it reads the lesson's text for a displayed equation or the words Example or "
        "experiment, and looks for a figure within five lines.",
    ]
    for label in data["labels"]:
        b = data["tiers"][label]
        m, p = b["math"], b["presets"]
        lines += ["", f"## Tier {label}, {b['title']}", ""]
        lines += [f"### 1. Bare math calls: {len(m['bound'])} inside a proven bound, {len(m['plain'])} plain floats"]
        lines += [f"#### Inside a proven bound ({len(m['bound'])})"]
        lines += [f"- `{c['where']}` `{c['call']}` in `{c['function']}`" for c in m["bound"]]
        lines += [f"#### A plain float ({len(m['plain'])})"]
        lines += [f"- `{c['where']}` `{c['call']}` in `{c['function']}`" for c in m["plain"]]
        lines += ["", f"### 2. Docstrings past six lines: {len(b['long_docstrings'])}"]
        lines += [f"- `{d['where']}` {d['name']}, {d['lines']} lines" for d in b["long_docstrings"]]
        lines += ["", f"### 3. Presets: {p['count']} in the tier"]
        lines += [f"#### Explainers missing a template section ({len(p['explainer'])})"]
        lines += [
            f"- `{e['key']}`: missing {', '.join(e['missing'])}" for e in p["explainer"]
        ]
        lines += [f"#### No moment line ({len(p['moment'])})"]
        lines += [f"- `{k}`" for k in p["moment"]]
        lines += [f"#### A literal 9.8 or 9.81 ({len(p['literal_g'])})"]
        lines += [f"- `{k}`" for k in p["literal_g"]]
        lines += [f"#### Not linked from the lesson ({len(p['unlinked'])})"]
        lines += [f"- `{k}`" for k in p["unlinked"]]
        lines += ["", f"### 4. Lesson passages with no figure (heuristic): {len(b['no_figure'])}"]
        lines += [f"- `{n['where']}`: {n['text']}" for n in b["no_figure"]]
        lines += ["", f"### 5. Rigour backlog items naming the tier: {len(b['backlog'])}"]
        lines += [f"- {t[:240]}" for t in b["backlog"]]
        if data["night"]:
            lines += ["", f"### 6. Failing tests known: {len(b['failing'])} files (night {data['night']['dir']})"]
            lines += [f"- `{f['file']}`: {f['outcome']}" for f in b["failing"]]
        else:
            lines += ["", "### 6. Failing tests known: no night summary found"]
        if b["coverage"]:
            c = b["coverage"]
            states = ", ".join(f"{s} {n}" for s, n in c["states"].items())
            lines += ["", f"### 7. Scene language coverage: {states} (of {c['total']} presets)"]
        else:
            lines += ["", "### 7. Scene language coverage: no coverage run found"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("tiers", nargs="+", help="tier labels, such as 0 1 or 11a 11b")
    parser.add_argument("--json", action="store_true", help="write the data as JSON")
    args = parser.parse_args(argv)
    tiers = load_tiers()
    titles = dict(tiers)
    wanted = {norm(t) for t in args.tiers}
    unknown = sorted(w for w in wanted if w not in titles)
    if unknown:
        raise SystemExit(f"not tier labels of physics/tiers.py: {', '.join(unknown)}")
    labels = [label for label, _ in tiers if label in wanted]
    data = collect(labels, titles)
    if args.json:
        print(json.dumps(data, indent=1, ensure_ascii=False, default=str))
    else:
        sys.stdout.write(render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
