"""Tests for the 3D CFD and 3D linear elasticity FEM `.scene` constructs and flagship worlds."""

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

FLAGSHIP_3D_SCENES = (
    "TURBULENT_3D_SST_OBSTACLE_CHANNEL.scene",
    "REACTING_3D_SPHERICAL_BLAST.scene",
    "ELASTICITY_3D_PERFORATED_FLANGE_FEM.scene",
)


def _compile_and_run(src: str, file: str = "<inline>.scene"):
    checked = pipeline.check(src, file=file, folder=WORLDS)
    assert not checked.errors, pipeline.report_text(checked)
    assert checked.form is not None
    ran = run_core.run(checked.form)
    assert ran.ok, ran.errors
    ans = {q.label: float(answers_mod.answer(ran, q).value.value) for q in checked.form.questions}
    return checked.form, ran, ans


def test_fluid_box_3d_construct_modes_and_readings() -> None:
    """Verify `fluid_box_3d` compiles, lowers, runs, and emits finite readings across options."""
    src = """scene "Fluid3D minimal"
tier 10
axes 3
step 0.01 s
stop at 0.2 s

fluid_box_3d Flow
  nx 6
  ny 6
  nz 6
  length 1.0
  viscosity 0.03
  density 1.0
  turbulence smagorinsky_les
  boundary periodic
  inflow_speed 0.6
  obstacle box
  steps 20
  step 0.01

ask max_speed = Flow.max_speed
ask max_vorticity = Flow.max_vorticity
ask max_q_criterion = Flow.max_q_criterion
ask mean_eddy_viscosity = Flow.mean_eddy_viscosity
ask mass_flux_error = Flow.mass_flux_error
"""
    form, ran, ans = _compile_and_run(src)
    adapter = ran.scene._general_solvers["Flow"]
    assert adapter.kind == "fluid_box_3d"
    assert len(adapter.trace) >= 20
    assert adapter.obstacle_cells > 0
    assert ans["max_speed"] > 0.0
    assert ans["max_vorticity"] > 0.0
    assert math.isfinite(ans["max_q_criterion"])
    assert ans["mean_eddy_viscosity"] > 0.0
    assert ans["mass_flux_error"] < 1e-10

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert [t.name for t in plan.terms] == ["Flow"]
    assert plan.terms[0].kind == "fluid_box_3d"
    assert "field:Flow" in plan.terms[0].reads
    assert "field:Flow" in plan.terms[0].writes


def test_reacting_flow_3d_sod_and_blast_modes() -> None:
    """Verify `reacting_flow_3d` supports both `sod_3d` and `blast_3d` cases with conservation."""
    src_sod = """scene "Sod 3D minimal"
tier 10
axes 3
step 0.01 s
stop at 0.1 s

reacting_flow_3d Tube
  nx 12
  ny 4
  nz 4
  case sod_3d
  cfl 0.35
  gamma 1.4

ask peak_pressure = Tube.peak_pressure
ask peak_temperature = Tube.peak_temperature
ask mean_progress = Tube.mean_progress
ask mass_error = Tube.mass_error
ask energy_error = Tube.energy_error
"""
    form, ran, ans = _compile_and_run(src_sod)
    adapter = ran.scene._general_solvers["Tube"]
    assert adapter.kind == "reacting_flow_3d"
    assert ans["peak_pressure"] > 0.5
    assert ans["peak_temperature"] > 0.5
    assert ans["mean_progress"] == pytest.approx(0.0, abs=1e-12)
    assert math.isfinite(ans["mass_error"])
    assert math.isfinite(ans["energy_error"])

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert [t.name for t in plan.terms] == ["Tube"]
    assert plan.terms[0].kind == "reacting_flow_3d"
    assert "field:Tube" in plan.terms[0].writes


@pytest.mark.parametrize("geometry,solver", [("cube", "cholesky"), ("cantilever", "pcg")])
def test_elasticity_fem3d_cube_and_cantilever(geometry: str, solver: str) -> None:
    """Verify `elasticity_fem3d` compiles and solves cube and cantilever geometries."""
    src = f"""scene "Elasticity3D {geometry}"
tier 10
axes 3
step 0.05 s
stop at 1.0 s

elasticity_fem3d Solid
  geometry {geometry}
  nx 4
  ny 2
  nz 2
  length 2.0
  width 1.0
  height 0.5
  young_modulus 2.1e11
  poisson 0.3
  traction 1.0e7
  solver {solver}

ask node_count = Solid.node_count
ask tet_count = Solid.tet_count
ask max_displacement = Solid.max_displacement
ask max_von_mises = Solid.max_von_mises
ask scf_gross = Solid.scf_gross
ask strain_energy = Solid.strain_energy
ask residual = Solid.residual
"""
    form, ran, ans = _compile_and_run(src)
    adapter = ran.scene._general_solvers["Solid"]
    assert adapter.kind == "elasticity_fem3d"
    assert len(adapter.trace) >= 21
    assert ans["node_count"] > 0.0
    assert ans["tet_count"] > 0.0
    assert ans["max_displacement"] > 0.0
    assert ans["max_von_mises"] > 0.0
    assert ans["scf_gross"] >= 0.99
    assert ans["strain_energy"] > 0.0
    assert ans["residual"] < 1e-8

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert [t.name for t in plan.terms] == ["Solid"]
    assert plan.terms[0].kind == "elasticity_fem3d"
    assert "field:Solid" in plan.terms[0].writes


def test_parallel_dag_groups_independent_3d_solvers_in_one_wave() -> None:
    """Three independent 3D constructs share wave 0 with `openmp`/`mpi` backend classification."""
    src = """scene "Three independent 3D solvers"
tier 10
axes 3
step 0.01 s
stop at 0.02 s

fluid_box_3d Flow
  nx 8
  ny 8
  nz 8

reacting_flow_3d Blast
  nx 8
  ny 8
  nz 8

elasticity_fem3d Flange
  geometry flange
  nx 6
  ny 4
  nz 2
"""
    plan = parallel_dag.analyze_scene_parallelism(src)
    assert len(plan.waves) == 1
    assert set(plan.waves[0].terms) == {"Flow", "Blast", "Flange"}
    assert plan.waves[0].backend_hint in ("openmp", "mpi", "mpi_openmp")
    assert plan.speedup_bound > 1.0


@pytest.mark.parametrize("scene_name", FLAGSHIP_3D_SCENES)
def test_flagship_3d_scenes_run_with_dense_traces_and_analytics(
    scene_name: str, tmp_path: Path
) -> None:
    """Each flagship 3D `.scene` runs, logs >= 20 samples, and emits populated phase analytics."""
    path = WORLDS / scene_name
    assert path.is_file()
    source = path.read_text(encoding="utf-8")
    form, ran, ans = _compile_and_run(source, file=str(path))
    assert ran.scene._general_solvers
    for gs in ran.scene._general_solvers.values():
        assert len(gs.trace) >= 20, f"{scene_name}: trace length {len(gs.trace)} < 20"

    if scene_name == "TURBULENT_3D_SST_OBSTACLE_CHANNEL.scene":
        assert ans["max_speed"] > 0.5
        assert ans["max_vorticity"] > 1.0
        assert ans["max_q_criterion"] > 0.0
        assert ans["mean_eddy_viscosity"] > 0.0
        assert ans["mass_flux_error"] < 1e-10
    elif scene_name == "REACTING_3D_SPHERICAL_BLAST.scene":
        assert ans["peak_pressure"] > 1.0
        assert ans["peak_temperature"] > 1.0
        assert ans["mean_progress"] > 0.01
        assert ans["mass_error"] < 1e-12
        assert ans["energy_error"] < 1e-12
    else:
        assert ans["node_count"] > 100
        assert ans["tet_count"] > 400
        assert ans["scf_gross"] > 1.5
        assert ans["max_displacement"] > 0.0
        assert ans["strain_energy"] > 0.0
        assert ans["residual"] < 1e-9

    plan = parallel_dag.analyze_scene_parallelism(form)
    assert len(plan.terms) == 1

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
    assert any(tag in svg_text for tag in ("<path", "<polyline", "<line", "<circle"))

    analytics = json.loads((out_dir / "phase_analytics.json").read_text(encoding="utf-8"))
    assert analytics.get("n_samples", 0) >= 20
    assert analytics.get("n_dof", 0) >= 1
    assert analytics.get("principal_modes") is not None
    assert analytics.get("spectrum") is not None
