"""End-to-end compilation, execution, blind-swap proof, and media bundle tests for 6 complex `.scene` worlds."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import pytest

from simulation.api.exec_bundle import solve_and_bundle
from simulation.language import pipeline
from simulation.language.analysis import answers as answers_mod
from simulation.language.analysis import run_core

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "worlds" / "general"

COMPLEX_SCENES = (
    "BLIND_CLOTH_SCULPTED_CAD_TET_ACOUSTIC.scene",
    "BLIND_OBSTACLE_SWAP_DISCOVERY.scene",
    "TURBULENT_SST_BAFFLED_CAVITY_ACOUSTIC.scene",
    "REACTING_ZND_DETONATION_AND_BLAST.scene",
    "ADAPTIVE_3D_CAD_FLANGE_TET_FEM.scene",
    "BENT_TWELVE_BODY_CHAOTIC_SWARM.scene",
)

EXPECTED_BUNDLE_ENTRIES = (
    "00_source.scene",
    "08_solution.json",
    "manifest.json",
    "principles.txt",
    "solution.json",
    "trajectory.csv",
    "phase.svg",
    "phase_analytics.json",
    "film.mp4",
)


def _check_finite_json(obj: object, path: str = "$") -> None:
    if isinstance(obj, bool) or obj is None or isinstance(obj, str):
        return
    if isinstance(obj, (int, float)):
        assert math.isfinite(float(obj)), f"non-finite value at {path}: {obj!r}"
        return
    if isinstance(obj, list):
        for idx, item in enumerate(obj):
            _check_finite_json(item, f"{path}[{idx}]")
        return
    if isinstance(obj, dict):
        for key, val in obj.items():
            _check_finite_json(val, f"{path}.{key}")


def _assert_valid_bundle(out_dir: Path, result: dict) -> None:
    assert result.get("ok") is True, result
    entries = {p.name for p in out_dir.iterdir()}
    for required in EXPECTED_BUNDLE_ENTRIES:
        assert required in entries, f"missing {required} in {sorted(entries)}"

    phase_svgs = sorted(out_dir.rglob("phase.svg"))
    assert phase_svgs, f"no phase.svg found under {out_dir}"
    svg_text = phase_svgs[0].read_text(encoding="utf-8")
    assert "<svg" in svg_text and len(svg_text) > 200
    assert any(tag in svg_text for tag in ("<path", "<polyline", "<line", "<circle")), (
        "phase.svg contains no plotted geometry"
    )

    analytics_files = sorted(out_dir.rglob("phase_analytics.json"))
    assert analytics_files, f"no phase_analytics.json found under {out_dir}"
    analytics = json.loads(analytics_files[0].read_text(encoding="utf-8"))
    _check_finite_json(analytics)

    mp4_files = sorted(out_dir.rglob("film.mp4"))
    assert mp4_files, f"no film.mp4 found under {out_dir}"
    mp4 = mp4_files[0]
    assert mp4.stat().st_size > 1024
    ffprobe = shutil.which("ffprobe")
    if ffprobe is not None:
        probe = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=codec_type,width,height,duration",
                "-of",
                "json",
                str(mp4),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        info = json.loads(probe.stdout)
        streams = info.get("streams") or []
        assert streams and streams[0].get("codec_type") == "video"
        assert int(streams[0].get("width", 0)) > 0
        assert int(streams[0].get("height", 0)) > 0
        assert float(streams[0].get("duration", 0.0)) > 0.0


def test_world_entity_rejects_obstacle_list_slots() -> None:
    """Cloth and tet entities disallow obstacle-list arguments so discovery stays blind."""
    src = """scene "Forbidden obstacle list"
tier 10
axes 3
step 0.02 s
stop at 0.04 s

unified_world Arena

world_entity Drape
  world Arena
  kind cloth
  obstacles Ridge
"""
    checked = pipeline.check(src, file="forbidden.scene")
    assert checked.errors, "expected compile error for obstacle-list slot on world_entity"


@pytest.mark.slow
@pytest.mark.parametrize("scene_name", COMPLEX_SCENES)
def test_complex_scene_bundles_cleanly(scene_name: str, tmp_path: Path) -> None:
    """Each complex general `.scene` compiles, executes, and produces a valid video bundle."""
    scene_path = WORLDS / scene_name
    assert scene_path.is_file()
    source = scene_path.read_text(encoding="utf-8")
    out_dir = tmp_path / scene_path.stem
    res = solve_and_bundle(
        source,
        out_dir,
        file=str(scene_path),
        folder=WORLDS,
        video=True,
        verbose=False,
    )
    _assert_valid_bundle(out_dir, res)


def test_blind_obstacle_swap_discovery_differs() -> None:
    """Scene 1 and Scene 2 drop the same blind cloth and discover distinct targets and times."""
    p_a = WORLDS / "BLIND_CLOTH_SCULPTED_CAD_TET_ACOUSTIC.scene"
    p_b = WORLDS / "BLIND_OBSTACLE_SWAP_DISCOVERY.scene"
    ca = pipeline.check(p_a.read_text(encoding="utf-8"), file=str(p_a), folder=WORLDS)
    cb = pipeline.check(p_b.read_text(encoding="utf-8"), file=str(p_b), folder=WORLDS)
    assert not ca.errors and ca.form is not None
    assert not cb.errors and cb.form is not None

    ra = run_core.run(ca.form)
    rb = run_core.run(cb.form)
    assert ra.ok and rb.ok

    arena_a = ra.scene._general_solvers["Arena"]
    arena_b = rb.scene._general_solvers["Arena"]
    cloth_a = ra.scene._general_solvers["Drape"].entity.mesh
    cloth_b = rb.scene._general_solvers["Drape"].entity.mesh

    # Blindness invariant: zero obstacle lists ever attached to ClothMesh3D.
    assert not cloth_a.spheres and not cloth_a.boxes and not cloth_a._tri_obstacles
    assert not cloth_b.spheres and not cloth_b.boxes and not cloth_b._tri_obstacles

    sum_a = arena_a.summary()
    sum_b = arena_b.summary()
    assert sum_a["first_contact_target"] is not None
    assert sum_b["first_contact_target"] is not None
    assert sum_a["first_contact_target"] != sum_b["first_contact_target"]
    assert sum_a["first_contact_time_s"] is not None
    assert sum_b["first_contact_time_s"] is not None
    assert abs(sum_a["first_contact_time_s"] - sum_b["first_contact_time_s"]) > 1e-3
    assert sum_a["peak_tet_deflection_m"] > 0.0
    assert sum_a["peak_acoustic_pressure_Pa"] > 0.0


def test_turbulent_reacting_and_adaptive_fem_readouts() -> None:
    """Verify emergent physics readouts for turbulent SST, reacting ZND/blast, and 3D CAD FEM."""
    p_turb = WORLDS / "TURBULENT_SST_BAFFLED_CAVITY_ACOUSTIC.scene"
    ct = pipeline.check(p_turb.read_text(encoding="utf-8"), file=str(p_turb), folder=WORLDS)
    assert not ct.errors and ct.form is not None
    rt = run_core.run(ct.form)
    assert rt.ok, rt.errors
    ans_t = {q.label: float(answers_mod.answer(rt, q).value.value) for q in ct.form.questions}
    assert ans_t["max_nu_t"] > 0.0
    assert ans_t["wall_shear"] > 0.0
    assert ans_t["flow_peak_pressure"] > 0.0
    assert ans_t["mic_peak"] > 0.0

    p_react = WORLDS / "REACTING_ZND_DETONATION_AND_BLAST.scene"
    cr = pipeline.check(p_react.read_text(encoding="utf-8"), file=str(p_react), folder=WORLDS)
    assert not cr.errors and cr.form is not None
    rr = run_core.run(cr.form)
    assert rr.ok, rr.errors
    ans_r = {q.label: float(answers_mod.answer(rr, q).value.value) for q in cr.form.questions}
    assert abs(ans_r["detonation_speed"] - ans_r["cj_speed"]) / ans_r["cj_speed"] < 0.05
    assert ans_r["detonation_peak_p"] > 10.0
    assert ans_r["detonation_burn"] > 0.4
    assert ans_r["blast_burn"] > 0.99

    p_fem = WORLDS / "ADAPTIVE_3D_CAD_FLANGE_TET_FEM.scene"
    cf = pipeline.check(p_fem.read_text(encoding="utf-8"), file=str(p_fem), folder=WORLDS)
    assert not cf.errors and cf.form is not None
    rf = run_core.run(cf.form)
    assert rf.ok, rf.errors
    ans_f = {q.label: float(answers_mod.answer(rf, q).value.value) for q in cf.form.questions}
    assert ans_f["conforming"] == 1.0
    assert ans_f["final_tets"] > ans_f["initial_tets"]
    assert ans_f["splits"] > 0.0
    assert ans_f["min_dihedral_deg"] > 5.0
    assert ans_f["u_peak"] > 0.0
