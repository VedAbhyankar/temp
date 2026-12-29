"""Run the worlds of Chapters 7 and 8 and reduce their runs to the figures the chapters quote.

Each world in `worlds/book/` is written from its laws (bodies, potentials, constraints, a dissipation function); the
general solver forms its Lagrangian and steps it. This script runs each world on the reference engine, reads the
trajectory of its action system, and writes the reductions, with the closed forms and the historical figures beside
them as checks, to `tools/book_figures/part1_motion_runs.json`, which the figures of `part1_motion.py` read.

    python3 tools/book_figures/part1_motion_runs.py            # every world (about half an hour)
    python3 tools/book_figures/part1_motion_runs.py HUYGENS_BOAT  # one world, merged into the file
    python3 tools/book_figures/part1_motion_runs.py --saved DIR   # reduce runs saved as DIR/NAME.json
"""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.gravitation import units  # noqa: E402
from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part1_motion_runs.json")
WORLDS = ROOT / "worlds" / "book"
GM = units.EARTH_GM.value
R_EARTH = units.EARTH_RADIUS.value
PARIS_FOOT = 0.32484  # m; the pied du roi, 1 toise = 6 ft = 1.949036 m
PARIS_LINE = PARIS_FOOT / 144


SAVED = None  # a folder of runs saved earlier, NAME.json each, reused on --saved DIR


def run(name, method=None):
    """The trajectory of the world's one action system (its rows q, p and H at every step)."""
    if SAVED and (SAVED / f"{name}.json").exists():
        saved = json.loads((SAVED / f"{name}.json").read_text())
        trajectory = next(iter(saved["systems"].values()))
        trajectory["seconds"] = saved["seconds"]
        trajectory["method"] = "rk4" if saved["method"] == "rk4" else "implicit midpoint (default)"
        return trajectory
    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    scene = built.scene
    if method:
        for system in scene._lagrangian.records:
            scene.set_system_integrator(system, method, None)
    start = time.time()
    scene.run()
    systems = list(scene._lagrangian.records)
    trajectory = scene._lagrangian.trajectory(systems[0])
    trajectory["seconds"] = time.time() - start
    trajectory["method"] = method or "implicit midpoint (default)"
    return trajectory


def masses(trajectory):
    parameters = trajectory["parameters"]
    return [parameters[f"m{i}"] for i in range(len([k for k in parameters if k[0] == "m" and k[1:].isdigit()]))]


def velocities(trajectory, row):
    """Velocity of each free Cartesian coordinate (p = m v), body by body, axis by axis."""
    names, ms = trajectory["names"], masses(trajectory)
    bodies = []
    for name in names:
        body = name.split(".")[0]
        if body not in bodies:
            bodies.append(body)
    out = {}
    for i, name in enumerate(names):
        out[name] = trajectory["p"][row][i] / ms[bodies.index(name.split(".")[0])]
    return out


def crossings(times, values, level=0.0):
    out = []
    for i in range(1, len(times)):
        a, b = values[i - 1] - level, values[i] - level
        if a != 0.0 and (a * b < 0 or b == 0.0):
            out.append(times[i - 1] + (times[i] - times[i - 1]) * a / (a - b))
    return out


def energy_drift(trajectory):
    h = trajectory["hamiltonian"]
    return {"start": h[0], "end": h[-1], "largest_departure": max(abs(x - h[0]) for x in h)}


def thin(times, series, every):
    return {"t": times[::every], **{k: v[::every] for k, v in series.items()}}


# --- Chapter 7 ----------------------------------------------------------------------------------------------

DESCARTES = [  # mC, uC, mB, uB, Descartes's vC, vB (art. 46-52); C on the left, B on the right
    (1.0, 2.0, 1.0, -2.0, -2.0, 2.0),
    (1.0, 2.0, 1.1, -2.0, -2.0, -2.0),
    (1.0, 4.0, 1.0, -6.0, -5.0, -5.0),
    (1.1, 0.0, 1.0, -4.0, 0.0, 4.0),
    (1.0, 0.0, 2.0, -3.0, -2.0, -2.0),
    (1.0, 0.0, 1.0, -4.0, -1.0, 3.0),
    (2.0, -2.0, 1.0, -5.0, -3.0, -3.0),
]


def elastic(m1, u1, m2, u2):
    """Huygens's rule: the speed of the centre of gravity kept, each speed relative to it reversed."""
    centre = (m1 * u1 + m2 * u2) / (m1 + m2)
    return 2 * centre - u1, 2 * centre - u2


def descartes_rules():
    tr = run("DESCARTES_RULES_BY_CONTACT")
    after = velocities(tr, -1)
    rules = []
    for n, (mc, uc, mb, ub, dc, db) in enumerate(DESCARTES, start=1):
        vc, vb = after[f"C{n}.x"], after[f"B{n}.x"]
        hc, hb = elastic(mc, uc, mb, ub)
        rules.append({
            "rule": n, "mC": mc, "uC": uc, "mB": mb, "uB": ub,
            "run": [vc, vb], "descartes": [dc, db], "huygens": [hc, hb],
            "momentum": [mc * uc + mb * ub, mc * vc + mb * vb],
            "vis_viva": [mc * uc ** 2 + mb * ub ** 2, mc * vc ** 2 + mb * vb ** 2],
            "descartes_quantity": [mc * abs(uc) + mb * abs(ub), mc * abs(dc) + mb * abs(db)],
            "descartes_momentum": mc * dc + mb * db,
            "descartes_vis_viva": mc * dc ** 2 + mb * db ** 2,
        })
    return {"rules": rules, "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"]}


def wallis():
    tr = run("WALLIS_SOFT_BODIES")
    out = two_body_from(tr, ["P.x", "Q.x"])
    ms = masses(tr)
    out["kinetic"] = [0.5 * ms[0] * out["before"]["P.x"] ** 2 + 0.5 * ms[1] * out["before"]["Q.x"] ** 2,
                      0.5 * ms[0] * out["after"]["P.x"] ** 2 + 0.5 * ms[1] * out["after"]["Q.x"] ** 2]
    out["closed_form"] = (ms[0] * 3.0) / (ms[0] + ms[1])
    return out


def two_body_from(tr, pairs):
    before, after = velocities(tr, 0), velocities(tr, -1)
    every = max(1, len(tr["times"]) // 400)
    series = {k: [velocities_row(tr, row, k) for row in range(len(tr["times"]))] for k in pairs}
    return {
        "before": {k: before[k] for k in pairs}, "after": {k: after[k] for k in pairs},
        "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"],
        "series": thin(tr["times"], series, every),
    }


def velocities_row(tr, row, key):
    return velocities(tr, row)[key]


def chapter7(selected):
    out = {}
    if not selected or "DESCARTES_RULES_BY_CONTACT" in selected:
        out["DESCARTES_RULES_BY_CONTACT"] = descartes_rules()
    for name, keys in [
        ("HUYGENS_INVERSE_SPEEDS", ["Heavy.x", "Light.x"]),
        ("HUYGENS_BOAT", ["BoatE.x", "BoatF.x", "ShoreE.x", "ShoreF.x"]),
        ("HUYGENS_INTERPOSED", ["StrikerAlone.x", "LargeAlone.x", "Striker.x", "Middle.x", "Large.x"]),
    ]:
        if not selected or name in selected:
            out[name] = two_body_from(run(name), keys)
    if not selected or "WALLIS_SOFT_BODIES" in selected:
        out["WALLIS_SOFT_BODIES"] = wallis()
    return out


# --- Chapter 8 ----------------------------------------------------------------------------------------------


def g_at(height):
    return GM / (R_EARTH + height) ** 2


def elliptic_k(k):
    """The complete elliptic integral of the first kind, by the arithmetic-geometric mean."""
    a, b = 1.0, math.sqrt(1 - k * k)
    for _ in range(40):  # the mean converges quadratically; 40 rounds reach the last bit
        a, b = (a + b) / 2, math.sqrt(a * b)
    return math.pi / (2 * a)


def cycloid_and_circle():
    tr = run("CYCLOID_AND_CIRCLE", "rk4")
    length = 0.99369
    names = tr["names"]
    times = tr["times"]
    rows = {}
    for i, name in enumerate(names):
        values = [q[i] for q in tr["q"]]
        cross = crossings(times, values)
        start = values[0]
        if name.startswith("p"):
            height = 1.0  # the cycloid's vertex, m
            closed = math.pi / 2 * math.sqrt(length / g_at(height))
            release = math.degrees(start) / 2
        else:
            height = 2.0 - length
            release = math.degrees(start)
            closed = elliptic_k(math.sin(start / 2)) * math.sqrt(length / g_at(height))
        rows[name] = {
            "release_deg": release, "first_bottom": cross[0],
            "half_periods": [b - a for a, b in zip(cross, cross[1:])],
            "closed_form": closed, "g": g_at(height),
            "small_swing": math.pi / 2 * math.sqrt(length / g_at(height)),
        }
    every = max(1, len(times) // 600)
    series = {name: [q[i] for q in tr["q"]] for i, name in enumerate(names)}
    return {"rows": rows, "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"],
            "series": thin(times, series, every)}


def theorem_v():
    tr = run("HUYGENS_THEOREM_V", "rk4")
    names, times = tr["names"], tr["times"]
    col = {n: i for i, n in enumerate(names)}
    hanging, whirling = [], []
    for q in tr["q"]:
        hanging.append(2.0 - q[col["Hanging.y"]] - 0.5)
        whirling.append(math.hypot(q[col["across"]], q[col["along"]]) - 0.5)
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731
    k, rest, g = 1e4, 0.5, g_at(1.5)
    speed = math.sqrt(g * (rest + g / k))
    return {
        "hanging": {"mean": mean(hanging), "low": min(hanging), "high": max(hanging)},
        "whirling": {"mean": mean(whirling), "low": min(whirling), "high": max(whirling)},
        "closed_form": 1.0 * g / k, "g": g, "speed": speed,
        "turns": times[-1] * speed / (2 * math.pi * (rest + g / k)),
        "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"],
    }


def seconds_pendulum(name):
    tr = run(name, "rk4")
    times = tr["times"]
    xs = [q[tr["names"].index("x")] for q in tr["q"]]
    zs = [q[tr["names"].index("z")] for q in tr["q"]]
    cross = crossings(times, xs)
    half = (cross[-1] - cross[0]) / (len(cross) - 1)
    length = 0.99369
    amplitude = 0.02 / length
    small = half / (1 + amplitude ** 2 / 16)
    return {
        "half_period": half, "half_periods": [b - a for a, b in zip(cross, cross[1:])],
        "seconds_length": length / half ** 2, "seconds_length_small_swing": length / small ** 2,
        "z_range": [min(zs), max(zs)], "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"],
    }


def somigliana(latitude_deg):
    """Normal gravity on the GRS 80 ellipsoid (Moritz 2000), m/s^2."""
    s2 = math.sin(math.radians(latitude_deg)) ** 2
    return 9.7803267715 * (1 + 0.001931851353 * s2) / math.sqrt(1 - 0.0066943800229 * s2)


def chapter8(selected):
    out = {}
    if not selected or "CYCLOID_AND_CIRCLE" in selected:
        out["CYCLOID_AND_CIRCLE"] = cycloid_and_circle()
    if not selected or "HUYGENS_THEOREM_V" in selected:
        out["HUYGENS_THEOREM_V"] = theorem_v()
    pendulums = [f"SECONDS_PENDULUM_{p}_{m}" for p in ("PARIS", "CAYENNE") for m in ("OBLATE", "SPHERE")]
    for name in pendulums:
        if not selected or name in selected:
            out[name] = seconds_pendulum(name)
    return out


def richer(data):
    """Paris less Cayenne, in Paris lines, from the runs and from normal gravity."""
    rows = {}
    for model in ("OBLATE", "SPHERE"):
        paris = data.get(f"SECONDS_PENDULUM_PARIS_{model}")
        cayenne = data.get(f"SECONDS_PENDULUM_CAYENNE_{model}")
        if paris and cayenne:
            d = paris["seconds_length_small_swing"] - cayenne["seconds_length_small_swing"]
            rows[model] = {"metres": d, "lines": d / PARIS_LINE}
    g_paris, g_cayenne = somigliana(48.8364), somigliana(4.9372)
    d = (g_paris - g_cayenne) / math.pi ** 2
    rows["SOMIGLIANA"] = {"g_paris": g_paris, "g_cayenne": g_cayenne, "metres": d, "lines": d / PARIS_LINE,
                          "paris_length": g_paris / math.pi ** 2, "cayenne_length": g_cayenne / math.pi ** 2}
    rows["RICHER"] = {"lines": 1.25, "least_count_lines": 0.25}
    rows["paris_line_m"] = PARIS_LINE
    return rows


def main(argv):
    global SAVED
    if "--saved" in argv:
        i = argv.index("--saved")
        SAVED = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    selected = set(argv)
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data.update(chapter7(selected))
    data.update(chapter8(selected))
    data["RICHER"] = richer(data)
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
