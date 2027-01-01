"""Tests for fluent `SceneBuilder`, C++-style `scenec`, and commercial binary interop."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe
from simulation.api import enterprise_interop as ei, scenec


def test_scene_builder_harmonic_and_multientity_run_cleanly():
    sb = (
        pe.SceneBuilder("Builder Harmonic Oscillator")
        .tier("10")
        .axes(2)
        .step(0.01, "s")
        .stop_at(0.5, "s")
        .let("k", 4.0, "N/m")
        .coordinate("q", start="1 m", rate="0 m/s")
        .body("Bob", mass="1 kg", place="(q, 0 m)")
        .potential("spring", "1 / 2 * k * q^2")
        .ask("final_x", "Bob.x")
    )
    assert sb.check().ok
    res = sb.run()
    assert res.ok, res.report
    assert res.answers and res.answers[0]["name"] == "final_x"

    me = (
        pe.SceneBuilder("Builder Multi-Entity Coupled")
        .tier("10")
        .axes(2)
        .step(0.005, "s")
        .stop_at(0.02, "s")
        .fluid_box("Flow", nx=12, ny=12, viscosity=0.01, lid_speed=1.0, length=1.0, boundary="cavity")
        .acoustic_box("Room", nx=12, ny=12, sound_speed=343.0, length=1.0, amplitude=1.0, boundary="absorbing")
        .couple("Pair", source="Flow", target="Room", mode="two_way", strength=0.05)
        .microphone("Mic", target="Room", x=0.5, y=0.5, sample_rate=44100)
        .ask("mic_peak", "Mic.peak_pressure")
    )
    res2 = me.run()
    assert res2.ok, res2.report
    assert any(a["name"] == "mic_peak" for a in res2.answers)


def test_scenec_emit_lib_and_compiled_fmu():
    src = (ROOT / "worlds" / "general" / "canonical" / "ROD_PENDULUM.scene").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        lib = scenec.emit_native_library(src, tmp / "lib", name="rod_unit")
        assert lib["ok"] and Path(lib["header"]).is_file() and Path(lib["cmake"]).is_file()
        assert Path(lib["pkgconfig"]).is_file()
        if shutil.which("cc"):
            assert lib["static_lib"] and Path(lib["static_lib"]).is_file()
            assert lib["shared_lib"] and Path(lib["shared_lib"]).is_file()

        fmu_v2 = scenec.emit_compiled_fmu(src, tmp / "RodV2.fmu", model_name="RodV2", fmi_version=2)
        assert fmu_v2["ok"] and fmu_v2["binary_compiled"]
        with zipfile.ZipFile(fmu_v2["fmu_path"]) as zf:
            names = zf.namelist()
            assert "modelDescription.xml" in names
            assert any(n.startswith("binaries/") for n in names)

        fmu_v3 = scenec.emit_compiled_fmu(src, tmp / "RodV3.fmu", model_name="RodV3", fmi_version=3)
        assert fmu_v3["ok"] and fmu_v3["fmi_version"] == 3


def test_enterprise_binary_vtu_xdmf_and_gmsh_emit():
    verts = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
    cells = [(0, 1, 2, 3)]
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        vtu_z = ei.export_vtu_binary(tmp / "z.vtu", verts, cells, [ei.VTK_TETRA], point_data={"u": [0, 1, 2, 3]}, compressed=True)
        vtu_r = ei.export_vtu_binary(tmp / "r.vtu", verts, cells, [ei.VTK_TETRA], compressed=False)
        assert vtu_z.is_file() and 'compressor="vtkZLibDataCompressor"' in vtu_z.read_text()
        assert vtu_r.is_file() and 'format="binary"' in vtu_r.read_text()

        xdmf, binp = ei.export_xdmf_bundle(tmp / "f.xdmf", [float(i) for i in range(8)], (2, 2, 2))
        assert xdmf.is_file() and binp.is_file() and binp.stat().st_size == 64

        msh = ei.export_gmsh_msh41_binary(tmp / "t.msh", verts, tets=cells)
        assert msh.is_file() and msh.read_bytes().startswith(b"$MeshFormat\n4.1 1 8\n")


def test_fluid_projection_immersed_solid_mask_divergence_free():
    from simulation.solvers.fluid_projection import FluidProjection2D
    from simulation.solvers.geometry import CircleSDF

    sim = FluidProjection2D(
        16, 16, 1.0, 1.0, nu=0.01, boundary="cavity", lid_velocity=1.0, poisson_tol=1e-12, max_cg_iter=2000
    )
    n_solid = sim.apply_sdf(CircleSDF(0.5, 0.5, 0.15))
    assert n_solid > 0
    sim.step(0.005, steps=5)
    u_stride = sim.nx + 1
    max_div = 0.0
    for j in range(sim.ny):
        for i in range(sim.nx):
            if sim.solid[j * sim.nx + i]:
                continue
            div = (
                (sim._uf[j * u_stride + i + 1] - sim._uf[j * u_stride + i]) / sim.dx
                + (sim._vf[(j + 1) * sim.nx + i] - sim._vf[j * sim.nx + i]) / sim.dy
            )
            max_div = max(max_div, abs(div))
    assert max_div < 1e-9, f"immersed solid fluid divergence too large: {max_div}"
