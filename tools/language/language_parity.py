"""The bit-for-bit round trip of every preset's program (language_spec.md Q6, M5, M12).

    python tools/language/language_parity.py --tier 0                 every Tier 0 preset, its program in worlds/tier0
    python tools/language/language_parity.py --tier 1 --keys LAUNCH_45 one preset
    python tools/language/language_parity.py --tier 0 --out DIR        the log directory (default logs/language_parity_<stamp>/)
    python tools/language/language_parity.py --tier 9 --action --short the calls and 20 steps alone, for presets whose runs
                                                              to the stop are slow (decision A8.4)
    python tools/language/language_parity.py --tier 0 --action         each program lowered through the action IR
                                                              (simulation/language/lowering/action.py), its Euler-Lagrange
                                                              accelerations checked against the Scene's at the start

For each preset whose program is whole (no "# not yet:" line, no error) the two are compared in two ways.

1. The calls. The preset's build function runs on a recording proxy (tools/figures_cli/scene_recorder.py) and gives its calls;
   the program's intermediate form (simulation/language, lower.lower) gives its calls, which are made on a fresh
   Scene in the form's order, as run.py makes them. Each list drops the calls that set a setting to the default a
   fresh Scene already holds (S36, M5): the test is that the call leaves a fresh Scene's state as it was. Each argument
   is bound to its parameter, defaults applied, and compared bit for bit: a quantity by its value, lower and upper ends
   (float.hex) and its dimension; a vector component by component; a reference by the index, among the kept calls, of
   the call that returned its object; a count, a word, a switch and a text by equality.
2. The readings. Both Scenes are stepped 20 steps, and the snapshot of simulation/readings.snapshot is compared as
   JSON (floats by float.hex, as compare_runs writes it). A scene with a stop is then run to its stop, and each
   watch's events (their times and each body's state then) and each body's final state are compared bit for bit.

The verdicts, one per preset, in parity.tsv beside a JSON record of each preset's first difference:
    equal | calls differ | readings differ | partly | refused | preset fails | program fails

Standard library and the simulation's own modules; the recording proxy is tools/figures_cli/scene_recorder.py. Run detached
through tools/queue_run.py (the gate's slots), e.g.
    nohup python tools/queue_run.py -- python tools/language/language_parity.py --tier 0 > log 2>&1 &
"""

from __future__ import annotations

import argparse
import inspect
import json
import math
import os
import re
import sys
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation import presets  # noqa: E402
from simulation.observables import readings
from simulation.scene import Scene  # noqa: E402
from simulation.language.lowering import action, lower  # noqa: E402
from simulation.language.analysis import run as engine_run  # noqa: E402
from tools.figures_cli.scene_recorder import record_build  # noqa: E402
from tools.bench.compare_runs import differences, plain  # noqa: E402

WORLDS = ROOT / "worlds"
CORPUS = ROOT / "tests" / "language" / "corpus"
STEPS = 20  # Q6, part 2: the snapshot after 20 steps
_ADDRESS = re.compile(r" at 0x[0-9a-fA-F]+")
_ID_PARAM = re.compile(r"(^|_)ids?$|^watch$")  # a parameter that names an object by its id or its Watch


def tier_dir(tier):
    """The tier folder: worlds/tierT for cut-over tiers, else tests/language/corpus/tierT."""
    name = f"tier{tier}"
    if str(tier) in presets.CUT_OVER and (WORLDS / name).is_dir():
        return WORLDS / name
    corpus_dir = CORPUS / name
    if corpus_dir.is_dir():
        return corpus_dir
    return WORLDS / name


@dataclass
class Verdict:
    key: str
    tier: str
    verdict: str
    detail: str = ""
    first: dict = field(default_factory=dict)  # the first difference, as data (JSON)


# ---- the calls ----------------------------------------------------------------------------------------------------


def _bind(method, args, kwargs):
    """The arguments bound to the parameters of the Scene's method: (explicit, full), full with the defaults applied."""
    signature = inspect.signature(getattr(Scene, method))
    bound = signature.bind(None, *args, **kwargs)  # the first parameter is self
    keywords = {name for name, p in signature.parameters.items() if p.kind is p.VAR_KEYWORD}

    def flat(arguments):  # decision A11.21: a method's **parameters are arguments by their own names
        out = {}
        for k, v in arguments.items():
            if k in keywords:
                out.update(v)
            elif k != "self":
                out[k] = v
        return out

    explicit = flat(bound.arguments)
    bound.apply_defaults()
    return explicit, flat(bound.arguments)


def _freeze(value, depth=0):
    """A Scene's state as comparable data: attributes by name, objects by their type and their attributes."""
    if depth > 8:
        return type(value).__name__
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        return ("f", value.hex()) if math.isfinite(value) else repr(value)
    if isinstance(value, (list, tuple)):
        return (type(value).__name__, tuple(_freeze(v, depth + 1) for v in value))
    if isinstance(value, (set, frozenset)):
        return ("set", tuple(sorted((_freeze(v, depth + 1) for v in value), key=repr)))
    if isinstance(value, dict):
        return ("dict", tuple(sorted(((repr(k), _freeze(v, depth + 1)) for k, v in value.items()), key=repr)))
    if hasattr(value, "__dict__"):
        return (type(value).__name__, _freeze(vars(value), depth + 1))
    return ("obj", type(value).__name__)


def _leaves_fresh_state(method, explicit):
    """True when the setter leaves a fresh Scene's state as it was (S36): the call sets a default."""
    if not method.startswith("set_"):
        return False
    try:
        fresh = Scene()
        before = _freeze(vars(fresh))
        getattr(fresh, method)(**explicit)
        return _freeze(vars(fresh)) == before
    except Exception:  # noqa: BLE001 - a call that fails on a fresh Scene sets something: it is kept
        return False


@dataclass
class Made:
    """One call as a side made it: its method, its explicit and full arguments, and what it returned."""

    method: str
    explicit: dict
    full: dict
    result: object


def _norm(value, name, ctx):
    """A value as comparable data, bit for bit (Q6, part 1)."""
    if value is None or isinstance(value, bool):
        return value
    if not isinstance(value, (int, float, str, tuple, list)) and id(value) in ctx["objects"]:
        return ("ref", ctx["objects"][id(value)])
    if isinstance(value, str) and _ID_PARAM.search(name or "") and value in ctx["ids"]:
        return ("ref", ctx["ids"][value])
    if isinstance(value, int) and _ID_PARAM.search(name or "") and value in ctx["ids"]:
        return ("ref", ctx["ids"][value])
    if hasattr(value, "value") and hasattr(value, "lower") and hasattr(value, "upper"):
        return ("q", float(value.value).hex(), float(value.lower).hex(), float(value.upper).hex(),
                repr(value.dimension))
    if hasattr(value, "components"):
        return ("v", tuple(_norm(c, None, ctx) for c in value.components))
    if isinstance(getattr(value, "parts", None), dict):  # a built Path: its builder's parts, bit for bit (Q6)
        return ("path", type(value).__name__,
                tuple(sorted((k, _norm(v, k, ctx)) for k, v in value.parts.items())))
    if isinstance(value, float):
        return ("f", value.hex())
    if isinstance(value, int):
        return ("i", value)
    if isinstance(value, str):
        return value
    if isinstance(value, (tuple, list)):
        return ("t", tuple(_norm(v, None, ctx) for v in value))
    return ("obj", type(value).__name__, _ADDRESS.sub("", repr(value)))


def _kept(made):
    """The calls that are not a setting to its default, with the references' context (Q6, part 1)."""
    kept = [m for m in made if not _leaves_fresh_state(m.method, m.explicit)]
    ids, objects = {}, {}
    for index, m in enumerate(kept):
        if m.result is None or isinstance(m.result, (bool, int, float, str)):
            continue
        # a reference is the declaring call's name when it has one (a body), else its index: an index moves when
        # the order of the calls changes, a name does not (Q6, part 1)
        label = m.full["name"] if isinstance(m.full.get("name"), str) else index
        objects[id(m.result)] = label
        if hasattr(m.result, "id"):
            ids[m.result.id] = label
    return kept, {"ids": ids, "objects": objects}


def _normal(kept, ctx):
    rows = []
    for m in kept:
        args = tuple(sorted((k, _norm(v, k, ctx)) for k, v in m.full.items()))
        rows.append((m.method, args))
    return rows


def _first_call_difference(python_rows, form_rows, python_kept, form_kept):
    for index, (a, b) in enumerate(zip(python_rows, form_rows)):
        if a == b:
            continue
        if a[0] != b[0]:
            return {"call": index, "python": a[0], "form": b[0], "argument": None}
        a_args, b_args = dict(a[1]), dict(b[1])
        for name in sorted(set(a_args) | set(b_args)):
            if a_args.get(name) != b_args.get(name):
                return {"call": index, "method": a[0], "argument": name,
                        "python": repr(a_args.get(name)), "form": repr(b_args.get(name))}
    if len(python_rows) != len(form_rows):
        index = min(len(python_rows), len(form_rows))
        extra = python_rows[index:] or form_rows[index:]
        side = "python" if len(python_rows) > len(form_rows) else "form"
        return {"call": index, "argument": None, "extra_side": side, "extra": extra[0][0]}
    return {}


# ---- the readings --------------------------------------------------------------------------------------------


def _bits(value):
    if hasattr(value, "lower") and hasattr(value, "upper") and hasattr(value, "value"):
        return (float(value.value).hex(), float(value.lower).hex(), float(value.upper).hex())
    if isinstance(value, (int, float)):
        return float(value).hex()
    return tuple(_bits(component) for component in value)


def _events(scene):
    out = []
    for occurrence in scene.occurrences():
        states = tuple(_bits(occurrence.states[key]) for key in sorted(occurrence.states))
        out.append((_bits(occurrence.noticed), states))
    return out


def _final(scene):
    return tuple(
        (_bits(reading.x), _bits(reading.v))
        for reading in (readings.reading_of(scene, body.id) for body in scene.objects() if not body.static)
    )


def _twenty_steps(scene):
    taken = 0
    while taken < STEPS and not scene.stopped:
        scene.step()
        taken += 1
    return taken


def _has_stop(methods):
    return any(method.startswith("stop") for method in methods)


# ---- the two sides ------------------------------------------------------------------------------------------


def python_side(preset):
    """The preset's calls and its Scene (the recording proxy's own), before any run."""
    recorded = record_build(preset, Scene())
    made = []
    for name, args, kwargs, result, _clock in recorded.calls:
        explicit, full = _bind(name, args, kwargs)
        made.append(Made(name, explicit, full, result))
    return made, recorded.scene


def form_side(form):
    """The form's calls made on a fresh Scene as run.py makes them, without the stop; the Scene and the calls."""
    scene = Scene()
    names: dict = {}
    pool: dict = {}  # run.py's pool: one engine quantity per distinct form value
    labels = {watch.call: watch.label for watch in form.watches}
    made = []
    for position, call in enumerate(form.calls):
        passed: dict = {}
        try:
            kwargs = {name: engine_run._engine(argument.value, names, pool) for name, argument in call.args.items()}
            passed = kwargs.copy()
            result = getattr(scene, call.method)(**kwargs)
        except Exception as failure:  # noqa: BLE001 - classified by run.py's E801 or E901
            error = engine_run._failed(scene, names, [], call, failure, passed, form)
            return scene, made, error.errors
        explicit, full = _bind(call.method, tuple(), kwargs)
        made.append(Made(call.method, explicit, full, result))
        if call.method in engine_run.MAKERS and "name" in call.args and isinstance(
                call.args["name"].value, engine_run.F.Text):
            # a body with no id (add_path's PrescribedPath) is named by the object itself: run.py fails here (E901)
            names[("body", call.args["name"].value.text)] = getattr(result, "id", result)
            if "x" in kwargs:  # K11, as run.py: a body's place as it was made, which its joints' anchors are taken from
                names[("place", call.args["name"].value.text)] = kwargs["x"]
        if call.method in engine_run.NAMED_BY_THEIR_NAME and isinstance(call.args["name"].value, engine_run.F.Text):
            # as run.py (decision A10.4): a grid, a ring, a bar, a tube or a magnet is named by its own name
            names[(engine_run.NAMED_BY_THEIR_NAME[call.method], call.args["name"].value.text)] = \
                call.args["name"].value.text
        if call.method == "add_chain" and isinstance(call.args["name"].value, engine_run.F.Text):
            names[("chain", call.args["name"].value.text)] = tuple(result)  # as run.py (decision A11.15)
        if call.method == "add_light_clock" and isinstance(call.args["name"].value, engine_run.F.Text):
            name = call.args["name"].value.text  # as run.py (decision A11.16): the clock is its first mirror
            names[("body", name)] = scene.light_clocks()[name][0]
        if position in labels:
            names[("watch", labels[position])] = result
    return scene, made, ()


def compare_calls(python_made, form_made):
    python_kept, python_ctx = _kept(python_made)
    form_kept, form_ctx = _kept(form_made)
    rows_python = _normal(python_kept, python_ctx)
    rows_form = _normal(form_kept, form_ctx)
    return _first_call_difference(rows_python, rows_form, python_kept, form_kept), len(rows_python), len(rows_form)


def compare_readings(key, python_scene, python_calls, form_scene, form_methods):
    """Snapshot after STEPS steps; then, with a stop, the run to it: events and final states (Q6, part 2)."""
    python_taken = _twenty_steps(python_scene)
    form_taken = _twenty_steps(form_scene)
    python_snap = plain(readings.snapshot(python_scene))
    form_snap = plain(readings.snapshot(form_scene))
    if python_snap != form_snap:
        first = next(iter(differences(python_snap, form_snap)), ("", None, None))
        return {"snapshot_path": first[0], "python": repr(first[1])[:200], "form": repr(first[2])[:200],
                "steps": [python_taken, form_taken]}
    if not _has_stop(form_methods):
        return {}
    python_stopped = python_scene.run()
    form_stopped = form_scene.run()
    if python_stopped != form_stopped:
        return {"stop": "reached on one side only", "python": python_stopped, "form": form_stopped}
    python_events, form_events = _events(python_scene), _events(form_scene)
    if python_events != form_events:
        index = next((i for i, (a, b) in enumerate(zip(python_events, form_events)) if a != b),
                     min(len(python_events), len(form_events)))
        return {"event": index, "events": [len(python_events), len(form_events)]}
    python_final, form_final = _final(python_scene), _final(form_scene)
    if python_final != form_final:
        index = next((i for i, (a, b) in enumerate(zip(python_final, form_final)) if a != b), 0)
        return {"final_body": index}
    return {}


def _agree(a, b):
    """Two readings agree within their ranges: a quantity's, or a vector's on every axis (A0.9)."""
    from mathematics.core.quantity import agrees
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)):
        return len(a) == len(b) and all(_agree(p, q) for p, q in zip(a, b))
    if hasattr(a, "components") and hasattr(b, "components"):
        return len(a.components) == len(b.components) and all(agrees(p, q) for p, q in zip(a.components, b.components))
    if hasattr(a, "components") or hasattr(b, "components"):
        return False
    return bool(agrees(a, b))


def _states_agree(python_scene, form_scene):
    """The first body whose place or velocity disagrees beyond the ranges, or None."""
    pairs = zip((b for b in python_scene.objects() if not b.static), (b for b in form_scene.objects() if not b.static))
    for index, (p, f) in enumerate(pairs):
        rp, rf = readings.reading_of(python_scene, p.id), readings.reading_of(form_scene, f.id)
        if not (_agree(rp.x, rf.x) and _agree(rp.v, rf.v)):
            return {"body": index, "python": f"{rp.x}, {rp.v}", "form": f"{rf.x}, {rf.v}"}
    return None


def compare_readings_within(python_scene, form_scene, form_methods, step):
    """The runs compared within their ranges (the action's cutover, docs/lab/language_cutover.md): every body's place
    and velocity after STEPS steps, then with a stop: the stop on both sides, each watch's event in a window of one
    step that overlaps the other's, the bodies' states there and at the stop within their ranges."""
    _twenty_steps(python_scene)
    _twenty_steps(form_scene)
    bad = _states_agree(python_scene, form_scene)
    if bad:
        return {"after_steps": STEPS, **bad}
    if SHORT or not _has_stop(form_methods):  # --short: the calls and 20 steps alone
        return {}
    python_stopped, form_stopped = python_scene.run(), form_scene.run()
    if python_stopped != form_stopped:
        return {"stop": "reached on one side only", "python": python_stopped, "form": form_stopped}
    python_events, form_events = python_scene.occurrences(), form_scene.occurrences()
    if len(python_events) != len(form_events):
        return {"events": [len(python_events), len(form_events)]}
    for index, (p, f) in enumerate(zip(python_events, form_events)):
        a, b = p.noticed, f.noticed
        if a.upper < b.lower - step.upper or b.upper < a.lower - step.upper:  # windows (t - dt, t] apart
            return {"event": index, "python": str(a), "form": str(b)}
        for key in p.states:
            if key in f.states and not _agree(p.states[key], f.states[key]):
                return {"event": index, "state": key, "python": str(p.states[key]), "form": str(f.states[key])}
    bad = _states_agree(python_scene, form_scene)
    return {"final": True, **bad} if bad else {}


# ---- the verdict of one preset --------------------------------------------------------------------------------


def compare_evidence(preset, python_scene, form_scene, path):
    """The evidence rows of the preset's own evidence function on its scene against the program's evidence lines (or
    the kept function) on the program's scene, after both runs, as the readings give them (readings.evidence), each
    row as JSON (B40b, M12). {} where they agree."""
    from simulation.presets.preset import Preset

    try:
        made = Preset.from_program(path)
    except Exception as failure:  # noqa: BLE001
        return {"evidence": f"the program does not make a preset: {type(failure).__name__}: {str(failure)[:160]}"}
    try:
        old = plain(readings.evidence(python_scene, preset))
        new = plain(readings.evidence(form_scene, made))
    except Exception as failure:  # noqa: BLE001
        return {"evidence": f"{type(failure).__name__}: {_ADDRESS.sub('', str(failure))[:200]}"}
    if old == new:
        return {}
    first = next(iter(differences(old, new)), ("", None, None))
    return {"evidence": first[0], "python": repr(first[1])[:200], "form": repr(first[2])[:200]}


THROUGH_ACTION = False  # --action: each form is the one the action IR makes (action.through)
SHORT = False  # --short: the calls and 20 steps, no run to the stop and no evidence


def _through_action(form):
    """The form the action IR makes, and a note: the IR's reason where it does not hold the program, or the agreement
    of the Euler-Lagrange accelerations with the Scene's at the start, one per group."""
    made_form, world = action.through(form)
    if isinstance(world, str):
        return form, f"not through the action: {world}"
    made = engine_run.make_calls(made_form)
    if made.failed is not None:
        return made_form, "the action's calls fail"
    rows = action.equations_agree(world, made.scene, made.names)
    bad = [name for name, _a, _b, ok in rows if not ok]
    note = f"action: {len(rows)} groups, Euler-Lagrange agrees" if not bad else f"action: EL DISAGREES for {bad}"
    return made_form, note


def check_preset(preset, text, file):
    """The verdict of one preset against its program's text.

    The runs decide (Q6, coordinator's ruling of 2026-12-01): both sides always run, and the verdict is the runs'.
    The calls are compared too, and their first difference is reported beside the run's verdict in the detail and
    in the record's JSON as `calls`. Verdicts: "equal" (runs and calls agree), "equal (order)" (runs agree, calls
    differ only in order), "equal run, calls differ" (runs agree, calls differ otherwise), "readings differ" (the runs
    differ), with " (order)" when the calls differ only in order.
    """
    if "# not yet:" in text:
        return Verdict(preset.key, str(preset.tier), "partly", "the program holds '# not yet:' lines")
    try:
        form = lower.lower(text, file=file)
    except Exception as failure:  # noqa: BLE001 - a program the lowering refuses
        return Verdict(preset.key, str(preset.tier), "refused", _ADDRESS.sub("", str(failure))[:300])
    note = ""
    if THROUGH_ACTION:
        form, note = _through_action(form)
    verdict = _check_form(preset, form, file)
    if note:
        verdict.detail = f"{note}; {verdict.detail}"
    return verdict


def _check_form(preset, form, file):
    try:
        action.STEP_BY_ACTION = not THROUGH_ACTION  # --action: the preset's side steps by today's closed forms
        try:
            python_made, python_scene = python_side(preset)
        finally:
            action.STEP_BY_ACTION = True
    except Exception as failure:  # noqa: BLE001
        return Verdict(preset.key, str(preset.tier), "preset fails",
                       f"{type(failure).__name__}: {_ADDRESS.sub('', str(failure))[:200]}")
    form_scene, form_made, form_errors = form_side(form)
    if form_errors:
        code = form_errors[0].code
        return Verdict(preset.key, str(preset.tier), "program fails",
                       f"{code} {form_errors[0].message[:200]}")
    if THROUGH_ACTION:  # the action's own choice of step, compared by the runs alone
        form_made = [m for m in form_made if m.method != "step_by_action"]
    difference, n_python, n_form = compare_calls(python_made, form_made)
    order_only = False
    if difference:
        python_kept, python_ctx = _kept(python_made)
        form_kept, form_ctx = _kept(form_made)
        rows_python = _normal(python_kept, python_ctx)
        rows_form = _normal(form_kept, form_ctx)
        order_only = sorted(map(repr, rows_python)) == sorted(map(repr, rows_form))
    if THROUGH_ACTION:  # the action's steps: the runs agree within their ranges
        readings_difference = compare_readings_within(python_scene, form_scene, [call.method for call in form.calls],
                                                      form_scene.step_size)
    else:
        readings_difference = compare_readings(preset.key, python_scene, python_made, form_scene,
                                               [call.method for call in form.calls])
    if not readings_difference and not SHORT:
        readings_difference = compare_evidence(preset, python_scene, form_scene, tier_dir(preset.tier) / file)
    calls ={"first": difference, "order_only": order_only} if difference else {}
    tag = " (order)" if order_only else ""
    if readings_difference:
        detail = json.dumps(readings_difference, default=str)
        if difference:
            detail = f"calls: {difference}; readings: {detail}"
        return Verdict(preset.key, str(preset.tier), f"readings differ{tag}", detail,
                       first={"readings": readings_difference, "calls": calls})
    if not difference:
        return Verdict(preset.key, str(preset.tier), "equal", f"{n_python} calls, {n_form} kept on the form side",
                       first={"calls": calls})
    if order_only:
        return Verdict(preset.key, str(preset.tier), "equal (order)",
                       f"calls differ only in order: first at call {difference.get('call')}",
                       first={"calls": calls})
    return Verdict(preset.key, str(preset.tier), "equal run, calls differ",
                   f"call {difference.get('call')}: {difference}", first={"calls": calls})


def program_text(preset, tier):
    path = tier_dir(tier) / f"{preset.key}.scene"
    if not path.exists():
        return None, path.name
    return path.read_text(encoding="utf-8"), path.name


def run_tier(tier, keys=None):
    selected = [p for p in presets.ALL if str(p.tier) == str(tier) and (not keys or p.key in keys)]
    results = []
    for preset in selected:
        text, file = program_text(preset, tier)
        if text is None:
            results.append(Verdict(preset.key, str(tier), "no program", f"{file} is not in the corpus"))
            continue
        started = time.time()
        try:
            verdict = check_preset(preset, text, file)
        except Exception:  # noqa: BLE001 - a fault of the harness is recorded as the preset's verdict
            verdict = Verdict(preset.key, str(tier), "harness fails", traceback.format_exc(limit=3)[-400:])
        verdict.detail = f"{verdict.detail} [{time.time() - started:.1f} s]"
        results.append(verdict)
        print(f"{verdict.key}\t{verdict.verdict}\t{verdict.detail[:160]}", flush=True)
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tier", required=True, help="the tier whose presets are compared: 0, 1, ...")
    parser.add_argument("--keys", nargs="*", help="only these presets")
    parser.add_argument("--out", help="the log directory")
    parser.add_argument("--action", action="store_true", help="lower each program through the action IR")
    parser.add_argument("--short", action="store_true", help="the calls and 20 steps alone (no run to the stop)")
    args = parser.parse_args(argv)
    global THROUGH_ACTION, SHORT
    THROUGH_ACTION, SHORT = args.action, args.short
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = Path(args.out) if args.out else ROOT / "logs" / f"language_parity_tier{args.tier}_{stamp}"
    out.mkdir(parents=True, exist_ok=True)
    results = run_tier(args.tier, set(args.keys) if args.keys else None)
    with (out / "parity.tsv").open("w", encoding="utf-8") as handle:
        handle.write("key\ttier\tverdict\tdetail\n")
        for r in results:
            handle.write(f"{r.key}\t{r.tier}\t{r.verdict}\t{r.detail}\n")
    (out / "parity.json").write_text(
        json.dumps([r.__dict__ for r in results], indent=1, default=str), encoding="utf-8")
    counts: dict = {}
    for r in results:
        counts[r.verdict] = counts.get(r.verdict, 0) + 1
    print(f"tier {args.tier}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print(f"log: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
