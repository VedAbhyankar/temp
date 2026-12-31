"""Tests for commercial polish wave: executable FMI 2.0 FMUs, Mesh OpenUSD/OBJ export, and 37-world video rendering."""

from __future__ import annotations

import math
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET

import pytest

import physics_engine as pe
from simulation.api.exec_bundle import solve_and_bundle
from simulation.solvers.mesh_dynamics import ClothMesh3D, Mesh2D, Mesh4D, TetMesh3D
from tools.scene_tools import audit_bundle

ROOT = Path(__file__).resolve().parents[1]


def _compile_and_probe_fmu(tmp_path: Path, c_source: str, harness_c: str) -> str:
    tmp_path.mkdir(parents=True, exist_ok=True)
    clang = shutil.which("clang") or shutil.which("cc")
    if not clang:
        pytest.skip("C compiler not available")
    ext = ".dylib" if Path("/System/Library").is_dir() else ".so"
    lib_path = tmp_path / f"model{ext}"
    comp = subprocess.run(
        [clang, "-shared", "-fPIC", "-O3", "-std=c99", c_source, "-lm", "-o", str(lib_path)],
        capture_output=True,
        text=True,
    )
    assert comp.returncode == 0, comp.stderr

    h_src = tmp_path / "harness.c"
    h_exe = tmp_path / "harness"
    h_src.write_text(harness_c, encoding="utf-8")
    comp_h = subprocess.run(
        [clang, "-O2", "-std=c99", str(h_src), "-ldl", "-o", str(h_exe)],
        capture_output=True,
        text=True,
    )
    assert comp_h.returncode == 0, comp_h.stderr
    run = subprocess.run([str(h_exe), str(lib_path)], capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    return run.stdout.strip()


def test_fmu_ode_compiled_dostep_matches_python_under_1e12(tmp_path: Path) -> None:
    src = (ROOT / "worlds" / "general" / "PENDULUM.scene").read_text(encoding="utf-8")
    fmu = pe.export_fmu_bundle(src, tmp_path / "pend_fmu", model_name="PendulumExecFMU")
    assert fmu["ok"], fmu
    assert fmu["executable_step"] is True
    assert fmu["kernel_kind"] == "ode"

    xml_root = ET.parse(fmu["xml"]).getroot()
    assert xml_root.attrib["fmiVersion"] == "2.0"
    var_names = [el.attrib["name"] for el in xml_root.findall("./ModelVariables/ScalarVariable")]
    assert "time" in var_names and "q0" in var_names and "p0" in var_names

    harness = r"""
#include <dlfcn.h>
#include <stddef.h>
#include <stdio.h>
typedef void* (*inst_fn)(const char*, int, const char*, const char*, const void*, int, int);
typedef int (*step_fn)(void*, double, double, int);
typedef int (*get_fn)(void*, const unsigned int[], size_t, double[]);
typedef int (*set_fn)(void*, const unsigned int[], size_t, const double[]);
typedef int (*reset_fn)(void*);
typedef void (*free_fn)(void*);
int main(int argc, char** argv) {
  void* lib = dlopen(argv[1], RTLD_NOW);
  if (!lib) { fprintf(stderr, "%s\n", dlerror()); return 1; }
  inst_fn f_inst = (inst_fn)dlsym(lib, "fmi2Instantiate");
  step_fn f_step = (step_fn)dlsym(lib, "fmi2DoStep");
  get_fn f_get = (get_fn)dlsym(lib, "fmi2GetReal");
  set_fn f_set = (set_fn)dlsym(lib, "fmi2SetReal");
  reset_fn f_reset = (reset_fn)dlsym(lib, "fmi2Reset");
  free_fn f_free = (free_fn)dlsym(lib, "fmi2FreeInstance");
  void* c = f_inst("pend", 1, "g", "", NULL, 0, 0);
  if (!c) return 2;
  unsigned int vrs[3] = {0, 1, 2};
  double vals[3] = {0};
  for (int i = 0; i < 20; ++i) {
    if (f_step(c, i * 0.1, 0.1, 1) != 0) return 3;
  }
  if (f_get(c, vrs, 3, vals) != 0) return 4;
  printf("final %.17g %.17g %.17g\n", vals[0], vals[1], vals[2]);
  if (f_reset(c) != 0) return 5;
  if (f_get(c, vrs, 3, vals) != 0) return 6;
  printf("reset %.17g %.17g %.17g\n", vals[0], vals[1], vals[2]);
  unsigned int vr1 = 1;
  double q_set = 0.25;
  if (f_set(c, &vr1, 1, &q_set) != 0) return 7;
  if (f_get(c, &vr1, 1, vals) != 0) return 8;
  printf("set %.17g\n", vals[0]);
  f_free(c);
  return 0;
}
"""
    out = _compile_and_probe_fmu(tmp_path / "ode_build", fmu["c_source"], harness)
    lines = dict((ln.split()[0], [float(x) for x in ln.split()[1:]]) for ln in out.splitlines())
    t_f, q0_f, p0_f = lines["final"]
    assert abs(t_f - 2.0) < 1e-11
    assert lines["reset"] == pytest.approx([0.0, 0.5, 0.0], abs=1e-15)
    assert lines["set"][0] == pytest.approx(0.25, abs=1e-15)

    py_em = pe.run_scene(src, backend="emitted-py")
    assert py_em.ok
    last_s = py_em._run.states[-1]
    py_q0 = 0.5 * (float(last_s[0]) + float(last_s[1]))
    py_p0 = 0.5 * (float(last_s[2]) + float(last_s[3]))
    assert abs(q0_f - py_q0) < 1e-12, f"q0 parity drift: {abs(q0_f - py_q0)}"
    assert abs(p0_f - py_p0) < 1e-12, f"p0 parity drift: {abs(p0_f - py_p0)}"


def test_fmu_pde_compiled_dostep_matches_python_under_1e12(tmp_path: Path) -> None:
    ac_src = """
scene "FMU Acoustic Cavity"
tier 10
axes 2
step 2e-5 s
stop at 4e-4 s
acoustic_box Room
  nx 16
  ny 16
  length 1.0
  sound_speed 343.0
ask en = Room.energy
"""
    fmu = pe.export_fmu_bundle(ac_src, tmp_path / "ac_fmu", model_name="AcousticExecFMU")
    assert fmu["ok"], fmu
    assert fmu["executable_step"] is True
    assert fmu["kernel_kind"] == "acoustic_box"

    harness = r"""
#include <dlfcn.h>
#include <stddef.h>
#include <stdio.h>
typedef void* (*inst_fn)(const char*, int, const char*, const char*, const void*, int, int);
typedef int (*step_fn)(void*, double, double, int);
typedef int (*get_fn)(void*, const unsigned int[], size_t, double[]);
typedef int (*reset_fn)(void*);
typedef void (*free_fn)(void*);
int main(int argc, char** argv) {
  void* lib = dlopen(argv[1], RTLD_NOW);
  if (!lib) { fprintf(stderr, "%s\n", dlerror()); return 1; }
  inst_fn f_inst = (inst_fn)dlsym(lib, "fmi2Instantiate");
  step_fn f_step = (step_fn)dlsym(lib, "fmi2DoStep");
  get_fn f_get = (get_fn)dlsym(lib, "fmi2GetReal");
  reset_fn f_reset = (reset_fn)dlsym(lib, "fmi2Reset");
  free_fn f_free = (free_fn)dlsym(lib, "fmi2FreeInstance");
  void* c = f_inst("ac", 1, "g", "", NULL, 0, 0);
  unsigned int vrs[2] = {0, 1};
  double vals[2] = {0};
  if (f_step(c, 0.0, 4e-4, 1) != 0) return 2;
  if (f_get(c, vrs, 2, vals) != 0) return 3;
  printf("final %.17g %.17g\n", vals[0], vals[1]);
  if (f_reset(c) != 0) return 4;
  if (f_get(c, vrs, 2, vals) != 0) return 5;
  printf("reset %.17g %.17g\n", vals[0], vals[1]);
  f_free(c);
  return 0;
}
"""
    out = _compile_and_probe_fmu(tmp_path / "ac_build", fmu["c_source"], harness)
    lines = dict((ln.split()[0], [float(x) for x in ln.split()[1:]]) for ln in out.splitlines())
    py_res = pe.run_scene(ac_src)
    assert py_res.ok
    py_en = float(py_res.answers[0]["value"]["value"])
    c_en = lines["final"][1]
    rel_err = abs(c_en - py_en) / max(1e-18, abs(py_en))
    assert rel_err < 1e-12, f"PDE FMU energy rel drift: {rel_err}"
    assert lines["reset"][0] == 0.0


def test_direct_mesh_dynamics_usda_and_obj_exports(tmp_path: Path) -> None:
    m2 = Mesh2D.rectangle(nx=4, ny=3)
    m2.step(1.0 / 60.0, substeps=4, iterations=2)
    p2_usd = m2.export_usda(tmp_path / "mesh2d.usda", name="Rect2D")
    p2_obj = m2.export_obj(tmp_path / "mesh2d.obj")
    assert p2_usd.is_file() and p2_obj.is_file()
    txt2 = p2_usd.read_text(encoding="utf-8")
    assert txt2.startswith("#usda 1.0")
    assert 'def Mesh "Rect2D"' in txt2
    assert "points.timeSamples" in txt2
    assert "primvars:stress" in txt2
    assert "primvars:displayColor" in txt2

    cloth = ClothMesh3D.grid(nx=5, ny=5, y=2.0)
    cloth.add_sphere_obstacle((0.0, 1.0, 0.0), 0.7)
    c_frames = [(0, cloth.positions3(), cloth.vertex_stress())]
    for fi in range(1, 4):
        cloth.step(1.0 / 60.0, substeps=4, iterations=2)
        c_frames.append((fi * 2, cloth.positions3(), cloth.vertex_stress()))
    pc_usd = cloth.export_usda(tmp_path / "cloth.usda", frames=c_frames, name="ClothDrape")
    pc_obj = cloth.export_obj(tmp_path / "cloth.obj")
    assert pc_usd.is_file() and pc_obj.is_file()
    txtc = pc_usd.read_text(encoding="utf-8")
    assert 'def Mesh "ClothDrape"' in txtc
    assert "6:" in txtc
    assert "primvars:stress.timeSamples" in txtc

    tet = TetMesh3D.box(nx=2, ny=2, nz=2, center=(0.0, 2.0, 0.0))
    tet.step(1.0 / 60.0, substeps=4, iterations=2)
    pt_usd = tet.export_usda(tmp_path / "tet.usda", name="JellyTet")
    pt_obj = tet.export_obj(tmp_path / "tet.obj")
    assert pt_usd.is_file() and pt_obj.is_file()
    assert 'def Mesh "JellyTet"' in pt_usd.read_text(encoding="utf-8")

    tess = Mesh4D.tesseract(half_extent=0.8)
    t_frames = []
    for fi in range(3):
        v3, ws, _e, _t = tess.project_stereographic()
        t_frames.append((fi, v3, ws))
        tess.step(1.0 / 60.0, substeps=4, iterations=2)
    p4_usd = tess.export_usda(tmp_path / "tess.usda", frames=t_frames, name="Tesseract4D")
    p4_obj = tess.export_obj(tmp_path / "tess.obj")
    assert p4_usd.is_file() and p4_obj.is_file()
    txt4 = p4_usd.read_text(encoding="utf-8")
    assert 'def Mesh "Tesseract4D"' in txt4
    assert "primvars:w_coord" in txt4
    assert "primvars:displayColor.timeSamples" in txt4

    # Public facade multi-mesh export
    combo = pe.export_mesh_dynamics_usda(
        tmp_path / "combo.usda",
        {"Cloth": cloth, "Tet": tet, "Hyper": tess},
    )
    assert combo.is_file()
    txt_combo = combo.read_text(encoding="utf-8")
    for prim in ('def Mesh "Cloth"', 'def Mesh "Tet"', 'def Mesh "Hyper"'):
        assert prim in txt_combo


@pytest.mark.parametrize(
    "rel_path",
    [
        "worlds/general/FRONTIER_SU2_LATTICE_PLAQUETTE.scene",
        "worlds/general/SAHA_HALF_IONISED.scene",
        "worlds/tier1/MIRROR_HELIX.scene",
        "worlds/tier6/POINSOT_CONSTRUCTION.scene",
    ],
)
def test_newly_renderable_world_videos(tmp_path: Path, rel_path: str) -> None:
    p = ROOT / rel_path
    out = tmp_path / p.stem
    res = solve_and_bundle(
        p.read_text(encoding="utf-8"),
        out,
        file=str(p),
        folder=p.parent,
        video=True,
        fps=24,
        size="1280x720",
        max_frames=120,
        video_max_frames=48,
    )
    assert res["ok"], res
    mp4 = out / "film.mp4"
    assert mp4.is_file() and mp4.stat().st_size > 4096
    rep = audit_bundle.audit_bundle(out, require_stages=False)
    assert rep["ok"], rep
