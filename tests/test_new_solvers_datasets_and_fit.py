"""Verification tests for pure-Python Dirac, Eigen/HF, QFT RG, 10 new datasets, fit_scene, and M4 API endpoints."""

from __future__ import annotations

import json
import math
from pathlib import Path

import physics_engine as pe
from simulation import datasets
from simulation.api.mcp_server import MCPServer
from simulation.api.server import dispatch_request


def test_ten_new_primary_source_datasets_registered():
    expected = (
        "EHT_BLACK_HOLES",
        "MUON_G2_2023",
        "GW170817",
        "HIGGS_LHC",
        "QUANTUM_HALL_1980",
        "SUPERFLUID_HE4_LAMBDA",
        "BEC_RUBIDIUM_1995",
        "STERN_GERLACH_1922",
        "FLAG_QCD_2024",
        "LAMB_SHIFT_2019",
    )
    assert len(datasets.DATASETS) >= 122
    for key in expected:
        ds = datasets.find(key)
        assert ds.key == key
        assert len(ds.measurements) >= 1
        assert ds.source.citation


def test_pure_python_dirac_pauli_eigen_and_qft_rg_solvers():
    # 1D Harmonic Oscillator eigenvalues: 0.5, 1.5, 2.5
    ho = pe.EigenSolver1D(x_min=-7.0, x_max=7.0, n_grid=250, potential=lambda x: 0.5 * x * x)
    vals, _ = ho.solve(n_states=3)
    assert abs(vals[0] - 0.5) < 5e-3
    assert abs(vals[1] - 1.5) < 5e-3
    assert abs(vals[2] - 2.5) < 5e-3

    # Hydrogen radial l=0 ground state: -0.5 Ha
    _, h_vals, _ = pe.radial_bound_states(lambda r: -1.0 / r, r_max=25.0, n_grid=300, l=0, n_states=2)
    assert abs(h_vals[0] + 0.5) < 5e-3
    assert abs(h_vals[1] + 0.125) < 5e-3

    # Helium Hartree-Fock ground state (~ -2.86 Ha)
    hf = pe.helium_hartree_fock(z=2.0, n_grid=200, r_max=10.0)
    assert -2.87 < hf["total_energy_ha"] < -2.84

    # 1+1D Dirac free packet unitarity
    dw = pe.DiracWave1D.gaussian_packet(128, 32.0, x0=-4.0, sigma=2.0, k0=1.2)
    n0 = dw.norm()
    dw.step(dt=0.05, steps=20)
    assert abs(dw.norm() - n0) < 1e-11
    assert dw.backend == "python"

    # Pauli Larmor spin-1/2 precession
    inv_r2 = 1.0 / math.sqrt(2.0)
    ps = pe.PauliSpinSolver(chi=(complex(inv_r2, 0.0), complex(inv_r2, 0.0)))
    ps.step(dt=math.pi / 40.0, b_field=lambda t: (0.0, 0.0, 2.0), steps=10)
    bx, by, bz = ps.bloch_vector()
    assert abs(bx * bx + by * by + bz * bz - 1.0) < 1e-12

    # 2-loop QCD asymptotic freedom running and 1D Casimir Abel sum
    flow = pe.run_rg_flow(lambda a: pe.qcd_beta(a, n_f=5, loops=2), 0.1183, 91.1876, 1000.0, steps=200)
    assert 0.084 < flow["alpha1"] < 0.089
    cas = pe.casimir_vacuum_energy(length=1.0, c=1.0, hbar=1.0)
    assert cas["rel_error"] < 1e-4


def test_fit_scene_recovers_parameter_and_fisher_uncertainty():
    src = """scene "Drop calibration"
tier 10
let grav = 8.0 m/s^2
step 0.5 s
variable y
  start 0 m
variable v
  start 0 m/s
equation dy y.t = v
equation dv v.t = grav
stop at 2 s
ask drop_dist = y.value
ask end_speed = v.value
"""
    res = pe.fit_scene(
        src,
        {"grav": (8.0, 1.0, 20.0)},
        {"drop_dist": (19.62, 0.05), "end_speed": (19.62, 0.05)},
        max_evals=50,
    )
    assert res.ok and res.converged
    assert abs(res.parameters["grav"] - 9.81) < 1e-3
    assert res.uncertainties["grav"] is not None
    assert abs(res.uncertainties["grav"] - 0.017678) < 1e-3


def test_workbench_http_and_mcp_new_endpoints():
    status, _, body = dispatch_request("GET", "/api/assumption-space")
    assert status == 200
    aspace = json.loads(body)
    assert aspace["ok"] and aspace["counts"]["total"] >= 660
    assert aspace["counts"]["bendable"] >= 42

    pend = Path("worlds/action/ROD_PENDULUM.scene").read_text(encoding="utf-8")
    status, _, body = dispatch_request(
        "POST", "/api/phase", json.dumps({"source": pend, "file": "worlds/action/ROD_PENDULUM.scene"}).encode()
    )
    assert status == 200
    ph = json.loads(body)
    assert ph["ok"] and len(ph["panels"]) >= 1

    srv = MCPServer()
    listing = srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = {t["name"] for t in listing["result"]["tools"]}
    assert {"physics_fit_scene", "physics_assumption_space", "physics_compare_universe"} <= names


def test_new_unsolved_tier_and_dataset_worlds_run():
    paths = (
        "worlds/equations/QCD_ALPHA_S_RUNNING.scene",
        "worlds/equations/QED_ALPHA_RUNNING.scene",
        "worlds/equations/ELECTROWEAK_HIGGS_COUPLING.scene",
        "worlds/equations/PAULI_LARMOR_PRECESSION.scene",
        "worlds/equations/HYDROGEN_RADIAL_SHOOTING.scene",
        "worlds/equations/GW170817_CHIRP.scene",
        "worlds/equations/EHT_SHADOW_SCALING.scene",
        "worlds/equations/BEC_CONDENSATE_FRACTION.scene",
        "worlds/equations/QUANTUM_HALL_PLATEAUS.scene",
        "worlds/equations/STERN_GERLACH_DEFLECTION.scene",
        "worlds/equations/LAMB_SHIFT_PROTON_RADIUS.scene",
        "worlds/equations/HE4_LAMBDA_SCALING.scene",
        "worlds/fields/CASIMIR_VACUUM_MODES.scene",
        "worlds/fields/RELATIVISTIC_KG_PACKET.scene",
    )
    for rel in paths:
        res = pe.run_file(Path(rel))
        assert res.ok, f"{rel} failed: {res.report}"
        assert len(res.answers) >= 1
