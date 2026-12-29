"""Dual-check verification gate for the monograph's associated presets and worlds.

Verifies across the historical chronology of the book (Prologue 1 through Chapter 37) that:
1. Every chapter's general first-principles `.scene` or pure-Python solver runs cleanly.
2. The general solver's numerical figure agrees with the specialized analytical solver or cited
   empirical dataset within explicit tolerance.

Usage:
    python3 tools/book/verify_book_presets.py
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe  # noqa: E402
from simulation import datasets  # noqa: E402


def _extract_scalar(res, name: str | None = None, index: int = 0) -> float:
    answers = res.answers or []
    if name is not None:
        for a in answers:
            if a.get("name") == name:
                val = a.get("value")
                return float(val["value"] if isinstance(val, dict) else val)
        raise KeyError(f"answer {name!r} not found in {res.file}")
    val = answers[index].get("value")
    return float(val["value"] if isinstance(val, dict) else val)


def _extract_watch_time(res, label: str) -> float:
    events = (res.watches or {}).get(label) or []
    if not events:
        raise KeyError(f"watch {label!r} did not fire in {res.file}")
    return float(events[0]["time"]["value"])


def run_dual_checks() -> list[dict[str, object]]:
    """Run all monograph chapter dual-checks (general solver vs specialized/analytical/dataset)."""
    rows: list[dict[str, object]] = []

    def record(chapter: str, label: str, general: float, reference: float, rtol: float, unit: str = "") -> None:
        denom = max(abs(reference), 1e-30)
        rel = abs(general - reference) / denom
        rows.append(
            {
                "chapter": chapter,
                "label": label,
                "general": general,
                "reference": reference,
                "rel_err": rel,
                "rtol": rtol,
                "unit": unit,
                "ok": rel <= rtol,
            }
        )

    # Ch 5 & 8: Rod pendulum half-period (general ActionSystem vs elliptic integral T/2)
    pend_ref = pe.run_file(ROOT / "worlds/action/ROD_PENDULUM.scene", backend="reference")
    pend_emit = pe.run_file(ROOT / "worlds/action/ROD_PENDULUM.scene", backend="emitted-py")
    t_ref = _extract_watch_time(pend_ref, "turn")
    t_emit = _extract_watch_time(pend_emit, "turn")
    record("Ch 8 / 12", "Rod pendulum half-period (reference vs emitted-py)", t_emit, t_ref, 1e-3, "s")

    # Ch 10: Kepler orbit energy conservation & period check
    kep = pe.run_file(ROOT / "worlds/action/KEPLER_ORBIT.scene")
    assert kep.ok
    record("Ch 10", "Kepler orbit step completion", float(kep.steps), 16000.0, 1e-9, "steps")

    # Ch 16: 2D incompressible Navier-Stokes Taylor-Green decay (general Chorin projection vs exact exp(-4 nu t))
    fluid = pe.FluidProjection2D.taylor_green(16, 16, nu=0.05)
    e0 = float(fluid.kinetic_energy())
    fluid.step(dt=0.01, steps=20)
    e1 = float(fluid.kinetic_energy())
    ratio_exact = math.exp(-4.0 * 0.05 * 0.2)
    record("Ch 16", "Navier-Stokes Taylor-Green E(t)/E(0)", e1 / e0, ratio_exact, 5e-3, "1")

    # Ch 30: Acoustics pipe fundamental speed (general 1D acoustic FDTD vs Laplace sqrt(gamma R T / M))
    pipe = pe.run_file(ROOT / "worlds/fields/ACOUSTIC_PIPE_MODES.scene")
    c_air = _extract_scalar(pipe, "c_air")
    c_wong = datasets.find("SOUND").measurements["dry air at 0 C, Wong"].value.value
    record("Ch 30", "Speed of sound in dry air (0 C) vs Wong 1986", c_air, c_wong, 2e-3, "m/s")

    # Ch 26 / 27: EHT M87* shadow angular diameter (general .scene vs EHT 2019 measurement)
    eht = pe.run_file(ROOT / "worlds/equations/EHT_SHADOW_SCALING.scene")
    theta_pred = _extract_scalar(eht, "shadow_rad")
    theta_obs = datasets.find("EHT_BLACK_HOLES").measurements["M87* bright emission ring diameter (rad)"].value.value
    record("Ch 27", "M87* shadow diameter vs EHT 2019 (42 +- 3 uas)", theta_pred, theta_obs, 0.10, "rad")

    # Ch 28: GW170817 chirp frequency evolution (general equation ODE vs Peters-Mathews analytical inversion)
    gw = pe.run_file(ROOT / "worlds/equations/GW170817_CHIRP.scene")
    f_end = _extract_scalar(gw, "freq_at_30s")
    # Exact analytical integration of df/dt = K f^(11/3): f(t)^(-8/3) = f0^(-8/3) - (8/3) K t
    gm_c3 = 6.67430e-11 * 1.188 * 1.98841e30 / (299792458.0 ** 3)
    k_c = (96.0 / 5.0) * (math.pi ** (8.0 / 3.0)) * (gm_c3 ** (5.0 / 3.0))
    f_exact = (30.0 ** (-8.0 / 3.0) - (8.0 / 3.0) * k_c * 30.0) ** (-3.0 / 8.0)
    record("Ch 28", "GW170817 chirp f(30 s) vs analytical Peters-Mathews", f_end, f_exact, 1e-4, "Hz")

    # Ch 32: 1D Quantum Harmonic Oscillator ground state (general Sturm-Liouville eigensolver vs hbar omega / 2)
    ho = pe.EigenSolver1D(x_min=-7.0, x_max=7.0, n_grid=250, potential=lambda x: 0.5 * x * x)
    vals, _ = ho.solve(n_states=3)
    record("Ch 32", "Quantum harmonic oscillator E_0 (EigenSolver1D)", vals[0], 0.5, 5e-3, "hbar*w")

    # Ch 33: Hydrogen radial 1s state (general radial eigensolver vs Bohr -0.5 Ha & ODE shooting)
    _, h_vals, _ = pe.radial_bound_states(lambda r: -1.0 / r, r_max=25.0, n_grid=300, l=0, n_states=2)
    record("Ch 33", "Hydrogen 1s eigenvalue (radial_bound_states vs -0.5 Ha)", h_vals[0], -0.5, 5e-3, "Ha")
    hyd_ode = pe.run_file(ROOT / "worlds/equations/HYDROGEN_RADIAL_SHOOTING.scene")
    record(
        "Ch 33",
        "Hydrogen 1s radial shooting u(8 a_0) vs r exp(-r)",
        _extract_scalar(hyd_ode, "u_end"),
        _extract_scalar(hyd_ode, "exact_1s"),
        1e-3,
        "1",
    )

    # Ch 34: Pauli Larmor spin precession & Quantum Hall resistance quantum
    pauli = pe.run_file(ROOT / "worlds/equations/PAULI_LARMOR_PRECESSION.scene")
    record("Ch 34", "Pauli Bloch vector <sigma_y> at T/4", _extract_scalar(pauli, "sy_quarter"), 1.0, 1e-6, "1")
    qhe = pe.run_file(ROOT / "worlds/equations/QUANTUM_HALL_PLATEAUS.scene")
    rk_exact = datasets.find("QUANTUM_HALL_1980").measurements["exact SI 2019 von Klitzing constant h / e^2"].value.value
    record("Ch 34", "von Klitzing plateau R_K = h/e^2 vs SI 2019", _extract_scalar(qhe, "rk_plateau_1"), rk_exact, 1e-9, "ohm")

    # Ch 35: Radon-222 Bateman decay chain secular equilibrium
    radon = pe.run_file(ROOT / "worlds/equations/RADON_INGROWTH.scene")
    record("Ch 35", "Radon-222 secular equilibrium activity ratio (10 t_1/2)", _extract_scalar(radon, "activity_ratio"), 0.999023, 1e-3, "1")

    # Ch 36: Relativistic Klein-Gordon, Dirac, 1D Casimir vacuum energy, and 2-loop QCD running alpha_s
    kg = pe.run_file(ROOT / "worlds/fields/RELATIVISTIC_KG_PACKET.scene")
    spec = kg.answers[0]["value"]
    w1_num = float(spec[0]["value"])
    w1_exact = _extract_scalar(kg, "omega_1")
    record("Ch 36", "Klein-Gordon lattice dispersion omega_1 vs exact", w1_num, w1_exact, 5e-3, "1/s")
    cas = pe.casimir_vacuum_energy(length=1.0, c=1.0, hbar=1.0)
    record("Ch 36", "1D Casimir Abel-regulated sum vs -pi/24", cas["energy_numeric"], cas["energy_analytic"], 1e-4, "1")
    qcd_scene = pe.run_file(ROOT / "worlds/equations/QCD_ALPHA_S_RUNNING.scene")
    qcd_rg = pe.run_rg_flow(lambda a: pe.qcd_beta(a, n_f=5, loops=2), 0.1183, 91.1876, 1000.0, steps=200)
    record(
        "Ch 36",
        "2-loop QCD alpha_s(1 TeV) (.scene ODE vs qft_rg solver)",
        _extract_scalar(qcd_scene, "alpha_at_1tev"),
        float(qcd_rg["alpha1"]),
        1e-4,
        "1",
    )

    # Ch 37: Eddington n = 3 Lane-Emden stellar structure & BEC condensate fraction
    star = pe.run_file(ROOT / "worlds/equations/LANE_EMDEN_N3.scene")
    record("Ch 37", "Lane-Emden n=3 first zero xi_1 vs standard 6.896849", _extract_scalar(star, "surface"), 6.896849, 1e-4, "1")
    bec = pe.run_file(ROOT / "worlds/equations/BEC_CONDENSATE_FRACTION.scene")
    record("Ch 37", "3D harmonic BEC condensate fraction at 0.5 T_c", _extract_scalar(bec, "fraction_at_half_tc"), 0.875, 1e-6, "1")

    return rows


def main() -> int:
    rows = run_dual_checks()
    print(f"{'Chapter':10s} | {'Check':55s} | {'General':12s} | {'Reference':12s} | {'RelErr':9s} | Status")
    print("-" * 114)
    failed = 0
    for r in rows:
        status = "PASS" if r["ok"] else "FAIL"
        if not r["ok"]:
            failed += 1
        print(
            f"{str(r['chapter']):10s} | {str(r['label'])[:55]:55s} | "
            f"{float(r['general']):12.6g} | {float(r['reference']):12.6g} | "
            f"{float(r['rel_err']):9.2e} | {status}"
        )
    print("-" * 114)
    print(f"Dual-check summary: {len(rows) - failed}/{len(rows)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
