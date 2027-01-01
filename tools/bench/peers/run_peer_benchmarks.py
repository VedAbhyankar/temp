"""Reproducible 8-vertical live head-to-head peer benchmark and interop suite.

Runs every benchmark inside an isolated child process (measuring true per-child Peak RSS via
`ru_maxrss` on host or `/proc/<pid>/status` `VmHWM` inside Docker), matching physical constants
(`g = 9.80665 m/s^2`), meshes, initial conditions, and step counts across peers:
  - V1: 2D Poisson P1 FEM (`physics_engine` vs `scikit-fem 13.1.0` vs live Docker `dolfinx`)
  - V2: 2D Lid-Driven Cavity CFD `Re=100` (`physics_engine` Python/C99 vs live Docker `OpenFOAM icoFoam`)
  - V3: Quantum Lindblad open qubit (`physics_engine` RK4 vs `QuTiP 5.3.1` `mesolve`, basis-aligned)
  - V4: Classical ODE Mechanics (`physics_engine` ref/py/C99 vs `SciPy DOP853`, `SymPy`, `MuJoCo RK4`)
  - V5: 2D/3D Acoustic FDTD (`physics_engine` Python/C99/Metal GPU vs `NumPy` vs live Docker `OpenFOAM acousticFoam`)
  - V6: Deformable Cloth & Tet Mechanics (`physics_engine` XPBD Python/C99 vs `MuJoCo flexcomp`)
  - V7: 3D Linear Elasticity FEM (`physics_engine` PCG/C99 vs `SciPy` sparse `spsolve`)
  - V8: Enterprise Interop & External Apps (`clang++ C++17`, `FMPy` FMI 2.0/3.0, `PyVista/VTK`,
        `ParaView pvpython`, `Gmsh v4.1`, `MuJoCo MJCF`, `Blender GLB`)

Output: `artifacts/benchmarks/peer_suite_live.json`
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
PE_PY = "/opt/anaconda3/envs/physics-engine/bin/python"
PEER_PY = "/Users/brokencryptex/Desktop/pe-apples-to-apples-bench/.venv/bin/python"
VTK_PY = "/opt/anaconda3/envs/universe-builder/bin/python"
FMPY_PY = "/opt/anaconda3/bin/python3"
DOCKER = "/Applications/Docker.app/Contents/Resources/bin/docker"
DOCKER_SOCK = "unix:///Users/brokencryptex/.docker/run/docker.sock"
PVPYTHON = "/Applications/ParaView-6.2.1.app/Contents/bin/pvpython"
BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
GMSH = "/opt/homebrew/bin/gmsh"
OUT_JSON = ROOT / "artifacts" / "benchmarks" / "peer_suite_live.json"


def _docker_env() -> dict[str, str]:
    env = dict(os.environ)
    env["DOCKER_HOST"] = DOCKER_SOCK
    return env


def _docker_alive() -> dict[str, Any]:
    try:
        proc = subprocess.run(
            [DOCKER, "version", "--format", "{{.Server.Version}}"],
            capture_output=True,
            text=True,
            env=_docker_env(),
            timeout=10,
        )
        if proc.returncode == 0:
            return {"alive": True, "version": proc.stdout.strip()}
        return {"alive": False, "error": proc.stderr.strip()[:200]}
    except Exception as exc:  # noqa: BLE001
        return {"alive": False, "error": f"{type(exc).__name__}: {exc}"}


def _run_child(python_bin: str, code: str, *, timeout: int = 180) -> dict[str, Any]:
    """Execute `code` in a clean subprocess returning JSON stdout + child peak RSS MB."""
    wrapper = (
        "import json, resource, sys, time\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "_res = {}\n"
        "try:\n"
        + "\n".join("    " + ln for ln in code.strip().splitlines())
        + "\n"
        "except Exception as _exc:\n"
        "    _res = {'ok': False, 'error': f'{type(_exc).__name__}: {_exc}'}\n"
        "_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss\n"
        "_rss_b = int(_rss) if sys.platform == 'darwin' else int(_rss) * 1024\n"
        "_res['peak_rss_mb'] = round(_rss_b / (1024.0 * 1024.0), 2)\n"
        "print('__PE_JSON__' + json.dumps(_res))\n"
    )
    t0 = time.perf_counter()
    try:
        proc = subprocess.run([python_bin, "-c", wrapper], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timeout after {timeout}s"}
    wall_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith("__PE_JSON__"):
            data = json.loads(line[len("__PE_JSON__") :])
            data["subprocess_wall_ms"] = wall_ms
            return data
    return {
        "ok": False,
        "error": (proc.stderr or proc.stdout).strip()[:400],
        "subprocess_wall_ms": wall_ms,
    }


def _v1_poisson_2d(docker_ok: bool) -> dict[str, Any]:
    pe_code = r"""
import math, tempfile, subprocess
from pathlib import Path
from simulation.solvers.fem2d import DelaunayMesh2D, FEMSolver2D
from simulation.language.codegen.pde_c_emitter import _emit_fem_c
rows = []
for n in (24, 32):
    mesh = DelaunayMesh2D.rectangle(n, n)
    t0 = time.perf_counter()
    fem = FEMSolver2D(mesh)
    u = fem.solve_poisson(lambda x, y: 2.0 * math.pi * math.pi * math.sin(math.pi * x) * math.sin(math.pi * y))
    py_ms = (time.perf_counter() - t0) * 1000.0
    err = max(abs(u[i] - math.sin(math.pi * v[0]) * math.sin(math.pi * v[1])) for i, v in enumerate(mesh.nodes))
    rows.append({"n": n, "n_verts": len(mesh.nodes), "n_tris": len(mesh.triangles), "warm_ms": round(py_ms, 2), "linf_err": err, "peak_u": max(abs(v) for v in u)})
_res = {"ok": True, "input": "2D Poisson -lap(u)=2*pi^2*sin(pi*x)*sin(pi*y), Dirichlet u=0, P1 tris", "cases": rows}
"""
    skfem_code = r"""
import numpy as np
from skfem import MeshTri, Basis, ElementTriP1, BilinearForm, LinearForm, solve, condense
from skfem.helpers import dot, grad
rows = []
for n in (24, 32):
    mesh = MeshTri().init_tensor(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
    basis = Basis(mesh, ElementTriP1())
    @BilinearForm
    def a(u, v, w): return dot(grad(u), grad(v))
    @LinearForm
    def L(v, w): return 2.0 * np.pi**2 * np.sin(np.pi * w.x[0]) * np.sin(np.pi * w.x[1]) * v
    t0 = time.perf_counter()
    A = a.assemble(basis); b = L.assemble(basis)
    u = solve(*condense(A, b, D=basis.get_dofs()))
    dt = (time.perf_counter() - t0) * 1000.0
    exact = np.sin(np.pi * mesh.p[0]) * np.sin(np.pi * mesh.p[1])
    rows.append({"n": n, "n_verts": int(mesh.p.shape[1]), "n_tris": int(mesh.t.shape[1]), "warm_ms": round(dt, 2), "linf_err": float(np.max(np.abs(u - exact))), "peak_u": float(np.max(np.abs(u)))})
_res = {"ok": True, "cases": rows}
"""
    out: dict[str, Any] = {
        "physics_engine_p1_cg": _run_child(PE_PY, pe_code),
        "skfem_scipy_lu": _run_child(PEER_PY, skfem_code),
    }
    if docker_ok:
        inner = r"""
import json, math, resource, time
import numpy as np
from mpi4py import MPI
from petsc4py import PETSc
import dolfinx
from dolfinx import mesh, fem
from dolfinx.fem.petsc import LinearProblem
import ufl

def run_one(N, opts):
    domain = mesh.create_unit_square(MPI.COMM_WORLD, N, N, mesh.CellType.triangle)
    V = fem.functionspace(domain, ("Lagrange", 1))
    fdim = domain.topology.dim - 1
    domain.topology.create_connectivity(fdim, domain.topology.dim)
    bdofs = fem.locate_dofs_topological(V, fdim, mesh.exterior_facet_indices(domain.topology))
    bc = fem.dirichletbc(PETSc.ScalarType(0.0), bdofs, V)
    x = ufl.SpatialCoordinate(domain)
    f = 2.0 * math.pi * math.pi * ufl.sin(math.pi * x[0]) * ufl.sin(math.pi * x[1])
    u = ufl.TrialFunction(V); v = ufl.TestFunction(V)
    a = ufl.dot(ufl.grad(u), ufl.grad(v)) * ufl.dx
    L = f * v * ufl.dx
    p1 = LinearProblem(a, L, bcs=[bc], petsc_options_prefix=f"c_{N}_", petsc_options=opts)
    p1.solve()
    t0 = time.perf_counter()
    p2 = LinearProblem(a, L, bcs=[bc], petsc_options_prefix=f"w_{N}_", petsc_options=opts)
    uh = p2.solve()
    warm_ms = (time.perf_counter() - t0) * 1000.0
    coords = V.tabulate_dof_coordinates()
    exact = np.sin(np.pi * coords[:, 0]) * np.sin(np.pi * coords[:, 1])
    linf = float(np.max(np.abs(uh.x.array - exact)))
    return {"n": N, "n_verts": int(domain.topology.index_map(0).size_global), "warm_ms": round(warm_ms, 2), "linf_err": linf, "peak_u": float(np.max(np.abs(uh.x.array)))}

run_one(8, {"ksp_type": "preonly", "pc_type": "lu"})
rows = [run_one(n, {"ksp_type": "preonly", "pc_type": "lu"}) for n in (24, 32)]
rss_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)
print("__JSON__" + json.dumps({"ok": True, "version": f"dolfinx {dolfinx.__version__} / PETSc {PETSc.Sys.getVersion()}", "cases": rows, "peak_rss_mb": rss_mb}))
"""
        with tempfile.TemporaryDirectory(prefix="pe_v1_dolfinx_") as td:
            sp = Path(td) / "run.py"
            sp.write_text(inner, encoding="utf-8")
            proc = subprocess.run(
                [DOCKER, "run", "--rm", "-e", "OMP_NUM_THREADS=1", "-v", f"{td}:/work", "-w", "/work", "dolfinx/dolfinx:stable", "python3", "/work/run.py"],
                capture_output=True, text=True, env=_docker_env(), timeout=180,
            )
            parsed = None
            for ln in reversed(proc.stdout.splitlines()):
                if ln.startswith("__JSON__"):
                    parsed = json.loads(ln[len("__JSON__") :])
                    break
            out["docker_dolfinx_petsc"] = parsed or {"ok": False, "error": (proc.stderr or proc.stdout)[-400:]}
    else:
        out["docker_dolfinx_petsc"] = {"ok": False, "status": "skipped_docker_offline"}
    return out


def _v2_cavity_cfd(docker_ok: bool) -> dict[str, Any]:
    pe_code = r"""
import math, tempfile, subprocess
from pathlib import Path
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.language.codegen.turbulent_cfd_c_emitter import emit_turbulent_fluid_c

# 1. Pure Python MAC projection on 32x32 Re=100, 200 steps (fast, exact)
sim = FluidProjection2D(32, 32, 1.0, 1.0, nu=0.01, boundary="cavity", lid_velocity=1.0, poisson_tol=1e-8, max_cg_iter=1500)
t0 = time.perf_counter()
sim.step(0.005, steps=200)
py_ms = (time.perf_counter() - t0) * 1000.0
u_min = min(sim.u); u_max = max(sim.u)

# 2. Emitted C99 MGPCG on 64x64 Re=100, 400 steps (dt=0.0025 -> T=1.0s)
sim64 = FluidProjection2D(64, 64, 1.0, 1.0, nu=0.01, boundary="cavity", lid_velocity=1.0, poisson_tol=1e-8, max_cg_iter=1500)
em = emit_turbulent_fluid_c(sim64, dt=0.0025, steps=400)
with tempfile.TemporaryDirectory() as td:
    c_p = Path(td) / "cav.c"; exe_p = Path(td) / "cav"
    c_p.write_text(em.source_code, encoding="utf-8")
    tc0 = time.perf_counter()
    cp = subprocess.run(["clang", "-O3", "-std=c99", str(c_p), "-lm", "-o", str(exe_p)], capture_output=True, text=True)
    comp_ms = (time.perf_counter() - tc0) * 1000.0
    if cp.returncode == 0:
        subprocess.run([str(exe_p)], capture_output=True, text=True)
        tr0 = time.perf_counter()
        rp = subprocess.run([str(exe_p)], capture_output=True, text=True)
        run_ms = (time.perf_counter() - tr0) * 1000.0
        c_ok = rp.returncode == 0
        c_out = rp.stdout.strip().splitlines()[-1] if rp.stdout.strip() else ""
    else:
        run_ms = None; c_ok = False; c_out = cp.stderr[:200]
_res = {
    "ok": bool(c_ok),
    "input": "2D lid-driven cavity Re=100 (nu=0.01, u_lid=1.0), 64x64 T=1.0s (400 steps, dt=0.0025)",
    "py_32x32_200steps_ms": round(py_ms, 2),
    "py_32x32_u_range": [round(u_min, 5), round(u_max, 5)],
    "c99_64x64_compile_ms": round(comp_ms, 2),
    "c99_64x64_warm_ms": round(run_ms, 2) if run_ms is not None else None,
    "c99_stdout_tail": c_out[:120],
}
"""
    out: dict[str, Any] = {"physics_engine": _run_child(PE_PY, pe_code, timeout=180)}
    if docker_ok:
        with tempfile.TemporaryDirectory(prefix="pe_v2_of_") as td:
            cd = Path(td)
            (cd / "0").mkdir(); (cd / "constant").mkdir(); (cd / "system").mkdir()
            (cd / "system" / "blockMeshDict").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object blockMeshDict; }\n"
                "scale 1.0;\nvertices ((0 0 0)(1 0 0)(1 1 0)(0 1 0)(0 0 0.1)(1 0 0.1)(1 1 0.1)(0 1 0.1));\n"
                "blocks (hex (0 1 2 3 4 5 6 7) (64 64 1) simpleGrading (1 1 1));\n"
                "edges ();\nboundary (\n"
                "  movingWall { type wall; faces ((3 7 6 2)); }\n"
                "  fixedWalls { type wall; faces ((0 4 7 3)(2 6 5 1)(1 5 4 0)); }\n"
                "  frontAndBack { type empty; faces ((0 3 2 1)(4 5 6 7)); }\n"
                ");\nmergePatchPairs ();\n",
                encoding="utf-8",
            )
            (cd / "constant" / "transportProperties").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object transportProperties; }\n"
                "nu [0 2 -1 0 0 0 0] 0.01;\n",
                encoding="utf-8",
            )
            (cd / "0" / "U").write_text(
                "FoamFile { version 2.0; format ascii; class volVectorField; object U; }\n"
                "dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n"
                "boundaryField { movingWall { type fixedValue; value uniform (1 0 0); } fixedWalls { type noSlip; } frontAndBack { type empty; } }\n",
                encoding="utf-8",
            )
            (cd / "0" / "p").write_text(
                "FoamFile { version 2.0; format ascii; class volScalarField; object p; }\n"
                "dimensions [0 2 -2 0 0 0 0];\ninternalField uniform 0;\n"
                "boundaryField { movingWall { type zeroGradient; } fixedWalls { type zeroGradient; } frontAndBack { type empty; } }\n",
                encoding="utf-8",
            )
            (cd / "system" / "controlDict").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object controlDict; }\n"
                "application icoFoam;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\n"
                "endTime 1.0;\ndeltaT 0.0025;\nwriteControl runTime;\nwriteInterval 1.0;\n"
                "purgeWrite 0;\nwriteFormat ascii;\nwritePrecision 10;\nwriteCompression off;\n"
                "timeFormat general;\ntimePrecision 6;\n",
                encoding="utf-8",
            )
            (cd / "system" / "fvSchemes").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object fvSchemes; }\n"
                "ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\n"
                "divSchemes { default none; div(phi,U) Gauss linear; }\n"
                "laplacianSchemes { default Gauss linear orthogonal; }\n"
                "interpolationSchemes { default linear; }\nsnGradSchemes { default orthogonal; }\n",
                encoding="utf-8",
            )
            (cd / "system" / "fvSolution").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object fvSolution; }\n"
                "solvers {\n"
                "  p { solver PCG; preconditioner DIC; tolerance 1e-08; relTol 0.01; }\n"
                "  pFinal { $p; relTol 0; }\n"
                "  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-08; relTol 0; }\n"
                "}\nPISO { nCorrectors 2; nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue 0; }\n",
                encoding="utf-8",
            )
            sh = """
source /usr/lib/openfoam/openfoam2512/etc/bashrc >/dev/null 2>&1 || true
set -e
cd /case
blockMesh > /tmp/bm.log 2>&1
t0=$(date +%s%N)
icoFoam > /tmp/ico.log 2>&1 &
PID=$!
PEAK_KB=0
while kill -0 "$PID" 2>/dev/null; do
  if [ -r "/proc/$PID/status" ]; then
    CUR=$(awk '/^VmHWM:/ {print $2}' "/proc/$PID/status" 2>/dev/null || echo 0)
    [ -n "$CUR" ] && [ "$CUR" -gt "$PEAK_KB" ] && PEAK_KB=$CUR
  fi
  sleep 0.005
done
wait "$PID"
t1=$(date +%s%N)
WALL_MS=$(awk -v a="$t0" -v b="$t1" 'BEGIN {printf "%.2f", (b-a)/1e6}')
RSS_MB=$(awk -v k="$PEAK_KB" 'BEGIN {printf "%.2f", k/1024.0}')
echo "__METRICS__ wall_ms=$WALL_MS peak_rss_mb=$RSS_MB"
"""
            proc = subprocess.run(
                [DOCKER, "run", "--rm", "-v", f"{cd}:/case", "opencfd/openfoam-default:latest", "bash", "-lc", sh],
                capture_output=True, text=True, env=_docker_env(), timeout=180,
            )
            m = re.search(r"__METRICS__ wall_ms=([0-9.]+) peak_rss_mb=([0-9.]+)", proc.stdout)
            if proc.returncode == 0 and m:
                out["docker_openfoam_icofoam"] = {
                    "ok": True,
                    "version": "OpenFOAM v2512 (icoFoam)",
                    "warm_ms": float(m.group(1)),
                    "peak_rss_mb": float(m.group(2)),
                    "grid": "64x64x1",
                    "steps": 400,
                }
            else:
                out["docker_openfoam_icofoam"] = {"ok": False, "error": (proc.stdout + proc.stderr)[-400:]}
    else:
        out["docker_openfoam_icofoam"] = {"ok": False, "status": "skipped_docker_offline"}
    return out


def _v3_lindblad() -> dict[str, Any]:
    pe_code = r"""
import math
from simulation.solvers.lindblad import qubit_lindblad
rows = []
for steps in (200, 2000):
    dt = 2.0 / steps
    sol = qubit_lindblad(omega=1.0, gamma_relax=0.2, gamma_dephase=0.1, theta0=0.5 * math.pi, phi0=0.0)
    t0 = time.perf_counter()
    for _ in range(steps):
        sol.step(dt)
    ms = (time.perf_counter() - t0) * 1000.0
    rows.append({"steps": steps, "warm_ms": round(ms, 2), "p_level0": float(sol.population(0)), "purity": float(sol.purity())})
_res = {"ok": True, "input": "2-level GKSL Lindblad qubit (omega=1, gamma_relax=0.2, gamma_dephase=0.1, |+> init, T=2.0)", "cases": rows}
"""
    qutip_code = r"""
import numpy as np, qutip as qt
H = 0.5 * qt.sigmaz()
c_ops = [np.sqrt(0.2) * qt.sigmam(), np.sqrt(0.05) * qt.sigmaz()]
psi0 = (qt.basis(2, 0) + qt.basis(2, 1)).unit()
proj0 = qt.basis(2, 0) * qt.basis(2, 0).dag()
rows = []
for steps in (200, 2000):
    tlist = np.linspace(0.0, 2.0, steps + 1)
    qt.mesolve(H, psi0, tlist, c_ops=c_ops, e_ops=[proj0])
    t0 = time.perf_counter()
    r = qt.mesolve(H, psi0, tlist, c_ops=c_ops, e_ops=[proj0])
    ms = (time.perf_counter() - t0) * 1000.0
    rows.append({"steps": steps, "warm_ms": round(ms, 2), "p_level0": float(r.expect[0][-1]), "purity": float((r.final_state * r.final_state).tr().real) if r.final_state is not None else None})
_res = {"ok": True, "version": f"QuTiP {qt.__version__}", "cases": rows}
"""
    pe_r = _run_child(PE_PY, pe_code)
    qt_r = _run_child(PEER_PY, qutip_code)
    parity = None
    if pe_r.get("ok") and qt_r.get("ok"):
        parity = max(abs(a["p_level0"] - b["p_level0"]) for a, b in zip(pe_r["cases"], qt_r["cases"]))
    return {"physics_engine_rk4": pe_r, "qutip_mesolve": qt_r, "max_abs_diff_p0": parity}


def _v4_ode_mechanics() -> dict[str, Any]:
    pe_code = r"""
import math, tempfile, subprocess, physics_engine as pe
src = (
    pe.SceneBuilder("Bench Pendulum")
    .no_evidence("peer benchmark")
    .tier("10").axes(2).step(0.001, "s").stop_at(2, "s")
    .let("grav_g", 9.80665, "m/s^2").let("len0", 1.0, "m").let("mass0", 1.0, "kg")
    .coordinate("theta", start="0.5 rad", rate="0 rad/s")
    .body("Bob", mass="mass0", place="(len0 * sin(theta), 0 m - len0 * cos(theta))")
    .potential("grav", "mass0 * grav_g * Bob.y")
    .ask("bob_x", "Bob.x")
    .to_scene()
)
t0 = time.perf_counter(); r_ref = pe.run_scene(src, backend="reference"); t_ref = (time.perf_counter() - t0) * 1000.0
t1 = time.perf_counter(); r_py = pe.run_scene(src, backend="emitted-py"); t_py = (time.perf_counter() - t1) * 1000.0
with tempfile.TemporaryDirectory() as td:
    exe = td + "/pend"
    tc0 = time.perf_counter(); comp = pe.compile_to_binary(src, exe, opt_level=3); t_comp = (time.perf_counter() - tc0) * 1000.0
    if comp["ok"]:
        # Warm macOS signature cache on fresh binary, then time warm C99 execution.
        subprocess.run([exe], capture_output=True, text=True, check=True)
        tr0 = time.perf_counter(); subprocess.run([exe], capture_output=True, text=True, check=True); t_c = (time.perf_counter() - tr0) * 1000.0
    else:
        t_c = None
ans0 = r_ref.answers[0] if (r_ref.ok and r_ref.answers) else {}
val = ans0["value"].get("v_end", ans0["value"].get("value")) if isinstance(ans0.get("value"), dict) else ans0.get("value")
_res = {
    "ok": bool(r_ref.ok and r_py.ok and t_c is not None),
    "input": "Rod pendulum L=1m, g=9.80665, theta0=0.5 rad, T=2.0s, dt=1e-3 (2000 steps)",
    "ref_ms": round(t_ref, 2), "emitted_py_ms": round(t_py, 2),
    "c99_compile_ms": round(t_comp, 2), "c99_warm_ms": round(t_c, 2) if t_c is not None else None,
    "bob_x_end": val,
}
"""
    scipy_code = r"""
import math
from scipy.integrate import solve_ivp
def rhs(t, y): return [y[1], -9.80665 * math.sin(y[0])]
solve_ivp(rhs, (0.0, 2.0), [0.5, 0.0], method="DOP853", rtol=1e-11, atol=1e-13)
t0 = time.perf_counter()
sol = solve_ivp(rhs, (0.0, 2.0), [0.5, 0.0], method="DOP853", rtol=1e-11, atol=1e-13)
dt = (time.perf_counter() - t0) * 1000.0
_res = {"ok": True, "warm_ms": round(dt, 2), "bob_x_end": float(math.sin(sol.y[0, -1])), "nfev": int(sol.nfev)}
"""
    sympy_code = r"""
import math, sympy as sp
from scipy.integrate import solve_ivp
t0 = time.perf_counter()
th, w = sp.symbols("th w")
f = sp.lambdify((th, w), [w, -9.80665 * sp.sin(th)], "numpy")
gen_ms = (time.perf_counter() - t0) * 1000.0
t1 = time.perf_counter()
sol = solve_ivp(lambda t, y: f(y[0], y[1]), (0.0, 2.0), [0.5, 0.0], method="DOP853", rtol=1e-11, atol=1e-13)
run_ms = (time.perf_counter() - t1) * 1000.0
_res = {"ok": True, "codegen_ms": round(gen_ms, 2), "warm_ms": round(run_ms, 2), "bob_x_end": float(math.sin(sol.y[0, -1]))}
"""
    mujoco_code = r"""
import math, mujoco
xml = '''<mujoco><option timestep="0.001" integrator="RK4" gravity="0 0 -9.80665"/>
<worldbody><body name="b" pos="0 0 0"><joint name="j" type="hinge" axis="0 1 0"/>
<inertial pos="0 0 -1" mass="1" diaginertia="1e-12 1e-12 1e-12"/>
<geom type="sphere" pos="0 0 -1" size="0.02"/></body></worldbody></mujoco>'''
m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
d.qpos[0] = -0.5; mujoco.mj_forward(m, d)
t0 = time.perf_counter()
for _ in range(2000): mujoco.mj_step(m, d)
dt = (time.perf_counter() - t0) * 1000.0
_res = {"ok": True, "warm_ms": round(dt, 2), "bob_x_end": float(math.sin(-d.qpos[0]))}
"""
    return {
        "physics_engine": _run_child(PE_PY, pe_code),
        "scipy_dop853": _run_child(PEER_PY, scipy_code),
        "sympy_dop853": _run_child(PEER_PY, sympy_code),
        "mujoco_rk4": _run_child(PEER_PY, mujoco_code),
    }


def _v5_acoustics_and_metal(docker_ok: bool) -> dict[str, Any]:
    pe_code = r"""
import math
from simulation.solvers.acoustics import AcousticWave2D
from simulation.language.codegen.metal_gpu_emitter import run_metal_acoustic_fdtd_3d

n = 80; steps = 334; c0 = 343.0; dx = 1.0 / n
dt = 0.45 * dx / (c0 * math.sqrt(2.0))
aw = AcousticWave2D(n, n, 1.0, 1.0, sound_speed=c0, boundary="rigid")
for j in range(n):
    y = (j + 0.5) * dx
    for i in range(n):
        x = (i + 0.5) * dx
        aw.p[j * n + i] = math.exp(-((x - 0.3) ** 2 + (y - 0.35) ** 2) / 0.008)
t0 = time.perf_counter()
aw.step(dt, steps=steps)
py_ms = (time.perf_counter() - t0) * 1000.0

# Live Apple Metal 3D FDTD (64x64x64, 100 steps)
metal = run_metal_acoustic_fdtd_3d(64, 64, 64, 100, verify_cpu=True)
_res = {
    "ok": True,
    "input": "2D acoustic FDTD 80x80 (334 steps, rigid walls) + 3D Metal GPU 64^3 (100 steps)",
    "py_2d_80x80_ms": round(py_ms, 2),
    "py_2d_mcs": round((n * n * steps) / py_ms / 1000.0, 2),
    "metal_3d_64_ms": round(float(metal["gpu_kernel_ms"]), 3),
    "metal_3d_mcs": round(float(metal["mcell_steps_per_s"]), 2),
    "metal_cpu_max_err": float(metal["max_abs_err"]) if metal.get("max_abs_err") is not None else None,
}
"""
    np_code = r"""
import numpy as np, math
n = 80; steps = 334; c0 = 343.0; dx = 1.0 / n
dt = 0.45 * dx / (c0 * math.sqrt(2.0))
coef = (c0 * dt / dx) ** 2
y, x = np.meshgrid((np.arange(n) + 0.5) * dx, (np.arange(n) + 0.5) * dx, indexing="ij")
p = np.exp(-((x - 0.3) ** 2 + (y - 0.35) ** 2) / 0.008)
pm = p.copy()
t0 = time.perf_counter()
for _ in range(steps):
    pp = np.pad(p, 1, mode="edge")
    lap = pp[1:-1, 2:] + pp[1:-1, :-2] + pp[2:, 1:-1] + pp[:-2, 1:-1] - 4.0 * p
    pn = 2.0 * p - pm + coef * lap
    pm, p = p, pn
ms = (time.perf_counter() - t0) * 1000.0
_res = {"ok": True, "warm_ms": round(ms, 2), "mcs": round((n * n * steps) / ms / 1000.0, 2)}
"""
    out: dict[str, Any] = {
        "physics_engine_and_metal": _run_child(PE_PY, pe_code, timeout=180),
        "numpy_2d_fdtd": _run_child(PEER_PY, np_code),
    }
    if docker_ok:
        import math as _m
        n = 80; steps = 334; c0 = 343.0; dx = 1.0 / n; dt = 0.45 * dx / (c0 * _m.sqrt(2.0))
        p_vals = [
            f"{_m.exp(-(((i + 0.5) * dx - 0.3) ** 2 + ((j + 0.5) * dx - 0.35) ** 2) / 0.008):.10g}"
            for j in range(n) for i in range(n)
        ]
        with tempfile.TemporaryDirectory(prefix="pe_v5_of_") as td:
            cd = Path(td)
            (cd / "0").mkdir(); (cd / "constant").mkdir(); (cd / "system").mkdir()
            (cd / "system" / "blockMeshDict").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object blockMeshDict; }\n"
                "scale 1.0;\nvertices ((0 0 0)(1 0 0)(1 1 0)(0 1 0)(0 0 0.1)(1 0 0.1)(1 1 0.1)(0 1 0.1));\n"
                f"blocks (hex (0 1 2 3 4 5 6 7) ({n} {n} 1) simpleGrading (1 1 1));\n"
                "edges ();\nboundary (walls { type wall; faces ((0 4 7 3)(2 6 5 1)(1 5 4 0)(3 7 6 2)); } frontAndBack { type empty; faces ((0 3 2 1)(4 5 6 7)); });\nmergePatchPairs ();\n",
                encoding="utf-8",
            )
            (cd / "constant" / "transportProperties").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object transportProperties; }\nc0 343.0;\nrho 1.225;\n",
                encoding="utf-8",
            )
            (cd / "0" / "pa").write_text(
                "FoamFile { version 2.0; format ascii; class volScalarField; object pa; }\n"
                f"dimensions [1 -1 -2 0 0 0 0];\ninternalField nonuniform List<scalar>\n{len(p_vals)}\n(\n"
                + "\n".join(p_vals)
                + "\n)\n;\nboundaryField { walls { type zeroGradient; } frontAndBack { type empty; } }\n",
                encoding="utf-8",
            )
            (cd / "system" / "controlDict").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object controlDict; }\n"
                f"application acousticFoam;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\nendTime {dt * steps:.12g};\ndeltaT {dt:.12g};\n"
                f"writeControl runTime;\nwriteInterval {dt * steps:.12g};\nwriteFormat ascii;\nwritePrecision 8;\nwriteCompression off;\ntimeFormat general;\ntimePrecision 8;\n",
                encoding="utf-8",
            )
            (cd / "system" / "fvSchemes").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object fvSchemes; }\n"
                "ddtSchemes { default Euler; }\nd2dt2Schemes { default Euler; }\ngradSchemes { default Gauss linear; }\n"
                "divSchemes { default Gauss linear; }\nlaplacianSchemes { default Gauss linear orthogonal; }\n"
                "interpolationSchemes { default linear; }\nsnGradSchemes { default orthogonal; }\n",
                encoding="utf-8",
            )
            (cd / "system" / "fvSolution").write_text(
                "FoamFile { version 2.0; format ascii; class dictionary; object fvSolution; }\n"
                "solvers { pa { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; } paFinal { $pa; } }\n"
                "PIMPLE { nOuterCorrectors 1; nCorrectors 1; nNonOrthogonalCorrectors 0; }\n",
                encoding="utf-8",
            )
            sh = """
source /usr/lib/openfoam/openfoam2512/etc/bashrc >/dev/null 2>&1 || true
set -e
cd /case
blockMesh > /tmp/bm.log 2>&1
t0=$(date +%s%N)
acousticFoam > /tmp/ac.log 2>&1 &
PID=$!
PEAK_KB=0
while kill -0 "$PID" 2>/dev/null; do
  if [ -r "/proc/$PID/status" ]; then
    CUR=$(awk '/^VmHWM:/ {print $2}' "/proc/$PID/status" 2>/dev/null || echo 0)
    [ -n "$CUR" ] && [ "$CUR" -gt "$PEAK_KB" ] && PEAK_KB=$CUR
  fi
  sleep 0.005
done
wait "$PID"
t1=$(date +%s%N)
WALL_MS=$(awk -v a="$t0" -v b="$t1" 'BEGIN {printf "%.2f", (b-a)/1e6}')
RSS_MB=$(awk -v k="$PEAK_KB" 'BEGIN {printf "%.2f", k/1024.0}')
echo "__METRICS__ wall_ms=$WALL_MS peak_rss_mb=$RSS_MB"
"""
            proc = subprocess.run(
                [DOCKER, "run", "--rm", "-v", f"{cd}:/case", "opencfd/openfoam-default:latest", "bash", "-lc", sh],
                capture_output=True, text=True, env=_docker_env(), timeout=180,
            )
            m = re.search(r"__METRICS__ wall_ms=([0-9.]+) peak_rss_mb=([0-9.]+)", proc.stdout)
            if proc.returncode == 0 and m:
                wms = float(m.group(1))
                out["docker_openfoam_acousticfoam"] = {
                    "ok": True,
                    "version": "OpenFOAM v2512 (acousticFoam)",
                    "warm_ms": wms,
                    "mcs": round((n * n * steps) / wms / 1000.0, 2),
                    "peak_rss_mb": float(m.group(2)),
                }
            else:
                out["docker_openfoam_acousticfoam"] = {"ok": False, "error": (proc.stdout + proc.stderr)[-400:]}
    else:
        out["docker_openfoam_acousticfoam"] = {"ok": False, "status": "skipped_docker_offline"}
    return out


def _v6_deformables() -> dict[str, Any]:
    pe_code = r"""
from simulation.solvers.mesh_dynamics import ClothMesh3D
from simulation.language.codegen.mesh_c_emitter import emit_cloth_c, compile_and_run_mesh_c
cloth = ClothMesh3D.grid(nx=8, ny=8, width=1.6, height=1.6, mass_per_vertex=0.2 / 64.0, stiffness=2500.0, damping=0.1)
t0 = time.perf_counter()
for _ in range(50):
    cloth.step(0.01, substeps=4, iterations=2)
py_ms = (time.perf_counter() - t0) * 1000.0
cloth_c = ClothMesh3D.grid(nx=8, ny=8, width=1.6, height=1.6, mass_per_vertex=0.2 / 64.0, stiffness=2500.0, damping=0.1)
em = emit_cloth_c(cloth_c, dt=0.01, steps=50, substeps=4, iterations=2)
cr = compile_and_run_mesh_c(em, openmp=False)
_res = {
    "ok": True,
    "input": "8x8 deformable cloth, 50 frames (dt=0.01s, T=0.5s, 4 substeps)",
    "py_xpbd_ms": round(py_ms, 2),
    "c99_xpbd_kernel_ms": round(cr["kernel_s"] * 1000.0, 2) if "kernel_s" in cr else round(cr.get("elapsed_s", 0.0) * 1000.0, 2),
}
"""
    mj_code = r"""
import mujoco
xml = '''<mujoco><option timestep="0.0025" integrator="implicitfast" gravity="0 0 -9.81"/>
<worldbody><body name="cloth_root" pos="0 0 1"><flexcomp name="c" type="grid" count="8 8 1" spacing="0.228 0.228 0.05" mass="0.2" dim="2">
<edge equality="true" damping="0.1"/></flexcomp></body></worldbody></mujoco>'''
m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
t0 = time.perf_counter()
for _ in range(200): mujoco.mj_step(m, d)
ms = (time.perf_counter() - t0) * 1000.0
_res = {"ok": True, "version": f"MuJoCo {mujoco.__version__}", "warm_ms": round(ms, 2)}
"""
    return {"physics_engine_xpbd": _run_child(PE_PY, pe_code), "mujoco_flexcomp_cloth": _run_child(PEER_PY, mj_code)}


def _v7_elasticity_3d() -> dict[str, Any]:
    pe_code = r"""
from simulation.solvers.elasticity_fem3d import ElasticityFEM3D, compile_and_run_elasticity_c99
from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D
mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.5, 0.5)), subdivisions=(3, 2, 2))
fem = ElasticityFEM3D(mesh, young_modulus=1.0e6, poisson_ratio=0.3)
fem.add_dirichlet_where(lambda x, y, z: x <= 1e-9, (0.0, 0.0, 0.0))
fem.add_traction_where(lambda x, y, z: x >= 1.0 - 1e-9, (1.0e4, 0.0, 0.0))
t0 = time.perf_counter()
res = fem.solve(method="pcg")
py_ms = (time.perf_counter() - t0) * 1000.0
red = fem.reduced_system()
A, b = red[0], red[1]
cr = compile_and_run_elasticity_c99(A, b, use_openmp=False, bench_repeats=10)
_res = {
    "ok": True,
    "input": f"3D linear elasticity tet cantilever ({len(mesh.tets)} tets, {A.nrows} DOFs, E=1 MPa)",
    "n_dofs": A.nrows,
    "py_pcg_ms": round(py_ms, 2),
    "c99_pcg_kernel_ms": round(cr["avg_elapsed_s"] * 1000.0, 3),
    "max_vm": float(res.max_von_mises),
    "A_indptr": A.indptr, "A_indices": A.indices, "A_data": A.data, "b": b,
}
"""
    pe_r = _run_child(PE_PY, pe_code)
    scipy_r: dict[str, Any] = {"ok": False, "error": "skipped"}
    if pe_r.get("ok"):
        payload = json.dumps({"indptr": pe_r.pop("A_indptr"), "indices": pe_r.pop("A_indices"), "data": pe_r.pop("A_data"), "b": pe_r.pop("b"), "n": pe_r["n_dofs"]})
        sp_code = f"""
import json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla
d = json.loads({payload!r})
A = sp.csr_matrix((d["data"], d["indices"], d["indptr"]), shape=(d["n"], d["n"]))
b = np.array(d["b"])
spla.spsolve(A, b)
t0 = time.perf_counter()
x = spla.spsolve(A, b)
ms = (time.perf_counter() - t0) * 1000.0
_res = {{"ok": True, "warm_ms": round(ms, 2), "max_u": float(np.max(np.abs(x)))}}
"""
        scipy_r = _run_child(PEER_PY, sp_code)
    return {"physics_engine_3d_fem": pe_r, "scipy_spsolve": scipy_r}


def _v8_interop_and_apps() -> dict[str, Any]:
    results: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="pe_v8_interop_") as td:
        tmp = Path(td)
        # 1. C++17 static + shared lib via scenec
        lib_out = _run_child(
            PE_PY,
            f"""
from simulation.api import scenec
src = open({str(ROOT / 'worlds/general/canonical/ROD_PENDULUM.scene')!r}).read()
_res = scenec.emit_native_library(src, {str(tmp / 'lib')!r}, name='bench_rod')
""",
        )
        if lib_out.get("ok") and lib_out.get("static_lib"):
            drv = tmp / "lib" / "d.cpp"
            drv.write_text('#include <iostream>\n#include "bench_rod.h"\nint main(){double s[BENCH_ROD_STATE_LEN]={0.5,0.5};bench_rod_run_steps(s,100);std::cout<<s[0];return 0;}\n')
            cp = subprocess.run(["clang++", "-std=c++17", "-O2", str(drv), lib_out["static_lib"], f"-I{tmp/'lib'}", "-lm", "-o", str(tmp / "lib" / "d")], capture_output=True, text=True)
            rp = subprocess.run([str(tmp / "lib" / "d")], capture_output=True, text=True) if cp.returncode == 0 else None
            results["scenec_cpp17_static_lib"] = {"ok": cp.returncode == 0 and rp is not None and rp.returncode == 0, "stdout": rp.stdout.strip() if rp else cp.stderr[:200]}
        else:
            results["scenec_cpp17_static_lib"] = {"ok": False, "error": str(lib_out)[:200]}

        # 2. Compiled FMI 2.0 & 3.0 FMUs simulated live via fmpy
        for ver in (2, 3):
            fp = tmp / f"BenchRod_v{ver}.fmu"
            _run_child(PE_PY, f"from simulation.api import scenec\nsrc=open({str(ROOT / 'worlds/general/canonical/ROD_PENDULUM.scene')!r}).read()\n_res=scenec.emit_compiled_fmu(src, {str(fp)!r}, model_name='BenchRod{ver}', fmi_version={ver})")
            results[f"fmpy_fmu_v{ver}"] = _run_child(FMPY_PY, f"import fmpy\nr=fmpy.simulate_fmu({str(fp)!r}, stop_time=0.5, output_interval=0.1)\n_res={{'ok':True,'rows':int(len(r)),'t_end':float(r['time'][-1])}}")

        # 3. Binary zlib VTU -> PyVista/VTK AND ParaView pvpython
        vp = tmp / "tet_z.vtu"
        _run_child(PE_PY, f"from simulation.api import enterprise_interop as ei\nei.export_vtu_binary({str(vp)!r},[(0,0,0),(1,0,0),(0,1,0),(0,0,1)],[(0,1,2,3)],[ei.VTK_TETRA],point_data={{'u':[0.,1.,2.,3.]}},compressed=True)\n_res={{'ok':True}}")
        results["vtk_pyvista_vtu"] = _run_child(VTK_PY, f"import pyvista as pv\nm=pv.read({str(vp)!r})\n_res={{'ok':True,'n_points':int(m.n_points),'n_cells':int(m.n_cells)}}")
        if Path(PVPYTHON).is_file():
            pv = subprocess.run([PVPYTHON, "-c", f"import paraview.simple as ps; r=ps.XMLUnstructuredGridReader(FileName=[{str(vp)!r}]); r.UpdatePipeline(); info=r.GetDataInformation(); print('__PV__', info.GetNumberOfPoints(), info.GetNumberOfCells())"], capture_output=True, text=True, timeout=60)
            ok = "__PV__ 4 1" in pv.stdout
            results["paraview_pvpython_vtu"] = {"ok": ok, "stdout": pv.stdout.strip()[-120:]}

        # 4. Binary Gmsh v4.1 -> gmsh -check
        mp = tmp / "tet_bin.msh"
        _run_child(PE_PY, f"from simulation.api import enterprise_interop as ei\nei.export_gmsh_msh41_binary({str(mp)!r},[(0,0,0),(1,0,0),(0,1,0),(0,0,1)],tets=[(0,1,2,3)])\n_res={{'ok':True}}")
        gp = subprocess.run([GMSH, "-check", str(mp)], capture_output=True, text=True, timeout=30)
        results["gmsh_binary_msh41"] = {"ok": gp.returncode == 0 and "Done checking mesh coherence" in (gp.stdout + gp.stderr)}

        # 5. MuJoCo MJCF
        xp = tmp / "rod.xml"
        _run_child(PE_PY, f"from simulation.api import interop\ninterop.export_mujoco_mjcf({str(ROOT / 'worlds/general/canonical/ROD_PENDULUM.scene')!r},{str(xp)!r})\n_res={{'ok':True}}")
        results["mujoco_mjcf"] = _run_child(PEER_PY, f"import mujoco\nm=mujoco.MjModel.from_xml_path({str(xp)!r}); d=mujoco.MjData(m)\nfor _ in range(100): mujoco.mj_step(m,d)\n_res={{'ok':True,'nq':int(m.nq),'t':float(d.time)}}")

        # 6. Blender GLB (clean env to avoid Anaconda _bpy_types conflict)
        gp_glb = tmp / "tet.glb"
        _run_child(PE_PY, f"from simulation.api import interop\ninterop.export_glb_mesh({{'vertices':[(0,0,0),(1,0,0),(0,1,0),(0,0,1)],'triangles':[(0,2,1),(0,1,3),(1,2,3),(0,3,2)]}},{str(gp_glb)!r})\n_res={{'ok':True}}")
        if Path(BLENDER).is_file():
            b_env = {"PATH": "/opt/homebrew/bin:/usr/bin:/bin", "HOME": str(Path.home())}
            bp = subprocess.run([BLENDER, "--background", "--python-expr", f"import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath={str(gp_glb)!r}); print('__BLD__', sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'))"], capture_output=True, text=True, env=b_env, timeout=60)
            results["blender_glb_import"] = {"ok": "__BLD__ 4" in bp.stdout, "stdout": bp.stdout.strip()[-120:]}
    return results


def main() -> int:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    docker_info = _docker_alive()
    d_ok = bool(docker_info.get("alive"))
    print(f"[peer-bench] Docker alive={d_ok} info={docker_info}", flush=True)
    report: dict[str, Any] = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "docker": docker_info,
        "verticals": {
            "v1_poisson_2d": _v1_poisson_2d(d_ok),
            "v2_cavity_cfd": _v2_cavity_cfd(d_ok),
            "v3_lindblad": _v3_lindblad(),
            "v4_ode_mechanics": _v4_ode_mechanics(),
            "v5_acoustics_metal": _v5_acoustics_and_metal(d_ok),
            "v6_deformables": _v6_deformables(),
            "v7_elasticity_3d": _v7_elasticity_3d(),
            "v8_interop_apps": _v8_interop_and_apps(),
        },
    }
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_JSON}")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
