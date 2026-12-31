"""Tests for external `mesh_file` loading on `world_entity` and the 4-level blind cascade scene."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from simulation.api.interop import export_glb_mesh
from simulation.language import pipeline
from simulation.language.analysis import answers as answers_mod
from simulation.language.analysis import run_core
from simulation.solvers.cad_author import BoxPart, CADDocument
from simulation.solvers.geometry import load_stl_triangles

ROOT = Path(__file__).resolve().parents[1]
CASCADE_SCENE = ROOT / "worlds" / "films" / "LONGFORM_MULTILEVEL_BLIND_CASCADE.scene"
FLANGE_STL = ROOT / "worlds" / "parts" / "flange_deflector.stl"


def _assert_finite(obj: object, path: str = "$") -> None:
    if isinstance(obj, bool) or obj is None or isinstance(obj, str):
        return
    if isinstance(obj, (int, float)):
        assert math.isfinite(float(obj)), f"non-finite value at {path}: {obj!r}"
        return
    if isinstance(obj, list):
        for idx, item in enumerate(obj):
            _assert_finite(item, f"{path}[{idx}]")
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_finite(v, f"{path}.{k}")


def test_flange_deflector_stl_is_multi_feature_cad() -> None:
    """Confirm `worlds/parts/flange_deflector.stl` exists and holds rich triangle geometry."""
    assert FLANGE_STL.is_file()
    tris = load_stl_triangles(FLANGE_STL.read_bytes())
    assert len(tris) >= 1000, f"expected multi-feature flange mesh, got {len(tris)} tris"
    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]
    assert max(xs) - min(xs) > 1.0
    assert max(ys) - min(ys) > 0.5
    assert max(zs) - min(zs) > 1.0


def test_mesh_file_loads_stl_obj_and_glb(tmp_path: Path) -> None:
    """Verify `world_entity kind mesh_file` loads `.stl`, `.obj`, and `.glb` into `CADSolidEntity`."""
    doc = CADDocument("block")
    doc.add_part(BoxPart("blk", size=(0.8, 0.3, 0.8), center=(0.0, 0.0, 0.0)))
    stl_p = tmp_path / "block.stl"
    obj_p = tmp_path / "block.obj"
    glb_p = tmp_path / "block.glb"
    doc.export_stl(stl_p, resolution=8, binary=True)
    doc.export_obj(obj_p, resolution=8)
    verts, tris = doc.extract_surface(resolution=8)
    export_glb_mesh({"name": "block", "vertices": verts, "triangles": tris}, glb_p)

    for mesh_path in (stl_p, obj_p, glb_p):
        src = f"""scene "Load {mesh_path.suffix}"
  no_evidence "unit test for mesh_file loader"
tier 10
axes 3
step 0.02 s
stop at 0.04 s

unified_world Arena

world_entity Obstacle
  world Arena
  kind mesh_file
  mesh_file "{mesh_path}"
  x 0.0
  y 1.0
  z 0.0

ask bvh_triangles = Arena.bvh_triangles
"""
        checked = pipeline.check(src, file=f"test_{mesh_path.suffix}.scene", folder=tmp_path)
        assert not checked.errors and checked.form is not None, checked.errors
        ran = run_core.run(checked.form)
        assert ran.ok, ran.errors
        obs = ran.scene._general_solvers["Obstacle"].entity
        assert obs.kind == "cad"
        assert obs.vertex_count() > 0
        assert len(obs.live_triangles()) > 0
        assert ran.scene._general_solvers["Arena"].world.spatial_index.triangle_count > 0


def test_mesh_file_rejects_missing_or_empty_path() -> None:
    """Confirm missing or empty `mesh_file` fails cleanly and does not pass silently."""
    src_empty = """scene "Empty mesh_file"
  no_evidence "unit test"
tier 10
axes 3
step 0.02 s
stop at 0.04 s

unified_world Arena

world_entity Obstacle
  world Arena
  kind mesh_file
"""
    checked = pipeline.check(src_empty, file="empty_mesh.scene")
    assert not checked.errors and checked.form is not None
    ran = run_core.run(checked.form)
    assert not ran.ok

    src_missing = """scene "Missing mesh_file"
  no_evidence "unit test"
tier 10
axes 3
step 0.02 s
stop at 0.04 s

unified_world Arena

world_entity Obstacle
  world Arena
  kind mesh_file
  mesh_file "worlds/parts/does_not_exist_12345.stl"
"""
    checked2 = pipeline.check(src_missing, file="missing_mesh.scene")
    assert not checked2.errors and checked2.form is not None
    ran2 = run_core.run(checked2.form)
    assert not ran2.ok


def test_multilevel_cascade_rejects_obstacle_list_on_cloth_or_tet() -> None:
    """Confirm cloth and tet entities still reject explicit obstacle lists."""
    for kind in ("cloth", "tet"):
        src = f"""scene "No obstacle list on {kind}"
  no_evidence "blind contact invariant"
tier 10
axes 3
step 0.02 s
stop at 0.04 s

unified_world Arena

world_entity Actor
  world Arena
  kind {kind}
  obstacles Deflector
"""
        checked = pipeline.check(src, file=f"no_obs_{kind}.scene")
        assert checked.errors, f"expected compile error for obstacles slot on {kind}"


@pytest.mark.slow
def test_multilevel_blind_cascade_scene_physics_and_dual_mics() -> None:
    """Run the pure `.scene` 4-level cascade and verify blind contact, beam bow, and mic lag."""
    assert CASCADE_SCENE.is_file()
    source = CASCADE_SCENE.read_text(encoding="utf-8")
    checked = pipeline.check(source, file=str(CASCADE_SCENE), folder=CASCADE_SCENE.parent)
    assert not checked.errors and checked.form is not None, checked.errors

    ran = run_core.run(checked.form)
    assert ran.ok, ran.errors

    drape_mesh = ran.scene._general_solvers["Drape"].entity.mesh
    assert not drape_mesh.spheres and not drape_mesh.boxes and not drape_mesh._tri_obstacles

    arena = ran.scene._general_solvers["Arena"].world
    summary = arena.summary()
    by_target = summary["discovered_contacts_by_target"]
    assert by_target.get("Deflector", 0) > 0, f"no blind contact on Deflector: {by_target}"
    assert by_target.get("Ridge", 0) > 0, f"no blind contact on Ridge: {by_target}"
    assert by_target.get("Beam", 0) > 0, f"no blind contact on Beam: {by_target}"
    assert summary["total_contact_impulse_Ns"] > 0.0
    assert summary["peak_acoustic_pressure_Pa"] > 0.0
    assert summary["bvh_triangles"] >= 3000

    # Verify both microphone histories show causal arrival lag (MicFar after MicNear).
    near_t, near_p = ran.scene._general_solvers["MicNear"].history()
    far_t, far_p = ran.scene._general_solvers["MicFar"].history()
    near_pk = max(abs(v) for v in near_p)
    far_pk = max(abs(v) for v in far_p)
    assert near_pk > 0.0 and far_pk > 0.0
    near_arr = next(t for t, v in zip(near_t, near_p) if abs(v) >= 0.05 * near_pk)
    far_arr = next(t for t, v in zip(far_t, far_p) if abs(v) >= 0.05 * far_pk)
    assert far_arr > near_arr, f"expected causal delay MicFar > MicNear: {far_arr} vs {near_arr}"

    ans = {q.label: float(answers_mod.answer(ran, q).value.value) for q in checked.form.questions}
    assert ans["deflector_contacts"] > 0.0
    assert ans["ridge_contacts"] > 0.0
    assert ans["beam_contacts"] > 0.0
    assert ans["mic_near_peak"] > ans["mic_far_peak"] > 0.0


def test_rendered_bundle_phase_analytics_schema() -> None:
    """When the rendered bundle exists on disk, verify full `analyze_phase_space` schema."""
    bundle_dir = Path(
        "/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_MULTILEVEL_BLIND_CASCADE"
    )
    pa_path = bundle_dir / "phase_analytics.json"
    if not pa_path.is_file():
        pytest.skip("rendered cascade bundle not present on this checkout")
    data = json.loads(pa_path.read_text(encoding="utf-8"))
    _assert_finite(data)
    for key in (
        "principal_modes",
        "fixed_points",
        "poincare_section",
        "lyapunov",
        "action_integral",
        "spectrum",
        "emergent_discoveries",
        "time_series",
    ):
        assert key in data, f"missing {key} in phase_analytics.json"
    assert data["principal_modes"].get("canonical_symplectic") is True
    assert data["emergent_discoveries"]["mic_arrival_lag_s"] > 0.0
