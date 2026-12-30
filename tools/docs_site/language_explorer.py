"""Build the in-depth interactive Per-Stage `.scene` Language Explorer for `docs/site/language.html`.

Runs the real `.scene` compiler pipeline stage-by-stage (`lex`, `parse`, `link`, `check`,
`action`, `lower`, `emit`, `run`) on six curated programs spanning constrained actions, Free-Body
Diagrams with Coulomb friction, explicit Hamiltonians, continuum field PDEs, coupled ODEs, and an
intentional faulty program showing exact compiler diagnostics and self-repair.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from scene_tools import phase as phase_cmd, run as run_cmd, show, stage as stage_cmd
from simulation.language import pipeline
from simulation.language.codegen import emit as emit_mod
from simulation.language.lowering import action_view, lower as lower_mod

STAGES_META: list[dict[str, Any]] = [
    {
        "id": "source",
        "num": "0",
        "name": "Source",
        "short": ".scene text",
        "input": "UTF-8 `.scene` program text",
        "output": "Line-numbered source with header, declarations, laws, and queries",
        "guarantees": "Declarative specification carrying explicit SI units, tier ceiling, and evidence or idealization statement.",
        "codes": "File encoding / top-level layout",
        "files": ["simulation/language/pipeline.py"],
        "cli": "cat {file}",
    },
    {
        "id": "lex",
        "num": "1",
        "name": "Lex",
        "short": "Tokens & spans",
        "input": "Raw UTF-8 source text",
        "output": "Ordered token stream `(line:col, kind, text)` plus `INDENT`/`DEDENT` and trivia",
        "guarantees": "Classifies keywords, SI units, numbers, labels, assumption IDs (`A10.1`), and operators against the language tables.",
        "codes": "E102–E108 (lexical errors)",
        "files": [
            "simulation/language/frontend/lexer.py",
            "simulation/language/tables/units.toml",
        ],
        "cli": "python3 tools/world.py stage lex {file}",
    },
    {
        "id": "parse",
        "num": "2",
        "name": "Parse",
        "short": "Syntax tree (AST)",
        "input": "Token stream from `lex`",
        "output": "Typed AST nodes (`Header`, `Body`, `Potential`, `Dissipation`, `Constraint`, `Field`, `Equation`, `Watch`, `Ask`)",
        "guarantees": "Checks block grammar (`grammar.ebnf`), expression precedence, and statement slot syntax with line-level error recovery.",
        "codes": "E200–E218 (syntax errors)",
        "files": [
            "simulation/language/frontend/parser.py",
            "simulation/language/frontend/expressions.py",
            "simulation/language/frontend/syntax.py",
        ],
        "cli": "python3 tools/world.py stage parse {file}",
    },
    {
        "id": "link",
        "num": "3",
        "name": "Link",
        "short": "Parts & symbols",
        "input": "Syntax tree + folder / `worlds/parts/`",
        "output": "Expanded statement list, SHA-256 part hashes (`scene.lock`), and resolved symbol declaration table",
        "guarantees": "Expands `include` parts deterministically, verifies lock hashes, and resolves every identifier (`let`, `body`, `coordinate`, `anchor`, `field`, `watch`).",
        "codes": "E301–E310, E701–E705 (name & include errors)",
        "files": [
            "simulation/language/frontend/expand.py",
            "simulation/language/frontend/names.py",
        ],
        "cli": "python3 tools/world.py stage link {file}",
    },
    {
        "id": "check",
        "num": "4",
        "name": "Check",
        "short": "SI dims & tiers",
        "input": "Linked AST & symbol table",
        "output": "Dimensional & tier verification report, assumption checks, and diagnostic list (`0 errors` when valid)",
        "guarantees": "Infers 6D SI dimensions on every expression, checks every construct against the declared `tier`, validates `bend` IDs against the assumption registry, and requires `evidence` or `no_evidence`.",
        "codes": "E401–E449 (types/units), E5xx (tiers/assumptions), E6xx (counts)",
        "files": [
            "simulation/language/checker/check.py",
            "simulation/language/checker/statements.py",
            "simulation/language/checker/stance.py",
            "simulation/language/checker/evaluate.py",
        ],
        "cli": "python3 tools/world.py stage check {file}",
    },
    {
        "id": "action",
        "num": "5",
        "name": "Action IR",
        "short": "Variational L/H",
        "input": "Checked program",
        "output": "`ActionWorld` configuration space, kinetic/potential/Hamiltonian terms, eliminated holonomic constraints, Rayleigh dissipation, and derived Euler-Lagrange or Hamilton equations",
        "guarantees": "Eliminates rigid constraints (`rod`) into generalized coordinates, separates conservative terms from non-variational dissipation, and selects the symplectic or RK4 integrator. Field PDE and ODE worlds pass directly to `lower`.",
        "codes": "E7xx / A10.4 (positive-definite kinetic matrix)",
        "files": [
            "simulation/language/lowering/action.py",
            "simulation/language/lowering/action_view.py",
            "simulation/solvers/action_world.py",
        ],
        "cli": "python3 tools/world.py stage action {file}",
    },
    {
        "id": "lower",
        "num": "6",
        "name": "Lower",
        "short": "Phased Scene IR",
        "input": "Checked program (+ Action IR when applicable)",
        "output": "Ordered 6-phase `Scene` call plan (`settings`, `bodies`, `links`, `forces`, `watches`, `stop`) + serializable `.world` JSON form",
        "guarantees": "Translates every declarative construct into explicit, deterministic `Scene` builder calls and records all defaults and active assumptions.",
        "codes": "E7xx (lowering refusals)",
        "files": [
            "simulation/language/lowering/lower.py",
            "simulation/language/lowering/form.py",
        ],
        "cli": "python3 tools/world.py stage lower {file}",
    },
    {
        "id": "emit",
        "num": "7",
        "name": "Emit (Py)",
        "short": "Interval codegen",
        "input": "Checked ActionWorld (separable / variational systems)",
        "output": "Straight-line pure-Python outward-rounded binary64 (`math.nextafter`) interval program: `init`, `step`, `observe`, `jacobian`, and symbolic equation listing",
        "guarantees": "Compiles the derived equations into zero-dependency straight-line Python interval code that preserves proven binary64 enclosures without AST interpretation overhead.",
        "codes": "`NotEmitted` when a world uses field PDEs, ODEs, or non-emitted dissipation",
        "files": [
            "simulation/language/codegen/emit.py",
            "simulation/language/codegen/emit_targets.py",
            "simulation/language/codegen/emit_runtime.py",
        ],
        "cli": "python3 tools/world.py stage emit {file}",
    },
    {
        "id": "run",
        "num": "8",
        "name": "Run & Audit",
        "short": "Live answers & 3σ",
        "input": "Lowered Form (executed on `Scene`)",
        "output": "Live stop time, watch window enclosures `[low, high]`, `ask` answers with SI units, and empirical `evidence` 3σ/5σ comparison verdicts",
        "guarantees": "Executes the compiled simulation to its stop condition and returns outward-rounded readings and dataset comparison verdicts.",
        "codes": "E801–E802 (runtime enforcement / unanswered query)",
        "files": [
            "simulation/language/analysis/run.py",
            "simulation/language/analysis/answers.py",
            "simulation/epistemic/data.py",
        ],
        "cli": "python3 tools/world.py run {file}",
    },
    {
        "id": "phase",
        "num": "9",
        "name": "Phase Space",
        "short": "Mandatory SVG",
        "input": "Executed trajectory (or compiler/runtime fault report)",
        "output": "Mandatory directed `(q, p)` phase-space portrait SVG with flow arrows, fixed points, and watch marks — or a diagnostic fault SVG showing exactly where and why the program halted",
        "guarantees": "ALWAYS emits a visual phase-space diagnostic artifact for every program (bodies, actions, Hamiltonians, ODEs, fields, AND faulty worlds).",
        "codes": "Diagnostic SVG emitted on E1xx–E8xx faults",
        "files": [
            "simulation/epistemic/phase_diagram.py",
            "tools/scene_tools/phase.py",
        ],
        "cli": "python3 tools/world.py phase {file}",
    },
]

FAULT_DEMO_SOURCE = """\
scene "Intentional Fault Demo: SI Unit Mismatch & Missing Symbol"
  description "Demonstrates how lex and parse succeed while check halts on dimensional mismatch (E401/E441) and unknown identifier (E301)."
  no_evidence "compiler diagnostic walkthrough"

tier 10

axes 2
step 0.005 s
theory newtonian

body Puck
  mass 1 kg
  place (1 s, 0 m)
  velocity (2 m/s, 0 m/s)

potential bad_spring = 1 / 2 * missing_k * Puck.x^2

stop at 1 s
"""

FAULT_DEMO_REPAIRED = """\
scene "Repaired World: 2D Harmonic Oscillator"
  description "Repaired version: place uses metres (1 m, 0 m) and stiffness k is declared with explicit SI units (4 N/m)."
  no_evidence "compiler diagnostic walkthrough (repaired)"

tier 10

axes 2
step 0.005 s
theory newtonian

let k = 4 N/m

body Puck
  mass 1 kg
  place (1 m, 0 m)
  velocity (2 m/s, 0 m/s)

potential spring = 1 / 2 * k * (Puck.x^2 + Puck.y^2)

stop at 1 s
"""

EXAMPLES_SPEC: list[dict[str, Any]] = [
    {
        "id": "rod_pendulum",
        "title": "Constrained Rod Pendulum",
        "badge": "All 9 stages + Emit (Py)",
        "file": "worlds/general/ROD_PENDULUM.scene",
        "summary": "Holonomic distance constraint eliminated into angle `Bob.theta`, compiled to straight-line pure-Python `nextafter` interval code, with a proven watch window at half-period.",
    },
    {
        "id": "fbd_incline",
        "title": "Free-Body Diagram: Rough Incline",
        "badge": "FBD + Coulomb Friction",
        "file": "worlds/general/FBD_BLOCK_ROUGH_INCLINE.scene",
        "summary": "Block on a 30-degree rough slope using generalized coordinate `s`, `planet earth`, set-valued Rayleigh Coulomb friction heating a thermal `Ramp` reservoir, and exact analytical `ask` checks.",
    },
    {
        "id": "hamiltonian_pendulum",
        "title": "Hamiltonian Form H(θ, p)",
        "badge": "Hamiltonian + Emit (Py)",
        "file": "worlds/general/PENDULUM_BY_HAMILTONIAN.scene",
        "summary": "Explicit `hamiltonian` row where the compiler derives `theta_dot = dH/dp` and `p_dot = -dH/dtheta` by dual numbers and emits straight-line Python interval code.",
    },
    {
        "id": "acoustic_pipe",
        "title": "1D Acoustic Wave Field PDE",
        "badge": "Field Density + Evidence",
        "file": "worlds/general/ACOUSTIC_PIPE_MODES.scene",
        "summary": "Spatial `grid`, `field`, and Lagrangian `density` lowering directly to the continuum wave solver, returning standing-wave normal-mode `spectrum` and empirical `evidence` against `SOUND`.",
    },
    {
        "id": "rlc_circuit",
        "title": "Underdamped Series RLC Circuit",
        "badge": "Coupled ODE Equations",
        "file": "worlds/general/PROB_RLC_SERIES_CIRCUIT.scene",
        "summary": "General `variable` + `equation` differential equations solving Kirchhoff's loop law and verifying simulated charge after one damped period against `exp(-gamma * T_d)`.",
    },
    {
        "id": "fault_demo",
        "title": "Compiler Diagnostics & Self-Repair",
        "badge": "Fault Halt Walkthrough",
        "file": "virtual/FAULT_DEMO.scene",
        "virtual_source": FAULT_DEMO_SOURCE,
        "repaired_source": FAULT_DEMO_REPAIRED,
        "summary": "Deliberately invalid program with a time literal inside a position vector (`1 s` where `m` is required) and an undeclared symbol (`missing_k`), showing exact early halt and repair.",
    },
]


def _truncate_lines(lines: list[str], limit: int) -> tuple[str, str]:
    if len(lines) <= limit:
        return "\n".join(lines), ""
    shown = "\n".join(lines[:limit])
    note = f"\n... ({len(lines) - limit} more lines omitted for display; run the CLI command above for full output)"
    return shown + note, f"{len(lines)} lines total (showing first {limit})"


def _run_example_stages(spec: dict[str, Any]) -> dict[str, Any]:
    rel = spec["file"]
    if "virtual_source" in spec:
        text = spec["virtual_source"]
        folder = ROOT / "worlds"
    else:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        folder = path.parent

    sources = {rel: tuple(text.split("\n"))}
    numbered = "\n".join(f"{i:>3} | {line}" for i, line in enumerate(text.splitlines(), 1))

    stages: dict[str, dict[str, Any]] = {
        "source": {
            "status": "ok",
            "meta": f"{len(text.splitlines())} lines",
            "output": numbered,
            "extra_note": spec.get("repaired_source", ""),
        }
    }

    # 1. Lex
    lexed = pipeline.lex_stage(text, rel)
    kind_counts = Counter(t.kind.name for t in lexed.tokens)
    lex_summary = ", ".join(f"{k}:{v}" for k, v in kind_counts.most_common(6))
    lex_out_lines = show.lex_lines(lexed)
    if lexed.errors:
        lex_out_lines += [""] + show.error_lines(lexed.errors, sources, rel)
    lex_text, lex_trunc = _truncate_lines(lex_out_lines, 90)
    stages["lex"] = {
        "status": "error" if lexed.errors else "ok",
        "meta": f"{len(lexed.tokens)} tokens ({lex_summary})" + (f" · {lex_trunc}" if lex_trunc else ""),
        "output": lex_text,
    }

    # 2. Parse
    parsed = pipeline.parse_stage(text, rel)
    parse_out_lines = show.parse_lines(parsed, text)
    if parsed.errors:
        parse_out_lines += [""] + show.error_lines(parsed.errors, sources, rel)
    stages["parse"] = {
        "status": "error" if parsed.errors else "ok",
        "meta": f"{max(0, len(parse_out_lines) - 1)} AST nodes, {len(parsed.errors)} syntax errors",
        "output": "\n".join(parse_out_lines),
    }

    # 3. Link
    linked = pipeline.link_stage(text, file=rel, folder=folder)
    if linked.errors:
        link_lines = show.link_lines(linked) + [""] + show.error_lines(linked.errors, sources, rel)
        stages["link"] = {
            "status": "error",
            "meta": f"Halted with {len(linked.errors)} link/name error(s)",
            "output": "\n".join(link_lines),
        }
        # Still try check_stage if link produced a tree, else halt cleanly
        checked = None
    else:
        link_lines = show.link_lines(linked)
        n_decls = len(linked.resolution.declarations) if linked.resolution else 0
        stages["link"] = {
            "status": "ok",
            "meta": f"{len(linked.parts)} included parts · {n_decls} resolved symbols",
            "output": "\n".join(link_lines),
        }
        checked = pipeline.check_stage(linked)

    # 4. Check
    if checked is None:
        stages["check"] = {
            "status": "halted",
            "meta": "Halted at Link stage (E3xx)",
            "output": "Check did not execute because Link reported unresolved symbols above.\nFix the Link error first, then re-run Check to verify SI dimensions and tier rules.",
        }
    elif checked.errors:
        err_lines = show.error_lines(checked.errors, sources, rel)
        stages["check"] = {
            "status": "error",
            "meta": f"Halted with {len(checked.errors)} type/unit/tier error(s)",
            "output": "\n".join(err_lines),
        }
    else:
        chk_lines = show.error_lines(checked.errors, sources, rel)
        chk_lines.append("")
        chk_lines.append("Verified invariants:")
        chk_lines.append("  - Every expression has consistent 6D SI dimensions (rules 4.x / 6.3.x)")
        chk_lines.append("  - Every construct is permitted at or below the declared tier (rules 5.x)")
        chk_lines.append("  - Stance header (evidence or no_evidence) is complete")
        stages["check"] = {
            "status": "ok",
            "meta": "0 errors · SI dimensions, tier ceiling, and assumptions verified",
            "output": "\n".join(chk_lines),
        }

    # Downstream stages only run when check passes
    if checked is None or checked.errors:
        for sid, label in (
            ("action", "Action IR"),
            ("lower", "Lower"),
            ("emit", "Emit (Py)"),
            ("run", "Run & Audit"),
        ):
            stages[sid] = {
                "status": "halted",
                "meta": "Skipped — earlier compiler stage reported errors",
                "output": f"{label} is never invoked on an ill-typed or unlinked program.\nSee the highlighted diagnostic in the failed stage above (or toggle 'Show Repaired Source' in Stage 0).",
            }
        # Mandatory Phase-Space Diagnostic SVG even on faulty programs!
        ph = phase_cmd.phase_svg_for_source(text, file=rel, folder=folder)
        stages["phase"] = {
            "status": "error",
            "meta": f"Mandatory diagnostic fault phase-space SVG (halted at {ph['stage']})",
            "output": ph["errors"],
            "svg": ph["svg"],
        }
        return {
            "id": spec["id"],
            "title": spec["title"],
            "badge": spec["badge"],
            "file": rel,
            "summary": spec["summary"],
            "stages": stages,
        }

    # 5. Action IR
    try:
        world = pipeline.action_stage(linked, checked=checked)
        if isinstance(world, str):
            stages["action"] = {
                "status": "bypass",
                "meta": "Direct lowering (non-particle domain)",
                "output": (
                    f"Not routed through particle ActionWorld:\n  {world}\n\n"
                    "This world uses a dedicated continuum field PDE or differential equation system,\n"
                    "so Lower emits direct Scene builder calls (add_field_system / add_equation_system)."
                ),
            }
        else:
            act_lines = action_view.lines(world)
            stages["action"] = {
                "status": "ok",
                "meta": f"{len(act_lines)} lines of ActionWorld variational IR",
                "output": "\n".join(act_lines),
            }
    except (lower_mod.LowerError, lower_mod.NotLowered) as exc:
        stages["action"] = {
            "status": "bypass",
            "meta": "Bypassed ActionWorld",
            "output": str(exc),
        }

    # 6. Lower (call table + raw Form JSON)
    form = pipeline.lower_stage(linked, checked=checked)
    lower_table = "\n".join(show.lower_lines(form, as_json=False))
    lower_json_full = show.lower_lines(form, as_json=True)
    lower_json_text, _ = _truncate_lines(lower_json_full, 120)
    stages["lower"] = {
        "status": "ok",
        "meta": f"{len(form.calls)} phased Scene calls · {len(form.watches)} watch(es) · {len(form.questions)} question(s)",
        "output": lower_table,
        "json_output": lower_json_text,
    }

    # 7. Emit (Py)
    try:
        made = pipeline.emit_stage(linked, checked=checked)
        em_lines = stage_cmd.emit_lines(made, "py")
        em_text, em_trunc = _truncate_lines(em_lines, 140)
        stages["emit"] = {
            "status": "ok",
            "meta": (
                f"{made.method} · init={len(made.init.code)} step={len(made.step.code)} "
                f"obs={len(made.observe.code)} interval ops" + (f" · {em_trunc}" if em_trunc else "")
            ),
            "output": em_text,
        }
    except emit_mod.NotEmitted as waiting:
        stages["emit"] = {
            "status": "bypass",
            "meta": "Executed via pure-Python reference solver",
            "output": (
                f"Straight-line interval emitter skipped:\n  {waiting}\n\n"
                "The pure-Python reference solver executes this world directly in Stage 8 (Run) "
                "using the full `ActionSystem`, continuum field PDE, or coupled ODE integrator."
            ),
        }

    # 8. Run & Audit
    outcome = run_cmd.execute(text, file=rel, folder=folder)
    if outcome.result is not None:
        r_lines = show.run_lines(Path(rel).name, outcome.result, outcome.form, outcome.answered, outcome.sources)
        stages["run"] = {
            "status": "ok" if outcome.status == 0 else "error",
            "meta": f"stop={outcome.result.stop} · {len(outcome.answered)} answered query/evidence row(s)",
            "output": "\n".join(r_lines),
        }
    else:
        stages["run"] = {
            "status": "error",
            "meta": f"Runtime refusal (exit {outcome.status})",
            "output": outcome.text,
        }

    # 9. Mandatory Phase-Space Diagram (generated for every world: particles, actions, ODEs, fields, faults)
    ph = phase_cmd.phase_svg_for_source(text, file=rel, folder=folder)
    stages["phase"] = {
        "status": "ok" if ph["ok"] else "error",
        "meta": f"{len(ph['panel_data'])} phase-space panel(s) generated" if ph["ok"] else f"Diagnostic fault SVG ({ph['stage']})",
        "output": ph["errors"] if not ph["ok"] else f"Rendered {len(ph['panel_data'])} directed phase-space panel(s) inline above.",
        "svg": ph["svg"],
    }

    return {
        "id": spec["id"],
        "title": spec["title"],
        "badge": spec["badge"],
        "file": rel,
        "summary": spec["summary"],
        "stages": stages,
    }


LANG_EXPLORER_CSS = """
.ex-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 10px;
  margin: 14px 0 18px;
}
.ex-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 12px 14px;
  cursor: pointer;
  transition: border-color 0.12s ease, transform 0.1s ease;
}
.ex-card:hover { border-color: var(--accent); transform: translateY(-1px); }
.ex-card.active {
  border-color: var(--accent);
  background: var(--accent-soft);
}
.ex-card .ex-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--surface-alt);
  color: var(--teal);
  margin-bottom: 5px;
}
.ex-card.active .ex-badge { background: #fff; color: var(--accent); }
.ex-card h4 { margin: 0 0 4px; font-size: 14.5px; color: var(--ink); }
.ex-card p { margin: 0; font-size: 12.5px; color: var(--muted); line-height: 1.4; }
.stage-stepper {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(112px, 1fr));
  gap: 8px;
  margin: 12px 0 16px;
}
.stage-pill {
  background: var(--surface);
  border: 1.5px solid var(--line);
  border-radius: 9px;
  padding: 9px 10px;
  cursor: pointer;
  text-align: left;
  transition: all 0.12s ease;
}
.stage-pill:hover { border-color: var(--accent); }
.stage-pill.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}
.stage-pill .sp-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11.5px;
  font-weight: 700;
  margin-bottom: 2px;
}
.stage-pill .sp-name { font-size: 13.5px; font-weight: 700; }
.stage-pill .sp-sub { font-size: 11.5px; opacity: 0.78; }
.st-badge {
  font-size: 10px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 999px;
  text-transform: uppercase;
}
.st-ok { background: #dcfce7; color: #166534; }
.st-bypass { background: #fef3c7; color: #92400e; }
.st-error { background: #fee2e2; color: #991b1b; }
.st-halted { background: #e2e8f0; color: #475569; }
.stage-pill.active .st-badge { background: rgba(255,255,255,0.22); color: #fff; }
.stage-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
.mode-btn {
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink);
  border-radius: 7px;
  padding: 6px 12px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}
.mode-btn.active { background: var(--teal); color: #fff; border-color: var(--teal); }
.stage-panel {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 16px;
}
.stage-contract {
  padding: 14px 18px;
  background: var(--bg);
  border-bottom: 1px solid var(--line);
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px 18px;
  font-size: 13.2px;
}
.stage-contract .sc-lbl {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
}
.stage-out-head {
  padding: 10px 16px;
  background: var(--surface-alt);
  border-bottom: 1px solid var(--line);
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
}
.stage-out-pre {
  margin: 0;
  border-radius: 0;
  max-height: 520px;
  overflow: auto;
  font-size: 12.6px;
  line-height: 1.48;
}
.mini-btn {
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink);
  border-radius: 6px;
  padding: 4px 10px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.mini-btn:hover { background: var(--accent-soft); border-color: var(--accent); }
.mini-btn.on { background: var(--accent); color: #fff; border-color: var(--accent); }
"""


LANG_EXPLORER_JS = r"""
<script>
(function() {
  const DATA = window.__LANG_EXPLORER__;
  const stagesById = Object.fromEntries(DATA.stages.map(s => [s.id, s]));

  let activeExId = DATA.examples[0].id;
  let activeStageId = 'action';
  let viewMode = 'single'; // 'single' | 'stacked'
  let showJson = false;
  let showRepaired = false;

  const exStrip = document.getElementById('lang-ex-strip');
  const stepper = document.getElementById('lang-stage-stepper');
  const summaryEl = document.getElementById('lang-ex-summary');
  const contentEl = document.getElementById('lang-stage-content');
  const btnSingle = document.getElementById('mode-single');
  const btnStacked = document.getElementById('mode-stacked');

  function esc(s) {
    return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function fmtCode(s) {
    return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
  }

  function currentEx() {
    return DATA.examples.find(e => e.id === activeExId) || DATA.examples[0];
  }

  function badgeHtml(status) {
    const map = { ok: ['OK','st-ok'], bypass: ['DIRECT','st-bypass'], error: ['ERROR','st-error'], halted: ['HALTED','st-halted'] };
    const [lbl, cls] = map[status] || ['OK', 'st-ok'];
    return `<span class="st-badge ${cls}">${lbl}</span>`;
  }

  function renderExamples() {
    exStrip.innerHTML = DATA.examples.map(ex => `
      <div class="ex-card ${ex.id===activeExId?'active':''}" data-ex="${esc(ex.id)}">
        <span class="ex-badge">${esc(ex.badge)}</span>
        <h4>${esc(ex.title)}</h4>
        <p>${fmtCode(ex.summary)}</p>
      </div>
    `).join('');
    exStrip.querySelectorAll('.ex-card').forEach(el => {
      el.addEventListener('click', () => {
        activeExId = el.dataset.ex;
        showJson = false;
        showRepaired = false;
        const ex = currentEx();
        // Auto-select the error stage when clicking the fault demo
        if (ex.id === 'fault_demo') activeStageId = 'check';
        renderAll();
      });
    });
  }

  function renderStepper() {
    const ex = currentEx();
    summaryEl.innerHTML = `<strong>${esc(ex.title)}</strong> (<code>${esc(ex.file)}</code>) &mdash; ${fmtCode(ex.summary)}`;
    stepper.innerHTML = DATA.stages.map(st => {
      const res = ex.stages[st.id] || {status: 'ok'};
      const act = viewMode === 'single' && activeStageId === st.id;
      return `<button class="stage-pill ${act?'active':''}" data-st="${esc(st.id)}">
        <div class="sp-top"><span>Stage ${esc(st.num)}</span>${badgeHtml(res.status)}</div>
        <div class="sp-name">${esc(st.name)}</div>
        <div class="sp-sub">${esc(st.short)}</div>
      </button>`;
    }).join('');
    stepper.querySelectorAll('.stage-pill').forEach(btn => {
      btn.addEventListener('click', () => {
        activeStageId = btn.dataset.st;
        viewMode = 'single';
        renderAll();
      });
    });
  }

  function renderStageCard(ex, st) {
    const res = ex.stages[st.id] || {status: 'ok', meta: '', output: ''};
    const cli = st.cli.replace('{file}', ex.file);
    const codeLinks = st.files.map(f =>
      `<a href="codebase.html#file=${encodeURIComponent(f)}"><code>${esc(f)}</code></a>`
    ).join(' &middot; ');

    let displayText = res.output || '';
    let extraControls = '';
    if (st.id === 'lower' && res.json_output) {
      if (showJson) displayText = res.json_output;
      extraControls += `<button class="mini-btn ${showJson?'on':''}" data-act="toggle-json">${showJson?'Showing Raw Form JSON':'Toggle Raw Form JSON'}</button>`;
    }
    if (st.id === 'source' && res.extra_note) {
      if (showRepaired) displayText = res.extra_note;
      extraControls += `<button class="mini-btn ${showRepaired?'on':''}" data-act="toggle-repaired">${showRepaired?'Showing Repaired Source':'Compare Repaired Source'}</button>`;
    }

    const svgBlock = res.svg
      ? `<div style="padding:14px;background:#fff;border-bottom:1px solid var(--line);overflow-x:auto;text-align:center">${res.svg}</div>`
      : '';

    return `
      <div class="stage-panel">
        <div class="stage-contract">
          <div><div class="sc-lbl">Stage ${esc(st.num)}: ${esc(st.name)} ${badgeHtml(res.status)}</div><div><strong>Input:</strong> ${fmtCode(st.input)}</div><div><strong>Output:</strong> ${fmtCode(st.output)}</div></div>
          <div><div class="sc-lbl">What This Stage Proves / Transforms</div><div>${fmtCode(st.guarantees)}</div></div>
          <div><div class="sc-lbl">Failure Modes &amp; Compiler Code</div><div><strong>Codes:</strong> ${fmtCode(st.codes)}</div><div><strong>Code:</strong> ${codeLinks}</div></div>
        </div>
        <div class="stage-out-head">
          <div><strong>Independent Stage Output</strong> &mdash; <span style="color:var(--muted)">${esc(res.meta)}</span></div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
            <code>${esc(cli)}</code>
            ${extraControls}
            <button class="mini-btn" data-copy="1">Copy Output</button>
          </div>
        </div>
        ${svgBlock}
        <pre class="stage-out-pre"><code>${esc(displayText)}</code></pre>
      </div>
    `;
  }

  function renderContent() {
    const ex = currentEx();
    btnSingle.className = 'mode-btn ' + (viewMode === 'single' ? 'active' : '');
    btnStacked.className = 'mode-btn ' + (viewMode === 'stacked' ? 'active' : '');

    if (viewMode === 'stacked') {
      contentEl.innerHTML = DATA.stages.map(st => renderStageCard(ex, st)).join('');
    } else {
      const st = stagesById[activeStageId] || DATA.stages[0];
      contentEl.innerHTML = renderStageCard(ex, st);
    }

    contentEl.querySelectorAll('button[data-act="toggle-json"]').forEach(b => {
      b.addEventListener('click', () => { showJson = !showJson; renderContent(); });
    });
    contentEl.querySelectorAll('button[data-act="toggle-repaired"]').forEach(b => {
      b.addEventListener('click', () => { showRepaired = !showRepaired; renderContent(); });
    });
    contentEl.querySelectorAll('button[data-copy="1"]').forEach(b => {
      b.addEventListener('click', () => {
        const pre = b.closest('.stage-panel').querySelector('pre');
        if (navigator.clipboard && pre) {
          navigator.clipboard.writeText(pre.textContent).then(() => {
            b.textContent = 'Copied';
            setTimeout(() => { b.textContent = 'Copy Output'; }, 1200);
          });
        }
      });
    });
  }

  function renderAll() {
    renderExamples();
    renderStepper();
    renderContent();
  }

  btnSingle.addEventListener('click', () => { viewMode = 'single'; renderAll(); });
  btnStacked.addEventListener('click', () => { viewMode = 'stacked'; renderAll(); });
  renderAll();
})();
</script>
"""


def build_stage_explorer_section() -> tuple[str, str]:
    """Return `(section_html, extra_script)` for the interactive Per-Stage Language Explorer."""
    examples = [_run_example_stages(spec) for spec in EXAMPLES_SPEC]
    payload_obj = {"stages": STAGES_META, "examples": examples}
    payload = json.dumps(payload_obj, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")

    section_html = f"""
    <style>{LANG_EXPLORER_CSS}</style>
    <section class="block">
      <h2>1. Interactive Per-Stage Compiler Explorer (6 Live Worked Examples)</h2>
      <p>
        Every <code>.scene</code> program travels through eight independent stages. Choose one of the six
        worked examples below — covering constrained actions, Free-Body Diagrams with Coulomb friction,
        explicit Hamiltonians, continuum wave PDEs, coupled ODEs, and an intentional compiler fault —
        then click any stage to inspect its exact independent output and jump straight into the compiler source files.
      </p>
      <div id="lang-ex-strip" class="ex-strip"></div>
      <div class="stage-toolbar">
        <div id="lang-ex-summary" style="font-size:14px"></div>
        <div style="display:flex;gap:6px">
          <button id="mode-single" class="mode-btn active">Inspect One Stage</button>
          <button id="mode-stacked" class="mode-btn">Compare All 9 Stages Stacked</button>
        </div>
      </div>
      <div id="lang-stage-stepper" class="stage-stepper"></div>
      <div id="lang-stage-content"></div>
    </section>
"""
    extra_script = f"<script>window.__LANG_EXPLORER__ = {payload};</script>\n{LANG_EXPLORER_JS}"
    return section_html, extra_script
