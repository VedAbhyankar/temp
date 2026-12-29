"""Run the worlds of Chapter 11, "The calculus", and reduce their runs to the figures the chapter quotes.

BRACHISTOCHRONE holds three beads on three wires between the same two points, under the Earth's pull from its
centre; the general solver forms the Lagrangian of each bead from its place written in one coordinate and steps it.
This script runs the world on the reference engine, reads the time at which each bead reaches B, and writes it with
the closed forms beside it as checks to `tools/book_figures/part2_calculus_runs.json`, which the figures of
`part2_calculus.py` and the chapter's text read.

    python3 tools/book_figures/part2_calculus_runs.py            # BRACHISTOCHRONE, twice (about three minutes)
    python3 tools/book_figures/part2_calculus_runs.py FAMILY     # BRACHISTOCHRONE_FAMILY, merged into the file
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from book_figures.part1_motion_runs import crossings, elliptic_k, energy_drift, g_at, thin  # noqa: E402
from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_calculus_runs.json")
WORLDS = ROOT / "worlds" / "book"

R = 1.0  # m, the drop and the run from A to B, the radius of Galileo's quarter circle
THETA_B = 2.412011144  # rad, the cycloid's turn at B: theta - sin theta = 1 - cos theta
A_CYCLOID = R / (1 - math.cos(THETA_B))  # m, the radius of the rolling circle
TOP = 2.0  # m, the height of A above the ground


def run(name, step=None):
    """The trajectory of the world's one action system, stepped by the fourth-order Runge-Kutta rule."""
    import time

    path = WORLDS / f"{name}.scene"
    text = path.read_text()
    if step:
        text = text.replace("step 0.0001 s", f"step {step} s")
    built = language_run.build(text, file=str(path), folder=path.parent)
    scene = built.scene
    for system in scene._lagrangian.records:
        scene.set_system_integrator(system, "rk4", None)
    start = time.time()
    scene.run()
    trajectory = scene._lagrangian.trajectory(list(scene._lagrangian.records)[0])
    trajectory["seconds"] = time.time() - start
    return trajectory


def brachistochrone(step=None):
    tr = run("BRACHISTOCHRONE", step)
    times, names = tr["times"], tr["names"]
    col = {n: i for i, n in enumerate(names)}
    g = g_at(TOP - R / 2)  # the pull halfway down, m/s^2
    targets = {"along": math.sqrt(2) * R, "turn": math.pi / 2, "roll": THETA_B}
    closed = {
        "along": 2 * math.sqrt(R / g),
        "turn": elliptic_k(math.sin(math.pi / 4)) * math.sqrt(R / g),
        "roll": THETA_B * math.sqrt(A_CYCLOID / g),
    }
    rows = {}
    for name, target in targets.items():
        values = [q[col[name]] for q in tr["q"]]
        rows[name] = {"at_B": crossings(times, values, target)[0], "closed_form": closed[name]}
    bottom = crossings(times, [q[col["roll"]] for q in tr["q"]], math.pi)
    rows["roll"]["at_bottom"] = bottom[0] if bottom else None
    rows["roll"]["bottom_closed_form"] = math.pi * math.sqrt(A_CYCLOID / g)
    every = max(1, len(times) // 400)
    series = {name: [q[col[name]] for q in tr["q"]] for name in names}
    # each bead's speed along its wire, from its generalized momentum p = (mass matrix) x rate, m = 1 kg:
    # the line's p = v; the circle's p = R^2 c', v = R c'; the cycloid's p = 2 a^2 (1 - cos phi) phi', v = 2 a sin(phi/2) phi'
    speeds = {"along": [], "turn": [], "roll": []}
    for q, mom in zip(tr["q"], tr["p"]):
        speeds["along"].append(mom[col["along"]])
        speeds["turn"].append(mom[col["turn"]] / R)
        phi = q[col["roll"]]
        rate = mom[col["roll"]] / (2 * A_CYCLOID ** 2 * (1 - math.cos(phi)))
        speeds["roll"].append(2 * A_CYCLOID * math.sin(phi / 2) * rate)
    series.update({f"speed_{name}": values for name, values in speeds.items()})
    return {
        "rows": rows, "g": g, "a": A_CYCLOID, "theta_B": THETA_B, "R": R, "step": step or 1e-4,
        "energy": energy_drift(tr), "seconds": tr["seconds"], "method": "rk4",
        "series": thin(times, series, every),
    }


BENDS = {"up2": 0.2, "up1": 0.1, "middle": 0.0, "down1": -0.1, "down2": -0.2}  # m, the height added at the bump's top


def family(step=None):
    """BRACHISTOCHRONE_FAMILY: the cycloid and four neighbours, the time each bead takes to reach B."""
    tr = run("BRACHISTOCHRONE_FAMILY", step)
    times, names = tr["times"], tr["names"]
    col = {n: i for i, n in enumerate(names)}
    g = g_at(TOP - R / 2)
    rows = {}
    for name, bend in BENDS.items():
        values = [q[col[name]] for q in tr["q"]]
        rows[name] = {"bend": bend, "at_B": crossings(times, values, THETA_B)[0]}
    rows["middle"]["closed_form"] = THETA_B * math.sqrt(A_CYCLOID / g)
    return {"rows": rows, "g": g, "step": step or 1e-4, "energy": energy_drift(tr), "seconds": tr["seconds"],
            "method": "rk4"}


def main(argv=()):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    if "FAMILY" in argv:
        data["BRACHISTOCHRONE_FAMILY"] = family()
        OUT.write_text(json.dumps(data, indent=1) + "\n")
        print(json.dumps(data["BRACHISTOCHRONE_FAMILY"]["rows"], indent=1), data["BRACHISTOCHRONE_FAMILY"]["energy"])
        return
    data["BRACHISTOCHRONE"] = brachistochrone()
    half = brachistochrone(2e-4)
    data["BRACHISTOCHRONE"]["double_step"] = {n: r["at_B"] for n, r in half["rows"].items()}
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print("wrote", OUT.relative_to(ROOT))
    for n, r in data["BRACHISTOCHRONE"]["rows"].items():
        print(n, r)
    print(data["BRACHISTOCHRONE"]["double_step"], data["BRACHISTOCHRONE"]["energy"])


if __name__ == "__main__":
    main(sys.argv[1:])
