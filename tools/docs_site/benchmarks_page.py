"""Build the live head-to-head Benchmarks page for `docs/site/benchmarks.html`.

Reads strictly from `artifacts/benchmarks/peer_suite_live.json` produced by
`tools/bench/peers/run_peer_benchmarks.py` (isolated child processes, identical physical
constants and grids, live Docker `dolfinx` and `OpenFOAM`, live Apple Metal GPU).
Zero hardcoded external-repo figures remain.
"""

from __future__ import annotations

from html import escape
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
LIVE_JSON = ROOT / "artifacts" / "benchmarks" / "peer_suite_live.json"


def _load_live() -> dict[str, Any]:
    if not LIVE_JSON.is_file():
        return {}
    return json.loads(LIVE_JSON.read_text(encoding="utf-8"))


def _table(headers: list[str], rows: list[list[str]], numeric_cols: set[int] | None = None) -> str:
    num = numeric_cols or set()
    ths = "".join(
        f'<th style="text-align:{"right" if i in num else "left"}">{escape(h)}</th>'
        for i, h in enumerate(headers)
    )
    body_rows = []
    for row in rows:
        tds = "".join(
            f'<td style="text-align:{"right" if i in num else "left"}">{cell}</td>'
            for i, cell in enumerate(row)
        )
        body_rows.append(f"<tr>{tds}</tr>")
    return (
        '<div class="table-wrap"><table><thead>'
        f"<tr>{ths}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div>"
    )


def _fmt_ms(val: Any) -> str:
    if isinstance(val, (int, float)):
        return f"{val:.2f} ms"
    return "n/a"


def _fmt_rss(val: Any) -> str:
    if isinstance(val, (int, float)):
        return f"{val:.2f} MB"
    return "n/a"


def _svg_rss_chart(data: dict[str, Any]) -> str:
    verts = data.get("verticals") or {}
    items: list[tuple[str, float, str]] = []

    def _add(label: str, val: Any, color: str) -> None:
        if isinstance(val, (int, float)) and val > 0:
            items.append((label, float(val), color))

    v1 = verts.get("v1_poisson_2d") or {}
    _add("PE 0.2.0 Poisson P1 CG (V1)", (v1.get("physics_engine_p1_cg") or {}).get("peak_rss_mb"), "#0f766e")
    _add("scikit-fem 13.1 + SciPy (V1)", (v1.get("skfem_scipy_lu") or {}).get("peak_rss_mb"), "#1d4e89")
    _add("Docker dolfinx / PETSc (V1)", (v1.get("docker_dolfinx_petsc") or {}).get("peak_rss_mb"), "#991b1b")

    v2 = verts.get("v2_cavity_cfd") or {}
    _add("PE 0.2.0 Cavity CFD (V2)", (v2.get("physics_engine") or {}).get("peak_rss_mb"), "#0f766e")
    _add("Docker OpenFOAM icoFoam (V2)", (v2.get("docker_openfoam_icofoam") or {}).get("peak_rss_mb"), "#1d4e89")

    v3 = verts.get("v3_lindblad") or {}
    _add("PE 0.2.0 Lindblad RK4 (V3)", (v3.get("physics_engine_rk4") or {}).get("peak_rss_mb"), "#0f766e")
    _add("QuTiP 5.3.1 mesolve (V3)", (v3.get("qutip_mesolve") or {}).get("peak_rss_mb"), "#6d2869")

    v4 = verts.get("v4_ode_mechanics") or {}
    _add("PE 0.2.0 Pendulum stack (V4)", (v4.get("physics_engine") or {}).get("peak_rss_mb"), "#0f766e")
    _add("MuJoCo 4.2.0 RK4 (V4)", (v4.get("mujoco_rk4") or {}).get("peak_rss_mb"), "#1d4e89")
    _add("SciPy 1.17.1 DOP853 (V4)", (v4.get("scipy_dop853") or {}).get("peak_rss_mb"), "#9a5b13")
    _add("SymPy 1.14.0 lambdify (V4)", (v4.get("sympy_dop853") or {}).get("peak_rss_mb"), "#6d2869")

    v5 = verts.get("v5_acoustics_metal") or {}
    _add("NumPy 2.4.6 FDTD 80x80 (V5)", (v5.get("numpy_2d_fdtd") or {}).get("peak_rss_mb"), "#526071")
    _add("Docker OpenFOAM acousticFoam (V5)", (v5.get("docker_openfoam_acousticfoam") or {}).get("peak_rss_mb"), "#1d4e89")

    v7 = verts.get("v7_elasticity_3d") or {}
    _add("PE 0.2.0 3D Elasticity FEM (V7)", (v7.get("physics_engine_3d_fem") or {}).get("peak_rss_mb"), "#0f766e")
    _add("SciPy spsolve 3D FEM (V7)", (v7.get("scipy_spsolve") or {}).get("peak_rss_mb"), "#9a5b13")

    if not items:
        return "<p>No live benchmark JSON found. Run <code>tools/bench/peers/run_peer_benchmarks.py</code>.</p>"

    items.sort(key=lambda t: t[1])
    x0, x1 = 310.0, 865.0
    max_val = max(v for _, v, _ in items)
    max_log = math.log10(max(250.0, max_val * 1.25))
    row_h = 25
    height = 70 + len(items) * row_h
    ticks = [1, 2, 5, 10, 20, 50, 100, 200]
    grid = []
    for t in ticks:
        if math.log10(t) > max_log:
            continue
        tx = x0 + (math.log10(t) / max_log) * (x1 - x0)
        grid.append(
            f'<line x1="{tx:.1f}" y1="42" x2="{tx:.1f}" y2="{height - 24}" '
            'stroke="#e5dfd3" stroke-dasharray="3 3"/>'
            f'<text x="{tx:.1f}" y="{height - 8}" text-anchor="middle" '
            f'font-size="11" fill="#526071">{t} MB</text>'
        )
    bars = []
    for idx, (label, val, color) in enumerate(items):
        y = 48 + idx * row_h
        w = max(4.0, (math.log10(val) / max_log) * (x1 - x0))
        bars.append(
            f'<text x="{x0 - 10}" y="{y + 14}" text-anchor="end" font-size="11.5" '
            f'fill="#1b222c">{escape(label)}</text>'
            f'<rect x="{x0}" y="{y + 3}" width="{w:.1f}" height="15" rx="3" fill="{color}"/>'
            f'<text x="{x0 + w + 7:.1f}" y="{y + 14}" font-size="11.5" '
            f'fill="{color}">{val:.2f} MB</text>'
        )
    return (
        f'<svg viewBox="0 0 960 {height}" width="960" height="{height}" role="img" '
        'aria-label="Live isolated child-process peak RSS comparison on log10 scale">'
        f'<rect x="6" y="6" width="948" height="{height - 12}" rx="10" '
        'fill="#fbfaf7" stroke="#dad3c5"/>'
        '<text x="24" y="28" font-size="13" fill="#1b222c">'
        "Live Peak RSS Footprint (MB, log10 scale, per isolated child process)</text>"
        f"{''.join(grid)}{''.join(bars)}</svg>"
    )


def _svg_throughput_chart(data: dict[str, Any]) -> str:
    v5 = (data.get("verticals") or {}).get("v5_acoustics_metal") or {}
    pe5 = v5.get("physics_engine_and_metal") or {}
    np5 = v5.get("numpy_2d_fdtd") or {}
    of5 = v5.get("docker_openfoam_acousticfoam") or {}
    bars_data = []
    if isinstance(pe5.get("metal_3d_mcs"), (int, float)):
        bars_data.append(("PE Metal 3D 64^3", float(pe5["metal_3d_mcs"]), "#0f766e"))
    if isinstance(np5.get("mcs"), (int, float)):
        bars_data.append(("NumPy 2D 80x80", float(np5["mcs"]), "#526071"))
    if isinstance(of5.get("mcs"), (int, float)):
        bars_data.append(("OpenFOAM acousticFoam", float(of5["mcs"]), "#1d4e89"))
    if isinstance(pe5.get("py_2d_mcs"), (int, float)):
        bars_data.append(("PE Pure-Python 2D", float(pe5["py_2d_mcs"]), "#9a5b13"))
    if not bars_data:
        return ""
    max_v = max(v for _, v, _ in bars_data)
    max_log = math.log10(max(10.0, max_v * 2.0))
    x0, x1 = 240.0, 865.0
    row_h = 34
    height = 70 + len(bars_data) * row_h
    elems = []
    for i, (lbl, val, col) in enumerate(bars_data):
        y = 48 + i * row_h
        w = max(4.0, (math.log10(max(1.0, val)) / max_log) * (x1 - x0))
        elems.append(
            f'<text x="{x0 - 10}" y="{y + 16}" text-anchor="end" font-size="12" fill="#1b222c">{escape(lbl)}</text>'
            f'<rect x="{x0}" y="{y + 4}" width="{w:.1f}" height="18" rx="3" fill="{col}"/>'
            f'<text x="{x0 + w + 8:.1f}" y="{y + 17}" font-size="12" fill="{col}">{val:.2f} Mcell&#183;steps/s</text>'
        )
    return (
        f'<svg viewBox="0 0 960 {height}" width="960" height="{height}" role="img" '
        'aria-label="Acoustic FDTD throughput comparison">'
        f'<rect x="6" y="6" width="948" height="{height - 12}" rx="10" fill="#fbfaf7" stroke="#dad3c5"/>'
        '<text x="24" y="28" font-size="13" fill="#1b222c">'
        "V5 Acoustic Wave FDTD Throughput (Mcell&#183;steps/s, log10 scale, higher is faster)</text>"
        f"{''.join(elems)}</svg>"
    )


def build_rows(data: dict[str, Any]) -> tuple[list[list[str]], list[list[str]]]:
    """Return (benchmark_rows, interop_rows) in strict `Input | Tool Used | Output` format."""
    verts = data.get("verticals") or {}
    rows: list[list[str]] = []

    # V1
    v1 = verts.get("v1_poisson_2d") or {}
    inp1 = escape(str((v1.get("physics_engine_p1_cg") or {}).get("input") or "2D Poisson P1 FEM"))
    for key, label in (
        ("physics_engine_p1_cg", "physics-engine 0.2.0 (Pure-Python P1 CG)"),
        ("skfem_scipy_lu", "scikit-fem 13.1.0 + SciPy LU"),
        ("docker_dolfinx_petsc", "Docker dolfinx 0.12.0 / PETSc 3.26.1 LU"),
    ):
        d = v1.get(key) or {}
        if d.get("ok") and d.get("cases"):
            parts = [f"N={c['n']}: {c['warm_ms']:.2f} ms (Linf={c['linf_err']:.2e})" for c in d["cases"]]
            out = "; ".join(parts) + f"; RSS {_fmt_rss(d.get('peak_rss_mb'))}"
        else:
            out = escape(str(d.get("error") or d.get("status") or "unavailable"))
        rows.append([inp1, escape(label), out])

    # V2
    v2 = verts.get("v2_cavity_cfd") or {}
    pe2 = v2.get("physics_engine") or {}
    of2 = v2.get("docker_openfoam_icofoam") or {}
    inp2 = escape(str(pe2.get("input") or "2D lid-driven cavity Re=100, 64x64, 400 steps"))
    if pe2.get("ok"):
        out2 = f"Py 32x32x200: {_fmt_ms(pe2.get('py_32x32_200steps_ms'))}; C99 64x64x400 compile {_fmt_ms(pe2.get('c99_64x64_compile_ms'))}, warm {_fmt_ms(pe2.get('c99_64x64_warm_ms'))}; RSS {_fmt_rss(pe2.get('peak_rss_mb'))}"
    else:
        out2 = escape(str(pe2.get("error") or "failed"))
    rows.append([inp2, "physics-engine 0.2.0 (MAC + C99 MGPCG)", out2])
    if of2.get("ok"):
        rows.append([inp2, escape(str(of2.get("version") or "OpenFOAM icoFoam")), f"warm {_fmt_ms(of2.get('warm_ms'))}; RSS {_fmt_rss(of2.get('peak_rss_mb'))}"])
    else:
        rows.append([inp2, "Docker OpenFOAM icoFoam", escape(str(of2.get("error") or "unavailable"))])

    # V3
    v3 = verts.get("v3_lindblad") or {}
    pe3 = v3.get("physics_engine_rk4") or {}
    qt3 = v3.get("qutip_mesolve") or {}
    inp3 = escape(str(pe3.get("input") or "2-level Lindblad qubit"))
    diff3 = v3.get("max_abs_diff_p0")
    diff_s = f"; max |dp0|={diff3:.2e}" if isinstance(diff3, (int, float)) else ""
    for d, lbl in ((pe3, "physics-engine 0.2.0 (Pure-Python RK4)"), (qt3, str(qt3.get("version") or "QuTiP mesolve"))):
        if d.get("ok") and d.get("cases"):
            parts = [f"{c['steps']} steps: {c['warm_ms']:.2f} ms (p0={c['p_level0']:.6f})" for c in d["cases"]]
            out = "; ".join(parts) + f"; RSS {_fmt_rss(d.get('peak_rss_mb'))}{diff_s if d is pe3 else ''}"
        else:
            out = escape(str(d.get("error") or "unavailable"))
        rows.append([inp3, escape(lbl), out])

    # V4
    v4 = verts.get("v4_ode_mechanics") or {}
    pe4 = v4.get("physics_engine") or {}
    inp4 = escape(str(pe4.get("input") or "Rod pendulum T=2.0s, dt=1e-3"))
    if pe4.get("ok"):
        rows.append([
            inp4,
            "physics-engine 0.2.0 (ref / emitted-py / C99)",
            f"ref {_fmt_ms(pe4.get('ref_ms'))}; emitted-py {_fmt_ms(pe4.get('emitted_py_ms'))}; C99 compile {_fmt_ms(pe4.get('c99_compile_ms'))}, warm {_fmt_ms(pe4.get('c99_warm_ms'))}; x={pe4.get('bob_x_end'):.9f}; RSS {_fmt_rss(pe4.get('peak_rss_mb'))}",
        ])
    for key, lbl in (("scipy_dop853", "SciPy 1.17.1 DOP853"), ("sympy_dop853", "SymPy 1.14.0 lambdify + DOP853"), ("mujoco_rk4", "MuJoCo 4.2.0 RK4")):
        d = v4.get(key) or {}
        if d.get("ok"):
            extra = f"codegen {_fmt_ms(d.get('codegen_ms'))}; " if "codegen_ms" in d else ""
            rows.append([inp4, lbl, f"{extra}warm {_fmt_ms(d.get('warm_ms'))}; x={d.get('bob_x_end'):.9f}; RSS {_fmt_rss(d.get('peak_rss_mb'))}"])
        else:
            rows.append([inp4, lbl, escape(str(d.get("error") or "unavailable"))])

    # V5
    v5 = verts.get("v5_acoustics_metal") or {}
    pe5 = v5.get("physics_engine_and_metal") or {}
    np5 = v5.get("numpy_2d_fdtd") or {}
    of5 = v5.get("docker_openfoam_acousticfoam") or {}
    inp5 = escape(str(pe5.get("input") or "2D acoustic FDTD 80x80 + 3D Metal 64^3"))
    if pe5.get("ok"):
        rows.append([
            inp5,
            "physics-engine 0.2.0 (Python 2D + Metal 3D GPU)",
            f"Py 2D: {_fmt_ms(pe5.get('py_2d_80x80_ms'))} ({pe5.get('py_2d_mcs')} Mcs/s); Metal 3D 64^3: {_fmt_ms(pe5.get('metal_3d_64_ms'))} ({pe5.get('metal_3d_mcs')} Mcs/s, max_err={pe5.get('metal_cpu_max_err')}); RSS {_fmt_rss(pe5.get('peak_rss_mb'))}",
        ])
    else:
        rows.append([inp5, "physics-engine 0.2.0 (Python 2D + Metal 3D GPU)", escape(str(pe5.get("error") or "failed"))])
    if np5.get("ok"):
        rows.append([inp5, "NumPy 2.4.6 vectorized 2D FDTD", f"warm {_fmt_ms(np5.get('warm_ms'))} ({np5.get('mcs')} Mcs/s); RSS {_fmt_rss(np5.get('peak_rss_mb'))}"])
    if of5.get("ok"):
        rows.append([inp5, escape(str(of5.get("version") or "OpenFOAM acousticFoam")), f"warm {_fmt_ms(of5.get('warm_ms'))} ({of5.get('mcs')} Mcs/s); RSS {_fmt_rss(of5.get('peak_rss_mb'))}"])

    # V6
    v6 = verts.get("v6_deformables") or {}
    pe6 = v6.get("physics_engine_xpbd") or {}
    mj6 = v6.get("mujoco_flexcomp_cloth") or {}
    inp6 = escape(str(pe6.get("input") or "8x8 deformable cloth, T=0.5s"))
    if pe6.get("ok"):
        rows.append([inp6, "physics-engine 0.2.0 (XPBD Python / C99)", f"Py {_fmt_ms(pe6.get('py_xpbd_ms'))}; C99 kernel {_fmt_ms(pe6.get('c99_xpbd_kernel_ms'))}; RSS {_fmt_rss(pe6.get('peak_rss_mb'))}"])
    else:
        rows.append([inp6, "physics-engine 0.2.0 (XPBD Python / C99)", escape(str(pe6.get("error") or "failed"))])
    if mj6.get("ok"):
        rows.append([inp6, escape(str(mj6.get("version") or "MuJoCo flexcomp")), f"warm {_fmt_ms(mj6.get('warm_ms'))}; RSS {_fmt_rss(mj6.get('peak_rss_mb'))}"])
    else:
        rows.append([inp6, "MuJoCo flexcomp cloth", escape(str(mj6.get("error") or "failed"))])

    # V7
    v7 = verts.get("v7_elasticity_3d") or {}
    pe7 = v7.get("physics_engine_3d_fem") or {}
    sp7 = v7.get("scipy_spsolve") or {}
    inp7 = escape(str(pe7.get("input") or "3D linear elasticity tet cantilever"))
    if pe7.get("ok"):
        rows.append([inp7, "physics-engine 0.2.0 (3D FEM PCG / C99)", f"Py PCG {_fmt_ms(pe7.get('py_pcg_ms'))}; C99 kernel {pe7.get('c99_pcg_kernel_ms')} ms; max_vm={pe7.get('max_vm'):.2f} Pa; RSS {_fmt_rss(pe7.get('peak_rss_mb'))}"])
    else:
        rows.append([inp7, "physics-engine 0.2.0 (3D FEM PCG / C99)", escape(str(pe7.get("error") or "failed"))])
    if sp7.get("ok"):
        rows.append([inp7, "SciPy 1.17.1 sparse spsolve", f"warm {_fmt_ms(sp7.get('warm_ms'))}; max |u|={sp7.get('max_u'):.6e}; RSS {_fmt_rss(sp7.get('peak_rss_mb'))}"])
    else:
        rows.append([inp7, "SciPy 1.17.1 sparse spsolve", escape(str(sp7.get("error") or "failed"))])

    # V8 interop
    v8 = verts.get("v8_interop_apps") or {}
    interop_labels = {
        "scenec_cpp17_static_lib": ("ROD_PENDULUM.scene -> static .a + header", "clang++ -std=c++17"),
        "fmpy_fmu_v2": ("ROD_PENDULUM.scene -> FMI 2.0 .fmu", "FMPy 0.3.32"),
        "fmpy_fmu_v3": ("ROD_PENDULUM.scene -> FMI 3.0 .fmu", "FMPy 0.3.32"),
        "vtk_pyvista_vtu": ("Binary zlib tetrahedron .vtu", "PyVista 0.48.4 / VTK 9.6.2"),
        "paraview_pvpython_vtu": ("Binary zlib tetrahedron .vtu", "ParaView 6.2.1 pvpython"),
        "gmsh_binary_msh41": ("Binary Gmsh v4.1 tetrahedron .msh", "Gmsh 5.0.0-git -check"),
        "mujoco_mjcf": ("ROD_PENDULUM.scene -> MJCF .xml", "MuJoCo 4.2.0"),
        "blender_glb_import": ("Binary glTF 2.0 tetrahedron .glb", "Blender 5.3.1 headless"),
    }
    irows: list[list[str]] = []
    for k, (inp_lbl, tool_lbl) in interop_labels.items():
        if k not in v8:
            continue
        d = v8[k]
        status = "PASS" if d.get("ok") else "FAIL"
        detail = ", ".join(f"{fk}={fv}" for fk, fv in d.items() if fk not in ("ok", "subprocess_wall_ms"))
        irows.append([escape(inp_lbl), escape(tool_lbl), f"{status}{(': ' + escape(detail)) if detail else ''}"])
    return rows, irows


def build_benchmarks_body() -> str:
    """Return HTML body for `docs/site/benchmarks.html` rendered live from JSON."""
    data = _load_live()
    gen = escape(str(data.get("generated_at") or "not generated yet"))
    plat = escape(str(data.get("platform") or "unknown"))
    docker = data.get("docker") or {}
    d_str = f"Online (Docker {escape(str(docker.get('version', 'unknown')))})" if docker.get("alive") else "Offline"

    bench_rows, interop_rows = build_rows(data)
    env_table = _table(
        ["Item", "Live Run Value"],
        [
            ["Source JSON", "<code>artifacts/benchmarks/peer_suite_live.json</code>"],
            ["Runner", "<code>tools/bench/peers/run_peer_benchmarks.py</code>"],
            ["Generated (UTC)", f"<code>{gen}</code>"],
            ["Platform", f"<code>{plat}</code>"],
            ["Docker Peers", d_str],
            ["Memory Method", "Isolated child process <code>ru_maxrss</code> (macOS) and <code>/proc/&lt;pid&gt;/status VmHWM</code> (Docker Linux)"],
        ],
    )
    bench_table = _table(["Input", "Tool Used", "Output"], bench_rows)
    interop_table = _table(["Input", "Tool Used", "Output"], interop_rows)

    return (
        "<section class=\"page-head\">"
        "<h1>Live Head-to-Head Peer Benchmarks</h1>"
        "<p>Every number on this page renders directly from "
        "<code>artifacts/benchmarks/peer_suite_live.json</code>, generated by isolated child "
        "processes across identical equations, constants, and meshes against live peer tools "
        "and Docker containers.</p>"
        "</section>"
        "<h2>Environment and Provenance</h2>"
        f"{env_table}"
        "<h2>Peak RSS Comparison</h2>"
        f"<div class=\"chart-wrap\">{_svg_rss_chart(data)}</div>"
        "<h2>Acoustic Wave FDTD Throughput</h2>"
        f"<div class=\"chart-wrap\">{_svg_throughput_chart(data)}</div>"
        "<h2>Verticals V1 to V7 (Input | Tool Used | Output)</h2>"
        f"{bench_table}"
        "<h2>Vertical V8: Enterprise Interop and Toolchain Round-Trips</h2>"
        f"{interop_table}"
    )
