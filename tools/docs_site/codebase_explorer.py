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
                doc = _first_line(ast.get_docstring(tree), limit=260)
                for node in tree.body:
                    if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                        symbols.append(["class", node.name, _first_line(ast.get_docstring(node), 110)])
                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                        symbols.append(["def", node.name + _sig_of(node), _first_line(ast.get_docstring(node), 110)])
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
"""


EXPLORER_JS = r"""
<script>
(function() {
  const DATA = window.__CODEBASE_DATA__;
  const layersById = Object.fromEntries(DATA.layers.map(l => [l.id, l]));
  const clustersById = Object.fromEntries(DATA.clusters.map(c => [c.id, c]));
  const pathToIdx = Object.fromEntries(DATA.files.map((f, i) => [f.path, i]));

  let activeLayer = 'all';
  let activeCluster = 'all';
  let searchQuery = '';
  let sortBy = 'path';
  let selectedIdx = pathToIdx['simulation/language/pipeline.py'] ?? 0;
  let activeTour = null;
  let historyStack = [selectedIdx];
  let historyPos = 0;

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

  function esc(s) {
    return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function fmtCode(s) {
    return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
  }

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
      btn.addEventListener('click', () => {
        activeLayer = btn.dataset.layer;
        activeCluster = 'all';
        renderAll();
      });
    });
  }

  function renderConceptBanner() {
    if (activeLayer === 'all') {
      conceptBanner.style.borderLeftColor = '#1d4e89';
      conceptBanner.innerHTML = `
        <h3>Repository Architecture: Strictly Layered, Zero-Cycle DAG</h3>
        <p>Every file lives in one conceptual layer with one-way import boundaries enforced by <code>tests/test_architecture.py</code>:
        <code>mathematics/</code> &rarr; <code>physics/</code> &rarr; <code>simulation/</code> &rarr; <code>physics_engine/</code>, <code>viz/</code>, <code>figures/</code>, <code>tools/</code>.
        Click any layer pill above or any conceptual grouping card below to isolate its modules.</p>
        <span class="boundary-chip">${DATA.files.length} Python files &middot; ${DATA.clusters.length} conceptual groupings &middot; ${DATA.total_edges} directed internal imports &middot; 0 dependency cycles</span>`;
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
      let html = '';
      for (const l of DATA.layers) {
        const tot = DATA.layer_totals[l.id] || {files: 0, lines: 0};
        const subCount = DATA.clusters.filter(c => c.layer === l.id).length;
        html += `<div class="cluster-card" style="border-top:3px solid ${l.color}" data-open-layer="${esc(l.id)}">
          <div class="cid" style="color:${l.color}">${esc(l.path)}</div>
          <h4>${esc(l.name)}</h4>
          <p>${fmtCode(l.concept)}</p>
          <div class="cluster-meta">${tot.files} files &middot; ${subCount} subpackage groupings &middot; ${tot.lines.toLocaleString()} lines &rarr;</div>
        </div>`;
      }
      clusterGrid.innerHTML = html;
      clusterGrid.querySelectorAll('[data-open-layer]').forEach(el => {
        el.addEventListener('click', () => {
          activeLayer = el.dataset.openLayer;
          activeCluster = 'all';
          renderAll();
        });
      });
      return;
    }
    const visible = DATA.clusters.filter(c => c.layer === activeLayer);
    let html = `<div class="cluster-card ${activeCluster==='all'?'active':''}" data-cid="all">
      <div class="cid">ALL IN ${esc(activeLayer.toUpperCase())}</div>
      <h4>All ${esc(layersById[activeLayer].name)} modules</h4>
      <p>Show every file across all ${visible.length} conceptual groupings in this layer.</p>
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
      el.addEventListener('click', () => {
        activeCluster = el.dataset.cid;
        renderClusters();
        renderFileList();
      });
    });
  }

  function renderTours() {
    let html = '';
    for (const t of DATA.tours) {
      const isAct = activeTour && activeTour.id === t.id;
      html += `<div class="tour-card ${isAct?'active':''}" data-tid="${esc(t.id)}">
        <h4>${esc(t.title)}</h4>
        <p>${fmtCode(t.summary)} (${t.indices.length} stops)</p>
      </div>`;
    }
    tourStrip.innerHTML = html;
    tourStrip.querySelectorAll('.tour-card').forEach(el => {
      el.addEventListener('click', () => {
        const t = DATA.tours.find(x => x.id === el.dataset.tid);
        if (activeTour && activeTour.id === t.id) {
          activeTour = null;
        } else {
          activeTour = t;
          if (t.indices.length) selectFile(t.indices[0], true);
        }
        renderTours();
        renderTourRail();
      });
    });
    renderTourRail();
  }

  function renderTourRail() {
    if (!activeTour) {
      tourRail.className = 'tour-rail';
      tourRail.innerHTML = '';
      return;
    }
    tourRail.className = 'tour-rail open';
    const stepsHtml = activeTour.indices.map((idx, stepNo) => {
      const f = DATA.files[idx];
      const base = f.path.split('/').slice(-2).join('/');
      const cls = idx === selectedIdx ? 'tour-step-btn current' : 'tour-step-btn';
      return `<button class="${cls}" data-idx="${idx}">${stepNo + 1}. ${esc(base)}</button>`;
    }).join('<span>&rarr;</span>');
    tourRail.innerHTML = `<div><strong>Guided Trace:</strong> ${esc(activeTour.title)} &mdash; <span style="color:var(--muted)">${esc(activeTour.summary)}</span></div>
      <div class="tour-steps">${stepsHtml}</div>`;
    tourRail.querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => selectFile(Number(btn.dataset.idx), true));
    });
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
    const slice = idxs.slice(0, 450);
    let html = '';
    for (const idx of slice) {
      const f = DATA.files[idx];
      const tierBadge = f.tier ? `<span>TIER (${esc(f.tier)})</span>` : '';
      html += `<div class="file-row ${idx===selectedIdx?'selected':''}" data-idx="${idx}">
        <div class="fpath">${esc(f.path)}</div>
        ${f.doc ? `<div class="fdoc">${esc(f.doc.slice(0, 125))}</div>` : ''}
        <div class="fstats">
          <span>${f.lines} lines</span>
          <span>${f.total_symbols} public symbols</span>
          <span>in: ${f.imported_by.length}</span>
          <span>out: ${f.imports.length}</span>
          ${tierBadge}
        </div>
      </div>`;
    }
    if (idxs.length > slice.length) {
      html += `<div style="padding:10px 14px;font-size:12.5px;color:var(--muted)">Showing first ${slice.length} of ${idxs.length}. Refine search or select a grouping.</div>`;
    }
    fileList.innerHTML = html || '<div style="padding:18px;color:var(--muted)">No files match the current filter.</div>';
    fileList.querySelectorAll('.file-row').forEach(row => {
      row.addEventListener('click', () => selectFile(Number(row.dataset.idx), true));
    });
  }

  function selectFile(idx, pushHist) {
    if (idx < 0 || idx >= DATA.files.length) return;
    selectedIdx = idx;
    if (pushHist) {
      if (historyStack[historyPos] !== idx) {
        historyStack = historyStack.slice(0, historyPos + 1);
        historyStack.push(idx);
        historyPos = historyStack.length - 1;
      }
    }
    const f = DATA.files[idx];
    if (window.location.hash !== '#file=' + encodeURIComponent(f.path)) {
      history.replaceState(null, '', '#file=' + encodeURIComponent(f.path));
    }
    renderInspector();
    renderFileList();
    renderTourRail();
    backBtn.disabled = historyPos <= 0;
    fwdBtn.disabled = historyPos >= historyStack.length - 1;
  }

  function renderInspector() {
    const f = DATA.files[selectedIdx];
    const l = layersById[f.layer] || {name: f.layer, boundary: ''};
    const c = clustersById[f.cluster] || {title: f.cluster, concept: ''};

    const outChips = f.imports.length
      ? f.imports.map(i => `<button class="dep-chip" data-jump="${i}">${esc(DATA.files[i].path)}</button>`).join('')
      : '<span style="font-size:13px;color:var(--muted)">No internal repository imports (leaf module).</span>';

    const inChips = f.imported_by.length
      ? f.imported_by.map(i => `<button class="dep-chip in-chip" data-jump="${i}">${esc(DATA.files[i].path)}</button>`).join('')
      : '<span style="font-size:13px;color:var(--muted)">Not imported by other Python modules (top-level entry or standalone script).</span>';

    const symItems = f.symbols.length
      ? '<ul class="sym-list">' + f.symbols.map(s =>
          `<li><span class="sym-kind">${esc(s[0])}</span><code>${esc(s[1])}</code>${s[2] ? `<span class="sym-doc">${esc(s[2])}</span>` : ''}</li>`
        ).join('') + '</ul>'
      : '<p style="font-size:13px;color:var(--muted)">No public top-level classes or functions (script or data/constants module).</p>';

    inspBody.innerHTML = `
      <div class="insp-title">${esc(f.path)}</div>
      <div class="insp-badges">
        <span class="pill">${esc(l.name)}</span>
        <span class="pill pill-teal">${esc(c.title)}</span>
        ${f.tier ? `<span class="pill pill-amber">TIER (${esc(f.tier)})</span>` : ''}
        <span class="pill pill-plum">${f.lines} lines</span>
      </div>
      <p style="margin:6px 0 10px;font-size:14px">${esc(f.doc || 'Module docstring not declared.')}</p>
      <div style="background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin-bottom:14px;font-size:13px">
        <strong>Conceptual Grouping (<code>${esc(f.cluster)}/</code>):</strong> ${fmtCode(c.concept)}<br>
        <strong>Layer Boundary:</strong> ${fmtCode(l.boundary)}
      </div>
      <h4 style="margin:12px 0 4px;font-size:14px">Upstream Providers — Imports From (${f.imports.length})</h4>
      <div class="dep-chips">${outChips}</div>
      <h4 style="margin:12px 0 4px;font-size:14px">Downstream Consumers — Imported By (${f.imported_by.length})</h4>
      <div class="dep-chips">${inChips}</div>
      <h4 style="margin:14px 0 4px;font-size:14px">Public API Outline (${f.total_symbols} symbols${f.total_symbols > f.symbols.length ? ', showing top ' + f.symbols.length : ''})</h4>
      ${symItems}
    `;
    inspBody.querySelectorAll('button[data-jump]').forEach(btn => {
      btn.addEventListener('click', () => {
        const targetIdx = Number(btn.dataset.jump);
        activeLayer = 'all';
        activeCluster = 'all';
        searchQuery = '';
        searchInput.value = '';
        renderLayers();
        renderConceptBanner();
        renderClusters();
        selectFile(targetIdx, true);
      });
    });
  }

  function renderAll() {
    renderLayers();
    renderConceptBanner();
    renderClusters();
    renderTours();
    renderFileList();
    renderInspector();
  }

  searchInput.addEventListener('input', () => {
    searchQuery = searchInput.value;
    renderFileList();
  });
  sortSelect.addEventListener('change', () => {
    sortBy = sortSelect.value;
    renderFileList();
  });
  backBtn.addEventListener('click', () => {
    if (historyPos > 0) {
      historyPos -= 1;
      selectFile(historyStack[historyPos], false);
    }
  });
  fwdBtn.addEventListener('click', () => {
    if (historyPos < historyStack.length - 1) {
      historyPos += 1;
      selectFile(historyStack[historyPos], false);
    }
  });

  function checkHash() {
    const m = window.location.hash.match(/^#file=(.+)$/);
    if (m) {
      const target = decodeURIComponent(m[1]);
      if (target in pathToIdx) {
        selectFile(pathToIdx[target], true);
      }
    }
  }
  window.addEventListener('hashchange', checkHash);
  renderAll();
  checkHash();
})();
</script>
"""


def build_codebase_body() -> tuple[str, str]:
    """Return `(body_html, extra_script)` for `docs/site/codebase.html`."""
    data = _scan_codebase()
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")

    body = f"""
    <style>{EXPLORER_CSS}</style>
    <div class="hero">
      <h1>Interactive Codebase Explorer</h1>
      <p class="lead">
        Explore all {len(data['files'])} Python modules by conceptual layer, physical domain, or dependency chain.
        Click any layer or grouping card to see why that division exists, trace guided Concept-to-Code paths,
        or click any module to inspect its public classes, functions, and upstream/downstream import graph.
      </p>
      <p style="margin-top: 10px; font-size: 14px;">
        Full zoomable SVG/HTML map: <a href="../project/dependency_graph.html">Repository File Dependency Graph ({len(data['files'])} files, {data['total_edges']} edges, 0 cycles)</a> &middot;
        Compiler stages: <a href="language.html">.scene Language Stage Explorer</a>
      </p>
    </div>

    <section class="block">
      <h2>1. Conceptual Layers &amp; Subpackage Divisions</h2>
      <div id="layer-strip" class="layer-strip"></div>
      <div id="concept-banner" class="concept-banner"></div>
      <div id="cluster-grid" class="cluster-grid"></div>
    </section>

    <section class="block">
      <h2>2. Guided Concept-to-Code Reading Tours</h2>
      <p>Click any workflow below to step through the exact files that implement that physical capability end to end.</p>
      <div id="tour-strip" class="tour-strip"></div>
      <div id="tour-rail" class="tour-rail"></div>
    </section>

    <section class="block">
      <h2>3. Interactive Module &amp; Dependency Inspector</h2>
      <div class="explorer-shell">
        <div class="pane">
          <div class="pane-head">
            <input id="file-search" type="search" placeholder="Filter by path, docstring, tier, or symbol...">
            <select id="file-sort" aria-label="Sort modules">
              <option value="path">Sort: Path</option>
              <option value="fanin">Sort: Most Imported (Fan-In)</option>
              <option value="fanout">Sort: Most Imports (Fan-Out)</option>
              <option value="lines">Sort: Lines</option>
              <option value="tier">Sort: TIER</option>
            </select>
            <span id="file-count" class="search-count"></span>
          </div>
          <div id="file-list" class="file-list"></div>
        </div>
        <div class="pane">
          <div class="pane-head">
            <strong>Module Inspector</strong>
            <div class="hist-bar">
              <button id="hist-back" class="hist-btn" disabled>&larr; Back</button>
              <button id="hist-fwd" class="hist-btn" disabled>Forward &rarr;</button>
            </div>
          </div>
          <div id="inspector-body" class="inspector-body"></div>
        </div>
      </div>
    </section>
"""
    extra_script = f"<script>window.__CODEBASE_DATA__ = {payload};</script>\n{EXPLORER_JS}"
    return body, extra_script
