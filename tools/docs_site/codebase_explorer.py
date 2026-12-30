"""Build the interactive conceptual Codebase Explorer page (`docs/site/codebase.html`).

Scans `mathematics/`, `physics/`, `simulation/`, `physics_engine/`, `viz/`, `figures/`, and `tools/`
via Python's `ast` module to emit an offline 3-pane explorer:
- Conceptual layer & subpackage architecture cards explaining why every division exists.
- Searchable, filterable, sortable module browser with `TIER`, LOC, fan-in/fan-out, and docstrings.
- Deep file inspector showing AST public classes/functions, clickable upstream/downstream edges
  with breadcrumb navigation, URL hash deep links (`#file=path/to/mod.py`), and guided reading tours.
"""

from __future__ import annotations

import ast
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
from typing import Any

from tools.docs_site import interactive_labs, project_atlas

ROOT = Path(__file__).resolve().parents[2]
SCAN_PKGS = ("mathematics", "physics", "simulation", "physics_engine", "viz", "figures", "tools")

LAYER_META: list[dict[str, Any]] = [
    {
        "id": "mathematics",
        "name": "Mathematics",
        "path": "mathematics/",
        "color": "#1d4e89",
        "soft": "#e6eef7",
        "boundary": "Imports only Python stdlib `math` and `mathematics`. Zero physics concepts.",
        "concept": (
            "Pure mathematical primitives detached from physical theories: outward-rounded binary64 "
            "intervals, 6D SI dimension algebra, tri-state interval comparisons, assumption refusal "
            "gates, nested dual automatic differentiation, symbolic trees, linear/spectral algebra, "
            "and stiff ODE / Lohner enclosure integrators."
        ),
    },
    {
        "id": "physics",
        "name": "Physics Laws",
        "path": "physics/",
        "color": "#0f766e",
        "soft": "#e4f3f1",
        "boundary": "Imports `math`, `mathematics`, and `physics` alone. Strict TIER DAG: no module imports a later tier.",
        "concept": (
            "Stateless physical laws grouped by domain from Tier 0 kinematics through Tier 19 stellar "
            "structure, plus the two-axis Theory Tree (`physics/theories/`) and the registered "
            "`A<tier>.<n>` assumption catalog (`physics/assumptions/`). Every formula checks its "
            "preconditions via `enforce()` on the line of the check."
        ),
    },
    {
        "id": "simulation",
        "name": "Simulation & Compiler",
        "path": "simulation/",
        "color": "#9a5b13",
        "soft": "#fbf1e1",
        "boundary": "Imports stdlib, `mathematics`, `physics`, and `simulation`. Single-threaded core (A0.49).",
        "concept": (
            "Turns abstract theories into runnable worlds. Splits cleanly into the base general layer "
            "(`solvers/`, `language/`, `numrel/`, `api/`) and the opt-in pedagogical/empirical layer "
            "(`presets/`, `datasets/`, `epistemic/`, `tier_assumptions/`). Runs 100% pure Python stdlib."
        ),
    },
    {
        "id": "physics_engine",
        "name": "Public SDK Facade",
        "path": "physics_engine/",
        "color": "#4338ca",
        "soft": "#eef2ff",
        "boundary": "Thin installable top-level package re-exporting solvers, SDK, sweeps, fitting, and exporters.",
        "concept": (
            "Provides `import physics_engine as pe` for users and external scripts without exposing "
            "internal module layout: `run_file`, `sweep_scene`, `fit_scene`, `compare_universes`, "
            "`assumption_space_graph`, pure-Python solvers, and CSV/.npy/.vtk exporters."
        ),
    },
    {
        "id": "viz",
        "name": "Visual & Film Layer",
        "path": "viz/",
        "color": "#6d2869",
        "soft": "#f5ebf4",
        "boundary": "Imports `simulation` and PySide6 alone. Zero imports from `mathematics`/`physics`; zero `particle` identifiers.",
        "concept": (
            "Presentation-only rendering: the PySide6 interactive desktop sandbox (`controls/`, `views/`, "
            "`overlays/`, `chrome/`, `gpu3d/`) and the 60 fps film recorder (`film/`). Draws plain-float "
            "readings emitted by `simulation/observables/` without computing physics."
        ),
    },
    {
        "id": "figures",
        "name": "SVG Figures",
        "path": "figures/",
        "color": "#0369a1",
        "soft": "#e0f2fe",
        "boundary": "Imports stdlib, `simulation`, and `figures` alone.",
        "concept": (
            "Deterministic standalone SVG figure generators for empirical plots, trajectories, "
            "and publication diagrams backed by live simulation runs."
        ),
    },
    {
        "id": "tools",
        "name": "CLIs & Builders",
        "path": "tools/",
        "color": "#475569",
        "soft": "#f1f5f9",
        "boundary": "Orchestration scripts, doc/book builders, training corpus tools, and verification gates.",
        "concept": (
            "Developer and user command-line entry points (`world.py`, `dep_graph.py`, `build_docs.py`, "
            "`build_book.py`, `style.py`), film gallery batch renderers, and SFT/RLVR corpus generators."
        ),
    },
]

CLUSTER_CONCEPTS: dict[str, tuple[str, str]] = {
    "mathematics/core": (
        "Intervals, Dimensions & Enforcement",
        "Outward-rounded binary64 `Quantity`, 6D SI dimensions, tri-state `decide()` (A0.11), and `enforce()` (A0.49).",
    ),
    "mathematics/geometry": (
        "Vectors, Metrics & Spacetime",
        "Dimensional Euclidean vectors, complex inner products, Lorentzian metrics, and frame handedness.",
    ),
    "mathematics/linalg": (
        "Matrices, Operators & Spectra",
        "Dense/sparse linear solvers, LU/QR/Cholesky/GMRES, Hermitian eigensolvers, and periodic lattices.",
    ),
    "mathematics/special": (
        "Interval-Safe Special Functions",
        "Range-enclosing trigonometric, exponential, hyperbolic, Bessel, elliptic, and Riemann zeta functions.",
    ),
    "mathematics/analysis": (
        "AD, Symbolic Trees, ODEs & Enclosures",
        "Nested dual-number automatic differentiation, symbolic differentiation, Gauss-Kronrod quadrature, Radau IIA, and Lohner QR enclosures.",
    ),
    "mathematics/spectral": (
        "FFT, Statistics & Monte Carlo",
        "Radix-2/Bluestein FFT, weighted fits, jackknife/bootstrap error bars, Markov-chain sampling, and sensitivity.",
    ),
    "physics/kinematics": ("Tiers 0-1: Motion & Geometry", "Position, velocity, acceleration, projectiles, and Frenet T/N frames."),
    "physics/dynamics": ("Tier 2: Force & Inertia", "Newton's laws, inertial mass, and free-body balance."),
    "physics/energy": ("Tier 3: Work, Potential & Heat", "Work integrals, kinetic energy, conservative potentials, and thermal reservoirs."),
    "physics/momentum": ("Tier 4: Impulse & Collisions", "Linear momentum conservation and point-mass elastic/inelastic impacts."),
    "physics/gravitation": ("Tier 5: Gravity & Orbits", "Universal gravitation, Kepler two-body solutions, tides, and bent inverse-power laws."),
    "physics/rotation": ("Tier 6: Rigid Rotation", "Inertia tensors, torque, angular momentum, quaternions, and precession."),
    "physics/collision": ("Tier 7: Contact Mechanics", "Broad-phase AABB, GJK/SAT narrow-phase contact manifolds, and restitution."),
    "physics/constraints": ("Tier 8: Joints & Friction", "Holonomic joints, distance/revolute constraints, and set-valued Coulomb friction."),
    "physics/oscillation": ("Tier 9: Waves & Normal Modes", "Harmonic/anharmonic oscillators, coupled chains, strings, and falling slinky waves."),
    "physics/analytical": (
        "Tier 10: Action, Hamilton & Symplectic",
        "Euler-Lagrange, Legendre transform, Hamilton's equations, Yoshida4/RK45/Verlet/Midpoint integrators, Noether charges, and chaos.",
    ),
    "physics/electromagnetism": ("Tiers 11a-11d: Maxwell & Optics", "Electrostatics, Lorentz force, retarded Lienard-Wiechert fields, Yee FDTD, and Fresnel/Snell optics."),
    "physics/thermodynamics": ("Tier 12: Statistical Mechanics", "Hard-disc kinetic gases, Boltzmann entropy, canonical ensembles, and 2D Ising lattice."),
    "physics/continuum": ("Tier 13a: Fluids, Solids & Sound", "Navier-Stokes balance laws, stress tensors, acoustic wave speed, Doppler shift, and pipe modes."),
    "physics/relativity": ("Tiers 13b, 15a-15d: SR & GR", "Lorentz boosts, Schwarzschild/Kerr geodesics, 1PN EIH gravity, and 3+1 ADM/BSSN equations."),
    "physics/quantum": ("Tiers 14, 16: Quantum & Dirac", "Schrodinger wavepackets, hydrogen spectrum, spin-1/2, exchange symmetry, Dirac spinors, and fine structure."),
    "physics/fields": ("Tiers 17a-17d: QFT & Gauge Theory", "QED/QCD RG flow, Casimir vacuum sums, lattice gauge actions, and Standard Model couplings."),
    "physics/cosmology": ("Tiers 18a-18d: Expanding Universe", "Friedmann cosmology, Big Bang nucleosynthesis, recombination, and linear structure growth."),
    "physics/stars": ("Tier 19: Stellar Structure", "Lane-Emden/TOV hydrostatic balance, nuclear burning, and stellar atmospheres."),
    "physics/theories": ("Two-Axis Theory Tree", "Fundamental-limit and coarse-graining edges governing `theory adaptive` hand-offs."),
    "physics/assumptions": ("Assumption Registry (Tiers 0-19)", "Machine-readable definitions of all `A<tier>.<n>` principles, limits, idealizations, and bends."),
    "simulation/core": ("Scene Shell & State Caches", "Top-level `Scene` container, event records, run/state caches, and theory handover driver."),
    "simulation/solvers": (
        "General Pure-Python Solvers",
        "Domain-general solvers (`WorldState`/`WorldRunner`, `ActionSystem`, 2D Navier-Stokes, Acoustics, Quantum, Dirac, Eigen/HF, Stiff PDE, QFT RG, Lattice Gauge MC, BSSN Spacetime).",
    ),
    "simulation/language": (
        "8-Stage .scene Compiler",
        "Frontend (`lexer`, `parser`, `expand`, `names`), dimensional `checker`, variational `lowering`, pure-Python interval `codegen`, `analysis` (`run`, `principles`, `phase`, `regime`), and TOML/EBNF `tables`.",
    ),
    "simulation/numrel": ("3+1 BSSN Numerical Relativity", "Pure-Python BSSN-OK spacetime evolution, Berger-Oliger AMR, puncture BBH data, and Valencia GRHD."),
    "simulation/api": ("SDK, CLI, MCP, Web & RLVR", "Programmatic SDK, `world` CLI, `physics-mcp` server, HTTP/PES1 workbench server, sweeps, inverse fitting, assumption-space explorer, exporters, and RLVR scorer."),
    "simulation/observables": ("Readings, Audio & Film Data", "Plain-float extraction for trajectories, energies, spectra, phase portraits, PCM WAV sonification, and film layouts."),
    "simulation/mechanics": ("Action Records & Rigid Bodies", "Runtime storage and stepping bridges for Lagrangian histories, constraints, collisions, and rigid bodies."),
    "simulation/spacetime": ("Geodesics, Lensing & Ephemeris", "Null/timelike geodesic tracers, black hole shadow rendering, and post-Newtonian orbits."),
    "simulation/epistemic": ("Empirical Verification & Provenance", "Quadrature model-error combination and 3-sigma/5-sigma dataset comparison verdicts."),
    "simulation/mixins": ("Modular Scene Mixins", "Domain capabilities mixed into `Scene` (charges, springs, constraints, Lagrangian, relativity, atoms)."),
    "simulation/presets": ("Pedagogical Presets & Explainers", "279 cut-over Tier 0-7 presets compiled from `.scene` files plus Markdown explainers."),
    "simulation/datasets": ("Primary-Source Empirical Datasets", "122 cited experimental datasets with standard uncertainties and provenance notes."),
    "simulation/tier_assumptions": ("Per-Tier Scene Guards", "Runtime assumption checks wired into each tier's scene operations."),
    "physics_engine/core": ("Installable Python Facade", "Top-level `physics_engine` package exposing SDK, solvers, fitting, sweeps, and exporters."),
    "viz/sandbox": ("Desktop Sandbox Core", "PySide6 application shell, simulation clock, and frame refresh scheduler."),
    "viz/film": ("60 fps Film Recorder & Layouts", "Headless Qt frame painter (`plane`, `heat`, `gas`, `light`, `space`, `levels`, `split`) piped to ffmpeg."),
    "viz/gpu3d": ("3D OpenGL Scene Views", "Interactive 3D camera, meshes, and field slices for the desktop sandbox."),
    "viz/views": ("2D Plots & Phase Views", "Live trajectory, energy, phase-space, and diagnostic canvas widgets."),
    "viz/controls": ("Sandbox Controls & Docks", "Interactive parameter sliders, preset picker, and assumption-bending panels."),
    "viz/overlays": ("Vector & Annotation Overlays", "Velocity/force arrows, axis ticks, and reading overlays."),
    "viz/chrome": ("Window Theme & Layout", "Application styling, menus, and dock arrangement."),
    "figures/svg": ("Standalone SVG Generators", "Scriptable SVG plot builders backed by live simulation outputs."),
    "tools/cli_and_builders": ("Primary CLI Entry Scripts", "`world.py`, `dep_graph.py`, `build_docs.py`, `build_book.py`, `style.py`, `assumptions_table.py`."),
    "tools/scene_tools": ("`world.py` Subcommands", "Handlers for `build`, `lint`, `link`, `run`, `stage`, `render`, `phase`, `principles`, `theory`."),
    "tools/language": ("Corpus & Evaluation Tools", "Training corpus export/augmentation, RLVR evaluation, and full-stage verification harness."),
    "tools/docs_site": ("Interactive Portal Builders", "Generators for the conceptual Codebase Explorer and Per-Stage Language Explorer."),
    "tools/figures_cli": ("Film & Phase Galleries", "Batch 60 fps film gallery renderer and SVG phase-portrait generator."),
    "tools/book": ("Monograph Build & Checks", "Volume I HTML/LaTeX builders and dual-solver preset verifier."),
}

READING_TOURS: list[dict[str, Any]] = [
    {
        "id": "scene_to_interval",
        "title": "Trace a .scene Program to Verified Intervals",
        "summary": "Follow how declarative `.scene` text becomes outward-rounded binary64 interval trajectories.",
        "files": [
            "simulation/language/frontend/lexer.py",
            "simulation/language/frontend/parser.py",
            "simulation/language/checker/check.py",
            "simulation/language/lowering/action.py",
            "simulation/language/codegen/emit.py",
            "simulation/language/codegen/emit_targets.py",
            "mathematics/core/quantity.py",
        ],
    },
    {
        "id": "fbd_friction",
        "title": "Trace a Free-Body Diagram with Coulomb Friction",
        "summary": "See how generalized coordinates, gravity, and Rayleigh dissipation compile and step.",
        "files": [
            "simulation/language/lowering/action.py",
            "simulation/solvers/action_world.py",
            "physics/analytical/lagrangian.py",
            "physics/analytical/integrators.py",
            "mathematics/analysis/calculus.py",
            "simulation/observables/film_readings.py",
        ],
    },
    {
        "id": "assumption_bend",
        "title": "Trace an Assumption Check & Mid-Run Bend",
        "summary": "Follow how `A<tier>.<n>` assumptions are registered, checked at runtime, and bent mid-simulation.",
        "files": [
            "mathematics/core/enforcement.py",
            "physics/assumptions/registry.py",
            "simulation/api/assumptions_explorer.py",
            "simulation/scene.py",
            "simulation/api/sdk.py",
        ],
    },
    {
        "id": "fluid_ns",
        "title": "Trace 2D Incompressible Navier-Stokes (Pure Python)",
        "summary": "Walk through Chorin projection, semi-Lagrangian advection, PCG Poisson solve, and VTK export.",
        "files": [
            "physics/continuum/fluid.py",
            "simulation/solvers/fluid_projection.py",
            "simulation/solvers/state.py",
            "simulation/api/exporters.py",
            "physics_engine/__init__.py",
        ],
    },
    {
        "id": "bssn_numrel",
        "title": "Trace 3+1 BSSN Numerical Relativity",
        "summary": "Inspect puncture initial data, BSSN-OK right-hand sides, AMR refinement, and Valencia GRHD.",
        "files": [
            "simulation/numrel/punctures.py",
            "simulation/numrel/bssn_core.py",
            "simulation/numrel/diagnostics.py",
            "simulation/numrel/hydro.py",
            "simulation/solvers/spacetime_evolved.py",
        ],
    },
    {
        "id": "film_audio",
        "title": "Trace 60 fps Film Rendering & Synced Audio",
        "summary": "Follow unified trace extraction, plane rendering, shot-locked WAV synthesis, and ffmpeg muxing.",
        "files": [
            "tools/scene_tools/render.py",
            "simulation/observables/film_readings.py",
            "viz/film/plane.py",
            "simulation/observables/audio.py",
            "viz/film/recorder.py",
        ],
    },
]

_TIER_RE = re.compile(r"^TIER\s*=\s*\(([^)]+)\)", re.M)


def _cluster_of(rel: str) -> str:
    parts = rel.split("/")
    pkg = parts[0]
    if pkg == "physics_engine":
        return "physics_engine/core"
    if pkg == "mathematics":
        return f"mathematics/{parts[1]}" if len(parts) > 2 else "mathematics/core"
    if pkg == "physics":
        return f"physics/{parts[1]}" if len(parts) > 2 else "physics/core"
    if pkg == "simulation":
        return f"simulation/{parts[1]}" if len(parts) > 2 else "simulation/core"
    if pkg == "viz":
        return f"viz/{parts[1]}" if len(parts) > 2 else "viz/sandbox"
    if pkg == "figures":
        return "figures/svg"
    if pkg == "tools":
        return f"tools/{parts[1]}" if len(parts) > 2 else "tools/cli_and_builders"
    return pkg


def _sig_of(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = node.args
    parts: list[str] = [a.arg for a in args.posonlyargs]
    if args.posonlyargs:
        parts.append("/")
    parts.extend(a.arg for a in args.args)
    if args.vararg:
        parts.append("*" + args.vararg.arg)
    elif args.kwonlyargs:
        parts.append("*")
    parts.extend(a.arg for a in args.kwonlyargs)
    if args.kwarg:
        parts.append("**" + args.kwarg.arg)
    joined = ", ".join(parts)
    if len(joined) > 64:
        joined = joined[:61] + "..."
    return f"({joined})"


def _first_line(doc: str | None, limit: int = 160) -> str:
    if not doc:
        return ""
    line = " ".join(doc.strip().split())
    return line if len(line) <= limit else line[: limit - 3] + "..."


def _scan_codebase() -> dict[str, Any]:
    mod_to_path: dict[str, str] = {}
    records: list[dict[str, Any]] = []
    raw_imports: dict[str, list[tuple[str, str | None]]] = {}

    for pkg in SCAN_PKGS:
        base = ROOT / pkg
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            rel = p.relative_to(ROOT).as_posix()
            text = p.read_text(encoding="utf-8", errors="replace")
            lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
            parts = p.relative_to(ROOT).with_suffix("").parts
            mod = ".".join(parts[:-1]) if parts[-1] == "__init__" else ".".join(parts)
            mod_to_path[mod] = rel
            if parts[-1] == "__init__":
                mod_to_path[".".join(parts)] = rel

            tier = ""
            m_tier = _TIER_RE.search(text)
            if m_tier:
                raw_parts = [p.strip().strip("'\"") for p in m_tier.group(1).split(",")]
                tier = "".join(p for p in raw_parts if p)

            doc = ""
            symbols: list[list[str]] = []
            imps: list[tuple[str, str | None]] = []
            try:
                tree = ast.parse(text, filename=rel)
                doc = _first_line(ast.get_docstring(tree), limit=160)
                for node in tree.body:
                    if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                        symbols.append(["c", node.name])
                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                        symbols.append(["f", node.name + _sig_of(node)])
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imps.append((alias.name, None))
                    elif isinstance(node, ast.ImportFrom):
                        base_mod = node.module or ""
                        if node.level > 0:
                            pkg_parts = mod.split(".")
                            if p.name != "__init__.py":
                                pkg_parts = pkg_parts[:-1]
                            if node.level > 1:
                                pkg_parts = pkg_parts[: -(node.level - 1)]
                            base_mod = ".".join(pkg_parts + ([base_mod] if base_mod else []))
                        for alias in node.names:
                            imps.append((base_mod, alias.name))
            except SyntaxError:
                pass

            records.append(
                {
                    "path": rel,
                    "layer": pkg,
                    "cluster": _cluster_of(rel),
                    "tier": tier,
                    "lines": lines,
                    "doc": doc,
                    "symbols": symbols[:20],
                    "total_symbols": len(symbols),
                }
            )
            raw_imports[rel] = imps

    path_to_idx = {r["path"]: i for i, r in enumerate(records)}
    out_edges: list[set[int]] = [set() for _ in records]
    in_edges: list[set[int]] = [set() for _ in records]

    for i, rec in enumerate(records):
        for mod_name, attr in raw_imports.get(rec["path"], ()):
            target = None
            if attr and f"{mod_name}.{attr}" in mod_to_path:
                target = mod_to_path[f"{mod_name}.{attr}"]
            elif mod_name in mod_to_path:
                target = mod_to_path[mod_name]
            else:
                chunks = mod_name.split(".")
                while len(chunks) > 1:
                    chunks.pop()
                    cand = ".".join(chunks)
                    if cand in mod_to_path:
                        target = mod_to_path[cand]
                        break
            if target is not None and target in path_to_idx:
                j = path_to_idx[target]
                if j != i:
                    out_edges[i].add(j)
                    in_edges[j].add(i)

    clusters_map: dict[str, dict[str, Any]] = {}
    layer_totals: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "lines": 0})
    for i, rec in enumerate(records):
        rec["imports"] = sorted(out_edges[i])
        rec["imported_by"] = sorted(in_edges[i])
        layer_totals[rec["layer"]]["files"] += 1
        layer_totals[rec["layer"]]["lines"] += rec["lines"]
        cid = rec["cluster"]
        if cid not in clusters_map:
            title, concept = CLUSTER_CONCEPTS.get(
                cid, (cid.split("/")[-1].replace("_", " ").title(), f"Modules under `{cid}/`.")
            )
            clusters_map[cid] = {
                "id": cid,
                "layer": rec["layer"],
                "title": title,
                "concept": concept,
                "files": 0,
                "lines": 0,
                "tiers": set(),
            }
        clusters_map[cid]["files"] += 1
        clusters_map[cid]["lines"] += rec["lines"]
        if rec["tier"]:
            clusters_map[cid]["tiers"].add(rec["tier"])

    clusters_list = []
    for cid in sorted(clusters_map):
        c = clusters_map[cid]
        c["tiers"] = sorted(c["tiers"])
        clusters_list.append(c)

    tours = []
    for tour in READING_TOURS:
        resolved = [path_to_idx[f] for f in tour["files"] if f in path_to_idx]
        tours.append(
            {
                "id": tour["id"],
                "title": tour["title"],
                "summary": tour["summary"],
                "indices": resolved,
            }
        )

    return {
        "layers": LAYER_META,
        "layer_totals": dict(layer_totals),
        "clusters": clusters_list,
        "files": records,
        "tours": tours,
        "total_edges": sum(len(s) for s in out_edges),
    }


EXPLORER_CSS = """
.layer-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 14px 0 18px;
}
.layer-btn {
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink);
  border-radius: 999px;
  padding: 7px 14px;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  transition: all 0.12s ease;
}
.layer-btn:hover { background: var(--surface-alt); }
.layer-btn.active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}
.layer-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  display: inline-block;
}
.concept-banner {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--accent);
  border-radius: 10px;
  padding: 16px 20px;
  margin-bottom: 18px;
}
.concept-banner h3 { margin: 0 0 6px; font-size: 17px; }
.concept-banner p { margin: 4px 0; font-size: 14.5px; color: var(--muted); }
.boundary-chip {
  display: inline-block;
  margin-top: 6px;
  padding: 3px 10px;
  border-radius: 6px;
  background: var(--surface-alt);
  font-size: 12.5px;
  color: var(--ink);
}
.cluster-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
  margin: 14px 0 24px;
}
.cluster-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 13px 15px;
  cursor: pointer;
  transition: border-color 0.12s ease, transform 0.1s ease;
}
.cluster-card:hover { border-color: var(--accent); transform: translateY(-1px); }
.cluster-card.active {
  border-color: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-soft);
}
.cluster-card .cid {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
  font-weight: 700;
  color: var(--accent);
}
.cluster-card h4 { margin: 3px 0 5px; font-size: 14.5px; }
.cluster-card p { margin: 0; font-size: 13px; color: var(--muted); line-height: 1.45; }
.cluster-meta {
  margin-top: 8px;
  font-size: 12px;
  color: var(--teal);
  font-weight: 600;
}
.tour-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
  gap: 12px;
  margin: 12px 0 18px;
}
.tour-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 13px 15px;
  cursor: pointer;
}
.tour-card:hover { border-color: var(--teal); }
.tour-card.active { border-color: var(--teal); background: var(--teal-soft); }
.tour-card h4 { margin: 0 0 4px; font-size: 14.5px; color: var(--ink); }
.tour-card p { margin: 0; font-size: 13px; color: var(--muted); }
.tour-rail {
  display: none;
  background: var(--surface);
  border: 1px solid var(--teal);
  border-radius: 10px;
  padding: 12px 16px;
  margin-bottom: 16px;
}
.tour-rail.open { display: block; }
.tour-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
  align-items: center;
}
.tour-step-btn {
  border: 1px solid var(--line);
  background: var(--bg);
  border-radius: 7px;
  padding: 5px 10px;
  font-size: 12.5px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  cursor: pointer;
}
.tour-step-btn.current {
  background: var(--teal);
  color: #fff;
  border-color: var(--teal);
}
.explorer-shell {
  display: grid;
  grid-template-columns: minmax(290px, 1.05fr) minmax(380px, 1.45fr);
  gap: 16px;
  align-items: start;
}
@media (max-width: 900px) {
  .explorer-shell { grid-template-columns: 1fr; }
}
.pane {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
  overflow: hidden;
}
.pane-head {
  padding: 12px 15px;
  background: var(--surface-alt);
  border-bottom: 1px solid var(--line);
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
}
.pane-head input, .pane-head select {
  padding: 6px 10px;
  border: 1px solid var(--line);
  border-radius: 7px;
  font-size: 13.5px;
  background: var(--surface);
  color: var(--ink);
}
.pane-head input { flex: 1; min-width: 160px; }
.file-list {
  max-height: 650px;
  overflow-y: auto;
}
.file-row {
  padding: 10px 14px;
  border-bottom: 1px solid var(--line);
  cursor: pointer;
}
.file-row:hover { background: var(--bg); }
.file-row.selected {
  background: var(--accent-soft);
  border-left: 4px solid var(--accent);
  padding-left: 10px;
}
.file-row .fpath {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
  word-break: break-all;
}
.file-row .fdoc {
  font-size: 12.5px;
  color: var(--muted);
  margin-top: 2px;
}
.file-row .fstats {
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 4px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}
.inspector-body {
  padding: 18px 20px;
  max-height: 650px;
  overflow-y: auto;
}
.insp-title {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 15.5px;
  font-weight: 700;
  color: var(--accent);
  word-break: break-all;
  margin: 0 0 8px;
}
.insp-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}
.dep-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 6px 0 12px;
}
.dep-chip {
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--accent);
  border-radius: 6px;
  padding: 3px 8px;
  font-size: 12px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  cursor: pointer;
}
.dep-chip:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
.dep-chip.in-chip { color: var(--teal); }
.dep-chip.in-chip:hover { background: var(--teal); color: #fff; border-color: var(--teal); }
.sym-list {
  list-style: none;
  margin: 6px 0 14px;
  padding: 0;
  border: 1px solid var(--line);
  border-radius: 8px;
  overflow: hidden;
}
.sym-list li {
  padding: 7px 11px;
  border-bottom: 1px solid var(--line);
  font-size: 13px;
}
.sym-list li:last-child { border-bottom: none; }
.sym-kind {
  display: inline-block;
  width: 42px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--plum);
}
.sym-doc {
  display: block;
  margin-top: 2px;
  color: var(--muted);
  font-size: 12.2px;
}
.hist-bar {
  display: flex;
  gap: 6px;
  align-items: center;
}
.hist-btn {
  border: 1px solid var(--line);
  background: var(--surface);
  border-radius: 6px;
  padding: 4px 9px;
  font-size: 12.5px;
  cursor: pointer;
}
.hist-btn:disabled { opacity: 0.45; cursor: default; }
.tab-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0 0 20px;
  padding: 8px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
}
.tab-btn {
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  padding: 8px 15px;
  border-radius: 8px;
  font-size: 13.8px;
  font-weight: 600;
  cursor: pointer;
}
.tab-btn:hover { background: var(--surface-alt); color: var(--ink); }
.tab-btn.active { background: var(--accent); color: #fff; }
.tab-panel { display: none; }
.tab-panel.active { display: block; }
.atlas-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 14px;
  margin-top: 14px;
}
.atlas-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 11px;
  padding: 15px 17px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.atlas-card .agroup {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--teal);
}
.atlas-card h4 { margin: 0; font-size: 15.5px; }
.atlas-path {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 3px 7px;
  border-radius: 5px;
  word-break: break-all;
}
.atlas-cmd {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--code-bg);
  color: var(--code-ink);
  padding: 7px 10px;
  border-radius: 7px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 11.5px;
  overflow-x: auto;
}
.atlas-cmd code { flex: 1; white-space: nowrap; background: transparent; color: inherit; padding: 0; }
.copy-btn {
  border: 1px solid #475569;
  background: #243041;
  color: #e2e8f0;
  border-radius: 5px;
  padding: 3px 8px;
  font-size: 11px;
  cursor: pointer;
  flex-shrink: 0;
}
.copy-btn:hover { background: #334155; }
.stage-dots {
  display: inline-flex;
  gap: 3px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 10.5px;
}
.sdot {
  display: inline-block;
  width: 17px;
  height: 17px;
  line-height: 17px;
  text-align: center;
  border-radius: 4px;
  font-weight: 700;
}
.sdot.ok { background: #dcfce7; color: #166534; }
.sdot.no { background: #f1f5f9; color: #94a3b8; }
.vbadge {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}
.v-PASS { background: #dcfce7; color: #166534; }
.v-PASS_STATIC, .v-PASS_NO_PHASE { background: #e0f2fe; color: #075985; }
.v-INTENTIONAL_WRAP, .v-SLOW { background: #fef3c7; color: #92400e; }
.v-WARN_DEGENERATE, .v-FAIL { background: #fee2e2; color: #991b1b; }
.ego-svg-wrap {
  background: #fbfaf7;
  border: 1px solid var(--line);
  border-radius: 9px;
  padding: 8px;
  margin: 10px 0 14px;
  overflow-x: auto;
}
.ego-svg-wrap svg { display: block; width: 100%; height: auto; }
.ego-node { cursor: pointer; }
.ego-node:hover rect { stroke-width: 2.2; }
.metric-bar-wrap { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 10px; margin: 12px 0; }
.metric-box { background: var(--bg); border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; }
.metric-box .mv { font-size: 20px; font-weight: 700; color: var(--accent); }
.metric-box .ml { font-size: 12px; color: var(--muted); }
"""


EXPLORER_JS = r"""
<script>
(function() {
  const DATA = window.__CODEBASE_DATA__;
  const ATLAS = window.__ATLAS_DATA__;
  const layersById = Object.fromEntries(DATA.layers.map(l => [l.id, l]));
  const clustersById = Object.fromEntries(DATA.clusters.map(c => [c.id, c]));
  const pathToIdx = Object.fromEntries(DATA.files.map((f, i) => [f.path, i]));

  let activeTab = 'atlas';
  let activeLayer = 'all';
  let activeCluster = 'all';
  let searchQuery = '';
  let sortBy = 'path';
  let fileLimit = 120;
  let selectedIdx = pathToIdx['simulation/language/pipeline.py'] ?? 0;
  let activeTour = null;
  let historyStack = [selectedIdx];
  let historyPos = 0;

  let atlasGroup = 'all';
  let atlasQuery = '';
  let worldCat = 'all';
  let worldVerdict = 'all';
  let worldSolver = 'all';
  let worldQuery = '';
  let worldLimit = 100;

  function esc(s) {
    return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function fmtCode(s) {
    return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
  }
  function copyText(txt, btn) {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(txt).then(() => {
        const old = btn.textContent;
        btn.textContent = 'Copied';
        setTimeout(() => { btn.textContent = old; }, 1100);
      });
    }
  }

  // ---- TAB SWITCHING ----
  const tabBtns = document.querySelectorAll('.tab-btn');
  const tabPanels = document.querySelectorAll('.tab-panel');
  function setTab(id) {
    activeTab = id;
    tabBtns.forEach(b => b.classList.toggle('active', b.dataset.tab === id));
    tabPanels.forEach(p => p.classList.toggle('active', p.id === 'tab-' + id));
    if (id === 'worlds' && !window.__worldsRendered) { renderWorlds(); window.__worldsRendered = true; }
    if (id === 'model' && !window.__modelRendered) { renderModelTab(); window.__modelRendered = true; }
    if (id === 'films' && !window.__filmsRendered) { renderFilmsTab(); window.__filmsRendered = true; }
  }
  tabBtns.forEach(b => b.addEventListener('click', () => setTab(b.dataset.tab)));

  // ---- TAB 1: ASSET & DIRECTORY ATLAS ----
  const atlasGroupsBar = document.getElementById('atlas-groups');
  const atlasSearch = document.getElementById('atlas-search');
  const atlasGrid = document.getElementById('atlas-grid');
  function renderAtlas() {
    const groups = ['all', ...new Set(ATLAS.atlas.map(a => a.group))];
    atlasGroupsBar.innerHTML = groups.map(g =>
      `<button class="layer-btn ${atlasGroup===g?'active':''}" data-ag="${esc(g)}">${esc(g === 'all' ? 'All Assets (' + ATLAS.atlas.length + ')' : g)}</button>`
    ).join('');
    atlasGroupsBar.querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => { atlasGroup = btn.dataset.ag; renderAtlas(); });
    });
    const q = atlasQuery.trim().toLowerCase();
    const rows = ATLAS.atlas.filter(a => {
      if (atlasGroup !== 'all' && a.group !== atlasGroup) return false;
      if (!q) return true;
      return (a.group + ' ' + a.name + ' ' + a.path + ' ' + a.summary + ' ' + (a.scripts||[]).join(' ') + ' ' + a.cmd).toLowerCase().includes(q);
    });
    atlasGrid.innerHTML = rows.map((a, idx) => {
      const scriptsHtml = (a.scripts || []).map(s => {
        const jumpIdx = pathToIdx[s];
        return jumpIdx !== undefined
          ? `<button class="dep-chip" data-open-code="${jumpIdx}">${esc(s)}</button>`
          : `<code>${esc(s)}</code>`;
      }).join(' ');
      return `<div class="atlas-card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
          <span class="agroup">${esc(a.group)}</span>
          <span style="font-size:12px;color:var(--muted);font-weight:600">${esc(a.stats)}</span>
        </div>
        <h4>${esc(a.name)}</h4>
        <div class="atlas-path">${esc(a.path)}</div>
        <p style="margin:0;font-size:13.5px;color:var(--muted)">${esc(a.summary)}</p>
        <div style="font-size:12px;color:var(--ink)"><strong>Associated scripts:</strong> ${scriptsHtml}</div>
        <div class="atlas-cmd"><code>${esc(a.cmd)}</code><button class="copy-btn" data-copy="${idx}">Copy</button></div>
      </div>`;
    }).join('') || '<p style="color:var(--muted)">No matching assets.</p>';
    atlasGrid.querySelectorAll('[data-copy]').forEach(btn => {
      btn.addEventListener('click', () => copyText(rows[Number(btn.dataset.copy)].cmd, btn));
    });
    atlasGrid.querySelectorAll('[data-open-code]').forEach(btn => {
      btn.addEventListener('click', () => {
        setTab('codebase');
        selectFile(Number(btn.dataset.openCode), true);
      });
    });
  }
  atlasSearch.addEventListener('input', () => { atlasQuery = atlasSearch.value; renderAtlas(); });

  // ---- TAB 2: CODEBASE & EGOCENTRIC DEPENDENCY SVG ----
  const layerStrip = document.getElementById('layer-strip');
  const conceptBanner = document.getElementById('concept-banner');
  const clusterGrid = document.getElementById('cluster-grid');
  const tourStrip = document.getElementById('tour-strip');
  const tourRail = document.getElementById('tour-rail');
  const fileList = document.getElementById('file-list');
  const fileCount = document.getElementById('file-count');
  const searchInput = document.getElementById('file-search');
  const sortSelect = document.getElementById('file-sort');
  const inspBody = document.getElementById('inspector-body');
  const backBtn = document.getElementById('hist-back');
  const fwdBtn = document.getElementById('hist-fwd');

  function renderLayers() {
    const totalFiles = DATA.files.length;
    let html = `<button class="layer-btn ${activeLayer==='all'?'active':''}" data-layer="all">All Layers (${totalFiles})</button>`;
    for (const l of DATA.layers) {
      const cnt = (DATA.layer_totals[l.id] || {files: 0}).files;
      html += `<button class="layer-btn ${activeLayer===l.id?'active':''}" data-layer="${esc(l.id)}">`
        + `<span class="layer-dot" style="background:${l.color}"></span>${esc(l.name)} (${cnt})</button>`;
    }
    layerStrip.innerHTML = html;
    layerStrip.querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => { activeLayer = btn.dataset.layer; activeCluster = 'all'; fileLimit = 120; renderCodebaseAll(); });
    });
  }

  function renderConceptBanner() {
    if (activeLayer === 'all') {
      conceptBanner.style.borderLeftColor = '#1d4e89';
      conceptBanner.innerHTML = `
        <h3>Repository Architecture: Strictly Layered, Zero-Cycle DAG</h3>
        <p>One-way import boundaries enforced by <code>tests/test_architecture.py</code>:
        <code>mathematics/</code> &rarr; <code>physics/</code> &rarr; <code>simulation/</code> &rarr; <code>physics_engine/</code>, <code>viz/</code>, <code>figures/</code>, <code>tools/</code>.</p>
        <span class="boundary-chip">${DATA.files.length} Python files &middot; ${DATA.clusters.length} groupings &middot; ${DATA.total_edges} directed imports &middot; 0 cycles</span>`;
      return;
    }
    const l = layersById[activeLayer];
    const t = DATA.layer_totals[l.id] || {files: 0, lines: 0};
    conceptBanner.style.borderLeftColor = l.color;
    conceptBanner.innerHTML = `
      <h3>${esc(l.name)} (<code>${esc(l.path)}</code>) &mdash; ${t.files} files, ${t.lines.toLocaleString()} lines</h3>
      <p>${fmtCode(l.concept)}</p>
      <span class="boundary-chip"><strong>Boundary Rule:</strong> ${fmtCode(l.boundary)}</span>`;
  }

  function renderClusters() {
    if (activeLayer === 'all') {
      clusterGrid.innerHTML = DATA.layers.map(l => {
        const tot = DATA.layer_totals[l.id] || {files: 0, lines: 0};
        const subCount = DATA.clusters.filter(c => c.layer === l.id).length;
        return `<div class="cluster-card" style="border-top:3px solid ${l.color}" data-open-layer="${esc(l.id)}">
          <div class="cid" style="color:${l.color}">${esc(l.path)}</div>
          <h4>${esc(l.name)}</h4>
          <p>${fmtCode(l.concept)}</p>
          <div class="cluster-meta">${tot.files} files &middot; ${subCount} groupings &middot; ${tot.lines.toLocaleString()} lines &rarr;</div>
        </div>`;
      }).join('');
      clusterGrid.querySelectorAll('[data-open-layer]').forEach(el => {
        el.addEventListener('click', () => { activeLayer = el.dataset.openLayer; activeCluster = 'all'; fileLimit = 120; renderCodebaseAll(); });
      });
      return;
    }
    const visible = DATA.clusters.filter(c => c.layer === activeLayer);
    let html = `<div class="cluster-card ${activeCluster==='all'?'active':''}" data-cid="all">
      <div class="cid">ALL IN ${esc(activeLayer.toUpperCase())}</div>
      <h4>All ${esc(layersById[activeLayer].name)} modules</h4>
      <p>Show every file across all ${visible.length} conceptual groupings.</p>
      <div class="cluster-meta">${visible.reduce((a,c)=>a+c.files,0)} files</div>
    </div>`;
    for (const c of visible) {
      const tierStr = c.tiers.length ? ` &middot; tiers ${esc(c.tiers[0])}${c.tiers.length>1?'..'+esc(c.tiers[c.tiers.length-1]):''}` : '';
      html += `<div class="cluster-card ${activeCluster===c.id?'active':''}" data-cid="${esc(c.id)}">
        <div class="cid">${esc(c.id)}/</div>
        <h4>${esc(c.title)}</h4>
        <p>${fmtCode(c.concept)}</p>
        <div class="cluster-meta">${c.files} files &middot; ${c.lines.toLocaleString()} lines${tierStr}</div>
      </div>`;
    }
    clusterGrid.innerHTML = html;
    clusterGrid.querySelectorAll('.cluster-card').forEach(el => {
      el.addEventListener('click', () => { activeCluster = el.dataset.cid; fileLimit = 120; renderClusters(); renderFileList(); });
    });
  }

  function renderTours() {
    tourStrip.innerHTML = DATA.tours.map(t => {
      const isAct = activeTour && activeTour.id === t.id;
      return `<div class="tour-card ${isAct?'active':''}" data-tid="${esc(t.id)}">
        <h4>${esc(t.title)}</h4>
        <p>${fmtCode(t.summary)} (${t.indices.length} stops)</p>
      </div>`;
    }).join('');
    tourStrip.querySelectorAll('.tour-card').forEach(el => {
      el.addEventListener('click', () => {
        const t = DATA.tours.find(x => x.id === el.dataset.tid);
        if (activeTour && activeTour.id === t.id) { activeTour = null; }
        else { activeTour = t; if (t.indices.length) selectFile(t.indices[0], true); }
        renderTours(); renderTourRail();
      });
    });
    renderTourRail();
  }

  function renderTourRail() {
    if (!activeTour) { tourRail.className = 'tour-rail'; tourRail.innerHTML = ''; return; }
    tourRail.className = 'tour-rail open';
    const stepsHtml = activeTour.indices.map((idx, stepNo) => {
      const f = DATA.files[idx];
      const base = f.path.split('/').slice(-2).join('/');
      return `<button class="tour-step-btn ${idx===selectedIdx?'current':''}" data-idx="${idx}">${stepNo + 1}. ${esc(base)}</button>`;
    }).join('<span>&rarr;</span>');
    tourRail.innerHTML = `<div><strong>Guided Trace:</strong> ${esc(activeTour.title)}</div><div class="tour-steps">${stepsHtml}</div>`;
    tourRail.querySelectorAll('button').forEach(btn => btn.addEventListener('click', () => selectFile(Number(btn.dataset.idx), true)));
  }

  function filteredFiles() {
    const q = searchQuery.trim().toLowerCase();
    const out = [];
    for (let i = 0; i < DATA.files.length; i++) {
      const f = DATA.files[i];
      if (activeLayer !== 'all' && f.layer !== activeLayer) continue;
      if (activeCluster !== 'all' && f.cluster !== activeCluster) continue;
      if (q) {
        const hay = (f.path + ' ' + f.doc + ' ' + f.tier + ' ' + f.symbols.map(s => s[1]).join(' ')).toLowerCase();
        if (!hay.includes(q)) continue;
      }
      out.push(i);
    }
    out.sort((ia, ib) => {
      const a = DATA.files[ia], b = DATA.files[ib];
      if (sortBy === 'lines') return b.lines - a.lines || a.path.localeCompare(b.path);
      if (sortBy === 'fanin') return b.imported_by.length - a.imported_by.length || a.path.localeCompare(b.path);
      if (sortBy === 'fanout') return b.imports.length - a.imports.length || a.path.localeCompare(b.path);
      if (sortBy === 'tier') return (a.tier || 'zz').localeCompare(b.tier || 'zz') || a.path.localeCompare(b.path);
      return a.path.localeCompare(b.path);
    });
    return out;
  }

  function renderFileList() {
    const idxs = filteredFiles();
    fileCount.textContent = `${idxs.length} files`;
    const slice = idxs.slice(0, fileLimit);
    let html = slice.map(idx => {
      const f = DATA.files[idx];
      const tierBadge = f.tier ? `<span>TIER (${esc(f.tier)})</span>` : '';
      return `<div class="file-row ${idx===selectedIdx?'selected':''}" data-idx="${idx}">
        <div class="fpath">${esc(f.path)}</div>
        ${f.doc ? `<div class="fdoc">${esc(f.doc.slice(0, 115))}</div>` : ''}
        <div class="fstats"><span>${f.lines}L</span><span>${f.total_symbols} syms</span><span>in:${f.imported_by.length}</span><span>out:${f.imports.length}</span>${tierBadge}</div>
      </div>`;
    }).join('');
    if (idxs.length > slice.length) {
      html += `<div style="padding:10px 14px;text-align:center"><button id="more-files-btn" class="hist-btn">Show more (${idxs.length - slice.length} remaining)</button></div>`;
    }
    fileList.innerHTML = html || '<div style="padding:18px;color:var(--muted)">No files match.</div>';
    fileList.querySelectorAll('.file-row').forEach(row => row.addEventListener('click', () => selectFile(Number(row.dataset.idx), true)));
    const moreBtn = document.getElementById('more-files-btn');
    if (moreBtn) moreBtn.addEventListener('click', () => { fileLimit += 150; renderFileList(); });
  }

  function buildEgoSvg(idx) {
    const f = DATA.files[idx];
    const ups = f.imports.slice(0, 7);
    const dns = f.imported_by.slice(0, 7);
    const rows = Math.max(ups.length, dns.length, 1);
    const H = Math.max(120, rows * 30 + 34);
    const W = 620;
    const midY = H / 2;
    const shortName = p => { const pts = p.split('/'); return pts.slice(-2).join('/'); };
    let edges = '', nodes = '';
    ups.forEach((ui, k) => {
      const y = 24 + k * 28;
      const col = (layersById[DATA.files[ui].layer] || {color:'#1d4e89'}).color;
      edges += `<path d="M 185 ${y+10} C 215 ${y+10}, 215 ${midY}, 238 ${midY}" fill="none" stroke="#94a3b8" stroke-width="1.3"/>`;
      nodes += `<g class="ego-node" data-jump="${ui}"><rect x="8" y="${y}" width="177" height="21" rx="5" fill="#fff" stroke="${col}" stroke-width="1.2"/><text x="14" y="${y+14}" font-size="10.5" fill="#1b222c" font-family="ui-monospace,monospace">${esc(shortName(DATA.files[ui].path).slice(0,25))}</text></g>`;
    });
    dns.forEach((di, k) => {
      const y = 24 + k * 28;
      const col = (layersById[DATA.files[di].layer] || {color:'#0f766e'}).color;
      edges += `<path d="M 382 ${midY} C 405 ${midY}, 405 ${y+10}, 435 ${y+10}" fill="none" stroke="#0f766e" stroke-width="1.3"/>`;
      nodes += `<g class="ego-node" data-jump="${di}"><rect x="435" y="${y}" width="177" height="21" rx="5" fill="#fff" stroke="${col}" stroke-width="1.2"/><text x="441" y="${y+14}" font-size="10.5" fill="#1b222c" font-family="ui-monospace,monospace">${esc(shortName(DATA.files[di].path).slice(0,25))}</text></g>`;
    });
    const cCol = (layersById[f.layer] || {color:'#1d4e89'}).color;
    nodes += `<rect x="238" y="${midY-15}" width="144" height="30" rx="7" fill="${cCol}" stroke="${cCol}" stroke-width="1.5"/>`
      + `<text x="310" y="${midY+4}" text-anchor="middle" font-size="11" font-weight="700" fill="#fff" font-family="ui-monospace,monospace">${esc(f.path.split('/').pop().slice(0,20))}</text>`;
    return `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">
      <text x="10" y="14" font-size="10" font-weight="700" fill="#526071">IMPORTS FROM (${f.imports.length})</text>
      <text x="310" y="14" text-anchor="middle" font-size="10" font-weight="700" fill="${cCol}">SELECTED MODULE</text>
      <text x="435" y="14" font-size="10" font-weight="700" fill="#0f766e">IMPORTED BY (${f.imported_by.length})</text>
      ${edges}${nodes}</svg>`;
  }

  function selectFile(idx, pushHist) {
    if (idx < 0 || idx >= DATA.files.length) return;
    selectedIdx = idx;
    if (pushHist && historyStack[historyPos] !== idx) {
      historyStack = historyStack.slice(0, historyPos + 1);
      historyStack.push(idx);
      historyPos = historyStack.length - 1;
    }
    const f = DATA.files[idx];
    if (window.location.hash !== '#file=' + encodeURIComponent(f.path)) {
      history.replaceState(null, '', '#file=' + encodeURIComponent(f.path));
    }
    renderInspector(); renderFileList(); renderTourRail();
    backBtn.disabled = historyPos <= 0;
    fwdBtn.disabled = historyPos >= historyStack.length - 1;
  }

  function renderInspector() {
    const f = DATA.files[selectedIdx];
    const l = layersById[f.layer] || {name: f.layer, boundary: ''};
    const c = clustersById[f.cluster] || {title: f.cluster, concept: ''};
    const outChips = f.imports.length
      ? f.imports.map(i => `<button class="dep-chip" data-jump="${i}">${esc(DATA.files[i].path)}</button>`).join('')
      : '<span style="font-size:13px;color:var(--muted)">Leaf module (no internal repo imports).</span>';
    const inChips = f.imported_by.length
      ? f.imported_by.map(i => `<button class="dep-chip in-chip" data-jump="${i}">${esc(DATA.files[i].path)}</button>`).join('')
      : '<span style="font-size:13px;color:var(--muted)">Top-level entry or standalone script.</span>';
    const symItems = f.symbols.length
      ? '<ul class="sym-list">' + f.symbols.map(s => `<li><span class="sym-kind">${s[0]==='c'?'class':'def'}</span><code>${esc(s[1])}</code></li>`).join('') + '</ul>'
      : '<p style="font-size:13px;color:var(--muted)">No public top-level classes or functions.</p>';

    inspBody.innerHTML = `
      <div class="insp-title">${esc(f.path)}</div>
      <div class="insp-badges">
        <span class="pill">${esc(l.name)}</span>
        <span class="pill pill-teal">${esc(c.title)}</span>
        ${f.tier ? `<span class="pill pill-amber">TIER (${esc(f.tier)})</span>` : ''}
        <span class="pill pill-plum">${f.lines} lines</span>
      </div>
      <p style="margin:6px 0 10px;font-size:14px">${esc(f.doc || 'Module docstring not declared.')}</p>
      <div class="ego-svg-wrap">${buildEgoSvg(selectedIdx)}</div>
      <div style="background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin-bottom:12px;font-size:12.8px">
        <strong>Grouping (<code>${esc(f.cluster)}/</code>):</strong> ${fmtCode(c.concept)}<br>
        <strong>Boundary:</strong> ${fmtCode(l.boundary)}
      </div>
      <h4 style="margin:10px 0 4px;font-size:13.5px">Upstream Providers (${f.imports.length})</h4>
      <div class="dep-chips">${outChips}</div>
      <h4 style="margin:10px 0 4px;font-size:13.5px">Downstream Consumers (${f.imported_by.length})</h4>
      <div class="dep-chips">${inChips}</div>
      <h4 style="margin:12px 0 4px;font-size:13.5px">Public API Outline (${f.total_symbols} symbols)</h4>
      ${symItems}`;
    inspBody.querySelectorAll('[data-jump]').forEach(el => {
      el.addEventListener('click', () => {
        activeLayer = 'all'; activeCluster = 'all'; searchQuery = ''; searchInput.value = '';
        renderLayers(); renderConceptBanner(); renderClusters();
        selectFile(Number(el.dataset.jump), true);
      });
    });
  }

  function renderCodebaseAll() {
    renderLayers(); renderConceptBanner(); renderClusters(); renderTours(); renderFileList(); renderInspector();
  }
  let searchTimer = null;
  searchInput.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { searchQuery = searchInput.value; fileLimit = 120; renderFileList(); }, 90);
  });
  sortSelect.addEventListener('change', () => { sortBy = sortSelect.value; renderFileList(); });
  backBtn.addEventListener('click', () => { if (historyPos > 0) { historyPos -= 1; selectFile(historyStack[historyPos], false); } });
  fwdBtn.addEventListener('click', () => { if (historyPos < historyStack.length - 1) { historyPos += 1; selectFile(historyStack[historyPos], false); } });

  // ---- TAB 3: WORLDS & EXPERIMENTS JUDGE ----
  const wCatSel = document.getElementById('world-cat');
  const wVerSel = document.getElementById('world-verdict');
  const wSolSel = document.getElementById('world-solver');
  const wSearch = document.getElementById('world-search');
  const wCount = document.getElementById('world-count');
  const wBody = document.getElementById('worlds-tbody');
  const wSummary = document.getElementById('worlds-summary');

  function initWorldFilters() {
    const cats = [...new Set(ATLAS.worlds.map(w => w[1]))].sort();
    const vers = [...new Set(ATLAS.worlds.map(w => w[2]))].sort();
    const sols = [...new Set(ATLAS.worlds.map(w => w[3]).filter(Boolean))].sort();
    wCatSel.innerHTML = '<option value="all">All Categories (' + cats.length + ')</option>' + cats.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
    wVerSel.innerHTML = '<option value="all">All Verdicts</option>' + vers.map(v => `<option value="${esc(v)}">${esc(v)}</option>`).join('');
    wSolSel.innerHTML = '<option value="all">All Solvers</option>' + sols.map(s => `<option value="${esc(s)}">${esc(s)}</option>`).join('');
    const vc = ATLAS.judge_summary.verdict_counts || {};
    wSummary.innerHTML = Object.entries(vc).map(([k, v]) =>
      `<div class="metric-box"><div class="mv">${v}</div><div class="ml">${esc(k)}</div></div>`
    ).join('');
  }

  const STAGE_LABELS = ['L','P','K','C','W','E','R'];
  function renderWorlds() {
    const q = worldQuery.trim().toLowerCase();
    const rows = ATLAS.worlds.filter(w => {
      if (worldCat !== 'all' && w[1] !== worldCat) return false;
      if (worldVerdict !== 'all' && w[2] !== worldVerdict) return false;
      if (worldSolver !== 'all' && w[3] !== worldSolver) return false;
      if (q && !(w[0] + ' ' + w[1] + ' ' + w[2] + ' ' + w[3] + ' ' + w[11] + ' ' + w[12]).toLowerCase().includes(q)) return false;
      return true;
    });
    wCount.textContent = `${rows.length} / ${ATLAS.worlds.length} worlds`;
    const slice = rows.slice(0, worldLimit);
    wBody.innerHTML = slice.map((w, idx) => {
      const dots = w[4].split('').map((b, i) => `<span class="sdot ${b==='1'?'ok':'no'}" title="${STAGE_LABELS[i]}">${STAGE_LABELS[i]}</span>`).join('');
      const cmd = `python3 tools/world.py exec ${w[0]} --out artifacts/exec_${w[0].split('/').pop().replace('.scene','')} --no-video`;
      return `<tr>
        <td><code>${esc(w[0])}</code><div style="font-size:11.5px;color:var(--muted)">${esc(w[11] || w[12])}</div></td>
        <td><span class="vbadge v-${esc(w[2])}">${esc(w[2])}</span></td>
        <td><code>${esc(w[3] || '-')}</code></td>
        <td><span class="stage-dots">${dots}</span></td>
        <td>${w[5]}f / ${w[6]}a</td>
        <td>${esc(w[7])} (${w[8]}p, ${w[9]}px)</td>
        <td>${w[10]}ms</td>
        <td><button class="copy-btn" data-wcmd="${esc(cmd)}">Copy exec</button></td>
      </tr>`;
    }).join('') + (rows.length > slice.length ? `<tr><td colspan="8" style="text-align:center"><button id="more-worlds-btn" class="hist-btn">Load more (${rows.length - slice.length} remaining)</button></td></tr>` : '');
    wBody.querySelectorAll('[data-wcmd]').forEach(btn => btn.addEventListener('click', () => copyText(btn.dataset.wcmd, btn)));
    const mb = document.getElementById('more-worlds-btn');
    if (mb) mb.addEventListener('click', () => { worldLimit += 120; renderWorlds(); });
  }
  wCatSel.addEventListener('change', () => { worldCat = wCatSel.value; worldLimit = 100; renderWorlds(); });
  wVerSel.addEventListener('change', () => { worldVerdict = wVerSel.value; worldLimit = 100; renderWorlds(); });
  wSolSel.addEventListener('change', () => { worldSolver = wSolSel.value; worldLimit = 100; renderWorlds(); });
  wSearch.addEventListener('input', () => { worldQuery = wSearch.value; worldLimit = 100; renderWorlds(); });

  // ---- TAB 4: AI MODEL & TRAINING LAB ----
  function renderModelTab() {
    const m = ATLAS.model;
    const cc = m.corpus_counts || {};
    const eb = m.eval_before || {}, ea = m.eval_after || {};
    const el = document.getElementById('model-tab-body');
    const scriptRows = (m.scripts || []).map(([sp, desc]) => {
      const idx = pathToIdx[sp];
      const link = idx !== undefined ? `<button class="dep-chip" data-open-script="${idx}">${esc(sp)}</button>` : `<code>${esc(sp)}</code>`;
      return `<tr><td>${link}</td><td>${esc(desc)}</td></tr>`;
    }).join('');
    el.innerHTML = `
      <div class="metric-bar-wrap">
        <div class="metric-box"><div class="mv">${(m.hf_size_mb/1024).toFixed(2)} GB</div><div class="ml">Fused HF .safetensors (qwen2 3B)</div></div>
        <div class="metric-box"><div class="mv">${m.lora_size_mb} MB</div><div class="ml">Apple Silicon MLX QLoRA Adapter</div></div>
        <div class="metric-box"><div class="mv">${cc.seeds_compiled || 772}</div><div class="ml">Compiled Seed Worlds</div></div>
        <div class="metric-box"><div class="mv">${(cc.sft_train||3900)+(cc.self_repair_trajectories||2314)}</div><div class="ml">MLX Train Examples (SFT + Repair)</div></div>
        <div class="metric-box"><div class="mv">${((eb.compile_at_repair2||0)*100).toFixed(1)}% &rarr; ${((ea.compile_at_repair2||0)*100).toFixed(1)}%</div><div class="ml">Pilot compile@repair2 Lift</div></div>
        <div class="metric-box"><div class="mv">${(eb.mean_reward||0).toFixed(3)} &rarr; ${(ea.mean_reward_repair2||0).toFixed(3)}</div><div class="ml">Pilot Mean Verifier Reward</div></div>
      </div>
      <div class="grid-2" style="margin-top:16px">
        <div class="card">
          <h3>Where Model Artifacts Live</h3>
          <ul style="margin:6px 0 0 18px;font-size:13.5px">
            <li><strong>Standalone HF Transformers (.safetensors):</strong> <code>${esc(m.hf_dir)}</code> (${m.hf_size_mb} MB)</li>
            <li><strong>MLX QLoRA Adapter + Eval JSONs:</strong> <code>${esc(m.lora_dir)}</code> (${m.lora_size_mb} MB)</li>
            <li><strong>Verified SFT / Repair / RLVR Corpus:</strong> <code>${esc(m.corpus_dir)}</code></li>
            <li><strong>Training Ratio:</strong> ~70% general compositional solvers (action, Hamiltonian, ODE, PDE, fluid, acoustics, Dirac, eigensolver, RG, lattice gauge, BSSN) / ~30% granular tiers, datasets, and assumption bends.</li>
          </ul>
        </div>
        <div class="card">
          <h3>Live Verified Turnkey Sample (ask_model.py)</h3>
          <pre style="font-size:12px"><code># MLX backend (fastest on Apple Silicon; verified reward=0.95 in 1 attempt):
.venv-mlx/bin/python tools/language/ask_model.py \\
  "Simulate a 1D underdamped harmonic oscillator with mass 1 kg, stiffness 16 N/m, damping 0.4 kg/s for 4 s" \\
  --backend mlx --model artifacts/models/scene-coder-3b-hf \\
  --out artifacts/model_demo --exec

# Standard PyTorch Hugging Face Transformers (.safetensors):
python3 tools/language/ask_model.py "Simulate a simple pendulum..." \\
  --backend hf --model artifacts/models/scene-coder-3b-hf --out artifacts/hf_demo --exec</code></pre>
        </div>
      </div>
      <h3 style="margin-top:22px">Associated Model, Corpus &amp; Judging Scripts</h3>
      <div class="table-wrap"><table><thead><tr><th>Script</th><th>Role</th></tr></thead><tbody>${scriptRows}</tbody></table></div>
    `;
    el.querySelectorAll('[data-open-script]').forEach(btn => {
      btn.addEventListener('click', () => { setTab('codebase'); selectFile(Number(btn.dataset.openScript), true); });
    });
  }

  // ---- TAB 5: FILMS & VIDEO JUDGE ----
  function renderFilmsTab() {
    const vids = ATLAS.videos || [];
    const el = document.getElementById('films-tab-body');
    const rows = vids.map(v => `<tr>
      <td><code>${esc(v.path)}</code></td>
      <td><span class="vbadge v-${esc(v.verdict)}">${esc(v.verdict)}</span></td>
      <td>${v.width}x${v.height} @ ${v.fps}fps</td>
      <td>${v.duration_s}s (${v.size_kb} KB)</td>
      <td>std=${v.mean_luma_std} / nonbg=${v.mean_nonbg_pct}%</td>
      <td>motion=${v.mean_motion}</td>
      <td>${v.has_audio ? ('sync ' + v.audio_sync_delta_s + 's') : 'video-only'}</td>
    </tr>`).join('');
    el.innerHTML = `
      <div class="metric-bar-wrap">
        <div class="metric-box"><div class="mv">${vids.length}</div><div class="ml">Rendered MP4 Films Judged</div></div>
        <div class="metric-box"><div class="mv">${vids.filter(v => v.verdict === 'PASS').length} / ${vids.length}</div><div class="ml">Visual &amp; Motion PASS</div></div>
        <div class="metric-box"><div class="mv">53 Pages</div><div class="ml">Volume I Monograph (<a href="../book/index.html">Open Book</a>)</div></div>
        <div class="metric-box"><div class="mv">122</div><div class="ml">Cited Empirical Datasets</div></div>
      </div>
      <div class="table-wrap" style="margin-top:14px">
        <table>
          <thead><tr><th>Rendered MP4 Path</th><th>Verdict</th><th>Resolution</th><th>Duration</th><th>Contrast / Coverage</th><th>Motion</th><th>Audio</th></tr></thead>
          <tbody>${rows || '<tr><td colspan="7">Run python3 tools/language/judge_scenes.py to populate live video scores.</td></tr>'}</tbody>
        </table>
      </div>`;
  }

  function checkHash() {
    const m = window.location.hash.match(/^#file=(.+)$/);
    if (m) {
      const target = decodeURIComponent(m[1]);
      if (target in pathToIdx) { setTab('codebase'); selectFile(pathToIdx[target], true); }
    } else if (window.location.hash.startsWith('#tab=')) {
      setTab(window.location.hash.slice(5));
    }
  }
  window.addEventListener('hashchange', checkHash);
  renderAtlas();
  renderCodebaseAll();
  initWorldFilters();
  checkHash();
})();
</script>
"""


def build_codebase_body() -> tuple[str, str]:
    """Return `(body_html, extra_script)` for the unified Master Project Explorer (`docs/site/codebase.html`)."""
    data = _scan_codebase()
    atlas = project_atlas.build_atlas_data()
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")
    atlas_payload = json.dumps(atlas, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")
    jsum = atlas["judge_summary"]

    body = f"""
    <style>{EXPLORER_CSS}</style>
    <div class="hero">
      <h1>Master Project Explorer &amp; Asset Atlas</h1>
      <p class="lead">
        One fast, exhaustive map of the entire repository: where every package, AI <code>.safetensors</code> model,
        training corpus, empirical dataset, rendered MP4 film, monograph chapter, and executable script lives —
        backed by live 7-stage compiler, phase-space, and video judge results across all {jsum.get('scenes_total') or len(atlas['worlds'])} standalone worlds.
      </p>
      <p style="margin-top: 10px; font-size: 14px;">
        Full zoomable SVG/HTML map: <a href="../project/dependency_graph.html">File Dependency Graph ({len(data['files'])} files, {data['total_edges']} edges, 0 cycles)</a> &middot;
        Compiler stages: <a href="language.html">.scene Language Stage Explorer</a> &middot;
        Monograph: <a href="../book/index.html">Volume I Book (53 pages)</a>
      </p>
    </div>

    <div class="tab-bar" role="tablist">
      <button class="tab-btn active" data-tab="atlas">1. Where Everything Lives ({len(atlas['atlas'])})</button>
      <button class="tab-btn" data-tab="codebase">2. Codebase &amp; Dependencies ({len(data['files'])})</button>
      <button class="tab-btn" data-tab="worlds">3. Worlds &amp; Stage Judge ({len(atlas['worlds'])})</button>
      <button class="tab-btn" data-tab="model">4. AI Model &amp; Training Lab</button>
      <button class="tab-btn" data-tab="films">5. Films, Book &amp; Datasets ({len(atlas['videos'])})</button>
      <button class="tab-btn" data-tab="labs">6. Interactive Engine Labs (7)</button>
    </div>

    <div id="tab-atlas" class="tab-panel active">
      <section class="block" style="margin-top:0">
        <h2>Complete Repository &amp; Artifact Atlas</h2>
        <p>Every folder, solver layer, model checkpoint, film directory, web studio, and associated CLI script with copyable run commands.</p>
        <div class="filter-bar" style="margin-bottom:10px">
          <input id="atlas-search" type="search" placeholder="Search assets, paths, models, scripts, Docker, WASM, book...">
        </div>
        <div id="atlas-groups" class="layer-strip"></div>
        <div id="atlas-grid" class="atlas-grid"></div>
      </section>
    </div>

    <div id="tab-codebase" class="tab-panel">
      <section class="block" style="margin-top:0">
        <h2>Conceptual Layers &amp; Subpackage Divisions</h2>
        <div id="layer-strip" class="layer-strip"></div>
        <div id="concept-banner" class="concept-banner"></div>
        <div id="cluster-grid" class="cluster-grid"></div>
      </section>
      <section class="block">
        <h2>Guided Concept-to-Code Reading Tours</h2>
        <div id="tour-strip" class="tour-strip"></div>
        <div id="tour-rail" class="tour-rail"></div>
      </section>
      <section class="block">
        <h2>Interactive Module &amp; Live 1-Hop Dependency Inspector</h2>
        <div class="explorer-shell">
          <div class="pane">
            <div class="pane-head">
              <input id="file-search" type="search" placeholder="Filter by path, docstring, tier, or symbol...">
              <select id="file-sort" aria-label="Sort modules">
                <option value="path">Sort: Path</option>
                <option value="fanin">Sort: Most Imported</option>
                <option value="fanout">Sort: Most Imports</option>
                <option value="lines">Sort: Lines</option>
                <option value="tier">Sort: TIER</option>
              </select>
              <span id="file-count" class="search-count"></span>
            </div>
            <div id="file-list" class="file-list"></div>
          </div>
          <div class="pane">
            <div class="pane-head">
              <strong>Module Inspector &amp; Local Dependency Graph</strong>
              <div class="hist-bar">
                <button id="hist-back" class="hist-btn" disabled>&larr; Back</button>
                <button id="hist-fwd" class="hist-btn" disabled>Forward &rarr;</button>
              </div>
            </div>
            <div id="inspector-body" class="inspector-body"></div>
          </div>
        </div>
      </section>
    </div>

    <div id="tab-worlds" class="tab-panel">
      <section class="block" style="margin-top:0">
        <h2>Live 7-Stage Compiler, Output &amp; Phase-Space Judge</h2>
        <p>Stage dots: <code>L</code> lex, <code>P</code> parse, <code>K</code> link, <code>C</code> check, <code>W</code> lower, <code>E</code> emit (optional), <code>R</code> live run.</p>
        <div id="worlds-summary" class="metric-bar-wrap"></div>
        <div class="filter-bar" style="flex-wrap:wrap;gap:8px;margin-bottom:12px">
          <input id="world-search" type="search" placeholder="Search worlds, answers, solvers, diagnostics..." style="flex:1;min-width:220px">
          <select id="world-cat"></select>
          <select id="world-verdict"></select>
          <select id="world-solver"></select>
          <span id="world-count" class="count-pill"></span>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>World &amp; Sample Output</th><th>Verdict</th><th>Solver</th><th>Stages</th><th>Out</th><th>Phase SVG</th><th>Time</th><th>Run</th></tr></thead>
            <tbody id="worlds-tbody"></tbody>
          </table>
        </div>
      </section>
    </div>

    <div id="tab-model" class="tab-panel">
      <section class="block" style="margin-top:0">
        <h2>AI .scene Coder Model (.safetensors) &amp; Training Lab</h2>
        <div id="model-tab-body"></div>
      </section>
    </div>

    <div id="tab-films" class="tab-panel">
      <section class="block" style="margin-top:0">
        <h2>Rendered MP4 Video Judge, Book &amp; Empirical Datasets</h2>
        <div id="films-tab-body"></div>
      </section>
    </div>

    <div id="tab-labs" class="tab-panel">
      {interactive_labs.labs_html()}
    </div>
"""
    extra_script = (
        f"<script>window.__CODEBASE_DATA__ = {payload};\n"
        f"window.__ATLAS_DATA__ = {atlas_payload};</script>\n{EXPLORER_JS}\n{interactive_labs.labs_js()}"
    )
    return body, extra_script
