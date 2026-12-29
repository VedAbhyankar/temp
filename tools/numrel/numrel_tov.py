"""The TOV star on the evolving geometry, read from its runs: the central density's oscillation and its spectrum.

Runs of `worlds/numrel/tov_star.py` record the density at the cell nearest the centre, the rest mass and the
central lapse. The star is the Font et al. (2002) test: polytrope K = 100, Gamma = 2, rho_c = 1.28e-3 (M = 1.400,
R = 9.586 in Schwarzschild r). The truncation error of the starting data excites the radial modes; their frequencies
are read off the spectrum of rho_c(t) and set beside the perturbative values (Font et al. 2002, PRD 65 084024,
table II: full GR F 1.442 kHz, H1 3.955, H2 5.916; Cowling F 2.696, H1 4.534, H2 6.346).

    python tools/numrel/numrel_tov.py run --h 0.5 --cowling --until 800 --out cowling_h0.5.json     (detach it)
    python tools/numrel/numrel_tov.py report --runs cow.json full.json
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulation.numrel.render import series_svg  # noqa: E402

T_SUN = 4.9255e-6          # G M_sun / c^3 in s (IAU 2015 nominal GM_sun = 1.3271244e20 m^3 s^-2)
OUT = ROOT / "films" / "numrel" / "tov_star"
PUBLISHED = {True: (2.696, 4.534, 6.346), False: (1.442, 3.955, 5.916)}


def spectrum(t, y, fmax_khz=10.0, n=2000, t0=0.0):
    """|DFT| of y - (linear fit) with a Hann window, on a dense frequency grid (kHz); the samples' own times."""
    pts = [(a, b) for a, b in zip(t, y) if a >= t0]
    t, y = [p[0] for p in pts], [p[1] for p in pts]
    m = len(t)
    tm, ym = sum(t) / m, sum(y) / m
    slope = sum((a - tm) * (b - ym) for a, b in zip(t, y)) / sum((a - tm) ** 2 for a in t)
    T = t[-1] - t[0]
    w = [0.5 - 0.5 * math.cos(2 * math.pi * (a - t[0]) / T) for a in t]
    d = [(b - ym - slope * (a - tm)) * wi for a, b, wi in zip(t, y, w)]
    out = []
    for k in range(1, n + 1):
        f = fmax_khz * k / n                        # kHz
        om = 2 * math.pi * f * 1e3 * T_SUN          # per unit of time M_sun
        re = sum(di * math.cos(om * a) for a, di in zip(t, d))
        im = sum(di * math.sin(om * a) for a, di in zip(t, d))
        out.append((f, math.hypot(re, im)))
    return out, T


def peaks(spec, n=4):
    pk = [spec[i] for i in range(1, len(spec) - 1) if spec[i][1] > spec[i - 1][1] and spec[i][1] >= spec[i + 1][1]]
    return sorted(pk, key=lambda p: -p[1])[:n]


def report(runs):
    OUT.mkdir(parents=True, exist_ok=True)
    lines = ["# tov_star", "",
             "Runs of `worlds/numrel/tov_star.py` (a Gamma = 2 polytrope, K = 100, rho_c = 1.28e-3: M = 1.400, R = 9.586; "
             "Valencia hydrodynamics on BSSN with moving-puncture gauge, octant) by `tools/numrel/numrel_tov.py`.", ""]
    for f in runs:
        rec = json.load(open(f))
        cow = rec["cowling"]
        name = ("cowling" if cow else "full") + ("" if rec["h"] == 0.5 else f"_h{rec['h']}")
        if Path(f).resolve().parent != OUT.resolve():
            json.dump(rec, open(OUT / f"{name.split('_h')[0]}_h{rec['h']}.json", "w"))
        t, rho = rec["t"], rec["rho_c"]
        spec, T = spectrum(t, rho)
        df = 1 / (T * T_SUN) / 1e3
        pk = sorted(peaks(spec), key=lambda p: p[0])
        series_svg(OUT / f"{name}_rho.svg", [("rho_c / rho_c(0)", [(a, b / rho[0]) for a, b in zip(t, rho)], "#1f77b4")],
                   "t (M_sun)", "rho_c / rho_c(0)", f"Central density, {name} (h = {rec['h']})")
        top = max(s for _, s in spec)
        series_svg(OUT / f"{name}_spectrum.svg", [("|DFT|", [(a, s / top) for a, s in spec], "#1f77b4")]
                   + [(f"published {p}", [(p, 0), (p, 1)], "#d62728") for p in PUBLISHED[cow]],
                   "frequency (kHz)", "relative amplitude", f"Spectrum of rho_c, {name}; red lines: perturbative modes")
        m0 = rec["mass0"]
        lines += [f"## {'Cowling (geometry frozen)' if cow else 'Full GR (geometry evolved)'}, h = {rec['h']}", "",
                  f"- Evolved to t = {t[-1]:.0f} M_sun = {t[-1] * T_SUN * 1e3:.2f} ms; frequency resolution 1/T = {df:.3f} kHz.",
                  f"- Rest mass: {m0[0]:.6f} at the start, {m0[-1]:.6f} at the end (relative change {abs(m0[-1] - m0[0]) / m0[0]:.1e}).",
                  f"- Central lapse: {rec['alpha_c'][0]:.5f} to {rec['alpha_c'][-1]:.5f}.",
                  "- Spectral peaks (kHz, the strongest four; each uncertain by about half the resolution): "
                  + ", ".join(f"{p:.2f}" for p, _ in pk) + ".",
                  "- Perturbative modes: F " + ", H1 ".join(f"{p}" for p in PUBLISHED[cow][:2]) + f", H2 {PUBLISHED[cow][2]} kHz.", ""]
    (OUT / "README.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def run(h, cowling, until, out, every=1.0):
    """Evolve the star; record the density at the cell nearest the centre, the rest mass and the central lapse."""
    import ctypes
    import importlib.util
    import time
    spec = importlib.util.spec_from_file_location("w", ROOT / "worlds" / "numrel" / "tov_star.py")
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    t0 = time.time()
    st = w.build(h, cowling=cowling)
    st.build()
    print("grid", st.nx, st.npt, "dt", st.dt, "build", round(time.time() - t0), flush=True)
    prims = (ctypes.c_double * (6 * st.npt))()
    st.lib.nr_fluid_prims.argtypes = [ctypes.POINTER(ctypes.c_double)] * 2
    c = st.index(4, 4, 4)            # the first evolved cell (octant: points at h/2 from the planes)
    oD, oA = st.names.index("D") * st.npt, st.names.index("alpha") * st.npt
    inv = [[1.0 / st.axes[a].j1[i] for i in range(st.nx[a])] for a in range(3)]
    rec = {"h": h, "cowling": cowling, "t": [], "rho_c": [], "mass0": [], "alpha_c": []}

    def watch(s):
        s.lib.nr_fluid_prims(s.U, prims)
        m0 = 0.0
        for k in range(4, s.nx[2] - 4):
            for j in range(4, s.nx[1] - 4):
                base, djk = s.index(0, j, k), inv[1][j] * inv[2][k]
                for i in range(4, s.nx[0] - 4):
                    m0 += s.U[oD + base + i] * inv[0][i] * djk
        rec["t"].append(s.t)
        rec["rho_c"].append(prims[c])
        rec["mass0"].append(8 * m0)
        rec["alpha_c"].append(s.U[oA + c])
        print(f"t {s.t:8.3f} rho_c {prims[c]:.6e} M0 {8 * m0:.6f} alpha_c {s.U[oA + c]:.5f} "
              f"wall {time.time() - t0:.0f}", flush=True)
        json.dump(rec, open(out, "w"))
    st.run(until, every=every, watch=watch)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["run", "report"])
    p.add_argument("--runs", nargs="+")
    p.add_argument("--h", type=float, default=0.5)
    p.add_argument("--cowling", action="store_true")
    p.add_argument("--until", type=float, default=800.0)
    p.add_argument("--out")
    a = p.parse_args()
    if a.cmd == "run":
        run(a.h, a.cowling, a.until, a.out)
    else:
        report(a.runs)


if __name__ == "__main__":
    main()
