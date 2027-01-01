"""Packageable CLI entry point (`world`) for the verified physics compiler and SDK.

Exposes declarative `.scene` checking, execution, Python interval emission, symbolic principles,
theory-tree inference, assumption lookup, dataset inspection, world listing, and the MCP server
using the standard library and `simulation.api.sdk` alone.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from simulation.api import (
    assumptions_explorer as explorer_mod,
    engineering as eng_mod,
    exec_bundle as bundle_mod,
    exporters as exporters_mod,
    fitting as fitting_mod,
    interop as interop_mod,
    sdk,
    sweep as sweep_mod,
    verifier as verifier_mod,
)


def _read_source(target: str) -> tuple[str, str, Path | None]:
    if target == "-":
        return sys.stdin.read(), "<stdin>.scene", None
    p = Path(target)
    if not p.exists():
        raise FileNotFoundError(f"no such file: {target}")
    return p.read_text(encoding="utf-8"), str(p), p.parent


def _print_json(payload) -> None:
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, dispatch the `world` subcommand, and return the process exit code."""
    parser = argparse.ArgumentParser(
        prog="world",
        description="First-principles verified physics compiler, solver, and epistemic CLI.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="Lex, parse, link, check, and lower a .scene file.")
    p_check.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_check.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_run = sub.add_parser("run", help="Compile and run a .scene file, saving the unified verbose bundle + phase.svg.")
    p_run.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_run.add_argument("--backend", choices=("reference", "emitted-py"), default="reference")
    p_run.add_argument("--out", default=None, help="Unified bundle directory (default: artifacts/runs/<stem>/).")
    p_run.add_argument("--quiet", action="store_true", help="Skip 01..07 stage files (still writes solution, phase.svg, video_input.json).")
    p_run.add_argument("--video", action="store_true", help="Also render film.mp4 inside the run bundle.")
    p_run.add_argument("--no-video", action="store_true", help="Skip MP4 rendering (default for world run).")
    p_run.add_argument("--no-bundle", action="store_true", help="Do not write the unified output bundle directory.")
    p_run.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_phase = sub.add_parser("phase", help="Generate mandatory directed phase-space SVG (including fault diagrams).")
    p_phase.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_phase.add_argument("--out", default=None, help="Output SVG path (default: <stem>_phase.svg).")
    p_phase.add_argument("--json", action="store_true", help="Emit JSON payload including SVG.")

    p_exec = sub.add_parser(
        "exec",
        help="Turnkey compile + solve + export unified verbose bundle (00..08 stages, phase.svg, video_input.json, player.html, film.mp4).",
    )
    p_exec.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_exec.add_argument("--out", default=None, help="Output directory (default: <stem>_out).")
    p_exec.add_argument("--quiet", action="store_true", help="Skip 01..07 stage files (still writes solution, phase.svg, video_input.json).")
    p_exec.add_argument("--no-video", action="store_true", help="Skip MP4 rendering.")
    p_exec.add_argument("--audio", action="store_true", help="Mux physics-driven audio into film.mp4.")
    p_exec.add_argument("--fps", type=int, default=30, help="Video frame rate (default 30).")
    p_exec.add_argument("--size", default="1280x720", help="Video frame size WxH (default 1280x720).")
    p_exec.add_argument("--json", action="store_true", help="Emit JSON manifest.")

    p_emit = sub.add_parser("emit", help="Emit straight-line, MPI, or GPU kernel code (python, c, c-omp, c-mpi, wgsl, metal, cuda).")
    p_emit.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_emit.add_argument("--target", choices=("python", "c", "c-omp", "c-mpi", "wgsl", "metal", "cuda"), default="python")
    p_emit.add_argument("--json", action="store_true", help="Emit JSON metadata and source.")

    p_compile = sub.add_parser("compile", help="Compile a .scene file (ODE or general PDE) to a standalone native C99 executable binary.")
    p_compile.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_compile.add_argument("-o", "--out", required=True, help="Output native executable binary path.")
    p_compile.add_argument("--opt", type=int, default=3, choices=(0, 1, 2, 3), help="Compiler optimization level.")
    p_compile.add_argument("--cc", default=None, help="Optional C99 compiler executable (default: cc/clang/gcc).")
    p_compile.add_argument("--keep-c", action="store_true", help="Keep the intermediate C99 source next to the binary.")
    p_compile.add_argument("--openmp", action="store_true", help="Emit OpenMP parallel loops and compile with -fopenmp if supported.")
    p_compile.add_argument("--compare", action="store_true", help="Run Python vs C99 numerical parity & speedup comparison.")
    p_compile.add_argument("--json", action="store_true", help="Emit JSON metadata.")

    p_cmpc = sub.add_parser("compare-c", help="Compare pure-Python solver vs compiled native C99 binary (parity + speedup).")
    p_cmpc.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_cmpc.add_argument("--opt", type=int, default=3, choices=(0, 1, 2, 3))
    p_cmpc.add_argument("--cc", default=None)
    p_cmpc.add_argument("--openmp", action="store_true")
    p_cmpc.add_argument("--json", action="store_true")

    p_cond = sub.add_parser(
        "export-conditioning",
        help="Export physics-locked G-buffers (depth/normals/optical_flow/masks .npy + camera_extrinsics.json + audio.wav).",
    )
    p_cond.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_cond.add_argument("--out", required=True, help="Output directory for conditioning tensors.")
    p_cond.add_argument("--frames", type=int, default=32, help="Target number of frames (default 32).")
    p_cond.add_argument("--json", action="store_true", help="Emit JSON summary.")

    p_usd = sub.add_parser(
        "export-usd",
        help="Export any .scene world to pure-ASCII OpenUSD (#usda 1.0) with animated Xform/Mesh timeSamples.",
    )
    p_usd.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_usd.add_argument("--out", required=True, help="Output .usda file path.")
    p_usd.add_argument("--frames", type=int, default=120, help="Maximum timeSample frames (default 120).")
    p_usd.add_argument("--json", action="store_true", help="Emit JSON summary.")

    p_bundle = sub.add_parser("bundle-app", help="Package any .scene world into a single-file runnable .pyz app.")
    p_bundle.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_bundle.add_argument("-o", "--out", required=True, help="Output .pyz file path.")
    p_bundle.add_argument("--json", action="store_true", help="Emit JSON metadata.")

    p_mat = sub.add_parser("materials", help="List or inspect primary-source SI engineering materials.")
    p_mat.add_argument("--category", default=None, help="Filter by category (gas, liquid, metal, dielectric, etc.).")
    p_mat.add_argument("--name", default=None, help="Inspect one material by exact key.")
    p_mat.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_bench = sub.add_parser("benchmark", help="Run NAFEMS / ASME V&V 20 accuracy/throughput & C99 speedup benchmarks.")
    p_bench.add_argument("--vv20", action="store_true", help="Run extended ASME V&V 20 eigenmode & 2D PDE C99 parity suite.")
    p_bench.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_princ = sub.add_parser("principles", help="Derive Euler-Lagrange/Noether principles and assumptions.")
    p_princ.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_princ.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_th = sub.add_parser("theory", help="Infer theory-tree placement, omitted corrections, or handover map.")
    p_th.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_th.add_argument("--precision", type=float, default=None, help="Precision threshold in metres.")
    p_th.add_argument("--verify", action="store_true", help="Run candidate theories and compare.")
    p_th.add_argument("--map", action="store_true", help="Print adaptive handover validity map.")
    p_th.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_assump = sub.add_parser("assumptions", help="Inspect registered A<tier>.<n> assumptions.")
    p_assump.add_argument("--id", dest="aid", default=None, help="Exact assumption ID (e.g. A0.7).")
    p_assump.add_argument("--tier", default=None, help="Filter by tier label (e.g. 0, 10, 11a).")
    p_assump.add_argument("--query", default=None, help="Case-insensitive substring search.")
    p_assump.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_ds = sub.add_parser("datasets", help="Inspect primary-source empirical datasets.")
    p_ds.add_argument("--key", default=None, help="Inspect one dataset by key.")
    p_ds.add_argument("--query", default=None, help="Case-insensitive substring search.")
    p_ds.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_tree = sub.add_parser("tree", help="Print the two-axis theory tree and open physics gaps.")
    p_tree.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_worlds = sub.add_parser("worlds", help="List .scene programs in worlds/.")
    p_worlds.add_argument("--category", default=None, help="Filter by subdirectory (e.g. action, fields, tier0).")
    p_worlds.add_argument("--json", action="store_true", help="Emit JSON output.")

    sub.add_parser("mcp", help="Run the stdio JSON-RPC Model Context Protocol server.")

    p_serve = sub.add_parser("serve", help="Run the local HTTP workbench and PES1 trajectory server.")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1).")
    p_serve.add_argument("--port", type=int, default=8765, help="TCP port (default 8765).")

    p_sweep = sub.add_parser("sweep", help="Sweep a parameter or step size across values and report convergence.")
    p_sweep.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_sweep.add_argument("--param", required=True, help="Parameter name ('step', 'let' name, or '{name}').")
    p_sweep.add_argument("--values", required=True, help="Comma-separated values (e.g. '0.04 s,0.02 s,0.01 s').")
    p_sweep.add_argument("--backend", choices=("reference", "emitted-py"), default="reference")
    p_sweep.add_argument("--csv", dest="csv_path", default=None, help="Optional path to export sweep CSV.")
    p_sweep.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_verify = sub.add_parser("verify", help="Score a candidate .scene file on [0.0, 1.0] with repair feedback.")
    p_verify.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_verify.add_argument("--backend", choices=("reference", "emitted-py"), default="reference")
    p_verify.add_argument("--keywords", default="", help="Comma-separated required keywords.")
    p_verify.add_argument("--dataset", default=None, help="Required dataset key.")
    p_verify.add_argument("--principles", action="store_true", help="Require symbolic principles analysis.")
    p_verify.add_argument("--conservation", action="store_true", help="Require conservation check.")
    p_verify.add_argument("--emittable", action="store_true", help="Require pure-Python interval emission.")
    p_verify.add_argument("--no-run", action="store_true", help="Skip execution stage.")
    p_verify.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_cmp = sub.add_parser("compare-universe", help="Compare Our Universe vs a Bent/Lifted Universe.")
    p_cmp.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_cmp.add_argument("--bend", action="append", default=[], help="Initial bend as 'ID=VALUE' (repeatable).")
    p_cmp.add_argument("--bend-at", action="append", default=[], help="Mid-run bend as 'TIME:ID=VALUE' (repeatable).")
    p_cmp.add_argument("--lift", action="append", default=[], help="Lift assumption ID in creative mode (repeatable).")
    p_cmp.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_aspace = sub.add_parser("assumption-space", help="Export the complete assumption dependency and bend graph.")
    p_aspace.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_fit = sub.add_parser("fit", help="Fit named `let` parameters against target observations with covariance.")
    p_fit.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_fit.add_argument(
        "--param",
        action="append",
        required=True,
        help="Parameter spec as 'name=start' or 'name=start:low:high' (repeatable).",
    )
    p_fit.add_argument(
        "--target",
        action="append",
        required=True,
        help="Target observation as 'answer=value:sigma' (repeatable).",
    )
    p_fit.add_argument("--backend", choices=("reference", "emitted-py"), default="reference")
    p_fit.add_argument("--max-evals", type=int, default=60)
    p_fit.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_opt = sub.add_parser("optimize", help="Optimize named `let` parameters to minimize/maximize/match an `ask`.")
    p_opt.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_opt.add_argument("--param", action="append", required=True, help="name=start:lo:hi (repeatable).")
    p_opt.add_argument("--target", required=True, help="Name of target `ask` readout.")
    p_opt.add_argument("--minimize", action="store_true", help="Minimize target answer (default).")
    p_opt.add_argument("--maximize", action="store_true", help="Maximize target answer.")
    p_opt.add_argument("--match", type=float, default=None, help="Match exact target value.")
    p_opt.add_argument("--method", choices=("coordinate", "bfgs"), default="coordinate", help="Optimizer algorithm.")
    p_opt.add_argument("--max-evals", type=int, default=36)
    p_opt.add_argument("--json", action="store_true")

    p_uq = sub.add_parser("uq", help="Run LHS or Sobol uncertainty quantification and sensitivity analysis.")
    p_uq.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_uq.add_argument("--uncertain", action="append", required=True, help="name=mean:sigma (repeatable).")
    p_uq.add_argument("--samples", type=int, default=24)
    p_uq.add_argument("--method", choices=("lhs", "sobol"), default="lhs")
    p_uq.add_argument("--seed", type=int, default=42)
    p_uq.add_argument("--json", action="store_true")

    p_cert = sub.add_parser("certify", help="Generate an auditable V&V verification certificate.")
    p_cert.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_cert.add_argument("--out", default=None, help="Optional JSON output path.")
    p_cert.add_argument("--report", default=None, help="Optional HTML audit report output path.")
    p_cert.add_argument("--json", action="store_true")

    p_grade = sub.add_parser("grade", help="Auto-grade student .scene submission(s) against a JSON rubric.")
    p_grade.add_argument("file", help="Path to submission .scene file (or directory when --batch is set).")
    p_grade.add_argument("--rubric", required=True, help="Path to rubric JSON file.")
    p_grade.add_argument("--batch", action="store_true", help="Grade every *.scene inside directory.")
    p_grade.add_argument("--csv", dest="csv_out", default=None, help="Optional Canvas/Moodle CSV gradebook path.")
    p_grade.add_argument("--json", action="store_true")

    p_fmu = sub.add_parser("fmu", help="Export an FMI 2.0 Co-Simulation skeleton bundle.")
    p_fmu.add_argument("file", help="Path to a .scene file.")
    p_fmu.add_argument("--out", required=True, help="Output directory for FMU bundle.")
    p_fmu.add_argument("--name", default="PhysicsEngineModel", help="FMI modelName identifier.")
    p_fmu.add_argument("--json", action="store_true")

    p_imp = sub.add_parser(
        "import-artifact",
        help="Import Gmsh .msh, VTK/VTU, OpenFOAM field, MJCF, URDF, glTF/GLB, or STEP artifacts.",
    )
    p_imp.add_argument("input", help="Path to input artifact file.")
    p_imp.add_argument(
        "--format",
        choices=("gmsh", "vtk", "vtu", "openfoam-field", "mjcf", "urdf", "glb", "gltf", "step"),
        default=None,
        help="Artifact format (auto-detected from extension or header when omitted).",
    )
    p_imp.add_argument("-o", "--out", default=None, help="Optional output file path (JSON or .scene).")
    p_imp.add_argument("--stop-time", type=float, default=2.0, help="Simulation stop time for imported MJCF/URDF scenes.")
    p_imp.add_argument("--dim", type=int, default=2, choices=(2, 3), help="Mesh dimension for STEP CAD import (2 or 3).")
    p_imp.add_argument("--lc", type=float, default=None, help="Optional maximum element size for STEP CAD meshing.")
    p_imp.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_exp = sub.add_parser(
        "export-artifact",
        help="Export to Gmsh .msh (v2.2/v4.1), ParaView .vtu, OpenFOAM case, MJCF, URDF, or glTF/GLB.",
    )
    p_exp.add_argument("input", help="Path to input .scene or JSON mesh/fluid config file.")
    p_exp.add_argument(
        "--format",
        required=True,
        choices=(
            "gmsh-2.2",
            "gmsh-4.1",
            "gmsh-binary",
            "vtu",
            "vtu-binary",
            "xdmf",
            "openfoam",
            "mjcf",
            "urdf",
            "glb",
            "gltf",
        ),
        help="Target production format.",
    )
    p_exp.add_argument("-o", "--out", required=True, help="Output file or directory path.")
    p_exp.add_argument("--json", action="store_true", help="Emit JSON metadata.")

    p_ask = sub.add_parser(
        "ask",
        help="Generate, self-repair, solve, and render a .scene physics world from natural language.",
    )
    p_ask.add_argument("prompt", help="Natural-language physics prompt.")
    p_ask.add_argument("--backend", choices=("mlx", "hf"), default="mlx")
    p_ask.add_argument("--model", default=None, help="Optional local .safetensors directory or model ID.")
    p_ask.add_argument("--out", default=None, help="Deterministic output bundle directory.")
    p_ask.add_argument("--no-video", action="store_true", help="Skip automatic MP4 video rendering.")
    p_ask.add_argument("--constrained", action="store_true", help="Enable EBNF grammar-constrained decoding.")
    p_ask.add_argument("--override", action="append", default=[], help="Override assumed default as key=value.")
    p_ask.add_argument("--max-repairs", type=int, default=3)

    args = parser.parse_args(argv)

    if args.cmd == "ask":
        repo_root = Path(__file__).resolve().parents[2]
        ask_script = repo_root / "tools" / "language" / "ask_model.py"
        if not ask_script.is_file():
            print("world ask requires the repository tools/language/ask_model.py and optional MLX/HF backend.", file=sys.stderr)
            return 2
        import importlib.util

        spec = importlib.util.spec_from_file_location("ask_model_cli", str(ask_script))
        mod = importlib.util.module_from_spec(spec)
        assert spec is not None and spec.loader is not None
        spec.loader.exec_module(mod)
        fwd = [args.prompt, "--backend", args.backend, "--max-repairs", str(args.max_repairs), "--exec"]
        if args.model:
            fwd.extend(["--model", args.model])
        if args.out:
            fwd.extend(["--out", args.out])
        if not args.no_video:
            fwd.append("--video")
        if args.constrained:
            fwd.append("--constrained")
        for ov in args.override:
            fwd.extend(["--override", ov])
        return int(mod.main(fwd))

    if args.cmd == "mcp":
        from simulation.api.mcp_server import main as mcp_main

        return mcp_main([])

    if args.cmd == "serve":
        from simulation.api.server import serve as serve_workbench

        return serve_workbench(host=args.host, port=args.port)

    if args.cmd == "assumption-space":
        graph = explorer_mod.assumption_space_graph()
        if args.json:
            _print_json(graph)
        else:
            c = graph["counts"]
            print(
                f"assumptions={c['total']} bendable={c['bendable']} "
                f"mid_run={c['mid_run_bendable']} edges={c['edges']}"
            )
        return 0

    if args.cmd == "tree":
        payload = sdk.theory_tree()
        if args.json:
            _print_json(payload)
        else:
            for key, node in payload["nodes"].items():
                parent = node["parent"] or "ROOT"
                print(f"{key:22s} <- {parent:18s} | {node['name']}")
        return 0

    if args.cmd == "assumptions":
        try:
            if args.aid:
                row = sdk.get_assumption(args.aid)
                _print_json(row) if args.json else print(f"{row['id']} [{row['kind']}]: {row['title']}\n{row['statement']}")
            else:
                rows = sdk.list_assumptions(tier=args.tier, query=args.query)
                if args.json:
                    _print_json(rows)
                else:
                    for row in rows:
                        print(f"{row['id']:10s} [{row['kind']:12s}] {row['title']}")
            return 0
        except KeyError as err:
            print(str(err), file=sys.stderr)
            return 1

    if args.cmd == "datasets":
        try:
            if args.key:
                ds = sdk.get_dataset(args.key)
                if args.json:
                    _print_json(ds)
                else:
                    print(f"{ds['key']}: {ds['title']} ({ds['source']['citation']})")
                    for label, rec in ds["measurements"].items():
                        print(f"  - {label}: {rec['kind']}")
            else:
                rows = sdk.list_datasets(query=args.query)
                if args.json:
                    _print_json(rows)
                else:
                    for row in rows:
                        print(f"{row['key']:28s} ({row['record_count']:2d} records)  {row['title']}")
            return 0
        except KeyError as err:
            print(str(err), file=sys.stderr)
            return 1

    if args.cmd == "worlds":
        rows = sdk.list_worlds(category=args.category)
        if args.json:
            _print_json(rows)
        else:
            for row in rows:
                print(f"{row['path']:48s}  {row['header']}")
        return 0

    if args.cmd == "materials":
        from simulation.datasets import materials as materials_mod

        try:
            if args.name:
                rec = materials_mod.get_material(args.name)
                if args.json:
                    _print_json(rec)
                else:
                    print(f"{rec['id']}: {rec['name']} [{rec['category']}]")
                    for k in ("density", "sound_speed", "youngs_modulus", "poisson_ratio", "refractive_index", "conductivity", "dynamic_viscosity"):
                        if rec.get(k) is not None:
                            print(f"  {k:20s} = {rec[k]}")
                    print(f"  source               = {rec['source']}")
            else:
                rows = materials_mod.list_materials(category=args.category)
                if args.json:
                    _print_json(rows)
                else:
                    for rec in rows:
                        c_s = f"{rec['sound_speed']:7.1f} m/s" if rec.get("sound_speed") else "      n/a"
                        print(f"{rec['id']:14s} [{rec['category']:13s}] rho={rec['density']:8.2f} kg/m^3  c={c_s}  {rec['name']}")
            return 0
        except KeyError as err:
            print(str(err), file=sys.stderr)
            return 1

    if args.cmd == "benchmark":
        rep = eng_mod.benchmark_solvers(vv20=bool(args.vv20))
        if args.json:
            _print_json(rep)
        else:
            print(
                f"benchmark ok={rep['ok']} total={rep['total_ms']} ms "
                f"c99_speedup={rep['c99_vs_python_speedup']}x"
            )
            for row in rep["benchmarks"]:
                if "python_ms" in row:
                    print(
                        f"  {row['name']:30s} ok={row['ok']} py={row['python_ms']}ms "
                        f"c99={row['c99_ms']}ms speedup={row['c99_speedup']}x"
                    )
                else:
                    print(
                        f"  {row['name']:30s} ok={row['ok']} grid={row['grid']} "
                        f"{row['elapsed_ms']}ms ({row['cell_steps_per_sec']:.0f} cell-steps/s)"
                    )
        return 0 if rep["ok"] else 1

    if args.cmd == "grade" and args.batch:
        rubric = json.loads(Path(args.rubric).read_text(encoding="utf-8"))
        rep = eng_mod.grade_batch(args.file, rubric, csv_out=args.csv_out)
        if args.json:
            _print_json(rep)
        else:
            print(f"grade batch {args.file}: {rep['passed']}/{rep['submissions']} passed, mean={rep['mean_score']}")
        return 0

    if args.cmd == "import-artifact":
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"no such file: {args.input}", file=sys.stderr)
            return 2
        try:
            fmt = args.format or interop_mod.detect_artifact_format(in_path)
            if fmt == "gmsh":
                data = interop_mod.import_gmsh_msh(in_path)
                payload_text = interop_mod.mesh_dict_to_json(data)
            elif fmt in ("vtk", "vtu"):
                data = interop_mod.import_vtu_mesh(in_path) if fmt == "vtu" else interop_mod.import_vtk_ascii(in_path)
                payload_text = interop_mod.mesh_dict_to_json(data)
            elif fmt == "openfoam-field":
                data = interop_mod.import_openfoam_field(in_path)
                payload_text = interop_mod.mesh_dict_to_json(data)
            elif fmt == "mjcf":
                scene_text = interop_mod.import_mujoco_mjcf(in_path, stop_time=args.stop_time)
                data = {"format": "mjcf", "source": scene_text}
                payload_text = scene_text
            elif fmt == "urdf":
                scene_text = interop_mod.import_urdf(in_path, stop_time=args.stop_time)
                data = {"format": "urdf", "source": scene_text}
                payload_text = scene_text
            elif fmt in ("glb", "gltf"):
                data = interop_mod.import_glb_mesh(in_path)
                payload_text = interop_mod.mesh_dict_to_json(data)
            elif fmt == "step":
                data = interop_mod.import_step_cad(in_path, dim=args.dim, lc=args.lc)
                payload_text = interop_mod.mesh_dict_to_json(data)
            else:
                raise ValueError(f"unsupported import format: {fmt}")
        except (ValueError, KeyError, FileNotFoundError, RuntimeError) as err:
            print(f"import-artifact failed: {err}", file=sys.stderr)
            return 1
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(payload_text, encoding="utf-8")
            summary = {"ok": True, "format": fmt, "input": str(in_path), "out": str(out_p)}
            if args.json:
                _print_json(summary)
            else:
                print(f"import-artifact [{fmt}] {in_path} -> {out_p}")
        elif args.json:
            _print_json({"ok": True, "format": fmt, "input": str(in_path), "data": data})
        else:
            print(payload_text, end="" if payload_text.endswith("\n") else "\n")
        return 0

    if args.cmd == "export-artifact":
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"no such file: {args.input}", file=sys.stderr)
            return 2
        fmt = args.format
        try:
            if fmt in ("gmsh-2.2", "gmsh-4.1"):
                ver = "2.2" if fmt == "gmsh-2.2" else "4.1"
                if in_path.suffix.lower() == ".json":
                    mesh_obj = json.loads(in_path.read_text(encoding="utf-8"))
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    mesh_obj = next(
                        (gs.mesh for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if mesh_obj is None:
                        raise ValueError("scene contains no fem_domain mesh to export")
                out_p = interop_mod.export_gmsh_msh(mesh_obj, args.out, version=ver)
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "vtu":
                if in_path.suffix.lower() == ".json":
                    spec = json.loads(in_path.read_text(encoding="utf-8"))
                    out_p = interop_mod.export_vtu_mesh(
                        spec["vertices"],
                        spec["cells"],
                        spec["cell_types"],
                        spec.get("point_data"),
                        spec.get("cell_data"),
                        args.out,
                    )
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    fem_gs = next(
                        (gs for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if fem_gs is None:
                        raise ValueError("scene contains no fem_domain mesh to export as .vtu")
                    out_p = interop_mod.export_vtu_mesh(
                        fem_gs.mesh.nodes,
                        fem_gs.mesh.triangles,
                        [interop_mod.VTK_TRIANGLE] * len(fem_gs.mesh.triangles),
                        {"u": list(fem_gs.u)},
                        None,
                        args.out,
                    )
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "gmsh-binary":
                from simulation.api import enterprise_interop as ei_mod

                if in_path.suffix.lower() == ".json":
                    spec = json.loads(in_path.read_text(encoding="utf-8"))
                    out_p = ei_mod.export_gmsh_msh41_binary(
                        args.out,
                        spec["vertices"],
                        triangles=spec.get("triangles") or (),
                        tets=spec.get("tets") or spec.get("tetrahedra") or (),
                    )
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    fem_gs = next(
                        (gs for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if fem_gs is None:
                        raise ValueError("scene contains no fem_domain mesh to export as gmsh-binary")
                    out_p = ei_mod.export_gmsh_msh41_binary(
                        args.out,
                        fem_gs.mesh.nodes,
                        triangles=fem_gs.mesh.triangles,
                    )
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "vtu-binary":
                from simulation.api import enterprise_interop as ei_mod

                if in_path.suffix.lower() == ".json":
                    spec = json.loads(in_path.read_text(encoding="utf-8"))
                    out_p = ei_mod.export_vtu_binary(
                        args.out,
                        spec["vertices"],
                        spec["cells"],
                        spec["cell_types"],
                        point_data=spec.get("point_data"),
                        cell_data=spec.get("cell_data"),
                        compressed=True,
                    )
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    fem_gs = next(
                        (gs for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if fem_gs is None:
                        raise ValueError("scene contains no fem_domain mesh to export as vtu-binary")
                    out_p = ei_mod.export_vtu_binary(
                        args.out,
                        fem_gs.mesh.nodes,
                        fem_gs.mesh.triangles,
                        [ei_mod.VTK_TRIANGLE] * len(fem_gs.mesh.triangles),
                        point_data={"u": list(fem_gs.u)},
                        compressed=True,
                    )
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "xdmf":
                from simulation.api import enterprise_interop as ei_mod

                if in_path.suffix.lower() == ".json":
                    spec = json.loads(in_path.read_text(encoding="utf-8"))
                    out_p = ei_mod.export_xdmf_bundle(
                        args.out,
                        spec["vertices"],
                        spec["cells"],
                        topology_type=spec.get("topology_type", "Tetrahedron"),
                        point_data=spec.get("point_data"),
                    )
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    fem_gs = next(
                        (gs for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if fem_gs is None:
                        raise ValueError("scene contains no fem_domain mesh to export as xdmf")
                    out_p = ei_mod.export_xdmf_bundle(
                        args.out,
                        fem_gs.mesh.nodes,
                        fem_gs.mesh.triangles,
                        topology_type="Triangle",
                        point_data={"u": list(fem_gs.u)},
                    )
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "openfoam":
                if in_path.suffix.lower() == ".json":
                    cfg = json.loads(in_path.read_text(encoding="utf-8"))
                    result = interop_mod.export_openfoam_case(cfg, args.out)
                else:
                    result = interop_mod.export_openfoam_case(in_path, args.out)
                result["format"] = fmt
            elif fmt == "mjcf":
                out_p = interop_mod.export_mujoco_mjcf(in_path, args.out)
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt == "urdf":
                out_p = interop_mod.export_urdf(in_path, args.out)
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            elif fmt in ("glb", "gltf"):
                if in_path.suffix.lower() == ".json":
                    mesh_obj = json.loads(in_path.read_text(encoding="utf-8"))
                else:
                    src_txt = in_path.read_text(encoding="utf-8")
                    ran = sdk.run_scene(src_txt, file=str(in_path), folder=in_path.parent)
                    if not ran.ok:
                        raise ValueError(f"scene run failed: {ran.report}")
                    raw_scene = getattr(getattr(ran, "_run", None), "scene", None)
                    gs_map = getattr(raw_scene, "_general_solvers", None) or {}
                    fem_gs = next(
                        (gs for gs in gs_map.values() if getattr(gs, "kind", "") == "fem_domain"),
                        None,
                    )
                    if fem_gs is None:
                        raise ValueError(f"scene contains no fem_domain mesh to export as .{fmt}")
                    mesh_obj = {
                        "vertices": list(fem_gs.mesh.nodes),
                        "triangles": list(fem_gs.mesh.triangles),
                        "stress": list(fem_gs.u),
                    }
                out_target = Path(args.out)
                if fmt == "gltf" and out_target.suffix.lower() != ".gltf":
                    out_target = out_target.with_suffix(".gltf")
                out_p = interop_mod.export_glb_mesh(mesh_obj, out_target)
                result = {"ok": True, "format": fmt, "out": str(out_p)}
            else:
                raise ValueError(f"unsupported export format: {fmt}")
        except (ValueError, KeyError, TypeError) as err:
            print(f"export-artifact failed: {err}", file=sys.stderr)
            return 1
        if args.json:
            _print_json(result)
        else:
            target_str = result.get("out") or result.get("out_dir")
            print(f"export-artifact [{fmt}] {in_path} -> {target_str}")
        return 0

    try:
        source, filename, folder = _read_source(args.file)
    except FileNotFoundError as err:
        print(str(err), file=sys.stderr)
        return 2

    if args.cmd == "check":
        res = sdk.compile_scene(source, file=filename, folder=folder)
        if args.json:
            print(res.to_json())
        elif res.ok:
            emit_tag = f"emittable ({res.emit_method})" if res.emittable else f"waiting ({res.emit_reason})"
            print(f"{res.file}: ok | tier {res.tier_stated or res.tier_needed} | axes {res.axes} | {emit_tag}")
        else:
            print(res.report, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "emit":
        res = sdk.emit_scene(source, file=filename, folder=folder, target=args.target)
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.source_code)
        else:
            print(f"emit failed: {res.reason}", file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "compile":
        res = eng_mod.compile_to_binary(
            source,
            args.out,
            opt_level=args.opt,
            cc=args.cc,
            keep_c=args.keep_c,
            openmp=args.openmp,
            file=filename,
            folder=folder,
        )
        if res["ok"] and args.compare:
            res["comparison"] = eng_mod.compare_python_vs_c(
                source, opt_level=args.opt, cc=args.cc, openmp=args.openmp, file=filename, folder=folder
            )
        if args.json:
            _print_json(res)
        elif res["ok"]:
            print(
                f"compiled {filename} -> {res['out_binary']} "
                f"({res['binary_bytes']} bytes, -O{res['opt_level']}, openmp={res['openmp_enabled']}, {res['compile_ms']} ms)"
            )
            if "comparison" in res and res["comparison"].get("ok"):
                cmp_r = res["comparison"]
                print(
                    f"  compare-c [{cmp_r['kind']}]: py={cmp_r['python_value']:.8g} c={cmp_r['c_value']:.8g} "
                    f"rel_diff={cmp_r['rel_diff']:.2e} parity_ok={cmp_r['parity_ok']} "
                    f"py={cmp_r['python_ms']}ms c={cmp_r['c_ms']}ms speedup={cmp_r['speedup_x']}x"
                )
        else:
            print(f"compile failed: {res.get('reason')}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.cmd == "compare-c":
        cmp_r = eng_mod.compare_python_vs_c(
            source, opt_level=args.opt, cc=args.cc, openmp=args.openmp, file=filename, folder=folder
        )
        if args.json:
            _print_json(cmp_r)
        elif cmp_r["ok"]:
            print(
                f"compare-c {filename} [{cmp_r['kind']}]: py={cmp_r['python_value']:.8g} c={cmp_r['c_value']:.8g} "
                f"rel_diff={cmp_r['rel_diff']:.2e} parity_ok={cmp_r['parity_ok']} "
                f"py={cmp_r['python_ms']}ms c={cmp_r['c_ms']}ms speedup={cmp_r['speedup_x']}x"
            )
        else:
            print(f"compare-c failed: {cmp_r.get('reason')}", file=sys.stderr)
        return 0 if (cmp_r.get("ok") and cmp_r.get("parity_ok")) else 1

    if args.cmd == "export-conditioning":
        from simulation.api.video_conditioning import export_video_conditioning

        res = export_video_conditioning(
            source, args.out, file=filename, folder=folder, target_frames=args.frames
        )
        if args.json:
            _print_json(res)
        elif res["ok"]:
            print(
                f"export-conditioning {filename} -> {res['out_dir']} "
                f"({res['frames']} frames, {res['width']}x{res['height']}, solver={res['solver_kind']})"
            )
        else:
            print(f"export-conditioning failed: {res.get('errors')}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.cmd == "export-usd":
        res = exporters_mod.export_usda_scene(
            source, args.out, max_frames=args.frames, file=filename, folder=folder
        )
        if args.json:
            _print_json(res)
        elif res["ok"]:
            print(
                f"export-usd {filename} -> {res['out_path']} "
                f"({res['prims']} prims, {res['frames']} frames, {res['bytes']} bytes)"
            )
        else:
            print(f"export-usd failed: {res.get('reason')}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.cmd == "bundle-app":
        res = eng_mod.bundle_scene_app(source, args.out, file=filename, folder=folder)
        if args.json:
            _print_json(res)
        elif res["ok"]:
            print(
                f"bundled {filename} -> {res['out_pyz']} "
                f"({res['pyz_bytes']} bytes, {res['files_bundled']} files)"
            )
        else:
            print(f"bundle-app failed: {res.get('reason')}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.cmd == "run":
        res = sdk.run_scene(source, file=filename, folder=folder, backend=args.backend)
        manifest = None
        if not args.no_bundle:
            stem = Path(filename).stem if filename != "<stdin>.scene" else "stdin_scene"
            out_dir = Path(args.out) if args.out else (Path("artifacts") / "runs" / stem)
            manifest = bundle_mod.solve_and_bundle(
                source,
                out_dir,
                file=filename,
                folder=folder,
                video=bool(args.video and not args.no_video),
                verbose=not args.quiet,
            )
        if args.json:
            payload = res.to_dict()
            if manifest is not None:
                payload["bundle_dir"] = manifest["out_dir"]
                payload["phase_svg"] = manifest["artifacts"]["phase_svg"]
                payload["video_input_json"] = manifest["artifacts"]["video_input_json"]
                payload["artifacts"] = manifest["artifacts"]
            _print_json(payload)
        elif res.ok:
            print(f"{res.file} [{res.backend}]: {res.stop} ({res.steps} steps)")
            for label, events in res.watches.items():
                print(f"  watch {label}: {len(events)} event(s)")
            for ans in res.answers:
                print(f"  ask {ans.get('name') or ''}: {ans.get('value')} [{ans.get('label', '')}]")
            if manifest is not None:
                print(f"  bundle          -> {manifest['out_dir']}")
                print(f"  phase.svg       -> {manifest['artifacts']['phase_svg']} ({manifest['phase_panels']} panels)")
                print(f"  08_solution     -> {manifest['artifacts']['08_solution_json']}")
                print(f"  video_input     -> {manifest['artifacts']['video_input_json']} ({manifest['trajectory_rows']} frames)")
                if manifest["artifacts"].get("film_mp4"):
                    print(f"  film.mp4        -> {manifest['artifacts']['film_mp4']}")
        else:
            print(res.report, file=sys.stderr)
            if manifest is not None:
                print(f"  fault bundle    -> {manifest['out_dir']} (phase.svg fault diagram saved)", file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "principles":
        res = sdk.inspect_principles(source, file=filename, folder=folder)
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.text)
        else:
            print(res.reason, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "theory":
        res = sdk.infer_theory(
            source,
            file=filename,
            folder=folder,
            precision=args.precision,
            verify=args.verify,
            adaptive_map=args.map,
        )
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.text)
        else:
            print(res.text, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "sweep":
        vals = [v.strip() for v in args.values.split(",") if v.strip()]
        try:
            rep = sweep_mod.sweep_scene(source, args.param, vals, backend=args.backend, file=filename, folder=folder)
        except ValueError as err:
            print(str(err), file=sys.stderr)
            return 2
        if args.csv_path:
            rep.to_csv(args.csv_path)
        if args.json:
            _print_json(rep.to_dict())
        else:
            order = rep.convergence_order()
            ord_str = f"{order:.3f}" if order is not None else "n/a"
            print(f"{filename} sweep {args.param} [{args.backend}]: ok={rep.ok} order={ord_str}")
            for pt in rep.points:
                val = pt.answer_scalar(0)
                print(f"  {args.param}={pt.parameter_value:14s} ok={pt.ok} steps={pt.steps} answer0={val}")
        return 0 if rep.ok else 1

    if args.cmd == "verify":
        kws = [k.strip() for k in args.keywords.split(",") if k.strip()]
        score = verifier_mod.score_scene_candidate(
            source,
            file=filename,
            folder=folder,
            backend=args.backend,
            expected_keywords=kws,
            expected_dataset=args.dataset,
            require_run=not args.no_run,
            require_principles=args.principles,
            require_conservation=args.conservation,
            require_emittable=args.emittable,
        )
        if args.json:
            print(score.to_json())
        else:
            print(f"{filename}: {score.summary} | stages={score.stages}")
            for item in score.repair_feedback:
                print(f"  [{item['stage']}:{item['code']}] line {item['line']}: {item['message']}")
        return 0 if score.ok else 1

    if args.cmd == "fit":
        params_spec = {}
        for spec in args.param:
            name, _, rhs = spec.partition("=")
            parts = rhs.split(":")
            if len(parts) == 1:
                params_spec[name.strip()] = float(parts[0])
            elif len(parts) == 3:
                params_spec[name.strip()] = (float(parts[0]), float(parts[1]), float(parts[2]))
            else:
                print(f"invalid --param spec: {spec}", file=sys.stderr)
                return 2
        targets_spec = {}
        for spec in args.target:
            name, _, rhs = spec.partition("=")
            parts = rhs.split(":")
            if len(parts) == 1:
                targets_spec[name.strip()] = (float(parts[0]), 1.0)
            elif len(parts) == 2:
                targets_spec[name.strip()] = (float(parts[0]), float(parts[1]))
            else:
                print(f"invalid --target spec: {spec}", file=sys.stderr)
                return 2
        res = fitting_mod.fit_scene(
            source,
            params_spec,
            targets_spec,
            backend=args.backend,
            max_evals=args.max_evals,
        )
        if args.json:
            _print_json(res.to_dict())
        else:
            print(f"{filename}: ok={res.ok} chi2={res.chi2:.4g} evals={res.evaluations} converged={res.converged}")
            for name, val in res.parameters.items():
                sig = res.uncertainties.get(name)
                sig_str = f" +- {sig:.4g}" if sig is not None else ""
                print(f"  {name} = {val:.6g}{sig_str}")
        return 0 if res.ok else 1

    if args.cmd == "compare-universe":
        bends_map = {}
        for spec in args.bend:
            aid, _, val = spec.partition("=")
            bends_map[aid.strip()] = val.strip()
        sched = []
        for spec in args.bend_at:
            t_part, _, rest = spec.partition(":")
            aid, _, val = rest.partition("=")
            sched.append((float(t_part.strip()), aid.strip(), val.strip()))
        res = explorer_mod.compare_universes(
            source,
            file=filename,
            folder=folder,
            bends=bends_map or None,
            scheduled_bends=sched,
            lifts=args.lift,
        )
        if args.json:
            _print_json(res)
        else:
            print(f"{filename}: ok={res['ok']} | deltas={len(res.get('answer_deltas', []))}")
            for d in res.get("answer_deltas", []):
                print(f"  {d['name'] or 'ask'}: ours={d['ours']:.6g} altered={d['altered']:.6g} delta={d['delta']:.3g} {d['dimension']}")
            for ev in (res.get("altered") or {}).get("events", []):
                print(f"  event t={ev['time_s']:.4g}s: {ev['assumption_id']} {ev['old_value']} -> {ev['new_value']}")
        return 0 if res.get("ok") else 1

    if args.cmd == "phase":
        res = bundle_mod.phase_svg(source, file=filename, folder=folder)
        out_path = Path(args.out) if args.out else Path(f"{Path(filename).stem}_phase.svg")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(res["svg"], encoding="utf-8")
        if args.json:
            _print_json({**res, "out": str(out_path)})
        else:
            kind = f"{res['panels']} panels" if res["ok"] else f"diagnostic fault at {res['stage']}"
            print(f"wrote {out_path} ({kind})")
        return 0 if res["ok"] else 1

    if args.cmd == "optimize":
        p_map = {}
        for spec in args.param:
            nm, _, rhs = spec.partition("=")
            parts = rhs.split(":")
            x0 = float(parts[0])
            lo = float(parts[1]) if len(parts) >= 2 else 0.5 * x0
            hi = float(parts[2]) if len(parts) >= 3 else 1.5 * x0
            p_map[nm.strip()] = (x0, lo, hi)
        obj = "match" if args.match is not None else ("maximize" if args.maximize else "minimize")
        res = eng_mod.optimize_scene(
            source, params=p_map, target_answer=args.target, objective=obj,
            target_value=args.match, max_evals=args.max_evals, method=args.method, file=filename, folder=folder,
        )
        if args.json:
            _print_json(res)
        else:
            print(f"optimize {filename}: ok={res['ok']} {res['initial_value']} -> {res['best_value']} ({res['improvement_pct']}%) params={res['best_params']}")
        return 0 if res["ok"] else 1

    if args.cmd == "uq":
        u_map = {}
        for spec in args.uncertain:
            nm, _, rhs = spec.partition("=")
            mu_s, _, sig_s = rhs.partition(":")
            u_map[nm.strip()] = (float(mu_s), float(sig_s or 0.0))
        res = eng_mod.uq_scene(
            source, uncertain_params=u_map, samples=args.samples, seed=args.seed,
            method=args.method, file=filename, folder=folder,
        )
        if args.json:
            _print_json(res)
        else:
            print(f"uq [{res['method']}] {filename}: {res['samples_succeeded']}/{res['samples_requested']} samples ok")
            for k, v in res["answers"].items():
                print(f"  {k}: mean={v['mean']:.6g} std={v['std']:.4g} p05..p95=[{v['p05']:.4g}, {v['p95']:.4g}] sens={v['sensitivity_r2']}")
        return 0 if res["ok"] else 1

    if args.cmd == "certify":
        cert = eng_mod.certify_scene(source, file=filename, folder=folder, report_path=args.report)
        if args.out:
            Path(args.out).write_text(json.dumps(cert, indent=2, ensure_ascii=False), encoding="utf-8")
        if args.json:
            _print_json(cert)
        else:
            print(f"certify {filename}: {cert['verdict']} sha256={cert['source_sha256'][:12]} order={cert['observed_convergence_order']}")
        return 0 if cert["verdict"] == "CERTIFIED" else 1

    if args.cmd == "fmu":
        res = exporters_mod.export_fmu_bundle(source, args.out, model_name=args.name, file=filename)
        if args.json:
            _print_json(res)
        elif res["ok"]:
            print(f"fmu {filename} -> {args.out} (modelName={res['model_name']})")
        else:
            print(f"fmu failed: {res.get('reason')}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.cmd == "grade":
        rubric = json.loads(Path(args.rubric).read_text(encoding="utf-8"))
        rep = eng_mod.grade_submission(source, rubric, file=filename, folder=folder)
        if args.json:
            _print_json(rep)
        else:
            print(f"grade {filename}: {rep['score']}/{rep['max_score']} ({rep['pct']}%) passed={rep['passed']}")
            for fb in rep["feedback"]:
                print(f"  - {fb}")
        return 0 if rep["passed"] else 1

    if args.cmd == "exec":
        out_dir = Path(args.out) if args.out else Path(f"{Path(filename).stem}_out")
        manifest = bundle_mod.solve_and_bundle(
            source,
            out_dir,
            file=filename,
            folder=folder,
            video=not args.no_video,
            audio=args.audio,
            fps=args.fps,
            size=args.size,
            verbose=not args.quiet,
        )
        if args.json:
            _print_json(manifest)
        else:
            status = "SOLVED" if manifest["ok"] else "FAULT"
            print(f"{status} {filename} -> {out_dir}")
            print(f"  stages          (00_source.scene .. 08_solution.json, verbose={manifest['verbose']})")
            print(f"  08_solution     ({len(manifest['run'].get('answers') or [])} answers)")
            print(f"  phase.svg       ({manifest['phase_panels']} panels)")
            print(f"  trajectory.csv  ({manifest['trajectory_rows']} frames)")
            print("  video_input.json (exact player/video frame payload)")
            print("  player.html     (interactive Canvas player + stage inspector + WebM capture)")
            print(f"  video           ({manifest['video_status']})")
        return 0 if manifest["ok"] else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
