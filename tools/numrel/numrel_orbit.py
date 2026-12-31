"""Run a world of moving boxes (simulation.numrel.boxes.Forest) and write its record: the holes' tracks, the
waves (Psi_4's l = 2 modes on spheres in one fixed box, and the radiated energy), and a plot of each.

    python tools/numrel/numrel_orbit.py worlds/numrel/orbit.py artifacts/films/numrel/orbit [--until T]

The record is rewritten at every sample, so a run stopped early leaves what it reached."""
import argparse
import importlib.util
import json
import math
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulation.numrel.render import series_svg  # noqa: E402
from simulation.numrel.waves import Extractor  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("world")
    ap.add_argument("out")
    ap.add_argument("--until", type=float, default=None)
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("world", a.world)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    run = dict(mod.RUN)
    until = a.until or run["until"]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    f = mod.build()
    f.build()
    wave_box = next(b for b in f.boxes if b.level == run["wave_level"])
    ex = Extractor(wave_box.st, run["radii"], n_theta=24, n_phi=48, lmax=4)
    rec = {"tracks": [], "boxes": [], "wall": []}

    def watch(f):
        ex()
        rec["tracks"].append([f.t] + [list(x) for x in f.positions])
        rec["boxes"].append([f.t] + [[b.level, list(b.center), list(b.half)] for b in f.boxes if b.level >= 4])
        rec["wall"].append([f.t, time.time() - t0])
        waves = {str(R): [[t, {f"{l},{m}": [md[(l, m)].real, md[(l, m)].imag] for (l, m) in md if l == 2}]
                          for t, md in ex.record[R]] for R in run["radii"]}
        energy = {str(R): ex.energy(R) for R in run["radii"]}
        (out / "record.json").write_text(json.dumps({"tracks": rec["tracks"], "boxes": rec["boxes"],
                                                     "wall": rec["wall"], "waves": waves, "energy": energy}))
        sep = [(row[0], math.dist(row[1], row[2])) for row in rec["tracks"]]
        if len(sep) > 1:
            series_svg(out / "separation.svg", [("separation", sep, "#1f4e9c")], "t / M", "coordinate separation",
                       "The holes' coordinate separation")
            R = run["radii"][-1]
            s = ex.series(R, 2, 2)
            series_svg(out / "psi4_22.svg", [("Re R psi4 (2,2)", [(t, R * v.real) for t, v in s], "#1f4e9c"),
                                             ("Im", [(t, R * v.imag) for t, v in s], "#c0392b")],
                       "t / M", f"R psi_4 at R = {R}", "The (2, 2) mode of Psi_4")
        print(f"t={f.t:7.2f} sep={math.dist(*f.positions):.3f} boxes={len(f.boxes)} "
              f"E={energy[str(run['radii'][-1])][0]:.3e} wall={time.time() - t0:.0f}s", flush=True)

    f.run(until, every=run["every"], watch=watch)


if __name__ == "__main__":
    main()
