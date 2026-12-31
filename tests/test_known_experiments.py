"""Known-experiment and invariant verification checks across the pure-Python general solvers.

Covers:
  - 2D P1 Galerkin FEM Poisson manufactured solution L2 convergence order near 2.0 (`fem2d.py`).
  - Rigid-wall acoustic cavity eigenmodes within 0.5% (`acoustics.py`, 2D (1,0)/(1,1) and 1D m=1).
  - Staggered MAC fluid C99 vs Python parity and (slow) Ghia, Ghia & Shin (1982) Re=100 cavity check.
  - Dirac 1+1D spinor norm/group-velocity conservation and Pauli SU(2) Larmor precession (`dirac.py`).
  - Lindblad GKSL trace/Hermiticity/positivity preservation and exact T1/T2 decay (`lindblad.py`).
  - 3+1 BSSN single-puncture constraint bound and lapse collapse (`simulation/numrel/spacetime.py`).
  - 1D ideal MHD Rusanov mass/energy/flux conservation and Brio-Wu positivity (`plasma.py`).
  - 1D1V Vlasov-Poisson positivity, mass conservation, zero-mean field, and Landau damping (`plasma.py`).
"""

from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from simulation.api import sdk
from simulation.datasets import cavity_ghia
from simulation.language.codegen import pde_c_emitter
from simulation.numrel.spacetime import Spacetime
from simulation.solvers.acoustics import AcousticWave1D, AcousticWave2D
from simulation.solvers.dirac import DiracWave1D, PauliSpinSolver
from simulation.solvers.fem2d import DelaunayMesh2D, FEMSolver2D
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.solvers.lindblad import _hermitian_eigenvalues, qubit_lindblad
from simulation.solvers.plasma import MHD1D, VlasovPoisson1D


def _measure_zero_crossing_freq(times: list[float], values: list[float]) -> float:
    crossings: list[float] = []
    for i in range(1, len(values)):
        if values[i - 1] < 0.0 <= values[i]:
            frac = -values[i - 1] / (values[i] - values[i - 1])
            crossings.append(times[i - 1] + frac * (times[i] - times[i - 1]))
    assert len(crossings) >= 3, f"expected >= 3 upward crossings, got {len(crossings)}"
    return (len(crossings) - 1) / (crossings[-1] - crossings[0])


def test_poisson_p1_fem_l2_convergence_order_near_2() -> None:
    exact = lambda x, y: math.sin(math.pi * x) * math.sin(math.pi * y)  # noqa: E731
    rhs = lambda x, y: 2.0 * math.pi * math.pi * math.sin(math.pi * x) * math.sin(math.pi * y)  # noqa: E731
    errs: list[float] = []
    for n in (8, 16, 32):
        mesh = DelaunayMesh2D.rectangle(n, n)
        solver = FEMSolver2D(mesh, diffusivity=1.0)
        u = solver.solve_poisson(rhs, 0.0)
        errs.append(solver.l2_error(u, exact))
    assert errs[0] > errs[1] > errs[2]
    p1 = math.log2(errs[0] / errs[1])
    p2 = math.log2(errs[1] / errs[2])
    assert 1.8 <= p1 <= 2.2, f"coarse-to-mid L2 order {p1:.4f} outside [1.8, 2.2]"
    assert 1.8 <= p2 <= 2.2, f"mid-to-fine L2 order {p2:.4f} outside [1.8, 2.2]"


def test_rigid_wall_acoustic_eigenmodes_within_half_percent() -> None:
    length, c = 1.0, 343.0
    nx, ny = 32, 32
    dt2 = 0.45 * (length / nx) / (c * math.sqrt(2.0))

    # 2D (1, 0) mode
    ac10 = AcousticWave2D(nx, ny, length, length, sound_speed=c, boundary="rigid")
    for j in range(ny):
        for i in range(nx):
            ac10.p[j * nx + i] = math.cos(math.pi * (i + 0.5) / nx)
    ac10.add_probe("p0", 0.0, 0.5 * length)
    f10_exact = c / (2.0 * length)
    ac10.step(dt2, int(round((5.0 / f10_exact) / dt2)))
    f10_meas = _measure_zero_crossing_freq(*ac10.probe_history("p0"))
    assert abs(f10_meas - f10_exact) / f10_exact < 0.005

    # 2D (1, 1) mode
    ac11 = AcousticWave2D(nx, ny, length, length, sound_speed=c, boundary="rigid")
    for j in range(ny):
        for i in range(nx):
            ac11.p[j * nx + i] = math.cos(math.pi * (i + 0.5) / nx) * math.cos(
                math.pi * (j + 0.5) / ny
            )
    ac11.add_probe("p0", 0.0, 0.0)
    f11_exact = c * math.sqrt(2.0) / (2.0 * length)
    ac11.step(dt2, int(round((5.0 / f11_exact) / dt2)))
    f11_meas = _measure_zero_crossing_freq(*ac11.probe_history("p0"))
    assert abs(f11_meas - f11_exact) / f11_exact < 0.005

    # 1D m = 1 mode
    ac1 = AcousticWave1D(257, length, sound_speed=c, boundary="rigid")
    ac1.set_pressure(lambda x: math.cos(math.pi * x / length))
    ac1.add_probe("p0", 0.0)
    dt1 = 0.5 * ac1.dx / c
    ac1.step(dt1, int(round((5.0 / f10_exact) / dt1)))
    f1_meas = _measure_zero_crossing_freq(*ac1.probe_history("p0"))
    assert abs(f1_meas - f10_exact) / f10_exact < 0.005


def test_staggered_mac_fluid_c99_fast_parity() -> None:
    if not (shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")):
        pytest.skip("no C compiler available")
    fluid_sc = """
scene "Fluid MAC C99 Parity"
tier 10
axes 2
step 0.01 s
stop at 0.2 s
fluid_box Cavity
  nx 16
  ny 16
  length 1.0
  viscosity 0.01
  lid_speed 1.0
ask ke = Cavity.energy
"""
    r_ref = sdk.run_scene(fluid_sc, backend="reference")
    r_c = sdk.run_scene(fluid_sc, backend="c99")
    assert r_ref.ok and r_c.ok
    ke_ref = r_ref.answers[0]["value"]
    if isinstance(ke_ref, dict):
        ke_ref = ke_ref["value"]
    ke_c = r_c.observables["energy"]["value"]
    assert abs(ke_ref - ke_c) / max(1e-12, abs(ke_ref)) < 1e-12


@pytest.mark.slow
def test_staggered_mac_fluid_c99_ghia_1982_re100_64x64() -> None:
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if not cc:
        pytest.skip("no C compiler available")

    class _Adapter:
        def __init__(self) -> None:
            self.name = "Cavity"
            self.solver = FluidProjection2D.lid_cavity(64, 64, L=1.0, nu=0.01, u_lid=1.0)

    em = pde_c_emitter._emit_fluid_c(_Adapter(), 0.004, 15.0)
    with tempfile.TemporaryDirectory(prefix="pe_ghia_") as td:
        c_path = Path(td) / "cavity.c"
        bin_path = Path(td) / "cavity"
        c_path.write_text(em.source_code, encoding="utf-8")
        subprocess.run([cc, "-O3", str(c_path), "-lm", "-o", str(bin_path)], check=True)
        out = subprocess.run([str(bin_path), "--ghia"], capture_output=True, text=True, check=True)
    summary_line = next(ln for ln in out.stdout.splitlines() if ln.startswith("GHIA_SUMMARY "))
    fields = dict(tok.split("=", 1) for tok in summary_line.split()[1:])
    u_min = float(fields["u_min"])
    max_div = float(fields["max_div"])
    u_ref = cavity_ghia.least_u()
    assert max_div < 1e-6
    assert abs(u_min - u_ref) / abs(u_ref) < 0.01, (
        f"64x64 Re=100 u_min={u_min:.6f} vs Ghia 1982 {u_ref:.5f}"
    )


def test_dirac_and_pauli_unitary_invariants() -> None:
    packet = DiracWave1D.gaussian_packet(
        128, 40.0, x0=12.0, k0=2.0, sigma=2.0, mass=1.0, c=1.0, hbar=1.0
    )
    n0 = packet.norm()
    x0 = packet.expectation_x()
    v_group = 2.0 / math.sqrt(1.0 + 4.0)
    packet.step(0.05, 80)
    assert abs(packet.norm() - n0) < 1e-12
    assert abs((packet.expectation_x() - x0) - v_group * 4.0) < 0.1

    spin = PauliSpinSolver((1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0)), gamma=2.0)
    spin.step(0.01, lambda _t: (0.0, 0.0, 1.0), 100)
    sx, sy, sz = spin.bloch_vector()
    assert abs(sx * sx + sy * sy + sz * sz - 1.0) < 1e-12
    assert abs(sz) < 1e-12
    assert abs(sx - math.cos(2.0)) < 1e-6
    assert abs(sy + math.sin(2.0)) < 1e-6  # H = -(hbar/2) gamma B . sigma rotates a* b by -gamma B t


def test_lindblad_invariants_and_exact_t1_t2_decay() -> None:
    # Unitary limit preserves purity = 1 and entropy = 0
    unitary = qubit_lindblad(omega=1.5, drive=0.4, gamma_relax=0.0, gamma_dephase=0.0)
    unitary.step(0.01, 100)
    assert abs(unitary.trace() - 1.0) < 1e-12
    assert abs(unitary.purity() - 1.0) < 1e-10
    assert unitary.entropy() < 1e-9

    # Dissipative T1 + T2 decay matches closed-form population and coherence exponentials
    gamma_r, gamma_phi = 0.4, 0.2
    open_sys = qubit_lindblad(
        omega=1.0, drive=0.0, gamma_relax=gamma_r, gamma_dephase=gamma_phi, theta0=0.5 * math.pi
    )
    p0_init = open_sys.population(0)
    coh0 = abs(open_sys.rho[0][1])
    open_sys.step(0.01, 200)
    t = open_sys.t
    assert abs(open_sys.trace() - 1.0) < 1e-12
    assert abs(open_sys.rho[0][1] - open_sys.rho[1][0].conjugate()) < 1e-12
    assert min(_hermitian_eigenvalues(open_sys.rho)) >= -1e-12
    assert 0.5 - 1e-12 <= open_sys.purity() <= 1.0 + 1e-12
    assert abs(open_sys.population(0) - p0_init * math.exp(-gamma_r * t)) < 1e-6
    assert abs(abs(open_sys.rho[0][1]) - coh0 * math.exp(-(0.5 * gamma_r + gamma_phi) * t)) < 1e-6


def test_bssn_single_puncture_invariants() -> None:
    st = Spacetime(h_in=1.0 / 6.0, r_fine=1.5, h_out=0.75, extent=3.0, axisymmetric=True, planes="xyz")
    st.add_black_hole(1.0, (0.0, 0.0, 0.0))
    st.build(initial=True)
    st.step(2)
    ham_l2, ham_max = st.constraint_norm()
    alpha_0 = st.value("alpha", 0.0, 0.0, 0.0)
    alpha_out = st.value("alpha", 2.5, 0.0, 0.0)
    chi_out = st.value("chi", 2.5, 0.0, 0.0)
    assert math.isfinite(ham_l2) and ham_l2 < 0.05
    assert math.isfinite(ham_max) and ham_max < 0.2
    assert 0.0 < alpha_0 < alpha_out < 1.0
    assert 0.0 < chi_out < 1.0


def test_mhd_conservation_and_brio_wu_positivity() -> None:
    mhd = MHD1D(64, 1.0, bx=0.75)
    mhd.set_alfven_wave(rho0=1.0, p0=1.0, amp=0.1, mode=1)
    m0 = sum(mhd.rho) * mhd.dx
    e0 = mhd.energy()
    by0 = sum(mhd.by) * mhd.dx
    mhd.step(0.004, 100)
    assert abs(sum(mhd.rho) * mhd.dx - m0) < 1e-12
    assert abs(mhd.energy() - e0) < 1e-11
    assert abs(sum(mhd.by) * mhd.dx - by0) < 1e-12

    shock = MHD1D(64, 1.0, gamma=2.0, bx=0.75, boundary="open")
    shock.set_brio_wu()
    shock.step(0.002, 40)
    assert all(math.isfinite(r) and r > 0.0 for r in shock.rho)
    assert all(math.isfinite(en) and en > 0.0 for en in shock.en)


def test_vlasov_poisson_invariants_and_landau_damping() -> None:
    vp = VlasovPoisson1D(32, 32, lx=4.0 * math.pi, v_max=6.0)
    mass0 = sum(vp.f) * vp.dx * vp.dv
    ee0 = vp.electric_energy()
    e0 = vp.energy()
    vp.step(0.1, 40)
    mass1 = sum(vp.f) * vp.dx * vp.dv
    ee1 = vp.electric_energy()
    e1 = vp.energy()
    assert min(vp.f) >= 0.0
    assert abs(mass1 - mass0) / mass0 < 1e-5
    assert abs(sum(vp.e_field) / vp.nx) < 1e-12
    assert ee1 < 0.1 * ee0  # Landau damping decays electric field energy
    assert abs(e1 - e0) / e0 < 0.05
