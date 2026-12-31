"""Run a numerical-relativity world and write what it shows: a film of a slice, the waves, the horizons, a summary.

    python tools/numrel/numrel_run.py worlds/numrel/head_on.py --out artifacts/films/numrel/head_on

A world is a Python file defining build() -> simulation.numrel.spacetime.Spacetime (with its sources added before
building) and RUN = {"until": t, "every": dt, "radii": [extraction radii], "slice": {"name", "half_width", "lo", "hi",
"signed"}, "horizons": True}. The directory gets film.mp4 and frames/, waves.svg, horizons.svg, summary.json and
README.md, every number read from the run.

Computes no physics itself: every figure comes from the Spacetime's readings.
"""

import argparse
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.numrel.horizon import HorizonFinder  # noqa: E402
from simulation.numrel.render import film, series_svg, slice_png  # noqa: E402
from simulation.numrel.waves import Extractor  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("world", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _outline(hf, h, c, s):
    surf = hf._surface(h.coeffs, c)
    if s.axisymmetric:   # the meridian found; its mirror image across the axis completes the curve
        surf = surf + [(-p[0], p[1], p[2]) for p in surf]
    return surf


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("world")
    ap.add_argument("--out", required=True)
    ap.add_argument("--until", type=float)
    args = ap.parse_args(argv)
    mod = load(args.world)
    run = dict(mod.RUN)
    if args.until:
        run["until"] = args.until
    out = Path(args.out)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    st = mod.build()
    st.build()
    log = open(out / "run.log", "w")

    def say(text):
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()
    say(f"grid {st.nx} ({st.npt} points), dt {st.dt:.4g}, starting-data residual {st.initial_residual:.2e}, "
        f"build {time.time() - t0:.1f} s")
    radii = run.get("radii", [])
    ex = None
    if radii:
        if st.axisymmetric:
            ex = Extractor(st, radii, n_theta=32, n_phi=1, lmax=4)
        else:
            ex = Extractor(st, radii, n_theta=24, n_phi=48, lmax=4)
    hf = HorizonFinder(st, lmax=6 if st.axisymmetric else 4) if run.get("horizons") else None
    sl = run.get("slice", {"name": "alpha", "half_width": 6.0, "lo": 0.0, "hi": 1.0})
    record = {"t": [], "horizons": [], "constraint": []}
    frame = [0]
    last_common = [None]

    def watch(s):
        if ex:
            ex()
        outlines, found = [], []
        if hf:
            mtot = sum(h.mass for h in s.holes) or 1.0
            singles = [(h.track[-1][1], h.mass / 2) for h in s.holes]
            if s.holes:
                cen = tuple(sum(h.track[-1][1][a] * h.mass for h in s.holes) / mtot for a in range(3))
            else:
                cen = (0.0, 0.0, 0.0)
            for c, r0 in singles if len(s.holes) > 1 else []:
                h = hf.find(c, r0, tol=1e-3, iters=1500)
                if h:
                    found.append({"center": list(c), "radius": h.radius, "mass_irr": h.mass_irr, "theta_max": h.theta_max})
                    outlines.append(_outline(hf, h, c, s))
            # the common (or the only) horizon: the outermost surface the flow reaches from several starting spheres,
            # since inside a horizon an inner marginal surface also exists and shrinks
            best = None
            for r0 in sorted({round(x, 6) for x in (last_common[0] or 0.5 * mtot, 1.0 * mtot, 1.6 * mtot)}):
                h = hf.find(cen, r0, tol=1e-3, iters=1500)
                if h and (best is None or h.radius > best.radius):
                    best = h
            if best:
                last_common[0] = best.radius
                found.append({"center": list(cen), "radius": best.radius, "mass_irr": best.mass_irr,
                              "theta_max": best.theta_max, "common": True})
                outlines.append(_outline(hf, best, cen, s))
        rms, mx = s.constraint_norm(exclude=1.0)
        record["t"].append(s.t)
        record["horizons"].append(found)
        record["constraint"].append(rms)
        marks = [h.track[-1][1] for h in s.holes]
        slice_png(s, out / "frames" / f"frame_{frame[0]:05d}.png", sl["name"], sl.get("half_width", 6.0),
                  sl.get("pixels", 400), plane=sl.get("plane", "xz"), lo=sl.get("lo"), hi=sl.get("hi"),
                  signed=sl.get("signed", False),
                  marks=marks, outlines=outlines)
        frame[0] += 1
        hz = "; ".join(f"AH r={h['radius']:.3f} M_irr={h['mass_irr']:.4f}" for h in found) or "no horizon"
        say(f"t={s.t:7.2f}  H_rms={rms:.2e}  {hz}  wall={time.time() - t0:.0f}s")
    st.run(run["until"], every=run.get("every", 1.0), watch=watch)
    film(out / "frames", out / "film.mp4", fps=run.get("fps", 12))
    summary = {"world": Path(args.world).name, "grid": st.nx, "points": st.npt, "dt": st.dt,
               "h_in": st.spec["h_in"], "h_out": st.spec["h_out"], "extent": st.spec["extent"],
               "initial_residual": st.initial_residual, "t": record["t"], "constraint_rms": record["constraint"],
               "horizons": record["horizons"], "wall_seconds": time.time() - t0}
    if ex:
        summary["waves"] = {}
        curves = []
        for R, col in zip(radii, ["#1f4e9c", "#c0392b", "#2e8b57"]):
            ser = ex.series(R, 2, 0)
            E, dE = ex.energy(R)
            summary["waves"][str(R)] = {"psi4_20": [(t, z.real, z.imag) for t, z in ser], "energy": E,
                                        "energy_halving_estimate": dE}
            curves.append((f"R = {R:g}", [(t - R, R * z.real) for t, z in ser], col))
        series_svg(out / "waves.svg", curves, "retarded time t - R", "R Re psi4 (l = 2, m = 0)", "The l = 2 wave")
    hs = [(t, max((h["mass_irr"] for h in hz), default=None)) for t, hz in zip(record["t"], record["horizons"])]
    hs = [(t, m) for t, m in hs if m is not None]
    if hs:
        series_svg(out / "horizons.svg", [("largest horizon's irreducible mass", hs, "#1f4e9c")], "t",
                   "M_irr", "Apparent horizons")
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    lines = [f"# {Path(args.world).stem}", "", f"Run of `{args.world}` by `tools/numrel/numrel_run.py`.", "",
             f"- Grid {st.nx}, {st.npt} points, finest spacing {st.spec['h_in']}, outer {st.spec['extent']}, "
             f"dt {st.dt:.4g}; wall time {summary['wall_seconds'] / 60:.1f} min.",
             f"- Starting-data residual of the Hamiltonian constraint: {st.initial_residual:.2e}.",
             f"- Hamiltonian constraint (rms outside r = 1 of each puncture): first {record['constraint'][0]:.2e}, "
             f"last {record['constraint'][-1]:.2e}."]
    if hs:
        lines.append(f"- Largest apparent horizon at the end: M_irr = {hs[-1][1]:.4f} (finder tolerance 1e-3 on the "
                     f"expansion, an estimate).")
    if ex:
        for R in radii:
            w = summary["waves"][str(R)]
            lines.append(f"- Radiated energy through R = {R:g}: {w['energy']:.3e} (halving estimate "
                         f"{w['energy_halving_estimate']:.1e}; finite-radius error of order M/R).")
    lines += ["", "Files: film.mp4 (frames/), waves.svg, horizons.svg, summary.json, run.log."]
    (out / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
