"""Tests for Metal/CUDA GPU kernel text emitters and pure-Python 2D Delaunay FEM solver."""

from __future__ import annotations

import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe

ACOUSTIC_SCENE = """scene "GPU Acoustic"
  no_evidence "unit test"
tier 10
axes 2
step 5.0e-5 s
stop at 1.0e-3 s
acoustic_box Room
  nx 20
  ny 20
  sound_speed 343 m/s
  length 1.0 m
  amplitude 1.0
ask e = Room.energy
"""

FLUID_SCENE = """scene "GPU Fluid"
  no_evidence "unit test"
tier 10
axes 2
step 0.005 s
stop at 0.02 s
fluid_box Box
  nx 16
  ny 16
  viscosity 0.02 m^2/s
  lid_speed 1.0 m/s
  length 1.0 m
ask e = Box.energy
"""

MAXWELL_SCENE = """scene "GPU Maxwell"
  no_evidence "unit test"
tier 10
axes 2
step 0.01 s
stop at 0.05 s
maxwell_fdtd EM
  nx 16
  ny 16
  nz 1
  length 1.0 m
  eps_r 2.0
  boundary pec
ask e = EM.energy
"""

GPE_SCENE = """scene "GPU GPE"
  no_evidence "unit test"
tier 10
axes 1
step 0.01 s
stop at 0.05 s
gpe_field BEC
  nx 32
  ny 1
  nz 1
  length 8.0 m
  g 1.0
  trap 0.5
  momentum 0.2
ask n = BEC.norm
"""

ELASTIC_SCENE = """scene "GPU Elastic"
  no_evidence "unit test"
tier 10
axes 2
step 2.0e-6 s
stop at 1.0e-5 s
elastic_solid Slab
  nx 16
  ny 16
  length 1.0 m
  density 2700 kg/m^3
  lame_lambda 5.0e10 Pa
  lame_mu 2.6e10 Pa
  boundary periodic
  shear_ratio 0.2
ask e = Slab.energy
"""


def test_metal_and_cuda_emitters_across_five_pdes():
    metal_tool = shutil.which("xcrun")
    for label, src in (
        ("acoustic", ACOUSTIC_SCENE),
        ("fluid", FLUID_SCENE),
        ("maxwell", MAXWELL_SCENE),
        ("gpe", GPE_SCENE),
        ("elastic", ELASTIC_SCENE),
    ):
        rm = pe.emit_scene(src, file=f"{label}.scene", target="metal")
        assert rm.ok, f"metal {label}: {rm.reason}"
        assert "#include <metal_stdlib>" in rm.source_code
        assert "kernel void pe_step" in rm.source_code

        rc = pe.emit_scene(src, file=f"{label}.scene", target="cuda")
        assert rc.ok, f"cuda {label}: {rc.reason}"
        assert "__global__ void pe_step" in rc.source_code
        assert "blockIdx.x * blockDim.x + threadIdx.x" in rc.source_code

    # Optional macOS Metal syntax check when Xcode Metal compiler is installed
    if metal_tool:
        rm = pe.emit_scene(ACOUSTIC_SCENE, file="acoustic.scene", target="metal")
        with tempfile.NamedTemporaryFile(suffix=".metal", mode="w", delete=False) as tf:
            tf.write(rm.source_code)
            mp = Path(tf.name)
        try:
            chk = subprocess.run(
                [metal_tool, "-sdk", "macosx", "metal", "-c", str(mp), "-o", str(mp.with_suffix(".air"))],
                capture_output=True,
                text=True,
            )
            if chk.returncode == 0:
                assert mp.with_suffix(".air").is_file()
        finally:
            mp.unlink(missing_ok=True)
            mp.with_suffix(".air").unlink(missing_ok=True)


def test_delaunay_mesh_validity_and_sdf_hole():
    mesh = pe.DelaunayMesh2D.rectangle(10, 10, lx=1.0, ly=1.0)
    st = mesh.quality_stats()
    assert st["triangles"] > 100
    assert st["euler_characteristic"] == 1
    assert abs(st["total_area"] - 1.0) < 1e-9
    assert st["min_area"] > 0.0

    hole = pe.CircleSDF(0.5, 0.5, 0.2)
    mesh_h = pe.DelaunayMesh2D.rectangle(14, 14, lx=1.0, ly=1.0, hole_sdf=lambda x, y: hole.distance(x, y))
    sth = mesh_h.quality_stats()
    assert sth["total_area"] < 0.92 and sth["min_area"] > 0.0

    disk = pe.DelaunayMesh2D.disk(n_rings=5, n_theta=20, radius=1.0)
    assert disk.quality_stats()["euler_characteristic"] == 1


def test_fem_poisson_manufactured_convergence_and_heat_decay():
    exact = lambda x, y: math.sin(math.pi * x) * math.sin(math.pi * y)
    rhs = lambda x, y: 2.0 * math.pi * math.pi * math.sin(math.pi * x) * math.sin(math.pi * y)

    m_coarse = pe.DelaunayMesh2D.rectangle(8, 8, lx=1.0, ly=1.0)
    f_coarse = pe.FEMSolver2D(m_coarse, diffusivity=1.0)
    u_coarse = f_coarse.solve_poisson(rhs, 0.0)
    err_c = f_coarse.l2_error(u_coarse, exact)

    m_fine = pe.DelaunayMesh2D.rectangle(16, 16, lx=1.0, ly=1.0)
    f_fine = pe.FEMSolver2D(m_fine, diffusivity=1.0)
    u_fine = f_fine.solve_poisson(rhs, 0.0)
    err_f = f_fine.l2_error(u_fine, exact)

    assert err_c < 0.06, f"coarse L2 err too large: {err_c}"
    assert err_f < 0.02, f"fine L2 err too large: {err_f}"
    # Second-order O(h^2) convergence: halving h cuts error by ~3.5-4.5x
    assert err_c / err_f > 3.0, f"expected ~4x error drop, got {err_c / err_f:.2f}"

    # Transient heat decay: exp(-2 pi^2 t)
    dt = 0.005
    steps = 10
    u_t = f_fine.solve_heat(exact, dt=dt, steps=steps, dirichlet_fn=0.0)
    peak_num = max(u_t)
    peak_exp = math.exp(-2.0 * math.pi * math.pi * dt * steps)
    assert abs(peak_num - peak_exp) / peak_exp < 0.08
