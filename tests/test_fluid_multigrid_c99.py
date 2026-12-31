"""Verification tests for geometric multigrid (MGPCG) C99 fluid emission."""

from __future__ import annotations

import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

import pytest

from simulation.api import sdk
from simulation.datasets import cavity_ghia
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run
from simulation.language.codegen import pde_c_emitter
from simulation.solvers.fluid_projection import FluidProjection2D

HAS_CLANG = bool(shutil.which("clang") or shutil.which("cc") or shutil.which("gcc"))
CC_BIN = shutil.which("clang") or shutil.which("cc") or shutil.which("gcc") or "clang"


def _compile_and_run_c99(
    source_code: str, extra_args: tuple[str, ...] = ()
) -> tuple[str, str, float]:
    """Compile emitted C99 with `-O3 -std=c99 -Wall -Wextra`, assert 0 warnings, and run."""
    with tempfile.TemporaryDirectory(prefix="pe_mgpcg_") as td:
        c_path = Path(td) / "fluid.c"
        bin_path = Path(td) / "fluid"
        c_path.write_text(source_code, encoding="utf-8")
        comp = subprocess.run(
            [
                CC_BIN,
                "-O3",
                "-std=c99",
                "-Wall",
                "-Wextra",
                str(c_path),
                "-lm",
                "-o",
                str(bin_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert comp.returncode == 0, comp.stderr
        assert comp.stderr.strip() == "", f"expected zero compiler warnings, got:\n{comp.stderr}"
        t0 = time.perf_counter()
        proc = subprocess.run(
            [str(bin_path), *extra_args],
            capture_output=True,
            text=True,
            timeout=120,
        )
        elapsed_s = time.perf_counter() - t0
        assert proc.returncode == 0, proc.stderr
        return proc.stdout, comp.stderr, elapsed_s


def _parse_pes_line(stdout: str) -> dict[str, float]:
    m = re.search(
        r"PES_C99\s+kind=fluid_box\s+name=\S+\s+steps=(\d+)\s+t=([^\s]+)"
        r"\s+energy=([^\s]+)\s+metric=([^\s]+)\s+max_div=([^\s]+)",
        stdout,
    )
    assert m is not None, f"missing PES_C99 output in:\n{stdout}"
    return {
        "steps": float(m.group(1)),
        "t": float(m.group(2)),
        "energy": float(m.group(3)),
        "metric": float(m.group(4)),
        "max_div": float(m.group(5)),
    }


def _check_scene_parity(scene_src: str, expected_method: str) -> dict[str, float]:
    em = sdk.emit_scene(scene_src, target="c", file="mgpcg_parity.scene")
    assert em.ok, em.reason
    assert em.method == expected_method

    checked = lang_pipeline.check(scene_src, file="mgpcg_parity.scene")
    assert checked.form is not None
    ran = lang_run.run(checked.form)
    fluid_adapter = next(
        gs for gs in ran.scene._general_solvers.values() if getattr(gs, "kind", "") == "fluid_box"
    )
    py_ke = float(fluid_adapter.solver.kinetic_energy())
    py_ens = float(fluid_adapter.solver.enstrophy())
    py_div = float(fluid_adapter.solver.max_divergence())
    is_fringe_or_solid = (
        fluid_adapter.solver.boundary == "channel" or fluid_adapter.solver.solid is not None
    )

    stdout, _, elapsed_s = _compile_and_run_c99(em.source_code)
    parsed = _parse_pes_line(stdout)
    rel_e = abs(parsed["energy"] - py_ke) / max(1e-12, abs(py_ke))
    rel_m = abs(parsed["metric"] - py_ens) / max(1e-12, abs(py_ens))
    assert rel_e < 1e-12, f"energy parity {rel_e:.3e}: py={py_ke:.15g} c={parsed['energy']:.15g}"
    assert (
        rel_m < 1e-12
    ), f"enstrophy parity {rel_m:.3e}: py={py_ens:.15g} c={parsed['metric']:.15g}"
    if is_fringe_or_solid:
        assert abs(parsed["max_div"] - py_div) <= max(
            1e-12, 1e-3 * abs(py_div)
        ), f"max_div parity: py={py_div:.3e} c={parsed['max_div']:.3e}"
    else:
        assert parsed["max_div"] < 1e-12, f"max_div={parsed['max_div']:.3e}"
    parsed["elapsed_s"] = elapsed_s
    parsed["rel_energy"] = rel_e
    parsed["rel_metric"] = rel_m
    return parsed


@pytest.mark.skipif(not HAS_CLANG, reason="C99 compiler not installed")
@pytest.mark.parametrize(
    ("label", "scene_src", "expected_method"),
    [
        (
            "cavity_16x16",
            """scene "MGPCG Cavity 16x16"
  no_evidence "geometric multigrid cavity parity test"
tier 10
axes 2
step 0.005 s
stop at 0.2 s
fluid_box Cavity
  nx 16
  ny 16
  length 1.0
  viscosity 0.01
  lid_speed 1.0
  boundary cavity
ask e = Cavity.energy
""",
            "staggered-mac-rk2-mgpcg-c99",
        ),
        (
            "cavity_24x24_non_pow2",
            """scene "MGPCG Cavity 24x24"
  no_evidence "geometric multigrid non-power-of-two cavity parity test"
tier 10
axes 2
step 0.004 s
stop at 0.16 s
fluid_box Cavity
  nx 24
  ny 24
  length 1.0
  viscosity 0.01
  lid_speed 1.0
  boundary cavity
ask e = Cavity.energy
""",
            "staggered-mac-rk2-mgpcg-c99",
        ),
        (
            "periodic_16x16",
            """scene "MGPCG Periodic 16x16"
  no_evidence "geometric multigrid periodic Taylor-Green parity test"
tier 10
axes 2
step 0.005 s
stop at 0.2 s
fluid_box Flow
  nx 16
  ny 16
  length 1.0
  viscosity 0.02
  lid_speed 0.0
  boundary periodic
ask e = Flow.energy
""",
            "staggered-mac-rk2-mgpcg-c99",
        ),
        (
            "channel_airfoil_les_24x24",
            """scene "MGPCG Channel Airfoil LES 24x24"
  no_evidence "geometric multigrid channel SDF obstacle Smagorinsky LES parity test"
tier 10
axes 2
step 0.004 s
stop at 0.12 s
fluid_box Tunnel
  nx 24
  ny 24
  length 1.0
  viscosity 0.005
  lid_speed 1.2
  boundary channel
  smagorinsky_cs 0.18
  obstacle_sdf "airfoil 0.35 0.50 0.28 0.12"
ask e = Tunnel.energy
ask ens = Tunnel.enstrophy
""",
            "staggered-mac-rk2-mgpcg-c99",
        ),
        (
            "cavity_odd_fallback_15x15",
            """scene "PCG Fallback Odd Cavity 15x15"
  no_evidence "odd-grid fallback to Jacobi-PCG parity test"
tier 10
axes 2
step 0.005 s
stop at 0.1 s
fluid_box Cavity
  nx 15
  ny 15
  length 1.0
  viscosity 0.01
  lid_speed 1.0
  boundary cavity
ask e = Cavity.energy
""",
            "staggered-mac-rk2-pcg-c99",
        ),
    ],
)
def test_fluid_multigrid_c99_scene_parity(label: str, scene_src: str, expected_method: str) -> None:
    res = _check_scene_parity(scene_src, expected_method)
    assert math.isfinite(res["energy"]) and math.isfinite(res["metric"]), label


@pytest.mark.skipif(not HAS_CLANG, reason="C99 compiler not installed")
@pytest.mark.parametrize(
    ("nx", "ny", "boundary", "smag"),
    [
        (32, 16, "cavity", 0.0),
        (32, 16, "periodic", 0.0),
        (20, 20, "periodic", 0.15),
        (20, 20, "cavity", 0.15),
    ],
)
def test_fluid_multigrid_c99_rectangular_and_odd_coarse_parity(
    nx: int, ny: int, boundary: str, smag: float
) -> None:
    """Verify rectangular anisotropic grids and odd-coarse hierarchies (20->10->5)."""
    Lx = 2.0 if nx != ny else 1.0
    Ly = 1.0
    if boundary == "periodic":
        u_init = [
            math.sin(2.0 * math.pi * (i + 0.5) / nx) * math.cos(2.0 * math.pi * (j + 0.5) / ny)
            for j in range(ny)
            for i in range(nx)
        ]
        v_init = [
            -math.cos(2.0 * math.pi * (i + 0.5) / nx) * math.sin(2.0 * math.pi * (j + 0.5) / ny)
            for j in range(ny)
            for i in range(nx)
        ]
        sol = FluidProjection2D(
            nx,
            ny,
            Lx=Lx,
            Ly=Ly,
            nu=0.01,
            boundary="periodic",
            u=u_init,
            v=v_init,
            smagorinsky_cs=smag,
        )
    else:
        sol = FluidProjection2D(
            nx,
            ny,
            Lx=Lx,
            Ly=Ly,
            nu=0.01,
            boundary="cavity",
            lid_velocity=1.0,
            smagorinsky_cs=smag,
        )

    class _Adapter:
        def __init__(self, solver: FluidProjection2D) -> None:
            self.name = "FluidRect"
            self.solver = solver

    dt = 0.004
    stop_t = 0.08
    em = pde_c_emitter._emit_fluid_c(_Adapter(sol), dt, stop_t)
    assert em.method == "staggered-mac-rk2-mgpcg-c99"
    sol.advance(stop_t, dt)
    py_ke = float(sol.kinetic_energy())
    py_ens = float(sol.enstrophy())

    stdout, _, _ = _compile_and_run_c99(em.source_code)
    parsed = _parse_pes_line(stdout)
    assert abs(parsed["energy"] - py_ke) / max(1e-12, abs(py_ke)) < 1e-12
    assert abs(parsed["metric"] - py_ens) / max(1e-12, abs(py_ens)) < 1e-12
    assert parsed["max_div"] < 1e-12


@pytest.mark.slow
@pytest.mark.skipif(not HAS_CLANG, reason="C99 compiler not installed")
def test_fluid_multigrid_c99_ghia_re100_64x64_speed_and_accuracy() -> None:
    """Verify 64x64 Ghia (1982) Re=100 (dt=0.0025 s, t=12 s) matches reference in < 12 s."""
    scene_src = """scene "Ghia Re100 64x64"
  no_evidence "Ghia 1982 lid-driven cavity benchmark"
tier 10
axes 2
step 0.0025 s
stop at 12.0 s
fluid_box Cavity
  nx 64
  ny 64
  length 1.0
  viscosity 0.01
  lid_speed 1.0
  boundary cavity
ask e = Cavity.energy
"""
    em = sdk.emit_scene(scene_src, target="c", file="ghia_64.scene")
    assert em.ok, em.reason
    assert em.method == "staggered-mac-rk2-mgpcg-c99"
    stdout, _, elapsed_s = _compile_and_run_c99(em.source_code, ("--ghia",))
    parsed = _parse_pes_line(stdout)
    summary_line = next(ln for ln in stdout.splitlines() if ln.startswith("GHIA_SUMMARY "))
    fields = dict(tok.split("=", 1) for tok in summary_line.split()[1:])
    u_min = float(fields["u_min"])
    u_ref = cavity_ghia.least_u()

    assert parsed["steps"] == 4800
    assert parsed["max_div"] < 1e-12
    assert abs(u_min - u_ref) / abs(u_ref) < 0.01
    assert elapsed_s < 12.0, f"expected MGPCG 64x64 runtime < 12 s, got {elapsed_s:.3f} s"
