"""Run the worlds of Interlude C, "Solving many contacts at once", and reduce them to the numbers its text quotes.

Two paths, as the worlds are written (intc_worlds.py):

- The cradles and the dominoes have smooth contacts and run through the general path: the compiler forms the
  Lagrangian of each world and emits its step (Stormer-Verlet, or the fourth-order Runge-Kutta rule where the world
  has a dissipation), run here as C on doubles (emitted_runs.py), with no enclosure. Their error is the method's
  truncation, checked by a run at a smaller step or stiffer contact, and the rounding of binary64.
- The stacks and the touching discs have rigid contacts solved by sequential impulses on the reference engine, in
  intervals; their constraint log gives each step's impulses and the largest residual after each pass (A8.8).

    python3 tools/book_figures/intc_runs.py            # every run, into intc_runs.json
    python3 tools/book_figures/intc_runs.py cradles    # one group, merged into the file
"""

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from book_figures import intc_worlds as W  # noqa: E402
from book_figures.emitted_runs import run_float  # noqa: E402

OUT = Path(__file__).with_name("intc_runs.json")
WORLDS = ROOT / "worlds" / "book"
TMP = Path("/tmp/intc_runs")


def variant(name, lets=None, step=None, stop=None, starts=None):
    """The world's program with some of its `let` lines, its step, its stop or its coordinates' starts rewritten,
    written to a scratch file whose path is returned."""
    text = (WORLDS / f"{name}.scene").read_text()
    for key, value in (lets or {}).items():
        text = re.sub(rf"^let {key} = .*$", f"let {key} = {value}", text, flags=re.M)
    if step is not None:
        text = re.sub(r"^step .*$", f"step {step!r} s", text, flags=re.M)
    if stop is not None:
        text = re.sub(r"^stop at .*$", f"stop at {stop!r} s", text, flags=re.M)
    for coordinate, value in (starts or {}).items():
        text = re.sub(rf"(^coordinate {coordinate}\n  start ).*$", rf"\g<1>{value!r} m", text, flags=re.M)
    TMP.mkdir(exist_ok=True)
    path = TMP / f"{name}_{abs(hash((repr(lets), step, stop, repr(starts)))) % 10**8}.scene"
    path.write_text(text)
    return path


def velocities(r):
    """The balls' velocities along the row from the observables, each sample."""
    obs = r["observables"]
    columns = [i for i, o in enumerate(obs) if o.endswith(".v.x")]
    return [[row[i] for i in columns] for row in r["seen"][1:]], r["t"][1:]


# --- the cradles -----------------------------------------------------------------------------------------------------


def cradle_outcome(path, every=100):
    start = time.time()
    r = run_float(path, every=every)
    v, t = velocities(r)
    out = v[-1]
    m = W.BALL
    return {"after": out, "momentum": m * sum(out), "energy": 0.5 * m * sum(x * x for x in out),
            "speed_in": W.SPEED, "momentum_in": m * W.SPEED, "energy_in": 0.5 * m * W.SPEED**2,
            "method": r["method"], "h": r["h"], "seconds": round(time.time() - start, 2)}


def contact_time(stiffness, law):
    """The duration of one head-on blow of two equal balls at W.SPEED: for Hertz's F = K x^(3/2), 2 (x_max/v) times
    the integral of 1/sqrt(1 - y^(5/2)) from 0 to 1 (derived in the text); pi sqrt(m*/k) for a linear spring."""
    m_star = W.BALL / 2
    if law == "linear":
        return math.pi * math.sqrt(m_star / stiffness)
    return 2.0 * HERTZ_INTEGRAL * compression(stiffness, law) / W.SPEED


def _hertz_integral(n=200000):
    """The integral of 1/sqrt(1 - y^(5/2)) over [0, 1], by y = 1 - z^2 (which removes the end's singularity) and the
    midpoint rule: 2 z / sqrt(1 - (1 - z^2)^(5/2)) dz on [0, 1]."""
    total = 0.0
    for k in range(n):
        z = (k + 0.5) / n
        total += 2 * z / math.sqrt(1 - (1 - z * z) ** 2.5)
    return total / n


HERTZ_INTEGRAL = _hertz_integral()


def compression(stiffness, law):
    """The greatest overlap of that blow: (5 m* v^2/(4 K))^(2/5) for Hertz's law, v sqrt(m*/k) for a spring."""
    m_star = W.BALL / 2
    if law == "linear":
        return W.SPEED * math.sqrt(m_star / stiffness)
    return (5 * m_star * W.SPEED**2 / (4 * stiffness)) ** 0.4


def cradles():
    out = {"ball_mass": W.BALL, "speed_in": W.SPEED, "hertz_K": W.HERTZ, "E_star": W.E_STAR, "R_star": W.R_STAR}
    out["hertz"] = cradle_outcome(WORLDS / "NEWTONS_CRADLE_HERTZ.scene")
    out["hertz_stiff"] = cradle_outcome(variant("NEWTONS_CRADLE_HERTZ", {"stiff": f"{W.HERTZ * 100!r} N/m^2"},
                                                step=2.5e-7 / 100**0.4, stop=0.002))
    out["hertz_half_step"] = cradle_outcome(variant("NEWTONS_CRADLE_HERTZ", step=1.25e-7), every=200)
    out["linear"] = cradle_outcome(WORLDS / "NEWTONS_CRADLE_LINEAR.scene")
    out["linear_stiff"] = cradle_outcome(variant("NEWTONS_CRADLE_LINEAR", {"stiff": "10000000.0 N/m"},
                                                 step=2.5e-8, stop=0.0006))
    out["gaps"] = cradle_outcome(WORLDS / "NEWTONS_CRADLE_GAPS.scene")
    out["contact_time"] = {"hertz": contact_time(W.HERTZ, "hertz"), "linear": contact_time(1e5, "linear")}
    out["compression"] = {"hertz": compression(W.HERTZ, "hertz"), "linear": compression(1e5, "linear")}
    # The velocities through the blow, for the figure.
    r = run_float(WORLDS / "NEWTONS_CRADLE_HERTZ.scene", stop=0.0004, every=8)
    v, t = velocities(r)
    out["hertz_series"] = {"t": t, "v": v}
    r = run_float(WORLDS / "NEWTONS_CRADLE_LINEAR.scene", stop=0.006, every=40)
    v, t = velocities(r)
    out["linear_series"] = {"t": t, "v": v}
    # The stiff-contact limit at a fixed gap: Hertz's K from 10^-2 to 10^6 times the steel's, gaps of 2 micrometres.
    sweep = []
    gap = 2e-6
    for factor in (1e-2, 1e-1, 1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6):
        K = W.HERTZ * factor
        h = contact_time(K, "hertz") / 200
        stop = 4 * contact_time(K, "hertz") + 5 * gap / W.SPEED + 6 * contact_time(K, "hertz")
        path = variant("NEWTONS_CRADLE_HERTZ", {"stiff": f"{K!r} N/m^2"}, step=h, stop=stop,
                       starts={f"g{i}": gap for i in range(1, 5)})
        res = cradle_outcome(path, every=max(1, int(stop / h) // 50))
        res.update(factor=factor, gap=gap, compression=compression(K, "hertz"))
        sweep.append(res)
    out["gap_sweep"] = sweep
    # The error against the step: the touching Hertz cradle by Stormer-Verlet from 2 to 0.0625 micro-seconds.
    steps = []
    for h in (2e-6, 1e-6, 5e-7, 2.5e-7, 1.25e-7, 6.25e-8):
        res = cradle_outcome(variant("NEWTONS_CRADLE_HERTZ", step=h, stop=0.002), every=max(1, int(0.002 / h) // 20))
        steps.append({"h": h, "after": res["after"], "energy": res["energy"], "energy_in": res["energy_in"]})
    out["step_sweep"] = steps
    return out


# --- the dominoes ----------------------------------------------------------------------------------------------------


def domino_run(name, every):
    start = time.time()
    r = run_float(WORLDS / f"{name}.scene", every=every)
    n = sum(1 for x in r["names"] if x.startswith("q"))
    t = r["t"]
    hits = []
    for i in range(n):  # the moment each domino first turns through 1 mrad, by linear interpolation
        k = next((k for k, row in enumerate(r["state"]) if row[i] > 1e-3), None)
        if k is None or k == 0:
            hits.append(None)
            continue
        a, b = r["state"][k - 1][i], r["state"][k][i]
        hits.append(t[k - 1] + (1e-3 - a) / (b - a) * (t[k] - t[k - 1]))
    g = W.GM / W.R_EARTH**2
    scale = math.sqrt(g * W.HEIGHT)
    gaps = [(i + 1, hits[i + 1] - hits[i]) for i in range(1, n - 1)]
    speeds = [(i, W.PITCH / d / scale) for i, d in gaps]
    # least squares of t against the place over dominoes 16 to 27, clear of the start and of the row's end (the
    # last domino has none to lean on, and the wave quickens into it): the slope's inverse is the speed
    tail = [hits[i] for i in range(15, n - 3)]
    xs = [W.PITCH * i for i in range(15, n - 3)]
    mx, mt = sum(xs) / len(xs), sum(tail) / len(tail)
    slope = sum((x - mx) * (y - mt) for x, y in zip(xs, tail)) / sum((x - mx) ** 2 for x in xs)
    every_k = max(1, len(t) // 400)
    return {"hits": hits, "speeds": speeds, "asymptotic": 1.0 / slope / scale, "asymptotic_m_s": 1.0 / slope,
            "g": g, "scale": scale, "final": r["state"][-1][:n], "method": r["method"], "h": r["h"],
            "series": {"t": t[::every_k], "angles": [row[:n] for row in r["state"][::every_k]]},
            "seconds": round(time.time() - start, 1)}


def dominoes():
    out = {"height": W.HEIGHT, "thick": W.THICK, "gap": W.GAP, "pitch": W.PITCH, "mass": W.DOMINO,
           "van_leeuwen": {"frictionless": 1.67865, "mu_0.1": 1.44771, "mu_0.2": 1.27272, "mu_0.3": 1.13420}}
    out["DOMINO_ROW"] = domino_run("DOMINO_ROW", 5)
    out["DOMINO_ROW_STIFF"] = domino_run("DOMINO_ROW_STIFF", 20)
    out["DOMINO_ROW_FRICTION"] = domino_run("DOMINO_ROW_FRICTION", 5)
    return out


# --- the rigid contacts ----------------------------------------------------------------------------------------------


def build(name):
    from simulation.language.analysis import run as language_run

    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    if not built.ok:
        raise ValueError(f"{name}: {built.errors[0]}")
    return built.scene


def stack(name, steps):
    scene = build(name)
    start = time.time()
    stopped = None
    try:
        scene.run()
    except Exception as error:  # a run whose ranges can no longer place the outlines stops (A7.19)
        stopped = f"{type(error).__name__}: {str(error)[:300]}"
    log = scene.constraint_log()
    boxes = sorted((o for o in scene.objects() if o.name.startswith("Box")), key=lambda o: int(o.name[4:]))
    top = scene.trace(boxes[-1].id)
    times, vy = list(top.time), list(top.column("v", 1))
    picked = {}
    for step in steps:
        if step <= len(log):
            island = log[step - 1]
            picked[step] = {"normals": [r["impulse"].value for r in island.rows if r["kind"] == "normal"],
                            "residuals": list(island.passes)}
    return {"steps": picked, "top_vy": {"t": times[::max(1, len(times) // 400)],
                                        "v": vy[::max(1, len(vy) // 400)]},
            "count": len(boxes), "logged": len(log), "stopped": stopped, "seconds": round(time.time() - start, 1)}


def rigid():
    out = {}
    out["STACK_THREE_FROM_NOTHING"] = stack("STACK_THREE_FROM_NOTHING", [1, 2, 3, 10, 50, 100, 200])
    out["STACK_THREE_REMEMBERED"] = stack("STACK_THREE_REMEMBERED", [1, 2, 3, 10, 100, 1000])
    out["STACK_TEN_REMEMBERED"] = stack("STACK_TEN_REMEMBERED", [1, 2, 3, 10, 30, 100])
    out["STACK_TEN_FROM_NOTHING"] = stack("STACK_TEN_FROM_NOTHING", [1, 10, 30])
    scene = build("CRADLE_RIGID_TOUCHING")
    scene.run()
    out["CRADLE_RIGID_TOUCHING"] = {o.name: [o.particle.v.components[0].value, o.particle.v.components[0].radius]
                                    for o in scene.objects()}
    scene = build("DOMINO_ROW_RIGID")
    try:
        scene.run()
        out["DOMINO_ROW_RIGID"] = {"stopped": None}
    except Exception as error:
        out["DOMINO_ROW_RIGID"] = {"stopped": f"{type(error).__name__}: {str(error)[:300]}",
                                   "at": scene.time.value}
    return out


GROUPS = {"cradles": cradles, "dominoes": dominoes, "rigid": rigid}


def main(names):
    found = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names or list(GROUPS):
        start = time.time()
        found[name] = GROUPS[name]()
        print(name, round(time.time() - start, 1), "s")
        OUT.write_text(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
