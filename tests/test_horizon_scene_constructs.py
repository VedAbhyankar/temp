"""Tests for `nonlinear_fem3d` and `unstructured_cfd_3d` `.scene` constructs and flagships."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from simulation.api.exec_bundle import solve_and_bundle
from simulation.language import pipeline
from simulation.language.analysis import answers as answers_mod
from simulation.language.analysis import parallel_dag, run_core

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "worlds" / "general"

FLAGSHIP_HORIZON_SCENES = (
    "NONLINEAR_3D_HYPERELASTIC_CONTACT_FEM.scene",
    "UNSTRUCTURED_3D_BODYFITTED_FVM.scene",
)


def _compile_and_run(src: str, file: str = "<inline>.scene"):
    checked = pipeline.check(src, file=file, folder=WORLDS)
    assert not checked.errors, pipeline.report_text(checked)
    assert checked.form is not None
    ran = run_core.run(checked.form)
    assert ran.ok, ran.errors
    ans = {q.label: float(answers_mod.answer(ran, q).value.value) for q in checked.form.questions}
    return checked.form, ran, ans


@pytest.mark.parametrize("model", ["p2_elastic", "neohookean", "j2_plastic", "contact"])
def test_nonlinear_fem3d_all_models(model: str) -> None:
    src = f"""scene "Nonlinear FEM3D {model}"
tier 10
axes 3
step 0.05 s
stop at 1.0 s

nonlinear_fem3d Solid
  model {model}
  nx 2
  ny 1
  nz 1
  length 1.0
  width 0.5
  height 0.5
  young_modulus 1.0e6
  poisson 0.3
  yield_stress 2.5e5
  hardening 2.0e4
  traction 1.0e4
  stretch 1.15
  friction 0.3
  load_steps 3
  solver cholesky

ask node_count = Solid.node_count
ask tet_count = Solid.tet_count
ask max_displacement = Solid.max_displacement
ask max_von_mises = Solid.max_von_mises
ask peak_stress = Solid.peak_stress
ask plastic_strain = Solid.plastic_strain
ask min_gap = Solid.min_gap
ask contact_force = Solid.contact_force
ask strain_energy = Solid.strain_energy
ask residual = Solid.residual
ask newton_iters = Solid.newton_iters
"""
    form, ran, ans = _compile_and_run(src)
    adapter = ran.scene._general_solvers["Solid"]
    assert adapter.kind == "nonlinear_fem3d"
    assert len(adapter.trace) >= 21
    assert ans["node_count"] > 0.0
    assert ans["tet_count"] > 0.0
    assert ans["max_displacement"] > 0.0
    assert ans["peak_stress"] > 0.0
    assert ans["strain_energy"] > 0.0
    assert math.isfinite(ans["residual"]) and ans["residual"] < 1e-6
    assert ans["newton_iters"] >= 1.0
    if model == "j2_plastic":
        assert ans["plastic_strain"] > 0.0
    if model == "contact":
        assert ans["min_gap"] >= -1e-6
        assert ans["contact_force"] > 0.0

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert [t.name for t in plan.terms] == ["Solid"]
    assert plan.terms[0].kind == "nonlinear_fem3d"
    assert "field:Solid" in plan.terms[0].writes


@pytest.mark.parametrize(
    "mode,geometry",
    [
        ("diffusion", "sphere"),
        ("incompressible", "duct"),
        ("compressible", "duct"),
    ],
)
def test_unstructured_cfd_3d_all_modes(mode: str, geometry: str) -> None:
    src = f"""scene "Unstructured CFD3D {mode} {geometry}"
tier 10
axes 3
step 0.05 s
stop at 1.0 s

unstructured_cfd_3d Flow
  mode {mode}
  geometry {geometry}
  nx 3
  ny 2
  nz 2
  length 2.0
  viscosity 0.15
  inflow_speed 0.5
  steps 20
  cfl 0.4

ask cell_count = Flow.cell_count
ask face_count = Flow.face_count
ask closure_error = Flow.closure_error
ask mass_residual = Flow.mass_residual
ask mass_flux_error = Flow.mass_flux_error
ask mass_error = Flow.mass_error
ask energy_error = Flow.energy_error
ask peak_pressure = Flow.peak_pressure
ask max_speed = Flow.max_speed
"""
    form, ran, ans = _compile_and_run(src)
    adapter = ran.scene._general_solvers["Flow"]
    assert adapter.kind == "unstructured_cfd_3d"
    assert len(adapter.trace) >= 21
    assert ans["cell_count"] > 0.0
    assert ans["face_count"] > 0.0
    assert ans["closure_error"] < 1e-12
    assert math.isfinite(ans["peak_pressure"])
    if mode == "incompressible":
        assert ans["mass_residual"] < 1e-10
        assert ans["max_speed"] > 0.0
    if mode == "compressible":
        assert ans["mass_error"] < 1e-12
        assert ans["energy_error"] < 1e-12
        assert ans["max_speed"] > 0.0

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert [t.name for t in plan.terms] == ["Flow"]
    assert plan.terms[0].kind == "unstructured_cfd_3d"
    assert "field:Flow" in plan.terms[0].writes


def test_parallel_dag_groups_horizon_solvers_in_one_wave() -> None:
    src = """scene "Horizon independent solvers"
tier 10
axes 3
step 0.05 s
stop at 1.0 s

nonlinear_fem3d Solid
  model neohookean
  nx 1
  ny 1
  nz 1

unstructured_cfd_3d Flow
  mode diffusion
  geometry duct
  nx 3
  ny 2
  nz 2
"""
    plan = parallel_dag.analyze_scene_parallelism(src)
    assert len(plan.waves) == 1
    assert set(plan.waves[0].terms) == {"Solid", "Flow"}
    assert plan.waves[0].backend_hint in ("openmp", "mpi", "mpi_openmp")
    assert plan.speedup_bound > 1.0


@pytest.mark.parametrize("scene_name", FLAGSHIP_HORIZON_SCENES)
def test_flagship_horizon_scenes_bundle_and_analytics(scene_name: str, tmp_path: Path) -> None:
    path = WORLDS / scene_name
    assert path.is_file()
    source = path.read_text(encoding="utf-8")
    form, ran, ans = _compile_and_run(source, file=str(path))
    assert ran.scene._general_solvers
    for gs in ran.scene._general_solvers.values():
        assert len(gs.trace) >= 20

    if scene_name == "NONLINEAR_3D_HYPERELASTIC_CONTACT_FEM.scene":
        assert ans["node_count"] > 10
        assert ans["tet_count"] >= 6
        assert ans["max_displacement"] > 0.1
        assert ans["peak_stress"] > 0.0
        assert ans["nh_residual"] < 1e-9
        assert ans["min_gap"] >= -1e-6
        assert ans["contact_force"] > 0.0
    else:
        assert ans["cell_count"] > 50
        assert ans["face_count"] > 100
        assert ans["closure_error"] < 1e-12
        assert ans["mass_residual"] < 1e-10
        assert ans["max_speed"] > 0.0

    out_dir = tmp_path / path.stem
    res = solve_and_bundle(
        source,
        out_dir,
        file=str(path),
        folder=WORLDS,
        video=False,
        verbose=False,
    )
    assert res.get("ok") is True, res
    svg_text = (out_dir / "phase.svg").read_text(encoding="utf-8")
    assert "<svg" in svg_text and len(svg_text) > 200
    analytics = json.loads((out_dir / "phase_analytics.json").read_text(encoding="utf-8"))
    assert analytics.get("n_samples", 0) >= 20
    assert analytics.get("n_dof", 0) >= 1
    assert analytics.get("principal_modes") is not None
    assert analytics.get("spectrum") is not None
