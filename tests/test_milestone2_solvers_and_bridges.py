"""Physics verification tests for Milestone 2 general pure-Python solvers, acoustics/WAV, couplings, bridges, and mid-run bends."""

from __future__ import annotations

import math
from pathlib import Path

import physics_engine as pe
from simulation.solvers.acoustics import AcousticWave2D, AcousticWave3D, VibroAcousticCouplingTerm
from simulation.solvers.bridges import (
    ChargeMaxwellPICBridge,
    GasFluidBridge,
    LatticeFieldBridge,
    SpringWaveBridge,
)
from simulation.solvers.elasticity import ElasticSolid2D
from simulation.solvers.lindblad import LindbladSolver, qubit_lindblad
from simulation.solvers.maxwell_fdtd import MaxwellFDTD2D, MaxwellFDTD3D
from simulation.solvers.plasma import MHD1D, VlasovPoisson1D
from simulation.solvers.quantum import GrossPitaevskii1D, GrossPitaevskii2D, QuantumWave3D
from simulation.solvers.state import WorldState


def test_maxwell_fdtd_2d_and_3d_energy_and_dispersion():
    em2 = MaxwellFDTD2D(16, 16, 1.0, 1.0, boundary="periodic")
    em2.set_gaussian_pulse(amplitude=1.0)
    e0 = em2.energy()
    em2.step(0.02, steps=15)
    e1 = em2.energy()
    assert e0 > 0.0
    assert abs(e1 - e0) / e0 < 0.03

    # Drude dispersive medium dissipates EM energy when gamma_d > 0
    em_drude = MaxwellFDTD2D(16, 16, 1.0, 1.0, omega_p=2.0, gamma_d=0.5, boundary="periodic")
    em_drude.set_gaussian_pulse(amplitude=1.0)
    ed0 = em_drude.energy()
    em_drude.step(0.02, steps=20)
    assert em_drude.energy() < ed0

    em3 = MaxwellFDTD3D(8, 8, 8, 1.0, 1.0, 1.0, boundary="periodic")
    em3.set_dipole_pulse(amplitude=1.0)
    e30 = em3.energy()
    em3.step(0.03, steps=8)
    assert e30 > 0.0
    assert abs(em3.energy() - e30) / e30 < 0.05


def test_gpe_and_3d_quantum_unitarity():
    nx = 40
    length = 8.0
    dx = length / nx
    xs = [(i + 0.5) * dx - 0.5 * length for i in range(nx)]
    raw = [math.exp(-(x * x) / 2.0) for x in xs]
    nrm = math.sqrt(sum(v * v for v in raw) * dx)
    psi = [complex(v / nrm, 0.0) for v in raw]
    gpe = GrossPitaevskii1D(-0.5 * length, dx, psi, [0.5 * x * x for x in xs], g=1.2)
    e0 = gpe.energy()
    gpe.step(0.02, steps=25)
    assert abs(gpe.norm().value - 1.0) < 1e-10
    assert abs(gpe.energy() - e0) / max(abs(e0), 1e-9) < 0.02

    # 2D GPE
    nx2, ny2 = 12, 12
    dx2 = 4.0 / nx2
    psi2 = []
    for j in range(ny2):
        y = (j + 0.5) * dx2 - 2.0
        for i in range(nx2):
            x = (i + 0.5) * dx2 - 2.0
            psi2.append(complex(math.exp(-(x * x + y * y)), 0.0))
    n2 = math.sqrt(sum(abs(z) ** 2 for z in psi2) * dx2 * dx2)
    psi2 = [z / n2 for z in psi2]
    gpe2 = GrossPitaevskii2D(-2.0, -2.0, dx2, dx2, nx2, ny2, psi2, g=0.8)
    gpe2.step(0.02, steps=8)
    assert abs(gpe2.norm().value - 1.0) < 1e-10

    # 3D TDSE unitarity
    n3 = 6
    dx3 = 3.0 / n3
    psi3 = [complex(1.0, 0.0)] * (n3 ** 3)
    norm3 = math.sqrt(len(psi3) * (dx3 ** 3))
    psi3 = [z / norm3 for z in psi3]
    q3 = QuantumWave3D(n3, n3, n3, dx3, dx3, dx3, psi3, boundary="periodic")
    q3.step(0.05, steps=5)
    assert abs(q3.norm().value - 1.0) < 1e-10


def test_lindblad_trace_purity_and_relaxation():
    q = qubit_lindblad(omega=2.0, drive=0.0, gamma_relax=0.3, gamma_dephase=0.1, theta0=0.5 * math.pi)
    assert abs(q.trace() - 1.0) < 1e-12
    p0 = q.purity()
    assert abs(p0 - 1.0) < 1e-12
    q.step(0.05, steps=40)
    assert abs(q.trace() - 1.0) < 1e-12
    assert 0.5 <= q.purity() < p0
    assert q.entropy() > 0.0
    # Excited population decays toward ground state
    assert q.bloch()[2] < 0.0


def test_elastic_solid_p_and_s_wave_speeds():
    sol = ElasticSolid2D(16, 16, 1.0, 1.0, density=2700.0, lame_lambda=5.0e10, lame_mu=2.6e10, boundary="periodic")
    assert abs(sol.c_p - math.sqrt((5.0e10 + 5.2e10) / 2700.0)) < 1e-6
    assert abs(sol.c_s - math.sqrt(2.6e10 / 2700.0)) < 1e-6
    assert sol.c_p > sol.c_s
    sol.set_gaussian_stress(amplitude=1.0e5, shear_ratio=0.3)
    e0 = sol.energy()
    sol.step(5.0e-6, steps=10)
    assert e0 > 0.0
    assert abs(sol.energy() - e0) / e0 < 0.05


def test_plasma_mhd_and_vlasov_poisson():
    mhd = MHD1D(32, 1.0, bx=0.75, boundary="periodic")
    mhd.set_alfven_wave(amp=0.1)
    e0 = mhd.energy()
    mhd.step(0.005, steps=20)
    assert abs(mhd.energy() - e0) / e0 < 0.02

    vp = VlasovPoisson1D(nx=16, nv=16, lx=4.0 * math.pi)
    ee0 = vp.electric_energy()
    vp.step(0.1, steps=15)
    assert ee0 > 0.0
    assert math.isfinite(vp.energy())


def test_acoustics_3d_obstacles_nonlinear_and_vibro_coupling(tmp_path: Path):
    ac2 = AcousticWave2D(20, 20, 1.0, 1.0, boundary="rigid", nonlinearity_beta=1.2)
    n_solid = ac2.add_solid_box(0.2, 0.2, 0.35, 0.35)
    assert n_solid > 0
    ac2.add_probe("mic", 0.7, 0.5)
    state = WorldState(coords={"Plate": [0.0]}, velocities={"Plate": [1.5]}, masses={"Plate": 2.0})
    coup = VibroAcousticCouplingTerm("vc", ac2, "Plate", x=0.5, y=0.5, area=0.1, two_way=True)
    coup.install(state)
    for _ in range(20):
        coup.step(state, 5.0e-5)
        ac2.step(5.0e-5)
    ts, ps = ac2.probe_history("mic")
    assert len(ts) == 21
    wav_path = pe.sonify_probe(ts, ps, tmp_path / "mic.wav", duration=0.1)
    assert wav_path.is_file() and wav_path.stat().st_size > 100

    ac3 = AcousticWave3D(8, 8, 8, 1.0, 1.0, 1.0, boundary="rigid")
    ac3.set_gaussian_pulse(amplitude=2.0)
    ac3.add_probe("m3", 0.6, 0.5, 0.5)
    e30 = ac3.energy()
    ac3.step(1.0e-4, steps=10)
    assert e30 > 0.0
    assert abs(ac3.energy() - e30) / e30 < 0.08


def test_discrete_continuous_bridges():
    sw = SpringWaveBridge(n_masses=24, length=1.0, mode=4)
    assert sw.dispersion_error > 0.0
    sw.step(0.001, steps=25)
    assert sw.discrepancy_l2() >= 0.0

    gf = GasFluidBridge(n_particles=48, nx=10, ny=10, length=1.0)
    gf.step(0.01, steps=8)
    assert gf.knudsen > 0.0
    assert math.isfinite(gf.discrepancy_l2())

    lf = LatticeFieldBridge(size=8, beta=0.5, sweeps=40)
    assert 0.0 <= lf.mean_magnetization() <= 1.0
    assert lf.onsager_continuum_magnetization() > 0.5

    pic_two = ChargeMaxwellPICBridge(nx=12, ny=12, two_way=True)
    pic_two.step(0.02, steps=10)
    assert pic_two.omitted_current_error == 0.0

    pic_one = ChargeMaxwellPICBridge(nx=12, ny=12, two_way=False)
    pic_one.step(0.02, steps=10)
    assert pic_one.omitted_current_error > 0.0


def test_new_scene_constructs_and_midrun_bend_compile_and_run():
    scenes = [
        "worlds/frontier/FRONTIER_MAXWELL_3D_DRUDE.scene",
        "worlds/frontier/FRONTIER_GPE_SOLITON_BEC.scene",
        "worlds/frontier/FRONTIER_QUANTUM_3D_WELL.scene",
        "worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene",
        "worlds/frontier/FRONTIER_ELASTIC_SEISMIC_PS.scene",
        "worlds/frontier/FRONTIER_PLASMA_MHD_ALFVEN.scene",
        "worlds/frontier/FRONTIER_VLASOV_LANDAU_DAMPING.scene",
        "worlds/frontier/FRONTIER_ACOUSTIC_3D_MICROPHONE.scene",
        "worlds/frontier/FRONTIER_VIBRO_ACOUSTIC_TWO_WAY.scene",
        "worlds/frontier/FRONTIER_BRIDGE_SPRING_WAVE.scene",
        "worlds/frontier/FRONTIER_BRIDGE_GAS_FLUID.scene",
        "worlds/frontier/FRONTIER_BRIDGE_CHARGE_PIC.scene",
        "worlds/frontier/FRONTIER_MIDRUN_GRAVITY_BEND.scene",
    ]
    for rel in scenes:
        res = pe.run_file(rel)
        assert res.ok, f"{rel} failed: {res.diagnostics}"
        assert len(res.answers) >= 1, f"{rel} returned no answers"
        ph = pe.phase_svg(Path(rel).read_text(encoding="utf-8"), file=rel)
        assert ph["ok"], f"{rel} phase_svg failed: {ph['error']}"
        assert ph["panels"] >= 1, f"{rel} produced 0 phase panels"
