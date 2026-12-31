"""Verifiable reward oracle and self-repair grader for `.scene` code generation (RLVR / MCP).

Scores a candidate `.scene` program deterministically on `[0.0, 1.0]` across four compiler and
physics stages:

1. `lex_parse` (0.20): lexical and syntactic validity (`E1xx`/`E2xx` diagnostics).
2. `type_unit_check` (0.30): dimensional, unit, tier, assumption, and IR lowering checks.
3. `lower_run` (0.25): numerical execution (and optional C99/WASM interval emission).
4. `physics_checks` (0.25): observable/evidence verdicts, symbolic principles, conservation,
   and optional task constraints (keywords, assumptions, dataset).

Returns exact line-anchored `repair_feedback` for both GRPO/RLVR reward loops and multi-turn MCP
compiler-in-the-loop repair. Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import signal
from typing import Any, Sequence

from simulation.api import sdk


class _CandidateTimeout(BaseException):
    """Raised by SIGALRM when a candidate `.scene` evaluation exceeds `timeout_s`."""


def _sigalrm_handler(_signum: int, _frame: Any) -> None:
    raise _CandidateTimeout("candidate evaluation exceeded timeout_s")


def _code_group(code: str) -> str:
    m = re.match(r"E(\d)", str(code).strip().upper())
    return m.group(1) if m else ""


@dataclass(frozen=True)
class CandidateScore:
    """Deterministic reward breakdown and structured repair feedback for a `.scene` candidate."""

    ok: bool
    reward: float
    stages: dict[str, float]
    compiled_ok: bool
    ran_ok: bool
    emittable: bool
    principles_ok: bool | None = None
    conservation_ok: bool | None = None
    evidence_verdicts: list[str] = field(default_factory=list)
    diagnostics: list[dict[str, Any]] = field(default_factory=list)
    repair_feedback: list[dict[str, Any]] = field(default_factory=list)
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return sdk._json_clean(asdict(self))

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


def score_scene_candidate(
    source: str,
    *,
    file: str = "<candidate>.scene",
    folder: str | Path | None = None,
    backend: str = "reference",
    expected_keywords: Sequence[str] = (),
    expected_assumptions: Sequence[str] = (),
    expected_dataset: str | None = None,
    require_run: bool = True,
    require_principles: bool = False,
    require_conservation: bool = False,
    require_emittable: bool = False,
    timeout_s: float | None = None,
) -> CandidateScore:
    """Grade a candidate `.scene` program through the verified compiler, solver, and physics checks."""
    use_alarm = bool(timeout_s is not None and timeout_s > 0.0 and hasattr(signal, "SIGALRM"))
    old_handler: Any = None
    armed = False
    if use_alarm:
        try:
            old_handler = signal.signal(signal.SIGALRM, _sigalrm_handler)
            signal.setitimer(signal.ITIMER_REAL, float(timeout_s))
            armed = True
        except ValueError:
            # Outside main interpreter thread; run without SIGALRM guard.
            armed = False
    try:
        return _score_scene_candidate_inner(
            source,
            file=file,
            folder=folder,
            backend=backend,
            expected_keywords=expected_keywords,
            expected_assumptions=expected_assumptions,
            expected_dataset=expected_dataset,
            require_run=require_run,
            require_principles=require_principles,
            require_conservation=require_conservation,
            require_emittable=require_emittable,
        )
    except _CandidateTimeout:
        msg = f"candidate exceeded timeout_s={float(timeout_s):.2f}s"
        return CandidateScore(
            ok=False,
            reward=0.0,
            stages={
                "lex_parse": 0.0,
                "type_unit_check": 0.0,
                "lower_run": 0.0,
                "physics_checks": 0.0,
            },
            compiled_ok=False,
            ran_ok=False,
            emittable=False,
            diagnostics=[
                {
                    "code": "TIMEOUT",
                    "file": file,
                    "line": 1,
                    "col_start": 1,
                    "col_end": 1,
                    "message": msg,
                    "help": "reduce grid size, stop time, or increase step size",
                }
            ],
            repair_feedback=[
                {
                    "stage": "timeout",
                    "code": "TIMEOUT",
                    "line": 1,
                    "message": msg,
                    "help": "reduce step count or ensure the stop condition is reachable",
                }
            ],
            summary=msg,
        )
    finally:
        if armed:
            signal.setitimer(signal.ITIMER_REAL, 0.0)
            signal.signal(signal.SIGALRM, old_handler)


def _score_scene_candidate_inner(
    source: str,
    *,
    file: str = "<candidate>.scene",
    folder: str | Path | None = None,
    backend: str = "reference",
    expected_keywords: Sequence[str] = (),
    expected_assumptions: Sequence[str] = (),
    expected_dataset: str | None = None,
    require_run: bool = True,
    require_principles: bool = False,
    require_conservation: bool = False,
    require_emittable: bool = False,
) -> CandidateScore:
    """Inner scoring logic run under optional SIGALRM wall-clock guard."""
    compiled = sdk.compile_scene(source, file=file, folder=folder)
    diags = [d.to_dict() for d in compiled.diagnostics]
    repair: list[dict[str, Any]] = [
        {
            "stage": "compile",
            "code": d.code,
            "line": d.line,
            "message": d.message,
            "help": d.help,
        }
        for d in compiled.diagnostics
    ]

    groups = {_code_group(d.code) for d in compiled.diagnostics}
    has_lex = "1" in groups
    has_parse = "2" in groups

    if not source.strip():
        return CandidateScore(
            ok=False,
            reward=0.0,
            stages={
                "lex_parse": 0.0,
                "type_unit_check": 0.0,
                "lower_run": 0.0,
                "physics_checks": 0.0,
            },
            compiled_ok=False,
            ran_ok=False,
            emittable=False,
            diagnostics=diags,
            repair_feedback=[
                {
                    "stage": "compile",
                    "code": "E100",
                    "line": 1,
                    "message": "empty source",
                    "help": "emit a complete .scene program",
                }
            ],
            summary="empty candidate source",
        )

    # Stage 1: lex and parse (0.20 max)
    if not has_lex and not has_parse:
        s_lex_parse = 0.20
    elif not has_lex:
        s_lex_parse = 0.10
    else:
        s_lex_parse = 0.0

    # Stage 2: type, unit, tier, assumption, and lowering check (0.30 max)
    if compiled.ok:
        s_type = 0.30
    elif s_lex_parse >= 0.20:
        # Smooth partial credit when syntax is valid and semantic errors are few.
        semantic_count = len(compiled.diagnostics)
        s_type = 0.15 if semantic_count == 1 else (0.08 if semantic_count == 2 else 0.0)
    else:
        s_type = 0.0

    if not compiled.ok:
        reward = round(s_lex_parse + s_type, 6)
        return CandidateScore(
            ok=False,
            reward=reward,
            stages={
                "lex_parse": s_lex_parse,
                "type_unit_check": s_type,
                "lower_run": 0.0,
                "physics_checks": 0.0,
            },
            compiled_ok=False,
            ran_ok=False,
            emittable=False,
            diagnostics=diags,
            repair_feedback=repair,
            summary=f"compile failed with {len(compiled.diagnostics)} diagnostic(s)",
        )

    # Stage 3: execution and optional emission (0.25 max)
    ran_ok = False
    run_res: sdk.RunResult | None = None
    if require_run:
        try:
            run_res = sdk.run_scene(source, file=file, folder=folder, backend=backend)
        except Exception as exc:  # noqa: BLE001
            msg = f"runtime error during execution: {type(exc).__name__}: {exc}"
            return CandidateScore(
                ok=False,
                reward=0.0,
                stages={
                    "lex_parse": 0.0,
                    "type_unit_check": 0.0,
                    "lower_run": 0.0,
                    "physics_checks": 0.0,
                },
                compiled_ok=True,
                ran_ok=False,
                emittable=compiled.emittable,
                diagnostics=[
                    *diags,
                    {
                        "code": "RUNTIME",
                        "file": file,
                        "line": 1,
                        "col_start": 1,
                        "col_end": 1,
                        "message": msg,
                        "help": "check initial conditions, step size, stability, and finite parameters",
                    },
                ],
                repair_feedback=[
                    *repair,
                    {
                        "stage": "run",
                        "code": "RUNTIME",
                        "line": 1,
                        "message": msg,
                        "help": "check initial conditions, step size, stability, and finite parameters",
                    },
                ],
                summary=msg,
            )
        ran_ok = bool(run_res.ok)
        if not ran_ok:
            for d in run_res.diagnostics:
                diags.append(d.to_dict())
                repair.append(
                    {
                        "stage": "run",
                        "code": d.code,
                        "line": d.line,
                        "message": d.message,
                        "help": d.help,
                    }
                )
            if not run_res.diagnostics and run_res.report:
                repair.append(
                    {
                        "stage": "run",
                        "code": "RUN",
                        "line": 1,
                        "message": run_res.report,
                        "help": "check initial conditions, step size, and stop condition",
                    }
                )
    else:
        ran_ok = True

    if require_emittable:
        s_run = (0.15 if ran_ok else 0.0) + (0.10 if compiled.emittable else 0.0)
        if not compiled.emittable:
            repair.append(
                {
                    "stage": "emit",
                    "code": "EMIT",
                    "line": 1,
                    "message": compiled.emit_reason
                    or "program cannot emit to straight-line C99/WASM intervals",
                    "help": "use an emittable action or field formulation",
                }
            )
    else:
        s_run = 0.25 if ran_ok else 0.0

    # Stage 4: physics, evidence, principles, and prompt-contract checks (0.25 max)
    verdicts: list[str] = []
    if run_res is not None:
        for ans in run_res.answers:
            val = ans.get("value")
            if isinstance(val, dict) and val.get("kind") == "evidence" and "verdict" in val:
                verdicts.append(str(val["verdict"]))

    principles_ok: bool | None = None
    conservation_ok: bool | None = None
    principles_text = ""
    if require_principles or require_conservation or expected_assumptions:
        try:
            pr = sdk.inspect_principles(source, file=file, folder=folder)
        except Exception as exc:  # noqa: BLE001
            msg = f"runtime error during principles analysis: {type(exc).__name__}: {exc}"
            return CandidateScore(
                ok=False,
                reward=0.0,
                stages={
                    "lex_parse": 0.0,
                    "type_unit_check": 0.0,
                    "lower_run": 0.0,
                    "physics_checks": 0.0,
                },
                compiled_ok=True,
                ran_ok=ran_ok,
                emittable=compiled.emittable,
                principles_ok=False,
                conservation_ok=False if require_conservation else None,
                evidence_verdicts=verdicts,
                diagnostics=[
                    *diags,
                    {
                        "code": "RUNTIME",
                        "file": file,
                        "line": 1,
                        "col_start": 1,
                        "col_end": 1,
                        "message": msg,
                        "help": "check initial conditions, step size, stability, and finite parameters",
                    },
                ],
                repair_feedback=[
                    *repair,
                    {
                        "stage": "principles",
                        "code": "RUNTIME",
                        "line": 1,
                        "message": msg,
                        "help": "check initial conditions, step size, stability, and finite parameters",
                    },
                ],
                summary=msg,
            )
        principles_ok = bool(pr.ok)
        principles_text = pr.text
        if not pr.ok:
            repair.append(
                {
                    "stage": "principles",
                    "code": "PRINC",
                    "line": 1,
                    "message": pr.reason or "principles analysis unavailable",
                    "help": "formulate the world with a variational Lagrangian, Hamiltonian, potential, or field density",
                }
            )
        if require_conservation:
            if pr.ok:
                phase_lines = "\n".join(pr.sections.get("Phase space (Hamilton)", ())).lower()
                noether_lines = pr.sections.get("Symmetries and what they keep (Noether)", ())
                promised_failed = any(
                    "promised" in line.lower()
                    and ("not kept" in line.lower() or "exceeds" in line.lower())
                    for line in noether_lines
                )
                hamilton_failed = (
                    "not kept" in phase_lines
                    or "not symplectic" in phase_lines
                    or "drifts" in phase_lines
                )
                has_kept_evidence = (
                    "kept" in phase_lines
                    or "symplectic" in phase_lines
                    or any("promised" in line.lower() for line in noether_lines)
                )
                conservation_ok = (
                    (not promised_failed) and (not hamilton_failed) and has_kept_evidence
                )
                if not conservation_ok:
                    repair.append(
                        {
                            "stage": "conservation",
                            "code": "CONS",
                            "line": 1,
                            "message": "conservation check failed or lacked a kept invariant",
                            "help": "reduce step size or select a symplectic integrator (verlet or yoshida4)",
                        }
                    )
            else:
                conservation_ok = False

    checks_passed = 0.0
    checks_total = 0.0

    if expected_keywords:
        checks_total += 1.0
        lower_src = source.lower()
        missing_kw = [kw for kw in expected_keywords if kw.lower() not in lower_src]
        checks_passed += (len(expected_keywords) - len(missing_kw)) / len(expected_keywords)
        if missing_kw:
            repair.append(
                {
                    "stage": "contract",
                    "code": "KW",
                    "line": 1,
                    "message": f"missing required construct(s): {', '.join(missing_kw)}",
                    "help": "include every required physical construct named in the task specification",
                }
            )

    if expected_dataset:
        checks_total += 1.0
        has_ds = expected_dataset.lower() in source.lower()
        no_disagree = "disagrees" not in verdicts
        if has_ds and no_disagree:
            checks_passed += 1.0
        elif has_ds:
            checks_passed += 0.4
            repair.append(
                {
                    "stage": "evidence",
                    "code": "EVID",
                    "line": 1,
                    "message": f"evidence comparison against {expected_dataset} returned disagrees",
                    "help": "check physical parameters, units, and theory choice against the cited dataset",
                }
            )
        else:
            repair.append(
                {
                    "stage": "evidence",
                    "code": "EVID",
                    "line": 1,
                    "message": f"missing evidence comparison against dataset {expected_dataset}",
                    "help": f"add an evidence check citing {expected_dataset}",
                }
            )

    if expected_assumptions:
        checks_total += 1.0
        found_a = [aid for aid in expected_assumptions if aid in principles_text or aid in source]
        checks_passed += len(found_a) / len(expected_assumptions)
        missing_a = [aid for aid in expected_assumptions if aid not in found_a]
        if missing_a:
            repair.append(
                {
                    "stage": "assumptions",
                    "code": "ASSUMP",
                    "line": 1,
                    "message": f"expected assumption(s) absent: {', '.join(missing_a)}",
                    "help": "verify theory choice and physical rows exercise the target assumptions",
                }
            )

    if require_principles:
        checks_total += 1.0
        if principles_ok:
            checks_passed += 1.0

    if require_conservation:
        checks_total += 1.0
        if conservation_ok:
            checks_passed += 1.0

    if verdicts and not expected_dataset:
        checks_total += 1.0
        if "disagrees" in verdicts:
            checks_passed += 0.3
            repair.append(
                {
                    "stage": "evidence",
                    "code": "EVID",
                    "line": 1,
                    "message": "evidence check disagreed with cited primary-source measurement (> 5 sigma)",
                    "help": "verify model parameters, initial conditions, and theory regime",
                }
            )
        else:
            checks_passed += 1.0

    if checks_total > 0.0:
        s_phys = round(0.25 * (checks_passed / checks_total), 6) if ran_ok else 0.0
    else:
        if not ran_ok:
            s_phys = 0.0
        elif run_res is not None and (run_res.answers or run_res.watches or run_res.observables):
            s_phys = 0.25
        else:
            s_phys = 0.20

    total_reward = round(min(1.0, s_lex_parse + s_type + s_run + s_phys), 6)
    all_ok = bool(
        compiled.ok
        and ran_ok
        and (compiled.emittable if require_emittable else True)
        and (principles_ok is not False)
        and (conservation_ok is not False)
        and not any(r["stage"] in ("contract", "evidence", "assumptions") for r in repair)
    )
    summary = (
        f"ok (reward {total_reward:.3f})"
        if all_ok
        else f"partial/failed (reward {total_reward:.3f}, {len(repair)} repair item(s))"
    )
    return CandidateScore(
        ok=all_ok,
        reward=total_reward,
        stages={
            "lex_parse": s_lex_parse,
            "type_unit_check": s_type,
            "lower_run": s_run,
            "physics_checks": s_phys,
        },
        compiled_ok=True,
        ran_ok=ran_ok,
        emittable=compiled.emittable,
        principles_ok=principles_ok,
        conservation_ok=conservation_ok,
        evidence_verdicts=verdicts,
        diagnostics=diags,
        repair_feedback=repair,
        summary=summary,
    )
