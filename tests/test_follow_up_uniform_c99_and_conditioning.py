"""Tests for uniform C99 general-solver coverage, OpenMP target, Smagorinsky LES, G-buffer conditioning, and streaming."""

from __future__ import annotations

import json
import math
from pathlib import Path
import shutil

import pytest

import physics_engine as pe
from simulation.api import cli, engineering, sdk
from simulation.api.exporters import load_npy
from simulation.api.video_conditioning import export_video_conditioning

HAS_CC = bool(shutil.which("cc") or shutil.which("clang") or shutil.which("gcc"))


_SCENES_UNIFORM_C99 = {
    "elastic_solid": """scene "Uniform C99 Elastic Solid"
  no_evidence "uniform C99 parity test"
tier 10
axes 2
step 4.0e-6 s
stop at 4.0e-5 s
elastic_solid Plate
  nx 16
  ny 16
  length 1.0
  material aluminum
  boundary free
  shear_ratio 0.4
ask e = Plate.energy
""",
    "dirac_field": """scene "Uniform C99 Dirac Spinor"
  no_evidence "uniform C99 parity test"
tier 10
axes 1
step 0.05 s
stop at 0.5 s
dirac_field Spinor
  cells 32
  length 10.0
  mass 1.0
  step_height 0.5
ask nrm = Spinor.norm
""",
    "lindblad_system": """scene "Uniform C99 Lindblad Qubit"
  no_evidence "uniform C99 parity test"
tier 10
axes 1
step 0.02 s
stop at 0.4 s
lindblad_system Qubit
  omega 1.5
  drive 0.6
  gamma_relax 0.12
  gamma_dephase 0.05
ask pur = Qubit.purity
""",
    "plasma_mhd": """scene "Uniform C99 MHD Alfven"
  no_evidence "uniform C99 parity test"
tier 10
axes 1
step 0.005 s
stop at 0.05 s
plasma_mhd Alfven
  cells 24
  length 1.0
  mode alfven
  bx 0.75
  eta 0.001
ask en = Alfven.energy
""",
    "vlasov_plasma": """scene "Uniform C99 Vlasov Landau"
  no_evidence "uniform C99 parity test"
tier 10
axes 1
step 0.05 s
stop at 0.25 s
vlasov_plasma Landau
  nx 16
  nv 16
  length 12.566370614
  mode landau
ask en = Landau.energy
""",
    "acoustic_3d": """scene "Uniform C99 3D Acoustics"
  no_evidence "uniform C99 parity test"
tier 10
axes 3
step 1.0e-4 s
stop at 5.0e-4 s
acoustic_3d Room3D
  nx 8
  ny 8
  nz 8
  sound_speed 343.0
  length 1.0
  boundary rigid
ask en = Room3D.energy
""",
    "maxwell_3d": """scene "Uniform C99 3D Maxwell FDTD"
  no_evidence "uniform C99 parity test"
tier 10
axes 3
step 1.0e-10 s
stop at 5.0e-10 s
maxwell_fdtd Cavity3D
  nx 8
  ny 8
  nz 8
  length 1.0
  boundary pec
ask en = Cavity3D.energy
""",
    "bridge_spring": """scene "Uniform C99 Spring-Wave Bridge"
  no_evidence "uniform C99 parity test"
tier 10
axes 1
step 2.0e-4 s
stop at 2.0e-3 s
bridge Lattice
  kind spring_wave
  n_discrete 16
  length 1.0
  mode 2
ask en = Lattice.energy
""",
    "couple_el_ac": """scene "Uniform C99 Coupled Elastic-Acoustic"
  no_evidence "uniform C99 parity test"
tier 10
axes 2
step 4.0e-6 s
stop at 3.2e-5 s
elastic_solid Plate
  nx 12
  ny 12
  length 1.0
  boundary free
acoustic_box Air
  nx 12
  ny 12
  sound_speed 343.0
  length 1.0
  boundary rigid
couple Vibro
  source Plate
  target Air
  mode two_way
  strength 0.05
ask ae = Air.energy
""",
}


@pytest.mark.skipif(not HAS_CC, reason="system C99 compiler not installed")
@pytest.mark.parametrize("name", sorted(_SCENES_UNIFORM_C99))
def test_uniform_c99_parity_all_general_solvers(name: str):
    src = _SCENES_UNIFORM_C99[name]
    cmp_res = engineering.compare_python_vs_c(src, file=f"{name}.scene")
    assert cmp_res["ok"], f"{name} failed: {cmp_res}"
    assert cmp_res["parity_ok"], f"{name} parity failed: {cmp_res}"
    assert math.isfinite(cmp_res["python_value"]) and math.isfinite(cmp_res["c_value"])


@pytest.mark.skipif(not HAS_CC, reason="system C99 compiler not installed")
def test_openmp_target_emits_pragmas_and_compiles(tmp_path: Path):
    src = _SCENES_UNIFORM_C99["elastic_solid"]
    emitted = sdk.emit_scene(src, target="c-omp", file="omp_test.scene")
    assert emitted.ok
    assert "#pragma omp parallel for" in emitted.source_code
    assert emitted.backend == "c99-omp"

    out_bin = tmp_path / "omp_plate"
    res = engineering.compile_to_binary(src, out_bin, openmp=True, file="omp_test.scene")
    assert res["ok"], res
    assert res["openmp_requested"] is True
    assert out_bin.is_file()


def test_smagorinsky_les_fluid_python_and_c99():
    base_src = """scene "Fluid LES Test"
  no_evidence "Smagorinsky LES test"
tier 10
axes 2
step 0.005 s
stop at 0.05 s
fluid_box Tunnel
  nx 16
  ny 16
  length 1.0
  viscosity 0.005
  lid_speed 1.5
  boundary channel
  smagorinsky_cs {cs}
  obstacle_sdf "circle 0.35 0.5 0.14"
ask en = Tunnel.energy
ask ens = Tunnel.enstrophy
"""
    r_lam = sdk.run_scene(base_src.format(cs="0.0"))
    r_les = sdk.run_scene(base_src.format(cs="0.18"))
    assert r_lam.ok and r_les.ok
    em = sdk.emit_scene(base_src.format(cs="0.18"), target="c-omp")
    assert em.ok
    assert "SMAG_CS_H2" in em.source_code
    assert "#pragma omp parallel for" in em.source_code
    if HAS_CC:
        cmp_res = engineering.compare_python_vs_c(base_src.format(cs="0.18"), openmp=True)
        assert cmp_res["ok"], cmp_res
        assert cmp_res["parity_ok"], cmp_res


def test_video_conditioning_gbuffer_exporter_and_cli(tmp_path: Path):
    src = """scene "Conditioning Acoustic Showcase"
  no_evidence "video conditioning export test"
tier 10
axes 2
step 5.0e-5 s
stop at 6.0e-4 s
acoustic_box Chamber
  nx 20
  ny 20
  sound_speed 343.0
  length 1.0
  boundary absorbing
  obstacle_sdf "circle 0.35 0.5 0.14"
microphone Mic
  target Chamber
  x 0.70
  y 0.50
  sample_rate 22050
ask e = Chamber.energy
"""
    out_dir = tmp_path / "cond_out"
    res = export_video_conditioning(src, out_dir, target_frames=6, file="cond.scene")
    assert res["ok"], res
    assert res["frames"] >= 2
    assert res["width"] == 20 and res["height"] == 20

    d_shape, d_vals = load_npy(out_dir / "depth.npy")
    n_shape, n_vals = load_npy(out_dir / "normals.npy")
    f_shape, f_vals = load_npy(out_dir / "optical_flow.npy")
    m_shape, m_vals = load_npy(out_dir / "masks.npy")

    assert d_shape == (res["frames"], 20, 20)
    assert n_shape == (res["frames"], 20, 20, 3)
    assert f_shape == (res["frames"], 20, 20, 2)
    assert m_shape == (res["frames"], 20, 20)
    assert all(v > 0.0 and math.isfinite(v) for v in d_vals)
    # Every normal vector is unit length
    for k in range(0, len(n_vals), 3):
        ln = math.sqrt(n_vals[k] ** 2 + n_vals[k + 1] ** 2 + n_vals[k + 2] ** 2)
        assert abs(ln - 1.0) < 1e-9
    assert all(math.isfinite(v) for v in f_vals)
    # Semantic mask contains obstacle (2.0), probe (3.0), and active wave (1.0)
    mask_set = set(m_vals)
    assert 2.0 in mask_set and 3.0 in mask_set and 1.0 in mask_set

    cam = json.loads((out_dir / "camera_extrinsics.json").read_text(encoding="utf-8"))
    assert cam["schema"] == "physics-engine.video-conditioning.v1"
    assert len(cam["camera_frames"]) == res["frames"]
    assert len(cam["intrinsics_K"]) == 3
    assert (out_dir / "audio.wav").is_file()

    # Verify CLI entrypoint `world export-conditioning`
    scene_file = tmp_path / "cond.scene"
    scene_file.write_text(src, encoding="utf-8")
    cli_out = tmp_path / "cond_cli"
    rc = cli.main(["export-conditioning", str(scene_file), "--out", str(cli_out), "--frames", "4", "--json"])
    assert rc == 0
    assert (cli_out / "camera_extrinsics.json").is_file()


def test_stream_scene_infinite_chunks_and_checkpoint_hashes():
    src = """scene "Streaming Acoustic World"
  no_evidence "streaming chunk test"
tier 10
axes 2
step 5.0e-5 s
stop at 2.0e-4 s
acoustic_box Box
  nx 12
  ny 12
  sound_speed 343.0
  length 1.0
  boundary rigid
ask e = Box.energy
"""
    chunks = list(pe.stream_scene(src, chunk_s=1.0e-4, max_chunks=4, ignore_stop=True))
    assert len(chunks) == 4
    assert chunks[-1]["t_end"] >= 3.9e-4
    hashes = [c["checkpoint_sha256"] for c in chunks]
    assert len(set(hashes)) == 4
    assert chunks[0]["world_state"].fields["Box"].components["p"]
    # Deterministic checkpoint replay
    chunks_replay = list(pe.stream_scene(src, chunk_s=1.0e-4, max_chunks=4, ignore_stop=True))
    assert [c["checkpoint_sha256"] for c in chunks_replay] == hashes
