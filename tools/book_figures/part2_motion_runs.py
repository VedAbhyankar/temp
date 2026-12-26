"""Run the worlds of Chapter 12 and Interlude B and reduce their runs to the figures the text quotes.

Each world in `worlds/book/` is written from its laws (bodies, the planet's pull, a Rayleigh function for the air);
the general solver forms its Lagrangian and steps it. This script runs each world on the reference engine, reads the
trajectory of its action system, and writes the reductions, with the closed forms beside them as checks, to
`tools/book_figures/part2_motion_runs.json`, which the figures of `part2_motion.py` and `intb_steps.py` read.

    python3 tools/book_figures/part2_motion_runs.py                     # every world
    python3 tools/book_figures/part2_motion_runs.py PROJECTILE_WITH_DRAG  # one, merged into the file

A step or a rule that the language cannot yet say for an action world (the rule is chosen by the solver: RK4 where
the world has a dissipation, the implicit midpoint rule otherwise) is set here, per system, before the run:
`Scene.set_system_integrator` and the program's own `step` line, rewritten. Each entry records what was set.
"""

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.gravitation import units  # noqa: E402
from simulation.language import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_motion_runs.json")
WORLDS = ROOT / "worlds" / "book"
GM = units.EARTH_GM.value
R_EARTH = units.EARTH_RADIUS.value

# The ball of PROJECTILE_WITH_DRAG and EULER_STEP_HALVING, as the programs write it.
RHO, CD, RADIUS, MASS = 1.204, 0.47, 0.009525, 0.0410
K_DRAG = 0.5 * RHO * CD * math.pi * RADIUS**2
V0 = 100.0


def run(name, step=None, method=None, stop=None, watches=True):
    """The trajectory of the world's one action system, with the step and the rule as given. `watches=False` drops
    the program's watches: their windows of Richardson are built for the solver's own rules, and the landing is read
    from the trajectory here."""
    path = WORLDS / f"{name}.scene"
    text = path.read_text()
    if step is not None:
        text = re.sub(r"^step .*$", f"step {step!r} s", text, count=1, flags=re.M)
    if stop is not None:
        text = re.sub(r"^stop at .*$", f"stop at {stop!r} s", text, count=1, flags=re.M)
    if not watches:
        text = re.sub(r"^watch .*$\n", "", text, flags=re.M)
    built = language_run.build(text, file=str(path), folder=path.parent)
    scene = built.scene
    systems = list(scene._lagrangian.records)
    if method:
        for system in systems:
            scene.set_system_integrator(system, method, None)
    start = time.time()
    scene.run()
    trajectory = scene._lagrangian.trajectory(systems[0])
    trajectory["seconds"] = time.time() - start
    trajectory["method"] = method or "the solver's choice"
    trajectory["step"] = step
    return trajectory


def masses(tr):
    p = tr["parameters"]
    return [p[f"m{i}"] for i in range(len([k for k in p if k[0] == "m" and k[1:].isdigit()]))]


def column(tr, name, kind="q"):
    i = tr["names"].index(name)
    if kind == "q":
        return [row[i] for row in tr["q"]]
    body = name.split(".")[0]
    bodies = []
    for n in tr["names"]:
        if n.split(".")[0] not in bodies:
            bodies.append(n.split(".")[0])
    m = masses(tr)[bodies.index(body)]
    return [row[i] / m for row in tr["p"]]


def hermite_crossing(t, y, vy, x, vx, level=0.0):
    """The first downward crossing of y = level after the start, by the cubic through the two states that bracket
    it (places and velocities); returns (t, x) there."""
    for i in range(1, len(t)):
        if y[i - 1] > level >= y[i] and vy[i] < 0:
            h = t[i] - t[i - 1]
            lo, hi = 0.0, 1.0
            for _ in range(80):
                s = (lo + hi) / 2
                if _cubic(s, h, y[i - 1], vy[i - 1], y[i], vy[i]) > level:
                    lo = s
                else:
                    hi = s
            s = (lo + hi) / 2
            return t[i - 1] + s * h, _cubic(s, h, x[i - 1], vx[i - 1], x[i], vx[i])
    return None


def _cubic(s, h, p0, m0, p1, m1):
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * p0 + h10 * h * m0 + h01 * p1 + h11 * h * m1


def thin(values, every):
    return values[::every]


def g_at(height):
    return GM / (R_EARTH + height) ** 2


# --- Chapter 12 -----------------------------------------------------------------------------------------------


def projectile_with_drag():
    tr = run("PROJECTILE_WITH_DRAG")
    t = tr["times"]
    out = {"method": "rk4 (the solver's choice for a world with a dissipation)", "step": 0.01,
           "seconds": round(tr["seconds"], 1)}  # fmt: skip
    paths = {}
    for body in ("Ball", "Vacuum", "Dropped"):
        x, y = column(tr, f"{body}.x"), column(tr, f"{body}.y")
        vx, vy = column(tr, f"{body}.x", "v"), column(tr, f"{body}.y", "v")
        landing = hermite_crossing(t, y, vy, x, vx)
        top = max(range(len(y)), key=lambda i: y[i])
        speeds = [math.hypot(a, b) for a, b in zip(vx, vy)]
        end = len(t) if landing is None else next(i for i in range(1, len(t)) if t[i] >= landing[0]) + 1
        every = max(1, end // 300)
        paths[body] = {"t": thin(t[:end], every), "x": thin(x[:end], every), "y": thin(y[:end], every),
                       "speed": thin(speeds[:end], every)}  # fmt: skip
        out[body] = {"landing_time": landing[0], "landing_x": landing[1], "top_height": y[top], "top_time": t[top],
                     "top_x": x[top], "speed_at_landing": None}  # fmt: skip
        i = end - 1
        out[body]["speed_at_landing"] = speeds[i]
        out[body]["least_speed"] = min(speeds[:end])
    out["paths"] = paths
    # Checks beside the run.
    g0 = g_at(0.0)
    out["k_drag"] = K_DRAG
    out["g_ground"] = g0
    out["g_300"] = g_at(300.0)
    out["vacuum_range_uniform_g"] = V0**2 / g0  # sin 90 degrees
    out["vacuum_time_uniform_g"] = 2 * V0 * math.sin(math.pi / 4) / g0
    out["vacuum_height_uniform_g"] = (V0 * math.sin(math.pi / 4)) ** 2 / (2 * g0)
    # The ball thrown down at 1 m/s from 300 m: v_T tanh, with g taken at the top and at the ground.
    bracket = []
    for g in (g_at(300.0), g0):
        vt = math.sqrt(MASS * g / K_DRAG)
        phi = math.atanh(1.0 / vt)
        # 300 = (vt^2/g) ln(cosh(g t / vt + phi) / cosh phi)
        u = math.acosh(math.cosh(phi) * math.exp(300.0 * g / vt**2))
        bracket.append({"g": g, "terminal": vt, "time": (u - phi) * vt / g})
    out["dropped_closed_form"] = bracket
    return out


def euler_step_halving():
    out = {"steps": [0.04, 0.02, 0.01], "rows": []}
    ref = run("EULER_STEP_HALVING", step=0.001, method="rk4", watches=False)
    rows = []
    for tr, label in [(ref, "rk4 0.001")] + [(run("EULER_STEP_HALVING", step=h, method="forward-euler", watches=False), f"euler {h}")
                                            for h in out["steps"]]:  # fmt: skip
        t = tr["times"]
        x, y = column(tr, "Ball.x"), column(tr, "Ball.y")
        vx, vy = column(tr, "Ball.x", "v"), column(tr, "Ball.y", "v")
        land = hermite_crossing(t, y, vy, x, vx)
        every = max(1, len(t) // 300)
        rows.append({"label": label, "step": tr["step"], "method": tr["method"], "landing_time": land[0],
                     "landing_x": land[1], "seconds": round(tr["seconds"], 1),
                     "path": {"x": thin(x, every), "y": thin(y, every)}})  # fmt: skip
    out["rows"] = rows
    r = [row["landing_x"] for row in rows]
    out["errors"] = [r[i] - r[0] for i in (1, 2, 3)]
    out["differences"] = [r[1] - r[2], r[2] - r[3]]
    out["order"] = math.log2(out["differences"][0] / out["differences"][1])
    out["richardson"] = 2 * r[3] - r[2]
    out["richardson_error"] = out["richardson"] - r[0]
    return out


# Newton's air globes from St Paul's (Principia II, Prop. 40, Scholium, Exper. 13), as the dataset holds them.
GRAIN, INCH, FOOT = 0.00006479891, 0.0254, 0.3048
GLOBES = [(510, 5.1, 8.5, 8.2, 226 + 11 / 12), (642, 5.2, 8.0, 7.7, 230 + 9 / 12), (599, 5.1, 8.0, 7.7, 227 + 10 / 12),
          (515, 5.0, 8.25, 7.95, 224 + 5 / 12), (483, 5.0, 8.5, 8.2, 225 + 5 / 12), (641, 5.2, 8.0, 7.7, 230 + 7 / 12)]
LATE = 0.01  # s: the world starts each globe 0.01 s after its release (|v|^3 has no derivative the compiler can take at 0)


def st_pauls_air_globes():
    """Each globe's time to the floor, and the space it falls in Newton's corrected time, against Newton's theory."""
    tr = run("ST_PAULS_AIR_GLOBES", watches=False)
    t = [time_ + LATE for time_ in tr["times"]]
    air = 1000.0 / 860
    height = 220 * FOOT
    g = g_at(height / 2)
    rows = []
    for i, (w, d, seen, corrected, newton_space) in enumerate(GLOBES, start=1):
        x, y = column(tr, f"G{i}.x"), column(tr, f"G{i}.y")
        vx, vy = column(tr, f"G{i}.x", "v"), column(tr, f"G{i}.y", "v")
        floor = hermite_crossing(t, y, vy, x, vx)[0]
        k = next(j for j in range(1, len(t)) if t[j] >= corrected)
        h = t[k] - t[k - 1]
        y_then = _cubic((corrected - t[k - 1]) / h, h, y[k - 1], vy[k - 1], y[k], vy[k])
        # the closed form: m dv/dt = W g - k v^2, m = W + air V, from rest, g at half the height
        weight, volume = w * GRAIN, math.pi / 6 * (d * INCH) ** 3
        k_air = 0.5 * 0.5 * air * math.pi / 4 * (d * INCH) ** 2
        vt = math.sqrt(weight * g / k_air)
        ge = g * weight / (weight + air * volume)
        closed = vt / ge * math.acosh(math.exp(height * ge / vt**2))
        rows.append({"globe": i, "grains": w, "inches": d, "observed": seen, "corrected": corrected,
                     "floor": floor, "closed_form": closed, "terminal": vt,
                     "fall_in_corrected_ft": (height - y_then) / FOOT, "newton_space_ft": newton_space})
    return {"rows": rows, "step": tr["step"], "g_half": g, "seconds": round(tr["seconds"], 1),
            "method": tr["method"]}


WORKS = {"PROJECTILE_WITH_DRAG": projectile_with_drag, "EULER_STEP_HALVING": euler_step_halving,
         "ST_PAULS_AIR_GLOBES": st_pauls_air_globes}


# --- Interlude B ----------------------------------------------------------------------------------------------

METHODS = ["forward-euler", "stormer-verlet", "implicit-midpoint", "rk4"]
TWO_PI = 2 * math.pi


def kepler_step_sweep():
    """One orbit at N steps an orbit, for each rule: the miss of the start after one period, and the energy's change;
    and ten orbits at 100 steps an orbit, the energy along them."""
    out = {"methods": METHODS, "N": [25, 50, 100, 200, 400, 800], "rows": {}, "energy": {}}
    for method in METHODS:
        rows = []
        for n in out["N"]:
            tr = run("KEPLER_STEP_SWEEP", step=TWO_PI / n, method=method, watches=False)
            x, y = column(tr, "Planet.x"), column(tr, "Planet.y")
            vx, vy = column(tr, "Planet.x", "v"), column(tr, "Planet.y", "v")
            rows.append({"N": n, "h": TWO_PI / n, "steps": len(tr["times"]) - 1, "t_end": tr["times"][-1],
                         "x": x[-1], "y": y[-1], "vx": vx[-1], "vy": vy[-1],
                         "miss": math.hypot(x[-1] - 0.5, y[-1]), "energy_end": tr["hamiltonian"][-1],
                         "energy_change": tr["hamiltonian"][-1] - tr["hamiltonian"][0],
                         "seconds": round(tr["seconds"], 2)})  # fmt: skip
        out["rows"][method] = rows
        for n in (100,):
            tr = run("KEPLER_STEP_SWEEP", step=TWO_PI / n, method=method, stop=10 * TWO_PI, watches=False)
            h = tr["hamiltonian"]
            every = max(1, len(h) // 500)
            x, y = column(tr, "Planet.x"), column(tr, "Planet.y")
            out["energy"][f"{method} {n}"] = {"t": thin(tr["times"], every), "E": thin(h, every),
                                              "r_max": max(math.hypot(a, b) for a, b in zip(x, y)),
                                              "x": thin(x, every), "y": thin(y, every)}  # fmt: skip
    # Euler's method needs far more steps before its error follows its order: more steps for it alone.
    for n in (1600, 3200, 6400, 12800):
        tr = run("KEPLER_STEP_SWEEP", step=TWO_PI / n, method="forward-euler", watches=False)
        x, y = column(tr, "Planet.x"), column(tr, "Planet.y")
        out["rows"]["forward-euler"].append({"N": n, "h": TWO_PI / n, "steps": len(tr["times"]) - 1,
                                             "t_end": tr["times"][-1], "x": x[-1], "y": y[-1],
                                             "miss": math.hypot(x[-1] - 0.5, y[-1]),
                                             "energy_end": tr["hamiltonian"][-1],
                                             "energy_change": tr["hamiltonian"][-1] - tr["hamiltonian"][0],
                                             "seconds": round(tr["seconds"], 2)})  # fmt: skip
    # A hundred orbits at 50 steps an orbit: the drift of RK4 against the bounded error of the symplectic rules.
    out["long"] = {}
    for method in ("stormer-verlet", "implicit-midpoint", "rk4"):
        tr = run("KEPLER_STEP_SWEEP", step=TWO_PI / 50, method=method, stop=100 * TWO_PI, watches=False)
        h = tr["hamiltonian"]
        every = max(1, len(h) // 1000)
        out["long"][method] = {"t": thin(tr["times"], every), "E": thin(h, every), "E_end": h[-1],
                               "E_min": min(h), "E_max": max(h)}  # fmt: skip
    return out


def spring_stability():
    """The oscillator at omega h from 0.5 to 3, each rule: the size sqrt(x^2 + v^2) (omega = 1) after each step."""
    out = {"methods": METHODS, "omega_h": [0.5, 1.0, 1.9, 1.99, 2.01, 2.1, 2.8, 2.9], "rows": {}}
    for method in METHODS:
        rows = []
        for wh in out["omega_h"]:
            n = 40
            try:
                tr = run("SPRING_STABILITY", step=wh, method=method, stop=n * wh, watches=False)
            except Exception as error:  # a rule that cannot take the step: recorded, not hidden
                rows.append({"omega_h": wh, "refused": str(error)[:200]})
                continue
            x, y = column(tr, "Bob.x"), column(tr, "Bob.y")
            vx, vy = column(tr, "Bob.x", "v"), column(tr, "Bob.y", "v")
            size = [math.sqrt(a * a + b * b + c * c + d * d) for a, b, c, d in zip(x, y, vx, vy)]
            k = len(size) - 1
            rows.append({"omega_h": wh, "steps": k, "size": size, "factor": (size[-1] / size[0]) ** (1 / k),
                         "largest": max(size)})  # fmt: skip
        out["rows"][method] = rows
    return out


WORKS["KEPLER_STEP_SWEEP"] = kepler_step_sweep
WORKS["SPRING_STABILITY"] = spring_stability


def main(names):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names or list(WORKS):
        start = time.time()
        data[name] = WORKS[name]()
        print(f"{name}: {time.time() - start:.0f} s", flush=True)
        OUT.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
