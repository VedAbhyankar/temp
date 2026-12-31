"""Build the Apples-to-Apples Production Benchmarks page for `docs/site/benchmarks.html`.

All measurements come verbatim from the isolated Apple M1 Pro post-upgrade benchmark report
(`APPLES_TO_APPLES_REPORT.md` and `results.json`, commit `928146c28`), the follow-up MJCF
SI-unit fix verified in commit `c0688438f`, the 6-app direct-object verification
(`vertical_12_final_direct_object_bfe06b559`) at commit `bfe06b559` (wheel SHA-256
`da3be6406e5fccc4adfec1b24a1054d3ef702800ba8f0e80081dbc709ddba6ad`), and the 11-experiment,
36-sub-experiment self-contained suite (`vertical_13_self_contained_suite_4d1752b24`) at commit
`4d1752b24` (wheel SHA-256 `6ae05290e7a594c4d2a3b2309b9352856b62b829199fde404482f74d89e82f58`,
`7,081,573` B, `__all__=200`). Live peer comparisons ran against `scikit-fem 13.1.0`,
`QuTiP 5.3.1`, `MuJoCo 4.2.0`, `SciPy 1.17.1`, `SymPy 1.14.0`, `NumPy 2.4.6`, `FMPy 0.3.32`,
`FreeCAD 26.3.0`, `ParaView 6.2.1`, `Blender 5.3.1`, `Gmsh 5.0.0-git`, and `MPICH 4.3.2`.
Docker peer baselines (`dolfinx 0.12.0` / `PETSc 3.26.1`, `OpenFOAM v2512` `icoFoam` and
`acousticFoam`) are retained from the pre-upgrade run with explicit cached labels because Docker
Desktop was offline.
"""

from __future__ import annotations

from html import escape
import math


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


def _svg_rss_chart() -> str:
    """Horizontal bar chart comparing measured peak RSS (MB) on a log10 visual scale."""
    items = [
        ("PE 0.2.0 C99 (Lindblad, V3)", 1.22, "#0f766e"),
        ("PE 0.2.0 C99 (Tet & Mesh4D, V7)", 1.23, "#0f766e"),
        ("PE 0.2.0 C99 (Poisson N=32, V1)", 1.42, "#0f766e"),
        ("PE 0.2.0 C99 (FDTD 80x80, V5)", 1.50, "#0f766e"),
        ("PE 0.2.0 C99 (Ghia MGPCG, V2)", 2.23, "#0f766e"),
        ("OpenFOAM icoFoam (cached Docker, V2)", 31.88, "#1d4e89"),
        ("MuJoCo 4.2.0 solid flexcomp (V7)", 52.92, "#1d4e89"),
        ("OpenFOAM acousticFoam (cached, V5)", 60.15, "#1d4e89"),
        ("scikit-fem 13.1.0 + SciPy LU (V1)", 63.59, "#1d4e89"),
        ("MuJoCo 4.2.0 cloth implicitfast (V7)", 68.02, "#1d4e89"),
        ("SciPy 1.17.1 DOP853 (V4)", 75.70, "#9a5b13"),
        ("QuTiP 5.3.1 mesolve 4-lvl (V3)", 106.17, "#6d2869"),
        ("SymPy 1.14.0 LagrangesMethod (V6)", 119.06, "#6d2869"),
        ("dolfinx 0.12.0 + PETSc (cached, V1)", 197.79, "#991b1b"),
    ]
    x0, x1 = 315.0, 865.0
    max_log = math.log10(250.0)
    row_h = 26
    height = 70 + len(items) * row_h
    ticks = [1, 2, 5, 10, 20, 50, 100, 200]
    grid = []
    for t in ticks:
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
        'aria-label="Peak RSS memory footprint comparison on log scale">'
        f'<rect x="6" y="6" width="948" height="{height - 12}" rx="10" '
        'fill="#fbfaf7" stroke="#dad3c5"/>'
        '<text x="24" y="28" font-size="13" fill="#1b222c">'
        "Measured Peak RSS Footprint (MB, log10 scale, lower is smaller)</text>"
        f"{''.join(grid)}{''.join(bars)}</svg>"
    )


def _svg_speed_chart() -> str:
    """Two-panel bar chart: 80x80 acoustic FDTD throughput and deformable mesh wall time."""
    fdtd = [
        ("PE 0.2.0 C99", 255.56, "#0f766e"),
        ("NumPy stand-in*", 99.35, "#526071"),
        ("OpenFOAM (cached)", 7.64, "#1d4e89"),
        ("PE 0.2.0 Python", 1.92, "#9a5b13"),
    ]
    deform = [
        ("PE C99 Tet (kernel)", 4.70, "#0f766e"),
        ("PE C99 Cloth (kernel)", 15.05, "#0f766e"),
        ("PE C99 Cloth (proc)", 21.35, "#0f766e"),
        ("MuJoCo Tet discrete", 65.78, "#1d4e89"),
        ("MuJoCo Cloth discrete", 84.28, "#1d4e89"),
        ("MuJoCo Cloth implicitfast", 501.21, "#991b1b"),
    ]
    left_bars = []
    for i, (lbl, val, col) in enumerate(fdtd):
        y = 66 + i * 42
        w = (val / 280.0) * 235.0
        left_bars.append(
            f'<text x="155" y="{y + 16}" text-anchor="end" font-size="11.5" '
            f'fill="#1b222c">{escape(lbl)}</text>'
            f'<rect x="165" y="{y + 3}" width="{max(2.0, w):.1f}" height="20" rx="3" fill="{col}"/>'
            f'<text x="{172 + max(2.0, w):.1f}" y="{y + 17}" font-size="11.5" '
            f'fill="{col}">{val:.2f}</text>'
        )
    right_bars = []
    for i, (lbl, val, col) in enumerate(deform):
        y = 58 + i * 31
        w = (val / 535.0) * 225.0
        right_bars.append(
            f'<text x="645" y="{y + 14}" text-anchor="end" font-size="11.5" '
            f'fill="#1b222c">{escape(lbl)}</text>'
            f'<rect x="655" y="{y + 3}" width="{max(2.0, w):.1f}" height="16" rx="3" fill="{col}"/>'
            f'<text x="{662 + max(2.0, w):.1f}" y="{y + 15}" font-size="11.5" '
            f'fill="{col}">{val:.2f} ms</text>'
        )
    return (
        '<svg viewBox="0 0 960 264" width="960" height="264" role="img" '
        'aria-label="Acoustic FDTD throughput and deformable mesh timing charts">'
        '<rect x="6" y="6" width="948" height="252" rx="10" fill="#fbfaf7" stroke="#dad3c5"/>'
        '<text x="24" y="32" font-size="13" fill="#1b222c">'
        "V5 Acoustic FDTD 80x80 (Mcell&#183;steps/s, higher is faster)</text>"
        '<line x1="472" y1="22" x2="472" y2="244" stroke="#dad3c5"/>'
        '<text x="492" y="32" font-size="13" fill="#1b222c">'
        "V7 Deformables T=1.0 s (ms, lower is faster)</text>"
        f"{''.join(left_bars)}{''.join(right_bars)}"
        '<text x="24" y="242" font-size="10.5" fill="#526071">'
        "*Hand-written vectorized NumPy stand-in. OpenFOAM figure cached from pre-upgrade run.</text>"
        '<text x="492" y="242" font-size="10.5" fill="#526071">'
        "PE C99 proc wall includes ~4.68 ms macOS process spawn floor.</text>"
        "</svg>"
    )


def build_benchmarks_body() -> str:
    """Return HTML body for `docs/site/benchmarks.html`."""
    env_table = _table(
        ["Item", "Specification"],
        [
            [
                "Commit",
                "<code>928146c28</code> (V1-V10); <code>c0688438f</code> (V11 MJCF/app pass); <code>bfe06b559</code> (V12 6-app direct-object pass); <code>4d1752b24</code> (V13 11-experiment / 36-sub-experiment suite, <code>__all__=200</code>); <code>09fe9d808</code> (B1-B11 public suite, nonlinear P2/contact FEM, unstructured 3D FVM, live Apple Metal GPU, 7B RSFT v3, <code>__all__=246</code>)",
            ],
            [
                "Wheel",
                "<code>physics_engine-0.2.0-py3-none-any.whl</code> — V13 (<code>4d1752b24</code>): <code>7,081,573</code> B, <code>__all__=200</code>; current (<code>09fe9d808</code>): <code>7,244,845</code> B, <code>__all__=246</code>, SHA-256 <code>0f90ae388be552ee3ec3fc739d32c0b3540026bdfe021710064bfb39b25ab477</code>",
            ],
            ["Hardware", "Apple M1 Pro (10 cores, 32 GiB RAM, <code>arm64</code>, Darwin 25.2.0)"],
            [
                "Native C99 Compiler",
                "Apple clang 21.0.0 (<code>arm64-apple-darwin25.2.0</code>), <code>-O3 -std=c99 -lm</code>",
            ],
            ["Python Runtime", "CPython 3.11.17 in isolated <code>.venv/</code>"],
            [
                "Production Python Packages",
                "<code>numpy 2.4.6</code>, <code>scipy 1.17.1</code>, <code>scikit-fem 13.1.0</code>, <code>qutip 5.3.1</code>, <code>sympy 1.14.0</code>, <code>mujoco 4.2.0</code>, <code>psutil 7.2.2</code>",
            ],
            [
                "OpenMP Runtime",
                "Homebrew <code>libomp</code> (<code>/opt/homebrew/opt/libomp/lib/libomp.dylib</code>)",
            ],
            [
                "Docker Peer Baselines (Cached)",
                "Docker Desktop daemon was offline during this pass. Pre-upgrade baselines from <code>dolfinx 0.12.0</code> / <code>ufl 2026.3.0</code> / <code>PETSc 3.26.1</code> and <code>OpenFOAM v2512</code> (<code>linuxARM64GccDPInt32Opt</code>) carry explicit cached labels so Docker VM startup stays idle beside detached training PID <code>44393</code>.",
            ],
            [
                "Headless External Apps (V12-V13)",
                "<code>FMPy 0.3.32</code> (<code>darwin64</code>), <code>MuJoCo 4.2.0</code>, <code>FreeCAD 26.3.0</code> (<code>freecadcmd</code>), <code>ParaView 6.2.1</code> (<code>pvpython</code>), <code>Blender 5.3.1</code> (<code>/Applications/Blender.app/Contents/MacOS/Blender</code>), <code>Gmsh 5.0.0-git</code> (<code>/opt/homebrew/bin/gmsh</code>), and <code>MPICH 4.3.2</code> (<code>/opt/anaconda3/bin/mpiexec</code>) verified live. V13 (<code>4d1752b24</code>) closes all three prior V12 defects.",
            ],
            [
                "Commercial Suites Absent",
                "COMSOL Multiphysics, ANSYS Fluent/Mechanical, MATLAB/Simulink, Wolfram Mathematica, and Abaqus/STAR-CCM+ have no local install or license.",
            ],
            [
                "macOS Spawn Floor",
                "<code>/usr/bin/true</code>: <code>4.677 ms</code> median across 7 runs in report summary (<code>4.166 ms</code> in JSON harness probe), <code>1.14 MB</code> RSS",
            ],
        ],
    )

    upgrade_table = _table(
        [
            "Upgrade Area",
            "Pre-Upgrade Baseline",
            "Post-Upgrade (<code>928146c28</code>)",
            "Measured Change",
        ],
        [
            [
                "V1 <code>DelaunayMesh2D</code> (<code>N=32</code>)",
                "<code>1,196.82 ms</code>",
                "<code>0.977 ms</code>",
                "1,225x faster",
            ],
            [
                "V1 <code>FEMSolver2D</code> Py asm+solve (<code>N=32</code>)",
                "<code>105.83 ms</code>",
                "<code>39.49 ms</code>",
                "2.68x faster",
            ],
            [
                "V1 <code>FEMSolver2D</code> C99 PCG proc wall (<code>N=32</code>)",
                "<code>9.08 ms</code>",
                "<code>5.22 ms</code> (<code>1.42 MB</code> RSS)",
                "1.74x faster",
            ],
            [
                "V1 <code>max |u - u_skfem|</code> (<code>N=32</code>)",
                "<code>5.15e-15</code>",
                "<code>8.33e-16</code>",
                "6.2x tighter",
            ],
            [
                "V2 Ghia <code>Re=100</code> <code>64x64</code> C99 (4,800 steps)",
                "<code>138,295.6 ms</code> (Jacobi-PCG)",
                "<code>2,857.6 ms</code> (MGPCG, <code>2.23 MB</code> RSS)",
                "48.4x faster",
            ],
            [
                "V4 <code>ROD_PENDULUM</code> C99 <code>stop when turn</code>",
                "Hardcoded 100 steps (<code>0.1 s</code>)",
                "Full watch trigger: 1,030 steps (<code>1.03 s</code>, <code>5.16 ms</code>)",
                "Complete event loop",
            ],
            [
                "V4 <code>FRONTIER_HENON_HEILES_CHAOS</code> C99",
                "Refused (<code>yoshida4</code> missing)",
                "Compiled and ran <code>yoshida4</code> (<code>5.77 ms</code>, <code>1.23 MB</code> RSS)",
                "Newly supported",
            ],
            [
                "V5 Acoustic FDTD <code>80x80</code> C99",
                "<code>19.94 ms</code> (<code>107.2 Mcs/s</code>)",
                "<code>8.36 ms</code> (<code>255.6 Mcs/s</code>, <code>1.50 MB</code> RSS)",
                "2.38x faster",
            ],
            [
                "V6 <code>DOUBLE_PENDULUM</code> C99 (2,000 steps)",
                "Failed (undeclared <code>pe_step</code>)",
                "Compiled and ran (<code>91.74 ms</code>, <code>1.36 MB</code> RSS)",
                "Bug fixed",
            ],
            [
                "V6 <code>TURNING_HOOP</code> C99 (5,000 steps)",
                "Failed (undeclared <code>pe_step</code>)",
                "Compiled and ran (<code>18.88 ms</code>, <code>1.23 MB</code> RSS)",
                "Bug fixed",
            ],
            [
                "V6 Static SI check (<code>compile_scene</code>)",
                "Runtime <code>E801</code> only",
                "Static <code>E409</code> caught on both negative tests",
                "Static check active",
            ],
            [
                "V8 <code>uq_scene</code> summary precision",
                "Rounded via <code>round(..., 8)</code>",
                "Full float64 (<code>mean = 3.053504646870876e-07</code>)",
                "Truncation fixed",
            ],
            [
                "V8 FMI 2.0 <code>fmi2DoStep</code>",
                "Skeleton stub (<code>t += h</code>)",
                "Executable <code>dlopen</code> <code>.dylib</code> parity (<code>5.83 ms</code>, <code>rel_err = 8.70e-16</code>)",
                "Executable FMU",
            ],
            [
                "V7 Direct mesh USD/OBJ exports",
                "Absent on mesh classes",
                "<code>.export_usda()</code>, <code>.export_obj()</code>, <code>export_mesh_dynamics_usda()</code> (<code>&lt;1.1 ms</code>)",
                "Newly supported",
            ],
            [
                "V9 Bidirectional interop round-trips",
                "Unbenchmarked",
                "Gmsh v2.2/v4.1 (<code>0.0</code>), <code>.vtu</code> (<code>4.53e-13</code>), <code>.vtk</code> (<code>0.0</code>), OpenFOAM, MJCF",
                "Verified live (SI fix in <code>c0688438f</code>)",
            ],
            [
                "V9 Phase-space analytics",
                "Unbenchmarked",
                "<code>analyze_phase_space</code>: exact <code>J=0.99993</code>, <code>lambda_max=-0.24975</code>",
                "Verified live",
            ],
            [
                "V9 <code>A_CHANGED_ALPHA.scene</code> theory",
                "Misclassified earlier",
                "<code>action_summary.theory = quantum_mechanics</code>",
                "Verified live",
            ],
        ],
    )

    matrix_table = _table(
        [
            "Vertical",
            "physics_engine 0.2.0 (<code>928146c28</code>)",
            "Production Peers (Live / Cached Docker)",
            "Commercial Suites Absent",
        ],
        [
            [
                "V1: 2D FEM &amp; Meshing",
                "<code>DelaunayMesh2D</code> <code>0.977 ms</code>; Py asm+solve <code>39.49 ms</code>; C99 PCG <code>5.22 ms</code> (<code>1.42 MB</code> RSS); parity <code>8.33e-16</code> vs <code>skfem</code>",
                "<code>scikit-fem 13.1.0</code> LU <code>5.04 ms</code> (<code>63.59 MB</code>); cached Docker <code>dolfinx 0.12.0</code> / <code>PETSc 3.26.1</code> LU <code>0.22 ms</code> pure solve (<code>197.79 MB</code>)",
                "COMSOL Multiphysics: GUI CAD, 3D adaptive tet meshing, multiphysics AMG/MUMPS",
            ],
            [
                "V2: Incompressible CFD",
                "Emitted C99 MGPCG <code>2,857.6 ms</code> (<code>2.23 MB</code> RSS); <code>56.6x</code> faster than cached <code>icoFoam</code> and faster than live SciPy <code>splu</code>; <code>4.97e-11</code> parity",
                "Cached Docker <code>OpenFOAM v2512 icoFoam</code> <code>161,714.5 ms</code> (<code>31.88 MB</code>); live SciPy <code>splu</code> stand-in <code>3,398.9 ms</code> (<code>72.27 MB</code>)",
                "ANSYS Fluent: RANS/LES turbulence, wall functions, polyhedral meshing, MPI clusters",
            ],
            [
                "V3: Open Quantum Lindblad",
                "Emitted C99 <code>4.85 ms</code> (2-lvl) / <code>6.75 ms</code> (4-lvl), <code>1.22 MB</code> RSS (<code>2.19-2.90x</code> faster and <code>87x</code> less RAM than <code>QuTiP</code>)",
                "Live <code>QuTiP 5.3.1 mesolve</code> warm <code>14.07 ms</code> (2-lvl) / <code>14.80 ms</code> (4-lvl), <code>105.03-106.17 MB</code> RSS",
                "No direct commercial paid suite in benchmark scope",
            ],
            [
                "V4: ODEs &amp; Mechanics",
                "C99 <code>ROD_PENDULUM</code> full <code>stop when</code> (<code>5.16 ms</code>, 1,030 steps); C99 <code>yoshida4</code> Henon-Heiles (<code>5.77 ms</code>); C99 Kepler (<code>8.56 ms</code>, wraps <code>270,574 m</code>)",
                "Live <code>SciPy 1.17.1 DOP853</code> <code>0.65-3.22 ms</code> (<code>75.31-75.70 MB</code>), <code>RK45</code> <code>11.74 ms</code> on HH; <code>MuJoCo 4.2.0</code> RK4 <code>5.70 ms</code>",
                "MATLAB/Simulink (<code>ode45</code>/<code>ode15s</code>): mature stiff/DAE event suite and block diagrams",
            ],
            [
                "V5: Acoustics FDTD",
                "Emitted C99 <code>8.36 ms</code> (<code>255.6 Mcell&#183;steps/s</code>, <code>1.50 MB</code> RSS); <code>2.57x</code> faster than NumPy and <code>33.5x</code> faster than cached <code>acousticFoam</code>",
                "Cached Docker <code>OpenFOAM v2512 acousticFoam</code> <code>279.79 ms</code> (<code>60.15 MB</code>); live NumPy stand-in <code>21.52 ms</code> (<code>33.95 MB</code>)",
                "COMSOL Acoustics/RF: PMLs, frequency-domain Helmholtz, BEM, vibro-acoustic GUI",
            ],
            [
                "V6: Symbolic Variational",
                "C99 implicit midpoint: Double Pendulum <code>91.74 ms</code> (<code>1.36 MB</code>), Turning Hoop <code>18.88 ms</code> (<code>1.23 MB</code>); static SI <code>E409</code> active in <code>compile_scene</code>",
                "Live <code>SymPy 1.14.0</code> fixed RK4 <code>138.14-266.68 ms</code>, <code>DOP853</code> <code>20.03-42.86 ms</code> (<code>118.8-119.1 MB</code>); <code>MuJoCo 4.2.0</code> <code>12.85 ms</code>",
                "Wolfram Mathematica: full CAS, arbitrary-precision symbolic integration, GUI notebooks",
            ],
            [
                "V7: 2D/3D/4D Deformables &amp; USD",
                "C99 serial: Cloth <code>15.05 ms</code> kernel / <code>21.35 ms</code> proc (<code>1.38 MB</code>), Tet <code>4.70 ms</code> / <code>10.27 ms</code> (<code>1.23 MB</code>), Tesseract 4D <code>0.65 ms</code>; direct <code>.export_usda()</code>/<code>.export_obj()</code>",
                "Live <code>MuJoCo 4.2.0 flexcomp</code>: Cloth <code>501.21 ms</code> (<code>implicitfast</code>) / <code>84.28 ms</code> (<code>discrete</code>), Tet <code>65.78 ms</code> (<code>52.92 MB</code>); no 4D <code>SO(4)</code>",
                "Local headless Blender absent. Commercial: Abaqus nonlinear plasticity, Blender Cycles",
            ],
            [
                "V8: Opt, Sobol UQ, V&amp;V 20, FMU",
                "<code>optimize_scene</code> <code>2,184.7 ms</code> (<code>-39.29%</code>, 30 evals); full float64 <code>uq_scene</code> <code>4,563.7 ms</code> (<code>65.25 MB</code>); V&amp;V 20 HTML; executable FMI 2.0 <code>fmi2DoStep</code> <code>5.83 ms</code> (<code>rel_err=8.70e-16</code>)",
                "Live <code>SciPy 1.17.1 L-BFGS-B</code> normalized <code>851.23 ms</code> (12 evals, <code>112.14 MB</code>); <code>qmc.Sobol</code> <code>4,528.9 ms</code> (<code>141.41 MB</code>)",
                "Simulink / ANSYS Optimetrics: adjoint optimization and FMI 3.0 co-simulation GUI",
            ],
            [
                "V9: Interop, Phase Space &amp; Theory",
                "Gmsh v2.2/v4.1 (<code>0.0</code>), <code>.vtu</code> (<code>4.53e-13</code>), <code>.vtk</code> (<code>0.0</code>), OpenFOAM, MJCF (SI fix in <code>c0688438f</code>); <code>analyze_phase_space</code>; <code>A_CHANGED_ALPHA</code> &#8594; <code>quantum_mechanics</code>",
                "Dedicated converters and toolboxes are split across external packages in typical stacks",
                "No native assumption ledger in commercial suites",
            ],
            [
                "V10: Footprint &amp; Invariants",
                "<code>6.634 MiB</code> wheel (<code>19.72 MB</code> unpacked), zero core runtime deps, <code>500</code> registered assumptions, <code>bool(UNDECIDED)</code> raises (<code>A0.11</code>)",
                "<code>81-199 MB</code> Python binary stacks; multi-GB Docker images for FEniCSx and OpenFOAM",
                "Multi-GB commercial installs with floating license servers",
            ],
        ],
    )

    v1_table = _table(
        [
            "N (nodes / tris)",
            "Solver (package &amp; status)",
            "Mesh (ms)",
            "Asm + Solve (ms)",
            "Pure Solve (ms)",
            "Peak RSS (MB)",
            "Peak u",
            "Rel. L2 Err",
            "Max |u - u_PE|",
        ],
        [
            [
                "8 (81 / 128)",
                "<code>physics_engine 0.2.0</code> FEMSolver2D (Py PCG)",
                "0.12",
                "0.57",
                "0.35",
                "16.59",
                "0.07278263",
                "1.28e-02",
                "-",
            ],
            [
                "8 (81 / 128)",
                "<code>physics_engine 0.2.0</code> C99 PCG (proc wall*)",
                "-",
                "4.90",
                "-",
                "1.22",
                "0.07278263",
                "-",
                "3.25e-19 (E)",
            ],
            [
                "8 (81 / 128)",
                "<code>scikit-fem 13.1.0</code> + <code>scipy</code> LU (same mesh)",
                "-",
                "4.08",
                "0.84",
                "60.48",
                "0.07278263",
                "1.28e-02",
                "4.16e-17",
            ],
            [
                "8 (81 / 128)",
                "<code>dolfinx 0.12.0</code> + <code>PETSc 3.26.1</code> LU (cached Docker)",
                "1.59",
                "0.79",
                "0.06",
                "197.79",
                "0.07278263",
                "1.28e-02",
                "-",
            ],
            [
                "16 (289 / 512)",
                "<code>physics_engine 0.2.0</code> FEMSolver2D (Py PCG)",
                "0.26",
                "4.79",
                "3.95",
                "16.53",
                "0.07344577",
                "3.26e-03",
                "-",
            ],
            [
                "16 (289 / 512)",
                "<code>physics_engine 0.2.0</code> C99 PCG (proc wall*)",
                "-",
                "4.56",
                "-",
                "1.30",
                "0.07344577",
                "-",
                "4.34e-19 (E)",
            ],
            [
                "16 (289 / 512)",
                "<code>scikit-fem 13.1.0</code> + <code>scipy</code> LU (same mesh)",
                "-",
                "1.81",
                "0.41",
                "61.78",
                "0.07344577",
                "3.26e-03",
                "3.89e-16",
            ],
            [
                "16 (289 / 512)",
                "<code>dolfinx 0.12.0</code> + <code>PETSc 3.26.1</code> LU (cached Docker)",
                "1.85",
                "1.42",
                "0.14",
                "197.79",
                "0.07344577",
                "3.26e-03",
                "-",
            ],
            [
                "24 (625 / 1152)",
                "<code>physics_engine 0.2.0</code> FEMSolver2D (Py PCG)",
                "0.46",
                "16.61",
                "14.67",
                "16.03",
                "0.07357080",
                "1.45e-03",
                "-",
            ],
            [
                "24 (625 / 1152)",
                "<code>physics_engine 0.2.0</code> C99 PCG (proc wall*)",
                "-",
                "4.77",
                "-",
                "1.36",
                "0.07357080",
                "-",
                "3.36e-18 (E)",
            ],
            [
                "24 (625 / 1152)",
                "<code>scikit-fem 13.1.0</code> + <code>scipy</code> LU (same mesh)",
                "-",
                "3.03",
                "0.96",
                "61.98",
                "0.07357080",
                "1.45e-03",
                "6.80e-16",
            ],
            [
                "24 (625 / 1152)",
                "<code>dolfinx 0.12.0</code> + <code>PETSc 3.26.1</code> LU (cached Docker)",
                "2.03",
                "1.93",
                "0.21",
                "197.79",
                "0.07357080",
                "1.45e-03",
                "-",
            ],
            [
                "32 (1089 / 2048)",
                "<code>physics_engine 0.2.0</code> FEMSolver2D (Py PCG)",
                "0.98",
                "39.49",
                "36.03",
                "17.11",
                "0.07361474",
                "8.24e-04",
                "-",
            ],
            [
                "32 (1089 / 2048)",
                "<code>physics_engine 0.2.0</code> C99 PCG (proc wall*)",
                "-",
                "5.22",
                "-",
                "1.42",
                "0.07361474",
                "-",
                "1.73e-18 (E)",
            ],
            [
                "32 (1089 / 2048)",
                "<code>scikit-fem 13.1.0</code> + <code>scipy</code> LU (same mesh)",
                "-",
                "5.04",
                "1.95",
                "63.59",
                "0.07361474",
                "8.24e-04",
                "8.33e-16",
            ],
            [
                "32 (1089 / 2048)",
                "<code>scikit-fem 13.1.0</code> + <code>scipy</code> Jacobi-PCG",
                "-",
                "4.91",
                "1.61",
                "61.13",
                "0.07361474",
                "-",
                "-",
            ],
            [
                "32 (1089 / 2048)",
                "<code>dolfinx 0.12.0</code> + <code>PETSc 3.26.1</code> LU (cached Docker)",
                "2.49",
                "3.01",
                "0.22",
                "197.79",
                "0.07361474",
                "8.24e-04",
                "-",
            ],
            [
                "32 (1089 / 2048)",
                "<code>dolfinx 0.12.0</code> + <code>PETSc 3.26.1</code> CG-Jacobi (cached Docker)",
                "2.42",
                "2.25",
                "1.18",
                "197.79",
                "0.07361474",
                "8.24e-04",
                "-",
            ],
        ],
        numeric_cols={2, 3, 4, 5, 6, 7, 8},
    )

    v2_table = _table(
        [
            "Software (binary &amp; status)",
            "Scheme / Linear Solver",
            "Emit / Mesh (ms)",
            "Compile (ms)",
            "Run Wall (ms)",
            "Peak RSS (MB)",
            "u_min (y)",
            "|u_min - Ghia|",
            "KE",
            "Max Div",
        ],
        [
            [
                "<code>physics_engine 0.2.0</code> C99 (<code>staggered-mac-rk2-mgpcg-c99</code>)",
                "Staggered MAC, Heun RK2, V-cycle MGPCG",
                "64.24",
                "304.96",
                "2,857.6",
                "2.23",
                "-0.212619 (0.4609)",
                "0.00172",
                "0.033978",
                "2.31e-14",
            ],
            [
                "<code>OpenFOAM v2512 icoFoam</code> (cached Docker)",
                "Collocated FVM, Euler, PISO (2 corr.), PCG+DIC",
                "150.86",
                "-",
                "161,714.5",
                "31.88",
                "-0.212317 (0.4609)",
                "0.00142",
                "0.033950",
                "5.98e-13",
            ],
        ],
        numeric_cols={2, 3, 4, 5, 7, 8, 9},
    )
    v2_standin = _table(
        [
            "Numerical Reference Stand-In (Live)",
            "Scheme / Linear Solver",
            "Factor (ms)",
            "Run Wall (ms)",
            "Peak RSS (MB)",
            "u_min (y)",
            "Max Div",
            "Max |u_PE - u_ref|",
        ],
        [
            [
                "Hand-written <code>NumPy 2.4.6</code> + <code>SciPy 1.17.1 splu</code>",
                "Identical staggered MAC, Heun RK2, cached sparse LU",
                "28.11",
                "3,398.9",
                "72.27",
                "-0.212619 (0.4609)",
                "7.11e-15",
                "4.97e-11",
            ],
        ],
        numeric_cols={2, 3, 4, 6, 7},
    )

    v3_table = _table(
        [
            "Case (d, dt, steps, t)",
            "Solver (package &amp; version)",
            "Wall (ms)",
            "Peak RSS (MB)",
            "Purity",
            "Energy &lt;H&gt;",
            "Error vs Ref",
        ],
        [
            [
                "<code>qubit_2lvl_40</code> (2, 0.05, 40, 2.0)",
                "<code>physics_engine 0.2.0</code> LindbladSolver (Py)",
                "2.60",
                "15.59",
                "0.69746666",
                "-0.12858394",
                "1.31e-06",
            ],
            [
                "<code>qubit_2lvl_40</code> (2, 0.05, 40, 2.0)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "4.47",
                "1.22",
                "0.69746666",
                "-0.12858394",
                "2.37e-06 (dPur)",
            ],
            [
                "<code>qubit_2lvl_40</code> (2, 0.05, 40, 2.0)",
                "<code>QuTiP 5.3.1 mesolve</code> (cold / warm)",
                "2.38 / 0.85",
                "103.16",
                "0.69746429",
                "-0.12858393",
                "1.80e-06",
            ],
            [
                "<code>qubit_2lvl_2000</code> (2, 0.005, 2000, 10.0)",
                "<code>physics_engine 0.2.0</code> LindbladSolver (Py)",
                "128.37",
                "15.78",
                "0.82330551",
                "-0.82406413",
                "1.35e-10",
            ],
            [
                "<code>qubit_2lvl_2000</code> (2, 0.005, 2000, 10.0)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "4.85",
                "1.22",
                "0.82330551",
                "-0.82406413",
                "5.56e-08 (dPur)",
            ],
            [
                "<code>qubit_2lvl_2000</code> (2, 0.005, 2000, 10.0)",
                "<code>QuTiP 5.3.1 mesolve</code> (cold / warm)",
                "14.84 / 14.07",
                "105.03",
                "0.82330546",
                "-0.82406413",
                "7.37e-07",
            ],
            [
                "<code>cavity_4lvl_500</code> (4, 0.01, 500, 5.0)",
                "<code>physics_engine 0.2.0</code> LindbladSolver (Py)",
                "66.97",
                "15.50",
                "0.35604500",
                "1.64969137",
                "1.79e-09",
            ],
            [
                "<code>cavity_4lvl_500</code> (4, 0.01, 500, 5.0)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "5.21",
                "1.22",
                "0.35604500",
                "1.64969137",
                "1.57e-08 (dPur)",
            ],
            [
                "<code>cavity_4lvl_500</code> (4, 0.01, 500, 5.0)",
                "<code>QuTiP 5.3.1 mesolve</code> (cold / warm)",
                "4.64 / 4.37",
                "104.28",
                "0.35604499",
                "1.64969137",
                "1.62e-07",
            ],
            [
                "<code>cavity_4lvl_2000</code> (4, 0.005, 2000, 10.0)",
                "<code>physics_engine 0.2.0</code> LindbladSolver (Py)",
                "263.83",
                "16.05",
                "0.53363932",
                "0.57818617",
                "8.42e-11",
            ],
            [
                "<code>cavity_4lvl_2000</code> (4, 0.005, 2000, 10.0)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "6.75",
                "1.22",
                "0.53363932",
                "0.57818617",
                "1.30e-08 (dPur)",
            ],
            [
                "<code>cavity_4lvl_2000</code> (4, 0.005, 2000, 10.0)",
                "<code>QuTiP 5.3.1 mesolve</code> (cold / warm)",
                "15.26 / 14.80",
                "106.17",
                "0.53363931",
                "0.57818617",
                "1.19e-07",
            ],
        ],
        numeric_cols={2, 3, 4, 5},
    )

    v4_table = _table(
        [
            "System",
            "Solver (package &amp; version)",
            "Wall (ms)",
            "Peak RSS (MB)",
            "Rel. |dE/E|",
            "Output / Interval Bounds",
        ],
        [
            [
                "Rod Pendulum (<code>stop when turn</code>)",
                "<code>physics_engine 0.2.0</code> Py interval (1,030 steps)",
                "475.26",
                "50.73",
                "-",
                "<code>ok=True</code>",
            ],
            [
                "Rod Pendulum (<code>stop when turn</code>)",
                "<code>physics_engine 0.2.0</code> C99 <code>stormer-verlet</code> (1,030 steps)",
                "5.16",
                "1.23",
                "-",
                "<code>stop_window=[1.029, 1.030] s</code>",
            ],
            [
                "Rod Pendulum (1.029 s)",
                "<code>MuJoCo 4.2.0</code> RK4 (dt=0.001)",
                "5.70",
                "50.13",
                "2.38e-15",
                "theta_f = -0.6434992",
            ],
            [
                "Rod Pendulum (1.029 s)",
                "<code>SciPy 1.17.1 RK45</code> (cold / warm)",
                "1.51 / 1.64",
                "74.94",
                "2.15e-10",
                "err = 5.30e-10",
            ],
            [
                "Rod Pendulum (1.029 s)",
                "<code>SciPy 1.17.1 DOP853</code> (cold / warm)",
                "0.55 / 0.65",
                "75.38",
                "2.73e-11",
                "err = 5.81e-11",
            ],
            [
                "Rod Pendulum (1.029 s)",
                "<code>SciPy 1.17.1 Radau</code> (cold / warm)",
                "15.78 / 16.65",
                "75.91",
                "4.55e-13",
                "err = 1.06e-12",
            ],
            [
                "Kepler Orbit (16,000 s)",
                "<code>physics_engine 0.2.0</code> Py interval (16,000 steps)",
                "3,081.42",
                "58.31",
                "-",
                "<code>ok=True</code>",
            ],
            [
                "Kepler Orbit (16,000 s)",
                "<code>physics_engine 0.2.0</code> C99 <code>stormer-verlet</code> (16,000 steps)",
                "8.56",
                "1.22",
                "-",
                "encloses ref; width <code>270,574 m</code>",
            ],
            [
                "Kepler Orbit (16,000 s)",
                "<code>SciPy 1.17.1 RK45</code> (cold / warm)",
                "7.90 / 7.89",
                "74.72",
                "4.17e-09",
                "err = 3.14e-08",
            ],
            [
                "Kepler Orbit (16,000 s)",
                "<code>SciPy 1.17.1 DOP853</code> (cold / warm)",
                "2.95 / 2.97",
                "75.70",
                "1.59e-09",
                "err = 5.44e-09",
            ],
            [
                "Kepler Orbit (16,000 s)",
                "<code>SciPy 1.17.1 Radau</code> (cold / warm)",
                "127.62 / 127.93",
                "74.97",
                "8.71e-12",
                "err = 8.32e-11",
            ],
            [
                "Henon-Heiles (18 s)",
                "<code>physics_engine 0.2.0</code> Py interval (<code>yoshida4</code>, 1,800 steps)",
                "3,031.09",
                "52.28",
                "-",
                "x=-0.14926891, y=-0.25471191",
            ],
            [
                "Henon-Heiles (18 s)",
                "<code>physics_engine 0.2.0</code> C99 <code>yoshida4</code> (1,800 steps)",
                "5.77",
                "1.23",
                "-",
                "x=[-0.149268910427857, -0.149268910427857]",
            ],
            [
                "Henon-Heiles (18 s)",
                "<code>SciPy 1.17.1 RK45</code> (cold / warm)",
                "11.83 / 11.74",
                "76.16",
                "3.26e-09",
                "err = 5.11e-09",
            ],
            [
                "Henon-Heiles (18 s)",
                "<code>SciPy 1.17.1 DOP853</code> (cold / warm)",
                "3.19 / 3.22",
                "75.31",
                "7.69e-10",
                "err = 1.12e-09",
            ],
            [
                "Henon-Heiles (18 s)",
                "<code>SciPy 1.17.1 Radau</code> (cold / warm)",
                "167.37 / 164.84",
                "76.23",
                "3.33e-12",
                "err = 4.94e-12",
            ],
        ],
        numeric_cols={2, 3, 4},
    )

    v5_table = _table(
        [
            "Grid (cell&#183;steps)",
            "Solver (binary &amp; status)",
            "Wall (ms)",
            "Throughput (Mcell&#183;steps/s)",
            "Peak RSS (MB)",
            "Final Energy",
        ],
        [
            [
                "48x48 (769,536)",
                "<code>physics_engine 0.2.0</code> AcousticWave2D (Py)",
                "401.29",
                "1.92",
                "16.61",
                "1.71081047e-08",
            ],
            [
                "48x48 (769,536)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "5.55",
                "138.72",
                "1.31",
                "1.71081047e-08",
            ],
            [
                "48x48 (769,536)",
                "<code>OpenFOAM v2512 acousticFoam</code> (cached Docker)",
                "276.30",
                "2.79",
                "60.69",
                "- (implicit FVM)",
            ],
            [
                "80x80 (2,137,600)",
                "<code>physics_engine 0.2.0</code> AcousticWave2D (Py)",
                "1,113.16",
                "1.92",
                "17.03",
                "2.55345678e-08",
            ],
            [
                "80x80 (2,137,600)",
                "<code>physics_engine 0.2.0</code> C99 (proc wall*)",
                "8.36",
                "255.56",
                "1.50",
                "2.55345678e-08",
            ],
            [
                "80x80 (2,137,600)",
                "<code>OpenFOAM v2512 acousticFoam</code> (cached Docker)",
                "279.79",
                "7.64",
                "60.15",
                "- (implicit FVM)",
            ],
        ],
        numeric_cols={2, 3, 4},
    )
    v5_standin = _table(
        [
            "Grid (cell&#183;steps)",
            "Numerical Reference Stand-In (Live)",
            "Cold / Warm Wall (ms)",
            "Throughput (Mcell&#183;steps/s)",
            "Peak RSS (MB)",
            "Max |p - p_PE|",
        ],
        [
            [
                "48x48 (769,536)",
                "Hand-written vectorized <code>NumPy 2.4.6</code> FDTD",
                "10.13 / 10.21",
                "75.39",
                "30.22",
                "2.21e-15",
            ],
            [
                "80x80 (2,137,600)",
                "Hand-written vectorized <code>NumPy 2.4.6</code> FDTD",
                "21.96 / 21.52",
                "99.35",
                "33.95",
                "0.00e+00",
            ],
        ],
        numeric_cols={3, 4, 5},
    )

    v6_table = _table(
        [
            "System",
            "Tool (package &amp; version)",
            "LOC",
            "Derive / Compile (ms)",
            "Sim (ms)",
            "Steps/s",
            "Peak RSS (MB)",
            "SI Check",
            "Conservation / Final",
        ],
        [
            [
                "Double Pendulum (2 s)",
                "<code>physics_engine 0.2.0</code> .scene (Py)",
                "21",
                "55.58 (check)",
                "19,893.12",
                "101",
                "53.41",
                "Static <code>E409</code> + runtime <code>E801</code>",
                "<code>ok=True</code>",
            ],
            [
                "Double Pendulum (2 s)",
                "<code>physics_engine 0.2.0</code> C99 (implicit midpoint)",
                "21",
                "1,437.12 (compile)",
                "91.74",
                "21,800",
                "1.36",
                "Static <code>E409</code>",
                "theta1 = -0.202521",
            ],
            [
                "Double Pendulum (2 s)",
                "<code>SymPy 1.14.0</code> LagrangesMethod + DOP853",
                "15",
                "147.56 + 70.94",
                "20.03",
                "-",
                "119.06",
                "None",
                "dE/E = 7.63e-12",
            ],
            [
                "Double Pendulum (2 s)",
                "<code>SymPy 1.14.0</code> LagrangesMethod + fixed RK4",
                "15",
                "218.50 total",
                "138.14",
                "14,478",
                "119.06",
                "None",
                "dE/E = 3.29e-13",
            ],
            [
                "Double Pendulum (2 s)",
                "<code>MuJoCo 4.2.0</code> RK4 (dt=0.001)",
                "13 XML",
                "-",
                "12.85",
                "155,684",
                "50.64",
                "None",
                "dE/E = 5.29e-13",
            ],
            [
                "Turning Hoop (5 s)",
                "<code>physics_engine 0.2.0</code> .scene (Py)",
                "15",
                "52.19 (check)",
                "18,726.79",
                "267",
                "55.28",
                "Static <code>E409</code> + runtime <code>E801</code>",
                "<code>ok=True</code>",
            ],
            [
                "Turning Hoop (5 s)",
                "<code>physics_engine 0.2.0</code> C99 (implicit midpoint)",
                "15",
                "166.75 (compile)",
                "18.88",
                "264,816",
                "1.23",
                "Static <code>E409</code>",
                "theta = 0.513160",
            ],
            [
                "Turning Hoop (5 s)",
                "<code>SymPy 1.14.0</code> LagrangesMethod + DOP853",
                "13",
                "88.06 + 42.03",
                "42.86",
                "-",
                "118.80",
                "None",
                "dJ/J = 7.55e-12",
            ],
            [
                "Turning Hoop (5 s)",
                "<code>SymPy 1.14.0</code> LagrangesMethod + fixed RK4",
                "13",
                "130.09 total",
                "266.68",
                "18,749",
                "118.80",
                "None",
                "dJ/J = 4.29e-12",
            ],
        ],
        numeric_cols={4, 5, 6},
    )

    v7_table = _table(
        [
            "Case (mesh topology)",
            "Solver (package &amp; version)",
            "Kernel (ms)",
            "Proc Wall (ms)",
            "Peak RSS (MB)",
            "Area / Vol Drift",
            "Max |dx| vs Py",
        ],
        [
            [
                "Cloth 24x24 (576 v, 1,058 tris)",
                "<code>physics_engine 0.2.0</code> ClothMesh3D (Py)",
                "-",
                "1,528.98",
                "21.84",
                "2.97% area",
                "-",
            ],
            [
                "Cloth 24x24 (576 v, 1,058 tris)",
                "<code>physics_engine 0.2.0</code> C99 serial",
                "15.05",
                "21.35*",
                "1.38",
                "2.97% area",
                "0.0",
            ],
            [
                "Cloth 24x24 (576 v, 1,058 tris)",
                "<code>physics_engine 0.2.0</code> C99 OpenMP (1t / 4t / 8t)",
                "17.52 / 339.32 / 567.11",
                "24.12 / 352.85 / 573.79",
                "1.88 / 1.97 / 2.16",
                "2.97% area",
                "0.0",
            ],
            [
                "Cloth 24x24 (576 v, 1,058 tris)",
                "<code>MuJoCo 4.2.0 flexcomp</code> (<code>implicitfast</code>)",
                "-",
                "501.21",
                "68.02",
                "3.51% area",
                "-",
            ],
            [
                "Cloth 24x24 (576 v, 1,058 tris)",
                "<code>MuJoCo 4.2.0 flexcomp</code> (<code>discrete</code>)",
                "-",
                "84.28",
                "66.34",
                "146.85% area",
                "-",
            ],
            [
                "Tet 3x3x3 (64 v, 135 tets)",
                "<code>physics_engine 0.2.0</code> TetMesh3D (Py)",
                "-",
                "584.62",
                "19.50",
                "4.46e-04 vol",
                "-",
            ],
            [
                "Tet 3x3x3 (64 v, 135 tets)",
                "<code>physics_engine 0.2.0</code> C99 serial",
                "4.70",
                "10.27*",
                "1.23",
                "4.46e-04 vol",
                "2.30e-14",
            ],
            [
                "Tet 3x3x3 (64 v, 135 tets)",
                "<code>physics_engine 0.2.0</code> C99 OpenMP (4t)",
                "1,251.32",
                "1,293.09",
                "1.86",
                "4.46e-04 vol",
                "2.30e-14",
            ],
            [
                "Tet 3x3x3 (64 v, 162 tets)",
                "<code>MuJoCo 4.2.0 flexcomp</code> (<code>discrete</code>)",
                "-",
                "65.78",
                "52.92",
                "3.34e-03 vol",
                "-",
            ],
            [
                "Tesseract 4D (16 v, 88 edges)",
                "<code>physics_engine 0.2.0</code> Mesh4D (Py)",
                "-",
                "88.17",
                "19.61",
                "1.20e-07 4-vol",
                "-",
            ],
            [
                "Tesseract 4D (16 v, 88 edges)",
                "<code>physics_engine 0.2.0</code> C99 serial",
                "0.65",
                "7.11*",
                "1.23",
                "1.20e-07 4-vol",
                "0.0",
            ],
        ],
        numeric_cols={4},
    )

    v7_export_table = _table(
        ["Target", "API", "Export (ms)", "Bytes", "Header / Counts"],
        [
            [
                "Baffled acoustic duct (24x24, 30 frames)",
                "<code>export_usda_scene</code>",
                "115.33",
                "665,362",
                "<code>#usda 1.0</code>, <code>points.timeSamples</code>",
            ],
            [
                "Kepler orbit (40 frames)",
                "<code>export_usda_scene</code>",
                "3,165.23",
                "2,227",
                "<code>#usda 1.0</code>, <code>xformOp:translate.timeSamples</code>",
            ],
            [
                "<code>ClothMesh3D</code> (8x8)",
                "<code>.export_usda()</code> / <code>.export_obj()</code>",
                "1.00",
                "9,098 / 3,339",
                "<code>#usda 1.0</code>, 64 verts / 98 faces",
            ],
            [
                "<code>TetMesh3D</code> (2x2x2)",
                "<code>.export_usda()</code> / <code>.export_obj()</code>",
                "0.84",
                "4,933 / 1,266",
                "<code>#usda 1.0</code>, 27 verts / 48 faces",
            ],
            [
                "<code>Mesh4D.tesseract</code>",
                "<code>.export_usda()</code> / <code>.export_obj()</code>",
                "0.63",
                "3,785 / 1,108",
                "<code>#usda 1.0</code>, 16 verts / 48 faces",
            ],
            [
                "Combined 3-mesh scene",
                "<code>export_mesh_dynamics_usda</code>",
                "0.87",
                "17,392",
                "<code>#usda 1.0</code>",
            ],
        ],
        numeric_cols={2},
    )

    v8_opt = _table(
        [
            "Tool / Method",
            "Objective Scaling",
            "Evals",
            "Wall (ms)",
            "Peak RSS (MB)",
            "Final Energy (J)",
            "Reduction",
        ],
        [
            [
                "<code>physics_engine 0.2.0 optimize_scene(bfgs)</code>",
                "Raw",
                "30",
                "2,184.74",
                "63.00",
                "1.84782017e-07",
                "39.29%",
            ],
            [
                "<code>SciPy 1.17.1 L-BFGS-B</code> (.scene)",
                "Raw (<code>pgtol=1e-5</code>)",
                "3",
                "230.24",
                "112.14",
                "3.04349618e-07",
                "0.00%",
            ],
            [
                "<code>SciPy 1.17.1 L-BFGS-B</code> (.scene)",
                "Normalized (<code>f / f0</code>)",
                "12",
                "851.23",
                "112.14",
                "1.84782017e-07",
                "39.29%",
            ],
            [
                "<code>SciPy 1.17.1 L-BFGS-B</code> (direct solver)",
                "Normalized (<code>f / f0</code>)",
                "12",
                "383.52",
                "130.61",
                "1.84782017e-07",
                "39.29%",
            ],
        ],
        numeric_cols={2, 3, 4, 6},
    )
    v8_uq = _table(
        [
            "Tool / Method",
            "Wall (ms)",
            "Peak RSS (MB)",
            "Mean (J)",
            "Std (J)",
            "c_sound S1 / ST",
            "damp S1 / ST",
        ],
        [
            [
                "<code>physics_engine 0.2.0 uq_scene(sobol)</code>",
                "4,563.71",
                "65.25",
                "3.05350465e-07",
                "2.51001874e-08",
                "1.0000 / 1.0000",
                "0.0000 / 0.0464",
            ],
            [
                "<code>SciPy 1.17.1 qmc.Sobol</code> (.scene)",
                "4,528.87",
                "141.41",
                "3.05032635e-07",
                "3.02817899e-08",
                "1.0000 / 0.9784",
                "0.1058 / 0.0246",
            ],
            [
                "<code>SciPy 1.17.1 qmc.Sobol</code> (direct solver)",
                "2,056.38",
                "130.61",
                "-",
                "-",
                "-",
                "-",
            ],
        ],
        numeric_cols={1, 2},
    )

    v9_interop = _table(
        ["Format", "Direction", "Status", "Time (ms)", "Size / Files", "Measured Fidelity"],
        [
            [
                "Gmsh <code>.msh</code> v2.2",
                "<code>export_gmsh_msh</code> &#8594; <code>import_gmsh_msh</code>",
                "Pass",
                "1.42",
                "4,411 B",
                "81/81 verts, 128/128 tris, max diff <code>0.0</code>",
            ],
            [
                "Gmsh <code>.msh</code> v4.1",
                "<code>export_gmsh_msh</code> &#8594; <code>import_gmsh_msh</code>",
                "Pass",
                "0.78",
                "3,265 B",
                "81/81 verts, 128/128 tris, max diff <code>0.0</code>",
            ],
            [
                "ParaView <code>.vtu</code>",
                "<code>export_vtu_mesh</code> &#8594; <code>import_vtu_mesh</code>",
                "Pass",
                "0.96",
                "5,770 B",
                "81/81 verts, 128/128 cells, max diff <code>4.53e-13</code>",
            ],
            [
                "Legacy <code>.vtk</code> (<code>STRUCTURED_POINTS</code>)",
                "<code>export_vtk_structured_points</code> &#8594; <code>import_vtk_ascii</code>",
                "Pass",
                "0.35",
                "1,352 B",
                "64/64 values, max diff <code>0.0</code>",
            ],
            [
                "OpenFOAM ASCII case/fields",
                "<code>export_openfoam_case</code> &#8594; <code>import_openfoam_field</code>",
                "Pass",
                "1.26",
                "7 files",
                "<code>0/p</code> (<code>volScalarField</code>) and <code>0/U</code> (<code>volVectorField</code>) parsed",
            ],
            [
                "MuJoCo MJCF <code>.xml</code> (dict spec)",
                "<code>export_mujoco_mjcf</code> &#8594; <code>MuJoCo 4.2.0</code> &#8594; <code>import_mujoco_mjcf</code>",
                "Pass",
                "1.21",
                "477 B",
                "<code>nbody=2, nq=7</code>; re-imported <code>.scene</code> compiled cleanly",
            ],
            [
                "MuJoCo MJCF <code>.xml</code> (<code>ROD_PENDULUM.scene</code>)",
                "<code>export_mujoco_mjcf(rod_scene_src)</code>",
                "Fixed in <code>c0688438f</code>",
                "-",
                "-",
                "At <code>928146c28</code> raised <code>ValueError</code> on <code>'0.6 m'</code>; <code>c0688438f</code> parses <code>m</code>/<code>cm</code>/<code>mm</code>/<code>km</code> and resets body blocks",
            ],
        ],
        numeric_cols={3},
    )

    v9_phase = _table(
        ["Test System", "Metric", "Exact Value", "Measured Output"],
        [
            [
                "Harmonic oscillator (<code>omega=2.0, q0=1.0</code>)",
                "Action integral <code>J = E / omega</code>",
                "1.0",
                "<code>j_mean=0.99993334</code> (<code>std=1.49e-08</code>, <code>drift=3.68e-08</code>)",
            ],
            [
                "Harmonic oscillator (<code>omega=2.0, q0=1.0</code>)",
                "Fixed point",
                "<code>center</code>, <code>0 &#177; 2i</code>",
                "<code>center</code>, <code>1.99e-17 &#177; 1.99987i</code> (<code>fit_r2=1.0</code>)",
            ],
            [
                "Harmonic oscillator (<code>omega=2.0, q0=1.0</code>)",
                "Lyapunov <code>lambda_max</code>",
                "0.0",
                "<code>-8.65e-05</code>",
            ],
            [
                "Harmonic oscillator (<code>omega=2.0, q0=1.0</code>)",
                "Poincare section (<code>q=0, p&gt;0</code>)",
                "<code>p=2.0</code>, periodic",
                "6 crossings, <code>p_mean=1.999934</code>, <code>periodic</code>",
            ],
            [
                "Harmonic oscillator (<code>omega=2.0, q0=1.0</code>)",
                "Spectral peak <code>omega</code>",
                "2.0 rad/s",
                "<code>1.999612</code> rad/s",
            ],
            [
                "Damped oscillator (<code>gamma=0.25, omega0=2.0</code>)",
                "Fixed point",
                "<code>stable_focus</code>, <code>-0.25 &#177; 2i</code>",
                "<code>stable_focus</code>, <code>-0.24980 &#177; 1.99949i</code> (<code>fit_r2=1.0</code>)",
            ],
            [
                "Damped oscillator (<code>gamma=0.25, omega0=2.0</code>)",
                "Lyapunov <code>lambda_max</code>",
                "-0.25",
                "<code>-0.24975</code> (<code>fit_r2=0.99998</code>)",
            ],
            [
                "<code>classify_jacobian_2x2</code> synthetic checks",
                "Center / saddle / focus",
                "Exact",
                "All 3 classified with exact trace and determinant",
            ],
        ],
    )

    v12_overview = _table(
        ["Application", "Direct Verification Scope", "Status", "Summary"],
        [
            [
                "<code>FMPy 0.3.32</code> (system <code>python3</code>)",
                "<code>validate_fmu()</code> and <code>simulate_fmu(validate=True)</code> on <code>darwin64</code> <code>.fmu</code> archives",
                "Pass (schema + sim); stub kernel on coupled scene",
                "<code>problems == []</code> and <code>validate=True</code> passed on <code>PENDULUM.scene</code> (<code>501</code> rows, <code>executable_step=True</code>) and <code>CONCERT_HALL_ACOUSTIC_BAFFLES.scene</code> (<code>601</code> rows, stub kernel <code>state0=0.0</code>)",
            ],
            [
                "<code>MuJoCo 4.2.0</code> (<code>.venv</code>)",
                "MJCF and URDF round-trips on <code>PENDULUM.scene</code> and <code>ROD_PENDULUM.scene</code>",
                "Pass",
                "<code>ROD_PENDULUM.scene</code> emits <code>Bob_hinge</code> with zero <code>&lt;freejoint&gt;</code>, swinging <code>[0.6, 0.0, -0.8]</code> &#8594; <code>[-0.5978, 0.0, -0.8017]</code> at <code>1.0 s</code>; both URDF exports load and re-import cleanly",
            ],
            [
                "<code>FreeCAD 26.3.0</code> (<code>freecadcmd</code>)",
                "STL voxelization at <code>z=0.0, 0.1, 0.2</code> and direct <code>import_step_cad</code> to FEM",
                "Pass",
                "All slices returned <code>900/1,024</code> (<code>hole_center=0</code>, <code>corner=1</code>); direct <code>import_step_cad</code> meshed <code>491</code> nodes / <code>876</code> tris and solved Poisson (<code>u_max=0.01726422</code>, <code>gmsh -check</code> <code>0</code> errors)",
            ],
            [
                "<code>ParaView 6.2.1</code> (<code>pvpython</code>)",
                "<code>.vtu</code>, <code>.vtk</code>, raw <code>export_openfoam_case()</code>, cached <code>cavity_64</code>, and offscreen render",
                "Pass",
                "<code>.vtu</code> (<code>1.95e-14</code>), <code>.vtk</code> (<code>0.0</code>), raw <code>case.foam</code> (zero <code>blockMesh</code>, <code>578</code> pts / <code>256</code> cells, <code>SkipZeroTime=0</code> + <code>Refresh()</code>), plus cached OpenFOAM v2512 mesh and PNG render",
            ],
            [
                "<code>Blender 5.3.1</code> (<code>blender -b</code>)",
                "Live <code>24x24</code> cloth drop, <code>.usda</code>, <code>.obj</code>, and <code>.glb</code> (<code>import_scene.gltf</code>)",
                "Pass (cloth, USD, cloth OBJ/GLB); partial (tet OBJ/GLB)",
                "Animated <code>.usda</code> matched to <code>1e-6 m</code>; <code>cloth_final.glb</code> preserved <code>576/576</code> and <code>COLOR_0</code>; <code>tet_final.obj</code> and <code>tet_final.glb</code> include <code>8</code> unreferenced interior verts pruned to <code>56</code> by Blender",
            ],
            [
                "<code>Gmsh 5.0.0-git</code> (<code>/opt/homebrew/bin/gmsh</code>)",
                "Live meshing, bidirectional <code>.msh</code> to FEM, and <code>gmsh -check</code>",
                "Pass",
                "<code>DelaunayMesh2D</code> <code>1.13 ms</code> vs <code>gmsh -2</code> <code>101.51 ms</code>; <code>10/10</code> exports and re-exports passed <code>gmsh -check</code> (<code>0</code> errors, <code>0</code> warnings)",
            ],
        ],
    )

    v12_fmpy = _table(
        [
            "Scene",
            "Archive (B)",
            "Export / Compile (ms)",
            "Kernel / Exec Step",
            "validate_fmu()",
            "simulate_fmu",
            "Rows",
            "Sim (ms)",
            "Final State",
        ],
        [
            [
                "<code>worlds/general/PENDULUM.scene</code>",
                "23,231",
                "65.67 / 182.59",
                "<code>ode</code> / <code>True</code>",
                "Pass (<code>[]</code>)",
                "Pass",
                "501",
                "458.77",
                "<code>q0=0.49681420</code>, <code>p0=0.17294615</code>, <code>Bob=(0.4766, -0.8791)</code>",
            ],
            [
                "<code>worlds/films/CONCERT_HALL_ACOUSTIC_BAFFLES.scene</code>",
                "9,052",
                "77.80 / 98.66",
                "<code>stub</code> / <code>False</code>",
                "Pass (<code>[]</code>)",
                "Pass",
                "601",
                "634.77",
                "<code>time=0.006</code>, <code>state0=0.0</code> (stub kernel)",
            ],
        ],
        numeric_cols={1, 6, 7},
    )

    v12_mujoco = _table(
        [
            "Scene",
            "Format",
            "Bytes",
            "Joint / Type",
            "&lt;freejoint&gt;",
            "MuJoCo 4.2.0 (1,000 steps)",
            "Bob Pos t=0 &#8594; t=1.0 s",
            "Re-import + compile_scene",
        ],
        [
            [
                "<code>PENDULUM.scene</code>",
                "MJCF",
                "654",
                "<code>theta</code> (hinge)",
                "No",
                "Pass (<code>nbody=2, nq=1, njnt=1</code>)",
                "<code>[0.0, 0.0, -1.0]</code> &#8594; <code>[0.0, 0.0, -1.0]</code> (<code>qpos=0.5, ref=0.5</code>)",
                "Pass (<code>0</code> diagnostics)",
            ],
            [
                "<code>ROD_PENDULUM.scene</code>",
                "MJCF",
                "639",
                "<code>Bob_hinge</code> (hinge)",
                "No",
                "Pass (<code>nbody=2, nq=1, njnt=1</code>)",
                "<code>[0.6, 0.0, -0.8]</code> &#8594; <code>[-0.5978, 0.0, -0.8017]</code> (<code>qpos=1.2844</code>)",
                "Pass (<code>0</code> diagnostics)",
            ],
            [
                "<code>PENDULUM.scene</code>",
                "URDF",
                "1,387",
                "<code>theta</code> (revolute)",
                "No",
                "Pass (<code>nq=1, njnt=1</code>, finite)",
                "-",
                "Pass (<code>0</code> diagnostics)",
            ],
            [
                "<code>ROD_PENDULUM.scene</code>",
                "URDF",
                "1,381",
                "<code>Bob_joint</code> (revolute)",
                "No",
                "Pass (<code>nq=1, njnt=1</code>, finite)",
                '<code>rpy="0 -0.643501108793 0"</code>',
                "Pass (<code>0</code> diagnostics)",
            ],
        ],
        numeric_cols={2},
    )

    v12_freecad = _table(
        [
            "Pipeline Step",
            "Input / Slice",
            "Time (ms)",
            "Count / Topology",
            "Solid Frac / Area (Exact)",
            "Check / Peak u",
            "Result",
        ],
        [
            [
                "<code>voxelize_stl_2d(32, 32, 1.0, 1.0)</code>",
                "<code>plate_with_hole.stl</code>, <code>z=0.0</code>",
                "2.94",
                "<code>900 / 1,024</code> cells",
                "<code>0.87891</code> (<code>0.87434</code>)",
                "<code>hole_center=0, corner=1</code>",
                "Pass",
            ],
            [
                "<code>voxelize_stl_2d(32, 32, 1.0, 1.0)</code>",
                "<code>plate_with_hole.stl</code>, <code>z=0.1</code>",
                "0.41",
                "<code>900 / 1,024</code> cells",
                "<code>0.87891</code> (<code>0.87434</code>)",
                "<code>hole_center=0, corner=1</code>",
                "Pass",
            ],
            [
                "<code>voxelize_stl_2d(32, 32, 1.0, 1.0)</code>",
                "<code>plate_with_hole.stl</code>, <code>z=0.2</code>",
                "3.08",
                "<code>900 / 1,024</code> cells",
                "<code>0.87891</code> (<code>0.87434</code>)",
                "<code>hole_center=0, corner=1</code>",
                "Pass",
            ],
            [
                "<code>voxelize_stl_2d(32, 32, 1.0, 1.0)</code>",
                "<code>plate_with_hole.stl</code>, <code>z=None</code>",
                "3.35",
                "<code>900 / 1,024</code> cells",
                "<code>0.87891</code> (<code>0.87434</code>)",
                "<code>hole_center=0, corner=1</code>",
                "Pass",
            ],
            [
                "<code>import_step_cad</code> &#8594; <code>FEMSolver2D</code>",
                "<code>plate_with_hole_2d.step</code> (<code>lc=0.05</code>)",
                "170.77 + 20.59",
                "<code>491</code> nodes / <code>876</code> tris",
                "<code>0.875556</code> (<code>0.874336</code>)",
                "<code>u_max=0.01726422</code>; <code>gmsh -check</code> <code>0</code> err",
                "Pass",
            ],
        ],
    )

    v12_paraview = _table(
        ["Artifact", "Reader", "Status", "Load (ms)", "Points / Cells", "Field Verification"],
        [
            [
                "<code>poisson16.vtu</code> (<code>24,948</code> B)",
                "<code>XMLUnstructuredGridReader</code>",
                "Pass",
                "156.58",
                "<code>289 / 512</code>",
                "<code>u</code> range err <code>[0.0, 1.95e-14]</code>; <code>cid</code> <code>[0.0, 1.0]</code>",
            ],
            [
                "<code>field16.vtk</code> (<code>4,840</code> B)",
                "<code>LegacyVTKReader</code>",
                "Pass",
                "2.41",
                "<code>256 / 225</code>",
                "<code>phi</code> range err <code>[0.0, 0.0]</code>",
            ],
            [
                "<code>pe_openfoam_16/case.foam</code> (raw, zero <code>blockMesh</code>)",
                "<code>OpenFOAMReader</code> (<code>SkipZeroTime=0</code> + <code>Refresh()</code>)",
                "Pass",
                "10.26",
                "<code>578 / 256</code>",
                "<code>constant/polyMesh/</code> written by <code>export_openfoam_case()</code> (<code>3.76 ms</code>); <code>U</code> and <code>p</code> match <code>0/U</code>, <code>0/p</code>",
            ],
            [
                "<code>openfoam_cavity_64/cavity.foam</code> (cached v2512)",
                "<code>OpenFOAMReader</code> (<code>SkipZeroTime=1</code>)",
                "Pass",
                "11.72",
                "<code>8,450 / 4,096</code>",
                "<code>U_x</code> <code>[-0.2416, 0.9523]</code>, <code>U_y</code> <code>[-0.5289, 0.2919]</code>, <code>p</code> <code>[-1.3540, 2.0760]</code>",
            ],
        ],
        numeric_cols={3},
    )

    v12_blender_cloth = _table(
        [
            "Solver (24x24 pinned cloth, 60 frames)",
            "Sim Wall (ms)",
            "Kernel (ms)",
            "Process Wall (ms)",
            "Peak RSS (MB)",
            "Area Drift",
            "Max Drop (m)",
        ],
        [
            [
                "<code>physics_engine 0.2.0 ClothMesh3D</code> (Python)",
                "1,477.85",
                "-",
                "-",
                "21.61",
                "2.01%",
                "3.15500",
            ],
            [
                "<code>physics_engine 0.2.0</code> emitted C99 serial (<code>-O3</code>)",
                "-",
                "14.59",
                "20.85",
                "1.38",
                "-",
                "-",
            ],
            [
                "<code>MuJoCo 4.2.0 flexcomp</code> (<code>implicitfast</code> + edge eq)",
                "496.67",
                "-",
                "-",
                "66.19",
                "6.28%",
                "4.74925",
            ],
            [
                "<code>Blender 5.3.1</code> Cloth modifier (<code>quality=6</code>)",
                "662.52",
                "-",
                "7,987.88",
                "233.55",
                "0.66%",
                "0.70652",
            ],
        ],
        numeric_cols={1, 2, 3, 4, 5, 6},
    )

    v12_blender_interop = _table(
        [
            "Artifact",
            "Bytes",
            "Blender Op",
            "Status",
            "Import (ms)",
            "Verts (BL / File)",
            "Faces",
            "Attributes / Notes",
        ],
        [
            [
                "<code>cloth_anim.usda</code> (30 f)",
                "1,388,205",
                "<code>wm.usd_import</code>",
                "Pass",
                "37.99",
                "<code>576 / 576</code>",
                "1,058",
                "<code>displayColor</code>, <code>stress</code>; motion <code>3.646527 m</code>, Y-up err <code>1e-6 m</code>",
            ],
            [
                "<code>tet_anim.usda</code> (30 f)",
                "136,780",
                "<code>wm.usd_import</code>",
                "Pass",
                "3.40",
                "<code>64 / 64</code>",
                "108",
                "<code>displayColor</code>, <code>stress</code>; motion <code>1.413724 m</code>, Y-up err <code>1e-6 m</code>",
            ],
            [
                "<code>cloth_final.obj</code>",
                "37,627",
                "<code>wm.obj_import</code>",
                "Pass",
                "0.82",
                "<code>576 / 576</code>",
                "1,058",
                "Exact topology match",
            ],
            [
                "<code>tet_final.obj</code>",
                "3,686",
                "<code>wm.obj_import</code>",
                "Partial",
                "0.39",
                "<code>56 / 64</code>",
                "108",
                "<code>8</code> unreferenced interior verts pruned by Blender",
            ],
            [
                "<code>cloth_final.glb</code>",
                "28,124",
                "<code>import_scene.gltf</code>",
                "Pass",
                "220.82",
                "<code>576 / 576</code>",
                "1,058",
                "GLB <code>COLOR_0</code>, <code>NORMAL</code>, <code>POSITION</code>; Blender <code>Color</code>",
            ],
            [
                "<code>tet_final.glb</code>",
                "4,016",
                "<code>import_scene.gltf</code>",
                "Partial",
                "2.02",
                "<code>56 / 64</code>",
                "108",
                "GLB <code>COLOR_0</code>, <code>NORMAL</code>, <code>POSITION</code>; <code>8</code> interior verts pruned",
            ],
        ],
        numeric_cols={1, 4, 6},
    )

    v12_gmsh = _table(
        [
            "Case",
            "Format",
            "Wall (ms)",
            "Peak RSS (MB)",
            "Nodes",
            "Tris",
            "Area",
            "q_min / q_mean / q_p05",
        ],
        [
            [
                "<code>DelaunayMesh2D.rectangle(32, 32)</code>",
                "internal",
                "1.13",
                "-",
                "1,089",
                "2,048",
                "1.000000",
                "0.82843 / 0.82843 / 0.82843",
            ],
            [
                "<code>gmsh -2</code> unit square (<code>lc=1/32</code>)",
                "v2.2",
                "112.65",
                "29.23",
                "1,265",
                "2,400",
                "1.000000",
                "0.86619 / 0.99314 / 0.95238",
            ],
            [
                "<code>gmsh -2</code> unit square (<code>lc=1/32</code>)",
                "v4.1",
                "101.51",
                "29.13",
                "1,265",
                "2,400",
                "1.000000",
                "0.86619 / 0.99314 / 0.95238",
            ],
            [
                "<code>gmsh -2</code> square with hole (<code>r=0.2</code>)",
                "v2.2",
                "100.39",
                "28.91",
                "916",
                "1,684",
                "0.874973",
                "0.79533 / 0.98309 / 0.92643",
            ],
            [
                "<code>gmsh -2</code> square with hole (<code>r=0.2</code>)",
                "v4.1",
                "98.70",
                "28.89",
                "916",
                "1,684",
                "0.874973",
                "0.79533 / 0.98309 / 0.92643",
            ],
        ],
        numeric_cols={2, 3, 4, 5, 6},
    )

    v13_closures = _table(
        ["Prior Defect (<code>bfe06b559</code>)", "Status on <code>4d1752b24</code>", "Measured Verification"],
        [
            [
                "<code>CONCERT_HALL_ACOUSTIC_BAFFLES.scene</code> FMU stub kernel (<code>state0=0.0</code>)",
                "Closed",
                "<code>kernel_kind=acoustic_box</code>, <code>executable_step=True</code>, <code>FMPy 0.3.32</code> <code>problems=[]</code>, <code>41</code> rows (<code>617.34 ms</code>): <code>energy</code> <code>4.3990e-07</code> &#8594; <code>5.2647e-07</code>, <code>probe_pressure</code> <code>1.7606</code> &#8594; <code>0.1402</code>, <code>coupling_back_pressure</code> <code>0.0</code> &#8594; <code>0.2167</code>",
            ],
            [
                "<code>TetMesh3D</code> <code>.obj</code> / <code>.glb</code> exported <code>64</code> verts (<code>8</code> unreferenced interior verts)",
                "Closed",
                "Compact exports write <code>56</code> surface verts and <code>108</code> tris (OBJ <code>1,989</code> B; GLB <code>3,656</code> B with <code>POSITION</code>, <code>NORMAL</code>, <code>COLOR_0</code>); <code>Blender 5.3.1</code> imports <code>56/56</code> verts and <code>Color</code> attribute on GLB",
            ],
            [
                "<code>PENDULUM.scene</code> MJCF resting offset (<code>ref=\"0.5\"</code>)",
                "Closed",
                "Exports <code>ref=\"0\"</code> with <code>nkey=1</code> <code>&lt;keyframe&gt;</code> (<code>qpos0_ref=0.0</code>, <code>qpos_t0=0.5</code>); <code>MuJoCo 4.2.0</code> swings <code>0.5</code> &#8594; <code>-0.49914255</code> over 1,000 steps (<code>1.68 ms</code>, <code>0</code> re-import diagnostics). <code>ROD_PENDULUM.scene</code> also exports <code>ref=\"0\"</code>, <code>nkey=1</code>",
            ],
        ],
    )

    v13_suite_overview = _table(
        ["Directory", "Sub-Experiments", "Key Live Results (<code>4d1752b24</code>)"],
        [
            [
                "<code>01_fem_poisson</code>",
                "3 (1 live, 2 archived)",
                "<code>AdaptiveTetMesh3D</code> / <code>FEMSolver3D</code> P1 order <code>1.8211</code> &#8594; <code>1.9384</code> (<code>n=4/8/12</code>, <code>rel_l2</code> <code>0.2396</code> / <code>0.0678</code> / <code>0.0309</code>); adaptive refinement <code>384</code> &#8594; <code>540</code> conforming tets; <code>gmsh -check</code> v4.1 <code>0</code> errors / <code>0</code> warnings",
            ],
            [
                "<code>02_incompressible_cfd</code>",
                "3 (1 live, 2 archived)",
                "<code>smagorinsky_les</code> (<code>57.81x</code>), <code>k_epsilon</code> (<code>58.18x</code>), and <code>k_omega_sst</code> (<code>60.16x</code>) warm C99 kernel speedups vs Python on <code>24x24</code> (<code>47.64x-49.92x</code> warm wall, <code>max_div &lt;= 4.64e-15</code>)",
            ],
            [
                "<code>03_compressible_reacting_cfd</code>",
                "3 (3 live)",
                "Sod shock tube (<code>nx=200</code>): <code>L1_rho=2.46e-03</code>, <code>137.75x</code> warm C99 kernel; ZND detonation (<code>nx=240</code>): <code>D_CJ=4.6809</code> vs <code>4.6667</code> (<code>0.303%</code> err, <code>1.29 ms</code> warm kernel); 2D reacting blast (<code>32x32</code>): <code>118.37x</code> warm C99 kernel, <code>mass_rel_drift=0.0</code>, <code>peak_p=9.4506</code>",
            ],
            [
                "<code>04_sparse_amg_and_mpi</code>",
                "4 (4 live)",
                "<code>RugeStubenAMG</code> PCG mesh-independent <code>[9, 9, 9]</code> iters (<code>n=16/32/64</code>, 4/5/6 levels, <code>rel_res &lt;= 2.41e-11</code>); Cholesky <code>5.34x</code> faster than LU at <code>n=28</code> (<code>15.22 ms</code> vs <code>81.24 ms</code>, <code>max diff &lt;= 6.51e-19</code>); live <code>MPICH 4.3.2</code> <code>-n 1/2/4</code> rank invariance <code>&lt;=8.53e-14</code> (Poisson) and <code>&lt;=5.33e-15</code> (acoustic)",
            ],
            [
                "<code>05_quantum_and_odes</code>",
                "4 (4 archived)",
                "Archived raw assets from <code>928146c28</code> (Lindblad, phase analytics, rod and Henon-Heiles, symbolic Euler-Lagrange)",
            ],
            [
                "<code>06_acoustics_and_fmu</code>",
                "3 (2 live, 1 archived)",
                "<code>ConcertHall</code> FMU <code>executable_step=True</code> (<code>41</code> rows, <code>problems=[]</code>) and <code>Pendulum</code> FMU (<code>501</code> rows, <code>q0: 0.5</code> &#8594; <code>-0.49920297</code>, <code>problems=[]</code>) verified in <code>FMPy 0.3.32</code>",
            ],
            [
                "<code>07_deformables_and_graphics</code>",
                "5 (4 live, 1 archived)",
                "Cloth self-collision BVH: <code>75</code> contacts, <code>0</code> close pairs <code>&lt;0.06 m</code> (<code>min_dist=0.1137 m</code> vs <code>1</code> close pair off); 6-brush <code>MeshSculptor</code> (<code>grab</code>, <code>inflate</code>, <code>smooth</code>, <code>pinch</code>, <code>flatten</code>, <code>crease</code>, <code>0.25-0.32 ms/brush</code>, <code>redo_max_error=0.0</code>); C99 OpenMP path tracer <code>320x240</code> <code>32 spp</code> in <code>1.017 s</code> (<code>1,260</code> tris); compact tet OBJ/GLB (<code>56</code> v, <code>COLOR_0</code>)",
            ],
            [
                "<code>08_cad_and_robotics_interop</code>",
                "4 (1 live, 3 archived)",
                "<code>PENDULUM.scene</code> MJCF <code>ref=\"0\"</code>, <code>nkey=1</code> swings <code>0.5</code> &#8594; <code>-0.49914255</code> in <code>MuJoCo 4.2.0</code> (<code>1.68 ms</code>); <code>ROD_PENDULUM.scene</code> <code>ref=\"0\"</code>, <code>nkey=1</code> swings to <code>1.28439165</code> (<code>1.68 ms</code>)",
            ],
            [
                "<code>09_unified_blind_world</code>",
                "2 (2 live)",
                "<code>UnifiedWorld</code> blind obstacle swap (<code>x=-0.45</code> vs <code>+0.45</code>): <code>355</code> vs <code>350</code> contacts, <code>delta_com_x=+0.1610 m</code>; two-way discrete-continuum coupling excites <code>peak_p=9.41e-04 Pa</code> (<code>acoustic_energy=6.73e-11 J</code> vs <code>0.0</code> uncoupled)",
            ],
            [
                "<code>10_parallel_dag_and_contextvar</code>",
                "2 (2 live)",
                "<code>ContextVar</code> regime isolation verified across concurrent threads (<code>errors=[]</code>, peer stays strict during lifting); <code>parallel_dag</code> wave scheduling reports <code>1.454x</code> (<code>7</code> terms, <code>5</code> waves) and <code>2.538x</code> (<code>10</code> terms, <code>5</code> waves) speedup bounds",
            ],
            [
                "<code>11_engineering_uq_and_vv20</code>",
                "3 (3 archived)",
                "Archived raw assets from <code>928146c28</code> (ASME V&amp;V 20, BFGS optimization, float64 Sobol UQ)",
            ],
        ],
    )

    v13_kernels = _table(
        ["Sub-Experiment", "Configuration", "Python (ms)", "C99 Warm Kernel (ms)", "Speedup (Kernel / Wall)", "Key Accuracy / Metric"],
        [
            [
                "<code>smagorinsky_les</code>",
                "<code>24x24</code>, 20 steps, <code>dt=0.005</code>",
                "913.35",
                "15.80",
                "<code>57.81x</code> / <code>47.64x</code>",
                "<code>max_div=4.64e-15</code>, <code>KE=1.86e-04</code>",
            ],
            [
                "<code>k_epsilon</code>",
                "<code>24x24</code>, 20 steps, <code>dt=0.005</code>",
                "932.29",
                "16.02",
                "<code>58.18x</code> / <code>48.29x</code>",
                "<code>max_div=4.51e-15</code>, <code>KE=1.79e-04</code>",
            ],
            [
                "<code>k_omega_sst</code>",
                "<code>24x24</code>, 20 steps, <code>dt=0.005</code>",
                "963.11",
                "16.01",
                "<code>60.16x</code> / <code>49.92x</code>",
                "<code>max_div=4.55e-15</code>, <code>KE=1.83e-04</code>",
            ],
            [
                "<code>sod_shock_tube</code>",
                "<code>nx=200</code>, 200 steps, <code>t=0.2</code>",
                "227.29",
                "1.65",
                "<code>137.75x</code> / <code>49.80x</code>",
                "<code>L1_rho=2.46e-03</code>, <code>L1_p=1.64e-03</code>",
            ],
            [
                "<code>znd_detonation_1d</code>",
                "<code>nx=240</code>, <code>q=10.0</code>, 100 steps",
                "999.15",
                "1.29",
                "-",
                "<code>D_CJ</code> err <code>0.303%</code>, <code>peak_p=14.50</code>",
            ],
            [
                "<code>reacting_blast_2d</code>",
                "<code>32x32</code>, 15 steps",
                "263.60",
                "2.23",
                "<code>118.37x</code> / <code>49.34x</code>",
                "<code>mass_drift=0.0</code>, <code>peak_p=9.45</code>",
            ],
        ],
        numeric_cols={2, 3},
    )

    v13_amg_mpi = _table(
        ["Solver / Test", "Size / Ranks", "Runtime (ms)", "Iters / Levels", "Residual / Rank Diff"],
        [
            [
                "<code>RugeStubenAMG</code> PCG",
                "<code>n=16</code> (256 DOFs)",
                "4.12 setup / 7.24 solve",
                "<code>9</code> iters / <code>4</code> lvls",
                "<code>rel_res=8.80e-12</code>",
            ],
            [
                "<code>RugeStubenAMG</code> PCG",
                "<code>n=32</code> (1,024 DOFs)",
                "17.63 setup / 30.02 solve",
                "<code>9</code> iters / <code>5</code> lvls",
                "<code>rel_res=1.58e-11</code>",
            ],
            [
                "<code>RugeStubenAMG</code> PCG",
                "<code>n=64</code> (4,096 DOFs)",
                "127.16 setup / 151.15 solve",
                "<code>9</code> iters / <code>6</code> lvls",
                "<code>rel_res=2.41e-11</code>",
            ],
            [
                "Direct Cholesky vs LU",
                "<code>n=12 / 20 / 28</code> (144-784 DOFs)",
                "<code>1.38/3.77</code>; <code>5.45/24.38</code>; <code>15.22/81.24</code>",
                "<code>2.72x</code> / <code>4.47x</code> / <code>5.34x</code>",
                "<code>max |dx| &lt;= 6.51e-19</code>",
            ],
            [
                "<code>MPICH 4.3.2</code> Poisson MGPCG",
                "<code>64x64</code>, <code>-n 1 / 2 / 4</code>",
                "10.29 / 13.09 / 14.83 (kernel)",
                "<code>1</code> iter / <code>1</code> lvl",
                "<code>L2 diff &lt;= 8.53e-14</code> (np=2), <code>4.97e-14</code> (np=4)",
            ],
            [
                "<code>MPICH 4.3.2</code> Acoustic FDTD",
                "<code>64x64</code>, 200 steps, <code>-n 1 / 2 / 4</code>",
                "0.37 / 0.62 / 1.05 (sim)",
                "<code>200</code> steps",
                "<code>L2 diff &lt;= 3.55e-15</code> (np=2), <code>5.33e-15</code> (np=4)",
            ],
        ],
    )

    public_suite_table = _table(
        ["ID", "Benchmark Scope", "Setup / Cold", "Warm Median (p25-p75)", "RSS", "Accuracy &amp; Parity Gates"],
        [
            [
                "<code>B1</code>",
                "MPI 2D Poisson MGPCG (<code>63x63</code>, <code>nprocs=2</code>)",
                "<code>0.736 / 1.491 s</code>",
                "<code>0.0346 s</code> (<code>0.0335-0.0354 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>rel_res=5.54e-14</code>, <code>max_err_exact=6.71e-4</code>, <code>8</code> iters, <code>5</code> lvls",
            ],
            [
                "<code>B2</code>",
                "C99 parabolic-inflow channel + cylinder (<code>66x13</code>, 80 steps)",
                "<code>0.202 / 0.601 s</code>",
                "<code>0.1164 s</code> (<code>0.1163-0.1164 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>0</code> warnings, <code>solid_max_speed=0.0</code>, <code>kernel_s=0.11117</code>",
            ],
            [
                "<code>B3</code>",
                "Pure-Python <code>RugeStubenAMG</code>-PCG 2D Poisson (<code>24x24</code>)",
                "<code>0.011 / 0.018 s</code>",
                "<code>0.0182 s</code> (<code>0.0181-0.0184 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>rel_res=1.35e-11</code>, <code>9</code> iters, <code>5</code> lvls",
            ],
            [
                "<code>B4</code>",
                "C99 path tracer, 35&#176; crease-angle flange (<code>160x120</code>, 8 spp)",
                "<code>0.004 / 0.733 s</code>",
                "<code>0.7249 s</code> (<code>0.6805-0.7967 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>0</code> warnings, <code>mean_luma=204.51</code>, <code>render_s=0.02888</code>",
            ],
            [
                "<code>B5</code>",
                "C99 Smagorinsky LES cavity parity (<code>16x16</code>, 10 steps)",
                "<code>0.380 / 0.517 s</code>",
                "<code>0.0071 s</code> (<code>0.0065-0.0077 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>0</code> warnings, <code>max_diff_u=1.39e-17</code>, <code>max_diff_v=6.94e-18</code>, <code>nut=4.24e-22</code>",
            ],
            [
                "<code>B6</code>",
                "MPI 2D acoustic leapfrog FDTD (<code>64x64</code>, 40 steps, <code>nprocs=2</code>)",
                "<code>0.190 / 0.570 s</code>",
                "<code>0.0310 s</code> (<code>0.0309-0.0323 s</code>)",
                "<code>71.7 MiB</code>",
                "<code>energy_drift_rel=1.74e-15</code>, <code>sim_time_s=0.000385</code>",
            ],
            [
                "<code>B7</code>",
                "3D <code>k_omega_sst</code> channel + obstacle, viscous reacting blast, 3D Sod",
                "<code>6.584 / 1.044 s</code>",
                "<code>0.0358 s</code> (<code>0.0357-0.0362 s</code>)",
                "<code>82.9 MiB</code>",
                "<code>0</code> warnings, <code>fluid_parity=6.80e-14</code>, <code>comp_parity=1.07e-14</code>, <code>sod_l1=0.005788</code>, <code>mass_drift=4.36e-16</code>, <code>energy_drift=2.79e-15</code>",
            ],
            [
                "<code>B8</code>",
                "3D P1 elasticity patch, CAD flange SCF, C99/OpenMP CSR PCG (<code>1080</code> DOFs)",
                "<code>1.211 / 0.508 s</code>",
                "<code>0.0271 s</code> (<code>0.0265-0.0282 s</code>)",
                "<code>82.9 MiB</code>",
                "<code>0</code> warnings, <code>disp_err=3.13e-15</code>, <code>vm_err=5.24e-15</code>, <code>flange_scf=2.348</code>, <code>parity_1t=1.62e-15</code>, <code>parity_4t=2.71e-15</code>",
            ],
            [
                "<code>B9</code>",
                "P2 quadratic FEM, Neo-Hookean, J2 plasticity, Signorini-Coulomb contact, C99 PCG",
                "<code>0.003 / 1.280 s</code>",
                "<code>1.1688 s</code> (<code>1.1608-1.1958 s</code>)",
                "<code>82.9 MiB</code>",
                "<code>0</code> warnings, <code>p2_patch=3.03e-14</code>, <code>cantilever=2.44%</code>, <code>nh_15%=1.80e-15</code>, <code>j2=1.36e-14</code>, <code>slip=1.52e-16</code>, <code>c99_parity=1.77e-13</code>",
            ],
            [
                "<code>B10</code>",
                "Unstructured body-fitted 3D FVM (diffusion, SIMPLE, HLLC, C99/OpenMP)",
                "<code>0.050 / 13.527 s</code>",
                "<code>13.5135 s</code> (<code>13.4635-13.5669 s</code>)",
                "<code>82.9 MiB</code>",
                "<code>0</code> warnings, <code>closure=9.20e-15</code>, <code>diff=7.53e-14</code>, <code>simple_mass=9.59e-11</code>, <code>hllc_free=1.77e-14</code>, <code>c99_parity=1.19e-15</code>",
            ],
            [
                "<code>B11</code>",
                "Live Apple Metal GPU (<code>Apple M1 Pro</code>): 3D FDTD, SpMV/PCG, MAC, path tracer",
                "<code>1.051 / 5.833 s</code>",
                "<code>5.6126 s</code> (<code>5.4992-5.9114 s</code>)",
                "<code>110.5 MiB</code>",
                "<code>0</code> clang warnings, <code>fdtd_24=1.15e-6</code>, <code>fdtd_64=3847.3 Mcs/s</code>, <code>spmv_res=3.05e-6</code>, <code>mac_u_diff=2.48e-8</code>, <code>pt_luma=0.550</code>",
            ],
        ],
    )

    gaps_list = """
      <div class="grid-2">
        <div class="card">
          <h3>Capabilities Outside Current Scope</h3>
          <ul style="margin:6px 0 0 18px;padding:0;font-size:14px;color:var(--muted);">
            <li>GUI CAD authoring and commercial interactive meshing suites.</li>
            <li>Distributed GPU clusters and multi-node HPC scheduling beyond local <code>MPICH 4.3.2</code> verification.</li>
            <li>Full industrial combustion chemistry mechanisms beyond single-step ZND / reacting blast models.</li>
            <li>Commercial paid suites absent from this test host: COMSOL, ANSYS, MATLAB/Simulink, Mathematica, and Abaqus/STAR-CCM+.</li>
          </ul>
        </div>
        <div class="card">
          <h3>Closed &amp; Remaining Items After <code>4d1752b24</code></h3>
          <ul style="margin:6px 0 0 18px;padding:0;font-size:14px;color:var(--muted);">
            <li>Closed on <code>4d1752b24</code>: <code>CONCERT_HALL_ACOUSTIC_BAFFLES.scene</code> FMU emits <code>kernel_kind=acoustic_box</code> with <code>executable_step=True</code> and passes <code>FMPy 0.3.32</code> (<code>problems=[]</code>, <code>41</code> rows).</li>
            <li>Closed on <code>4d1752b24</code>: <code>TetMesh3D</code> compact <code>.obj</code> and <code>.glb</code> exports emit <code>56</code> surface vertices and <code>108</code> triangles with GLB <code>COLOR_0</code>, matching <code>Blender 5.3.1</code> imports exactly (<code>56/56</code>).</li>
            <li>Closed on <code>4d1752b24</code>: <code>PENDULUM.scene</code> MJCF exports <code>ref="0"</code> with <code>nkey=1</code> <code>&lt;keyframe&gt;</code> and swings <code>0.5</code> &#8594; <code>-0.49914255</code> in <code>MuJoCo 4.2.0</code>.</li>
            <li>Static SI check <code>E409</code> runs inside <code>physics_engine.compile_scene()</code>; <code>simulation.language.pipeline.check()</code> still relies on runtime <code>E801</code>.</li>
            <li>Graph-colored OpenMP barrier overhead slows small meshes (cloth 576 v: <code>339.32 ms</code> at 4t vs <code>15.05 ms</code> serial; tet 64 v: <code>1,251.32 ms</code> at 4t vs <code>4.70 ms</code> serial).</li>
            <li><code>optimize_scene(bfgs)</code> uses 30 evals (<code>2,184.74 ms</code>) versus 12 evals (<code>851.23 ms</code>) for normalized SciPy <code>L-BFGS-B</code>; naive Kepler interval wrapping widens to <code>270,574 m</code> over 16,000 s while enclosing the SciPy reference.</li>
            <li>Docker Desktop was offline during this pass, so <code>dolfinx 0.12.0</code> and <code>OpenFOAM v2512</code> rows retain cached pre-upgrade figures.</li>
          </ul>
        </div>
      </div>
    """

    return f"""
    <div class="hero">
      <h1>Apples-to-Apples Production Benchmarks</h1>
      <p class="lead">
        Post-upgrade head-to-head measurements on Apple M1 Pro comparing <code>physics_engine 0.2.0</code>
        (commit <code>928146c28</code>, V11 <code>c0688438f</code>, V12 <code>bfe06b559</code>, and final
        11-experiment / 36-sub-experiment suite at <code>4d1752b24</code>, wheel <code>7,081,573</code> B,
        <code>__all__=200</code>, SHA-256 <code>6ae05290e7a5...</code>) against live
        <code>scikit-fem 13.1.0</code>, <code>QuTiP 5.3.1</code>, <code>MuJoCo 4.2.0</code>,
        <code>SciPy 1.17.1</code>, <code>SymPy 1.14.0</code>, <code>NumPy 2.4.6</code>,
        <code>FMPy 0.3.32</code>, <code>FreeCAD 26.3.0</code>, <code>ParaView 6.2.1</code>,
        <code>Blender 5.3.1</code>, <code>Gmsh 5.0.0-git</code>, and <code>MPICH 4.3.2</code>, plus cached
        Docker baselines for <code>dolfinx 0.12.0</code> (<code>PETSc 3.26.1</code>) and
        <code>OpenFOAM v2512</code> (<code>icoFoam</code> and <code>acousticFoam</code>).
      </p>
      <div class="stats-bar">
        <div class="stat"><span class="num">1.22-2.23 MB</span><span class="lbl">C99 peak RSS (14.3-139x lower)</span></div>
        <div class="stat"><span class="num">56.6x</span><span class="lbl">MGPCG faster than cached icoFoam</span></div>
        <div class="stat"><span class="num">1,225x</span><span class="lbl">DelaunayMesh2D speedup (N=32)</span></div>
        <div class="stat"><span class="num">137.8x</span><span class="lbl">Sod shock tube C99 kernel</span></div>
        <div class="stat"><span class="num">3/3 Closed</span><span class="lbl">V12 defects fixed (4d1752b24)</span></div>
        <div class="stat"><span class="num">11 / 36</span><span class="lbl">Self-contained suite (4d1752b24)</span></div>
      </div>
    </div>

    <section class="block">
      <h2>1. Test Harness &amp; Methodological Boundaries</h2>
      <p>
        Every measurement ran in an isolated directory (<code>pe-apples-to-apples-bench/</code>) with zero
        edits inside the solver tree. Detached training PID <code>44393</code> remained untouched throughout.
        Docker Desktop stayed offline during these passes, so <code>dolfinx 0.12.0</code> and
        <code>OpenFOAM v2512</code> baselines retain explicit cached labels from the pre-upgrade run.
        Commercial suites (COMSOL Multiphysics, ANSYS Fluent/Mechanical, MATLAB/Simulink, Wolfram Mathematica,
        and Abaqus/STAR-CCM+) are absent on this host. Hand-written NumPy/SciPy reference implementations sit
        in dedicated stand-in tables separate from production software suites. Section 10 records the
        historical 6-app direct-object verification at commit <code>bfe06b559</code>, and Section 11
        records the final 11-experiment, 36-sub-experiment suite at <code>4d1752b24</code> closing all
        three prior <code>bfe06b559</code> defects.
      </p>
      {env_table}
    </section>

    <section class="block">
      <h2>2. Visual Summary: Memory Footprint &amp; Kernel Speed</h2>
      <div class="figure-box">
        {_svg_rss_chart()}
        <div class="figure-caption">Measured peak resident set size (MB) on a log10 scale across Verticals 1 through 7.</div>
      </div>
      <div class="figure-box">
        {_svg_speed_chart()}
        <div class="figure-caption">Left: 80x80 acoustic FDTD throughput. Right: 1.0 s 3D deformable cloth and tet solve times.</div>
      </div>
    </section>

    <section class="block">
      <h2>3. Before-vs-After Post-Upgrade Summary (<code>928146c28</code>)</h2>
      <p>
        This table pairs the pre-upgrade wheel baselines against the live post-upgrade measurements at
        <code>928146c28</code>.
      </p>
      {upgrade_table}
    </section>

    <section class="block">
      <h2>4. Ten-Vertical Capability &amp; Benchmark Matrix</h2>
      {matrix_table}
    </section>

    <section class="block">
      <h2>5. Verticals 1-3: FEM Poisson, Ghia CFD &amp; Open Quantum Lindblad</h2>
      <h3>Vertical 1 — 2D Poisson (<code>-&#8711;&#178;u = 1</code> on <code>[0,1]&#178;</code>, P1 Galerkin)</h3>
      <p>
        Exact analytic series value at center: <code>u_exact(0.5, 0.5) = 0.07367110205303597</code>.
        <code>scikit-fem 13.1.0</code> ran on identical <code>DelaunayMesh2D</code> vertices and triangles
        exported by <code>physics_engine</code>. Starred C99 times include the macOS process spawn floor.
        At <code>N=32</code>, C99 emit took <code>4.40 ms</code> and <code>clang -O3</code> compile took
        <code>112.52 ms</code>; <code>DelaunayMesh2D.rectangle</code> built the mesh in <code>0.98 ms</code>
        (down from <code>1,196.82 ms</code>), beating cached <code>dolfinx</code> (<code>2.49 ms</code>).
      </p>
      {v1_table}

      <h3>Vertical 2 — Ghia et al. (1982) Lid-Driven Cavity (<code>Re=100</code>, <code>64x64</code>, <code>4,800</code> steps)</h3>
      <p>
        Reference centerline minimum from Ghia, Ghia &amp; Shin (1982) Table I (<code>129x129</code> multigrid,
        with an unverified-transcription flag in <code>simulation/datasets/cavity_ghia.py</code>):
        <code>u_min = -0.21090</code> at <code>y = 0.4531</code>. Geometric V-cycle MGPCG cut emitted C99
        runtime from <code>138,295.6 ms</code> to <code>2,857.6 ms</code> (<code>48.4x</code> faster),
        beating cached <code>OpenFOAM v2512 icoFoam</code> by <code>56.6x</code> (<code>14.3x</code> less RAM)
        and finishing faster than the live <code>SciPy splu</code> stand-in (<code>3,398.9 ms</code>,
        <code>32.4x</code> less RAM). Centerline <code>u</code> agrees with <code>SciPy splu</code> to
        <code>4.97e-11</code> and <code>v</code> agrees to <code>4.92e-11</code>.
      </p>
      {v2_table}
      <p>Live numerical reference stand-in (separate from third-party CFD suites):</p>
      {v2_standin}

      <h3>Vertical 3 — Open Quantum Lindblad Master Equation</h3>
      <p>
        Ground truth: <code>QuTiP 5.3.1 mesolve</code> at <code>atol=1e-13, rtol=1e-12</code>. Starred C99
        times include the macOS spawn floor (emit <code>0.048-0.077 ms</code>, compile
        <code>96.54-115.83 ms</code>). On the 2,000-step cases, emitted C99 runs <code>2.90x</code> faster
        than warm <code>QuTiP</code> on the 2-level qubit and <code>2.19x</code> faster on the 4-level cavity,
        using <code>87x</code> less RSS (<code>1.22 MB</code> vs <code>106.17 MB</code>).
      </p>
      {v3_table}
    </section>

    <section class="block">
      <h2>6. Verticals 4-6: ODEs, Acoustics FDTD &amp; Symbolic Euler-Lagrange</h2>
      <h3>Vertical 4 — Nonlinear / Chaotic ODE &amp; Mechanics</h3>
      <p>
        <code>ROD_PENDULUM.scene</code> uses Earth model <code>g = 9.8202 m/s&#178;</code>; SciPy and MuJoCo
        runs used standard <code>g = 9.80665 m/s&#178;</code>. Both pre-upgrade V4 emitter gaps are closed:
        <code>ROD_PENDULUM.scene</code> emits a full watch-triggered loop stopping at step 1,030
        (<code>stop_window = [1.029, 1.030] s</code>, <code>5.16 ms</code>, compile <code>153.78 ms</code>),
        and <code>FRONTIER_HENON_HEILES_CHAOS.scene</code> emits and runs <code>yoshida4</code> in ISO C99
        (<code>5.77 ms</code>, compile <code>181.8 ms</code>), <code>2.0x</code> faster than SciPy
        <code>RK45</code> and <code>28.6x</code> faster than <code>Radau</code>.
      </p>
      {v4_table}

      <h3>Vertical 5 — 2D Acoustic FDTD with CSG Circular Baffle (<code>334</code> steps)</h3>
      <p>
        Rigid walls, <code>c0 = 343 m/s</code>, <code>rho0 = 1.225 kg/m&#179;</code>, circular baffle at
        <code>(0.5, 0.5, r=0.14)</code>. Starred C99 times include the macOS spawn floor (emit/compile:
        <code>4.40 / 160.23 ms</code> at <code>48x48</code>; <code>11.18 / 143.36 ms</code> at
        <code>80x80</code>). At <code>80x80</code>, C99 reaches <code>255.56 Mcell&#183;steps/s</code>:
        <code>2.57x</code> faster than vectorized NumPy and <code>33.5x</code> faster than cached
        <code>OpenFOAM acousticFoam</code> (<code>40.1x</code> less RAM).
      </p>
      {v5_table}
      <p>Live numerical reference stand-in (separate from third-party acoustics suites):</p>
      {v5_standin}

      <h3>Vertical 6 — Symbolic Euler-Lagrange (Double Pendulum &amp; Turning Hoop)</h3>
      <p>
        Both implicit-midpoint action worlds compile and execute in ISO C99 after the <code>pe_step</code> fix.
        On Double Pendulum, emitted C99 (<code>91.74 ms</code>) is <code>1.51x</code> faster than SymPy fixed
        RK4 (<code>138.14 ms</code>) with <code>87.6x</code> less RAM. On Turning Hoop, emitted C99
        (<code>18.88 ms</code>, <code>264,816 steps/s</code>) is <code>2.27x</code> faster than SymPy plus
        <code>DOP853</code> and <code>14.1x</code> faster than SymPy fixed RK4 with <code>96.3x</code> less RAM.
        Static SI checking (<code>E409</code>) in <code>physics_engine.compile_scene()</code> catches both
        negative tests: <code>1 m * sin(theta_1) + 1 s</code> and <code>10 rad/s^2 * t</code>.
      </p>
      {v6_table}
    </section>

    <section class="block">
      <h2>7. Vertical 7: 2D/3D/4D Deformable Meshes, OpenUSD &amp; OBJ</h2>
      <p>
        Horizon <code>T = 1.0 s</code> (60 frames). Cloth and tesseract used 360 substeps; solid tet cube
        used 480 substeps. Serial emitted C99 beats <code>MuJoCo 4.2.0</code> on all 3D deformable cases:
        cloth runs <code>33.3x</code> faster kernel (<code>23.5x</code> proc wall, <code>49.5x</code> less RAM)
        than <code>implicitfast</code>, and tet runs <code>14.0x</code> faster kernel (<code>6.41x</code> proc wall,
        <code>42.9x</code> less RAM, <code>7.5x</code> lower volume drift). Starred C99 process times include the
        macOS spawn floor (compile times: cloth <code>123.99 ms</code>, tet <code>108.81 ms</code>, tesseract
        <code>139.84 ms</code>).
      </p>
      {v7_table}
      <h3>OpenUSD (<code>#usda 1.0</code>) &amp; Wavefront OBJ Exports</h3>
      {v7_export_table}
    </section>

    <section class="block">
      <h2>8. Vertical 8: Optimization, Saltelli Sobol UQ, V&amp;V 20 &amp; Executable FMI 2.0</h2>
      <p>
        Problem: 2D staggered-baffle acoustic silencer duct (<code>24x24</code>, 120 steps at
        <code>dt = 1.5e-5 s</code> to <code>0.0018 s</code>, baseline energy <code>3.04349618e-07 J</code>).
        UQ uses Saltelli base <code>N = 16</code> (64 total evaluations). All <code>uq_scene</code> summary
        statistics retain full IEEE 754 float64 precision (exact JSON: <code>mean=3.053504646870876e-07</code>,
        <code>std=2.5100187415749515e-08</code>, <code>p05=2.735204588695044e-07</code>,
        <code>p50=3.0251523546545944e-07</code>, <code>p95=3.4546457328940187e-07</code>).
      </p>
      {v8_opt}
      {v8_uq}
      <div class="grid-2">
        <div class="card">
          <h3>ASME V&amp;V 20 Certificate (<code>certify_scene</code>)</h3>
          <p>
            <code>682.46 ms</code>, <code>71.77 MB</code> RSS. Produces a <code>7,929</code> B HTML report
            (SHA-256 prefix <code>92e66726311612ab</code>) with 8 logged assumptions, 3/4 checks passed,
            and verdict <code>NEEDS_REVIEW</code> (<code>p = 0.6572</code>, <code>GCI_fine = 23.735%</code>).
          </p>
        </div>
        <div class="card">
          <h3>Executable FMI 2.0 FMU (<code>export_fmu_bundle</code>)</h3>
          <p>
            <code>61.19 ms</code> export (<code>modelDescription.xml</code> <code>1,107</code> B,
            <code>sources/model.c</code> <code>21,274</code> B, <code>executable_step=True</code>,
            <code>kernel_kind=acoustic_box</code>, 4 scalar vars). Shared library compile took
            <code>183.95 ms</code>. A <code>dlopen</code> C harness stepping 120 calls to
            <code>fmi2DoStep</code> finished in <code>5.83 ms</code> median (<code>1.33 MB</code> RSS)
            with final energy <code>3.0434961839829764e-07 J</code> vs PE reference
            <code>3.043496183982979e-07 J</code> (<code>abs_err=2.65e-22 J</code>,
            <code>rel_err=8.70e-16</code>).
          </p>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>9. Verticals 9-10: Interop, Phase-Space Analytics, Theory &amp; Footprint</h2>
      <h3>Bidirectional Artifact Interop Round-Trips</h3>
      {v9_interop}

      <h3>Quantitative Phase-Space Analytics (<code>analyze_phase_space</code>)</h3>
      {v9_phase}

      <h3>Theory Classification &amp; Package Footprint</h3>
      <p>
        <code>compile_scene(A_CHANGED_ALPHA.scene)</code> returns <code>ok=True</code>,
        <code>tier_stated='16b'</code>, <code>tier_needed='16b'</code>, and
        <code>action_summary['theory'] = 'quantum_mechanics'</code>. Default <code>infer_theory</code> at
        <code>precision=0 m</code> returns <code>'core'</code> (and <code>'Newtonian'</code> at
        <code>precision=1e-6 m</code>). The <code>0.2.0</code> wheel measures <code>6,955,978</code> B
        (<code>6.634 MiB</code>; <code>19,719,397</code> B unpacked) with zero core runtime dependencies,
        <code>500</code> registered assumptions, and <code>bool(UNDECIDED)</code> raising as required by
        <code>A0.11</code>.
      </p>
    </section>

    <section class="block">
      <h2>10. Vertical 12: Historical 6-App Direct-Object Verification (<code>bfe06b559</code>)</h2>
      <p>
        Wheel reinstalled into <code>.venv/</code>: <code>physics_engine-0.2.0-py3-none-any.whl</code>
        (<code>6,968,761</code> B, SHA-256
        <code>da3be6406e5fccc4adfec1b24a1054d3ef702800ba8f0e80081dbc709ddba6ad</code>). Results come from
        <code>vertical_12_final_direct_object_bfe06b559</code> in <code>results.json</code>. All three
        defects flagged during this pass are closed on <code>4d1752b24</code> (Section 11).
      </p>
      {v12_overview}

      <h3>FMPy 0.3.32 (<code>darwin64</code>, <code>arm64</code>)</h3>
      <p>
        Outputs carry <code>initial="calculated"</code> without <code>start="0"</code>,
        <code>&lt;ModelStructure&gt;&lt;InitialUnknowns&gt;</code> lists every output, and
        <code>sources/model.c</code> exports <code>fmi2CancelStep</code>. The coupled acoustic baffle scene
        still emits a schema-valid stub kernel (<code>state0=0.0</code>).
      </p>
      {v12_fmpy}

      <h3>MuJoCo 4.2.0 MJCF &amp; URDF Round-Trips</h3>
      {v12_mujoco}

      <h3>FreeCAD 26.3.0 CAD-to-Simulation Pipeline</h3>
      <p>
        Parametric solid: <code>[0, 1] x [0, 1] x [0, 0.2]</code> plate with centered hole
        (<code>r=0.2</code>), exact volume <code>0.17486726</code>, face area <code>0.87433629</code>,
        <code>plate_with_hole.stl</code> (<code>268</code> facets, <code>13,484</code> B), exported in
        <code>18.35 ms</code> (<code>93.06 MB</code> RSS).
      </p>
      {v12_freecad}

      <h3>ParaView 6.2.1 (<code>pvpython</code>) Interoperability</h3>
      <p>
        Offscreen <code>Cool to Warm</code> render of <code>poisson16.vtu</code> succeeded
        (<code>640x480</code>, <code>49,242</code> B, <code>746.58 ms</code>,
        <code>mean_rgb=0.41982</code>, <code>rms_contrast=0.13151</code>).
      </p>
      {v12_paraview}

      <h3>Blender 5.3.1 Live <code>24x24</code> Cloth &amp; USD / OBJ / GLB Interoperability</h3>
      <p>
        Combined <code>.usda</code> render succeeded headless via <code>BLENDER_WORKBENCH</code>
        (<code>640x480</code>, <code>166,875</code> B, <code>239.03 ms</code>,
        <code>mean_rgb=0.13645</code>, <code>rms_contrast=0.22599</code>,
        <code>non_black_frac=0.34046</code>). <code>import_glb_mesh</code> round-tripped both
        <code>.glb</code> files (<code>cloth</code>: <code>576</code> v / <code>1,058</code> tris;
        <code>tet</code>: <code>64</code> v / <code>108</code> tris, both with normals and colors).
      </p>
      {v12_blender_cloth}
      {v12_blender_interop}

      <h3>Gmsh 5.0.0-git Meshing &amp; <code>10/10</code> <code>gmsh -check</code></h3>
      <p>
        All 4 Gmsh meshes imported into <code>FEMSolver2D.solve_poisson</code> with zero degenerate
        triangles (<code>unit_square</code> <code>u_max=0.07363028</code>,
        <code>square_with_hole</code> <code>u_max=0.01734702</code>). All <code>10/10</code> exports and
        re-exports passed <code>gmsh -check</code> with return code <code>0</code>, <code>0</code> errors,
        and <code>0</code> warnings.
      </p>
      {v12_gmsh}
    </section>

    <section class="block">
      <h2>11. Vertical 13: Self-Contained 11-Experiment Suite &amp; Defect Closures (<code>4d1752b24</code>)</h2>
      <p>
        Final wheel installed in <code>.venv/</code>: <code>physics_engine-0.2.0-py3-none-any.whl</code>
        from commit <code>4d1752b24</code> (<code>7,081,573</code> B, <code>__all__=200</code>, SHA-256
        <code>6ae05290e7a594c4d2a3b2309b9352856b62b829199fde404482f74d89e82f58</code>). Measurements come
        from <code>vertical_13_self_contained_suite_4d1752b24</code> in <code>results.json</code> and
        <code>experiments/README.md</code> (<code>11</code> experiment directories, <code>36</code>
        sub-experiments: <code>20</code> live runs on <code>4d1752b24</code> and <code>16</code> archived
        asset slices from <code>928146c28</code> and <code>bfe06b559</code>).
      </p>
      <h3>Closure of All Three Prior <code>bfe06b559</code> Defects</h3>
      {v13_closures}

      <h3>11-Experiment / 36-Sub-Experiment Overview</h3>
      {v13_suite_overview}

      <h3>Turbulent, Compressible &amp; Reacting CFD Kernels (C99 Warm Timing)</h3>
      {v13_kernels}

      <h3>Sparse AMG, Direct Factorizations &amp; Live <code>MPICH 4.3.2</code></h3>
      {v13_amg_mpi}

      <h3>3D Adaptive FEM, Deformables, Path Tracing, UnifiedWorld &amp; Scheduling</h3>
      <p>
        <code>AdaptiveTetMesh3D</code> and <code>FEMSolver3D</code> converge at order
        <code>1.8211</code> (<code>n=4&#8594;8</code>) and <code>1.9384</code>
        (<code>n=8&#8594;12</code>) with minimum dihedral angle <code>45.0&#176;</code>; local refinement
        expands <code>384</code> tets to <code>540</code> conforming tets, and <code>gmsh -check</code> on
        <code>cube_n8_v41.msh</code> (<code>88,041</code> B) reports <code>0</code> errors and
        <code>0</code> warnings.
      </p>
      <p>
        Cloth self-collision BVH detects <code>75</code> contacts with <code>0</code> non-adjacent pairs
        closer than <code>0.06 m</code> (<code>min_dist=0.11365 m</code>), whereas turning self-collision
        off leaves <code>1</code> pair below <code>0.06 m</code> (<code>min_dist=0.04645 m</code>).
        <code>MeshSculptor</code> runs all 6 brushes (<code>grab</code>, <code>inflate</code>,
        <code>smooth</code>, <code>pinch</code>, <code>flatten</code>, <code>crease</code>) on
        <code>162</code> vertices (<code>19</code> verts touched per stroke, <code>0.25-0.32 ms</code> per
        brush, <code>undo_ok=True</code>, <code>redo_max_error=0.0</code>). The C99 OpenMP path tracer
        renders a <code>320x240</code>, <code>32 spp</code> Cornell scene (<code>1,260</code> tris,
        <code>191,375</code> B) in <code>1.017 s</code> (<code>1.533 s</code> wall,
        <code>mean_luma=186.57</code>).
      </p>
      <p>
        <code>UnifiedWorld</code> blind obstacle swap moves the obstacle from <code>x=-0.45</code> to
        <code>x=+0.45</code> with <code>355</code> vs <code>350</code> contacts, shifting cloth center of
        mass by <code>+0.1610 m</code> (<code>opposite_deflection_verified=True</code>). Enabling two-way
        discrete-continuum coupling excites acoustic pressure to <code>9.41e-04 Pa</code>
        (<code>acoustic_energy=6.73e-11 J</code> vs <code>0.0</code> uncoupled). Concurrent
        <code>ContextVar</code> regime isolation passes with <code>errors=[]</code> and restores on exit,
        and <code>parallel_dag</code> wave analysis extracts <code>1.454x</code>
        (<code>EMERGENT_COUPLED_VIBRO_ACOUSTIC_EVENT.scene</code>, <code>5</code> waves) and
        <code>2.538x</code> (<code>EMERGENT_BENT_SWARM_ESCAPE.scene</code>, <code>5</code> waves) speedup
        bounds.
      </p>
    </section>

    <section class="block">
      <h2>12. Reproducible Public Suite B1-B11 (<code>09fe9d808</code>)</h2>
      <p>
        Idle-host verification run via <code>tools/bench/public_suite/run_suite.py --repeats 7 --verify-accuracy</code>
        saved to <code>artifacts/benchmarks/public_suite_final/results.json</code>:
        <code>passed=11/11</code>, <code>disqualified=0</code>. Rebuilt wheel:
        <code>physics_engine-0.2.0-py3-none-any.whl</code> (<code>7,244,845</code> B,
        <code>__all__=246</code>, SHA-256
        <code>0f90ae388be552ee3ec3fc739d32c0b3540026bdfe021710064bfb39b25ab477</code>),
        clean-venv smoke test passed on <code>NONLINEAR_3D_HYPERELASTIC_CONTACT_FEM.scene</code>,
        <code>UNSTRUCTURED_3D_BODYFITTED_FVM.scene</code>, and live <code>Apple M1 Pro</code> Metal GPU detection.
      </p>
      {public_suite_table}
      <p>
        Horizon and language additions merged at <code>09fe9d808</code>: five 3D <code>.scene</code> constructs
        (<code>fluid_box_3d</code>, <code>reacting_flow_3d</code>, <code>elasticity_fem3d</code>,
        <code>nonlinear_fem3d</code>, <code>unstructured_cfd_3d</code>), live Apple Metal GPU compute plus
        CUDA/WGSL text emitters, four-level blind-contact <code>LONGFORM_MULTILEVEL_BLIND_CASCADE.scene</code>
        with external <code>flange_deflector.stl</code> (<code>3,480</code> BVH tris, <code>8,301</code> contacts,
        <code>0.1875 s</code> dual-mic causal delay), and populated <code>phase_analytics.json</code>
        across <code>1,104 / 1,120</code> standalone worlds (<code>98.57%</code>). Visual audit covered
        <code>1,112 / 1,112</code> valid MP4s across <code>56</code> contact sheets with
        <code>0</code> corrupt files.
      </p>
    </section>

    <section class="block">
      <h2>13. Open Commercial Gaps &amp; Remaining Items</h2>
      {gaps_list}
    </section>
"""
