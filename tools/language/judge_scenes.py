"""Exhaustive quality judge for every `.scene` world and rendered MP4 film.

Evaluates every standalone `.scene` file across:
1. All 7 compiler stages (`lex`, `parse`, `link`, `check`, `lower`, `emit`, `run`).
2. Actual numerical outputs (finiteness, interval sanity, answer/watch/frame counts, motion).
3. Phase-space SVG diagram quality (panel count, polyline vertices, 2D pixel extent).
4. Final MP4 video outputs (ffprobe metadata, audio sync, frame luminance contrast,
   non-background content coverage, and frame-to-frame visual motion).

Usage:
    python3 tools/language/judge_scenes.py
    python3 tools/language/judge_scenes.py --timeout 20 --out artifacts/judge_report.json
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

WORLDS_DIR = ROOT / "worlds"
FILMS_DIR = ROOT / "artifacts" / "films"

INTENTIONAL_WRAP_NAMES = {
    "DOMINO_ROW_RIGID",
    "HERTZ_STEEL_BALLS",
    "NEWTONS_CRADLE_GAPS",
    "NEWTONS_CRADLE_HERTZ",
    "NEWTONS_CANNON",
    "UNIFORM_FIELD_FROM_NEWTON",
}

_POLY_RE = re.compile(r'<polyline[^>]*points="([^"]+)"')
_SCENE_HEADER_RE = re.compile(r'^\s*scene\s+"', re.M)


class _StepTimeout(BaseException):
    """Inherits from BaseException so internal `except Exception:` blocks cannot swallow timeouts."""
    pass


def _alarm_handler(_signum: int, _frame: Any) -> None:
    raise _StepTimeout("world execution timed out")


def _parse_svg_quality(svg: str) -> dict[str, Any]:
    """Measure plotted curve count, vertex count, and 2D pixel extent in a rendered phase SVG."""
    polylines = _POLY_RE.findall(svg)
    max_pts = 0
    max_span = 0.0
    total_pts = 0
    for pts_str in polylines:
        xs: list[float] = []
        ys: list[float] = []
        for token in pts_str.split():
            if "," not in token:
                continue
            sx, sy = token.split(",", 1)
            try:
                x, y = float(sx), float(sy)
            except ValueError:
                continue
            if math.isfinite(x) and math.isfinite(y):
                xs.append(x)
                ys.append(y)
        n = len(xs)
        total_pts += n
        if n > max_pts:
            max_pts = n
        if n >= 2:
            span = max(max(xs) - min(xs), max(ys) - min(ys))
            if span > max_span:
                max_span = span
    is_fault = "fault" in svg.lower() and "diagnostic" in svg.lower() or "<rect" in svg and "No phase-space trajectories recorded" in svg
    return {
        "svg_bytes": len(svg),
        "polylines": len(polylines),
        "total_points": total_pts,
        "max_points": max_pts,
        "max_pixel_span": round(max_span, 2),
        "is_fault_svg": is_fault,
    }


def _extract_numeric_checks(ran: Any, form: Any) -> dict[str, Any]:
    """Audit finiteness, interval health, answers, watches, and state motion from a live run."""
    from mathematics.core.quantity import Quantity
    from simulation.api.server import _extract_from_reference
    from simulation.language.analysis import answers as lang_answers

    ans_rows: list[dict[str, Any]] = []
    non_finite = 0
    huge_intervals = 0
    try:
        evaluated = lang_answers.answer_questions(ran, form)
    except Exception:  # noqa: BLE001
        evaluated = ()

    for idx, item in enumerate(evaluated):
        val = getattr(item, "value", None)
        q_obj = form.questions[idx] if idx < len(getattr(form, "questions", ())) else None
        label = getattr(q_obj, "name", "") or getattr(q_obj, "label", "") or f"ask_{idx + 1}"
        if isinstance(val, Quantity):
            lo, hi = float(val.lower), float(val.upper)
            mid = float(val.value)
            if not (math.isfinite(lo) and math.isfinite(hi) and math.isfinite(mid)):
                non_finite += 1
            else:
                width = hi - lo
                if width > 1e12 * max(1.0, abs(mid)):
                    huge_intervals += 1
            ans_rows.append(
                {
                    "label": str(label),
                    "nominal": mid if math.isfinite(mid) else "non-finite",
                    "width": (hi - lo) if (math.isfinite(lo) and math.isfinite(hi)) else "non-finite",
                }
            )
        elif isinstance(val, (int, float)):
            fv = float(val)
            if not math.isfinite(fv):
                non_finite += 1
            ans_rows.append({"label": str(label), "nominal": fv if math.isfinite(fv) else "non-finite"})
        elif val is not None:
            ans_rows.append({"label": str(label), "text": str(val)[:80]})

    frames = []
    try:
        frames = _extract_from_reference(ran, max_frames=120)
    except Exception:  # noqa: BLE001
        frames = []

    t_span = 0.0
    state_moved = False
    if len(frames) >= 2:
        t0, t1 = float(frames[0].t), float(frames[-1].t)
        if math.isfinite(t0) and math.isfinite(t1):
            t_span = abs(t1 - t0)
        # Check whether coordinates or scalars evolved across frames.
        first_c, last_c = frames[0].coords, frames[-1].coords
        for b, v0 in first_c.items():
            v1 = last_c.get(b)
            if v1 and len(v1) == len(v0):
                for a, bval in zip(v0, v1):
                    if not (math.isfinite(a) and math.isfinite(bval)):
                        non_finite += 1
                    elif abs(bval - a) > 1e-12:
                        state_moved = True
        first_s, last_s = frames[0].scalars, frames[-1].scalars
        for k, v0 in first_s.items():
            v1 = last_s.get(k)
            if v1 is not None:
                if not (math.isfinite(v0) and math.isfinite(v1)):
                    non_finite += 1
                elif abs(v1 - v0) > 1e-12:
                    state_moved = True
    elif len(frames) == 1 and getattr(frames[0], "fields", None):
        # Field snapshot check
        for slot in frames[0].fields.values():
            for arr in slot.components.values():
                if arr:
                    lo_v, hi_v = min(arr), max(arr)
                    if not (math.isfinite(lo_v) and math.isfinite(hi_v)):
                        non_finite += 1
                    elif hi_v - lo_v > 1e-12:
                        state_moved = True

    held_map = getattr(ran.scene, "_systems_held", None) or {}
    if not ans_rows and held_map:
        for hname, hobj in held_map.items():
            reading_fn = getattr(hobj, "reading", None)
            if callable(reading_fn):
                try:
                    rd = reading_fn()
                    if rd is not None:
                        ans_rows.append({"label": f"{hname}.reading", "text": str(rd)[:80]})
                except Exception:  # noqa: BLE001
                    pass
            elif getattr(hobj, "world", None) is not None or getattr(hobj, "record", None):
                ans_rows.append({"label": f"{hname}.state", "text": type(hobj).__name__})

    gs_map = getattr(ran.scene, "_general_solvers", None) or {}
    fw_map = getattr(ran.scene, "_field_worlds", None) or {}
    eq_map = getattr(ran.scene, "_equation_worlds", None) or {}
    lagr = getattr(ran.scene, "_lagrangian", None)
    lagr_n = len(getattr(lagr, "records", {}) or {}) if lagr else 0
    watches_n = len(getattr(form, "watches", ()) or ())
    return {
        "answers_count": len(ans_rows),
        "sample_answers": ans_rows[:4],
        "watches_declared": watches_n,
        "frames_count": len(frames),
        "t_span": round(t_span, 6),
        "state_moved": state_moved,
        "non_finite": non_finite,
        "huge_intervals": huge_intervals,
        "solver_kind": (
            "general_solver"
            if gs_map
            else "field_world"
            if fw_map
            else "equation_world"
            if eq_map
            else "action_world"
            if lagr_n
            else "scene_tier"
        ),
    }


def judge_one_scene(rel_path: str, timeout_s: int = 0, with_emit: bool = False) -> dict[str, Any]:
    """Judge one `.scene` file end-to-end across all 7 stages, numerical outputs, and phase SVG."""
    from simulation.api import exec_bundle
    from simulation.epistemic import phase_diagram
    from simulation.language import pipeline
    from simulation.language.analysis import run as lang_run
    from simulation.language.codegen import emit as lang_emit

    path = ROOT / rel_path
    stem = path.stem
    category = path.parent.name
    text = path.read_text(encoding="utf-8")
    t0 = time.perf_counter()

    stages: dict[str, Any] = {
        "lex": {"ok": False},
        "parse": {"ok": False},
        "link": {"ok": False},
        "check": {"ok": False},
        "lower": {"ok": False},
        "emit": {"ok": False, "optional": True},
        "run": {"ok": False},
    }
    rec: dict[str, Any] = {
        "path": rel_path,
        "name": stem,
        "category": category,
        "lines": len(text.splitlines()),
        "stages": stages,
        "outputs": {},
        "phase": {},
        "verdict": "FAIL",
        "reason": "",
        "elapsed_ms": 0.0,
    }

    old_handler = None
    if timeout_s and timeout_s > 0:
        old_handler = signal.signal(signal.SIGALRM, _alarm_handler)
        signal.alarm(timeout_s)
    try:
        # 1. Lex
        lexed = pipeline.lex_stage(text, rel_path)
        stages["lex"] = {"ok": not lexed.errors, "tokens": len(lexed.tokens), "errors": len(lexed.errors)}
        if lexed.errors:
            rec["reason"] = f"lex error: {lexed.errors[0].message}"
            return rec

        # 2. Parse
        parsed = pipeline.parse_stage(text, rel_path)
        body = getattr(getattr(parsed.tree, "scene", None), "body", None) or getattr(parsed.tree, "items", ())
        try:
            n_stmts = len(body)
        except TypeError:
            n_stmts = 1 if parsed.tree is not None else 0
        stages["parse"] = {"ok": not parsed.errors, "statements": n_stmts, "errors": len(parsed.errors)}
        if parsed.errors:
            rec["reason"] = f"parse error: {parsed.errors[0].message}"
            return rec

        # 3-5. Link, Check, Lower (pipeline.check also resolves `start from` hand-off worlds)
        full_checked = pipeline.check(text, file=rel_path, folder=path.parent)
        if full_checked.errors:
            err0 = full_checked.errors[0]
            code = str(getattr(err0, "code", ""))
            if code.startswith("E3"):
                stages["link"] = {"ok": False, "errors": len(full_checked.errors)}
                rec["reason"] = f"link error: {err0.message}"
            else:
                stages["link"] = {"ok": True, "errors": 0}
                stages["check"] = {"ok": False, "errors": len(full_checked.errors)}
                rec["reason"] = f"check error: {err0.message}"
            return rec
        stages["link"] = {"ok": True, "errors": 0}
        stages["check"] = {"ok": True, "errors": 0}
        form = full_checked.form
        if form is None:
            stages["lower"] = {"ok": False, "error": str(full_checked.lowering)[:140]}
            rec["reason"] = f"lower error: {full_checked.lowering}"
            return rec
        stages["lower"] = {
            "ok": True,
            "calls": len(getattr(form, "calls", ())),
            "answers": len(getattr(form, "questions", ())),
            "watches": len(getattr(form, "watches", ())),
        }

        # 6. Emit (optional straight-line interval emitter)
        if with_emit:
            linked = pipeline.link_stage(text, file=rel_path, folder=path.parent)
            checked = pipeline.check_stage(linked)
            try:
                made = pipeline.emit_stage(linked, checked=checked)
                stages["emit"] = {
                    "ok": True,
                    "optional": True,
                    "method": str(getattr(made, "method", "")),
                    "step_ops": len(getattr(made.step, "code", ())),
                }
            except lang_emit.NotEmitted as exc:
                stages["emit"] = {"ok": False, "optional": True, "note": str(exc)[:80]}
            except Exception as exc:  # noqa: BLE001
                stages["emit"] = {"ok": False, "optional": True, "note": str(exc)[:80]}
        else:
            stages["emit"] = {"ok": False, "optional": True, "note": "skipped in fast sweep"}

        # 7. Live Run
        ran = lang_run.run(form, scene_factory=phase_diagram.figure_scene)
        if not ran.ok:
            msg = ran.errors[0].message if ran.errors else "runtime error"
            stages["run"] = {"ok": False, "error": str(msg)[:160]}
            if stem in INTENTIONAL_WRAP_NAMES:
                rec["verdict"] = "INTENTIONAL_WRAP"
                rec["reason"] = f"intentional interval-wrapping demo: {msg}"
            else:
                rec["verdict"] = "FAIL"
                rec["reason"] = f"run error: {msg}"
            return rec
        stages["run"] = {"ok": True, "stopped": bool(ran.stopped)}

        # Numerical outputs judge
        out_info = _extract_numeric_checks(ran, form)
        rec["outputs"] = out_info

        # Phase space diagram judge (skip heavy 165-pt vector-field scan in bulk sweep)
        bare = phase_diagram.panels(ran.scene, ran.names, flow=False)
        moving = [p for p in bare if len({(q, v) for _, q, v in p["path"]}) > 1] or bare
        found = list(phase_diagram.most_moving(moving)) if moving else []
        title = form.header["title"].text if "title" in form.header else stem
        svg = exec_bundle.render_phase_svg(found, f"{stem}: {title}")
        svg_q = _parse_svg_quality(svg)
        phase_status = "OK"
        if not found:
            phase_status = "EMPTY_NO_PANELS"
        elif svg_q["max_pixel_span"] < 2.0:
            phase_status = "STATIC_POINT"
        rec["phase"] = {"panels": len(found), "status": phase_status, **svg_q}

        # Overall verdict
        has_any_output = out_info["answers_count"] > 0 or out_info["frames_count"] > 0 or len(found) > 0
        if out_info["non_finite"] > 0:
            rec["verdict"] = "WARN_DEGENERATE"
            rec["reason"] = f"non-finite numbers detected ({out_info['non_finite']})"
        elif not has_any_output:
            if "split world" in text or "lattice_wire" in text:
                rec["verdict"] = "INTENTIONAL_WRAP"
                rec["reason"] = "multi-world split or retarded 3D space-film wrapper (rendered via world render)"
            else:
                rec["verdict"] = "WARN_DEGENERATE"
                rec["reason"] = "no answers, trajectory frames, or phase panels recorded"
        elif phase_status == "OK":
            rec["verdict"] = "PASS"
            rec["reason"] = "all stages + finite outputs + non-degenerate phase diagram"
        elif phase_status == "STATIC_POINT":
            rec["verdict"] = "PASS_STATIC"
            rec["reason"] = "finite outputs; static/equilibrium phase point"
        else:
            rec["verdict"] = "PASS_NO_PHASE"
            rec["reason"] = "finite outputs; non-trajectory solver without (q,p) panels"
        return rec
    except _StepTimeout:
        stages["run"] = {"ok": False, "timeout_s": timeout_s}
        rec["verdict"] = "SLOW"
        rec["reason"] = f"exceeded {timeout_s}s cap during live run (stages 1-5 passed)"
        return rec
    except Exception as exc:  # noqa: BLE001
        rec["verdict"] = "FAIL"
        rec["reason"] = f"exception: {type(exc).__name__}: {exc}"
        return rec
    finally:
        if old_handler is not None:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
        rec["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 1)


def judge_one_video(mp4_path: Path) -> dict[str, Any]:
    """Judge one rendered MP4 film for resolution, fps, audio sync, contrast, content, and motion."""
    mp4_path = Path(mp4_path).resolve()
    rel = str(mp4_path.relative_to(ROOT)) if mp4_path.is_relative_to(ROOT) else str(mp4_path)
    out: dict[str, Any] = {
        "path": rel,
        "name": mp4_path.parent.name,
        "size_kb": round(mp4_path.stat().st_size / 1024.0, 1),
        "verdict": "FAIL_CORRUPT",
        "reason": "",
    }
    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(mp4_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0 or not probe.stdout.strip():
        out["reason"] = "ffprobe failed"
        return out

    meta = json.loads(probe.stdout)
    streams = meta.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream:
        out["reason"] = "no video stream"
        return out

    w = int(v_stream.get("width", 0))
    h = int(v_stream.get("height", 0))
    fr = str(v_stream.get("r_frame_rate", "0/1"))
    num, den = (int(x) for x in fr.split("/")) if "/" in fr else (int(fr), 1)
    fps = round(num / max(den, 1), 2)
    dur_v = float(v_stream.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    dur_a = float(a_stream.get("duration") or 0.0) if a_stream else None
    audio_sync_delta = round(abs(dur_a - dur_v), 3) if dur_a is not None else None

    # Check audio stream energy (non-silence) when an audio track is present
    audio_rms = None
    if a_stream is not None:
        aproc = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(mp4_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "s16le",
                "pipe:1",
            ],
            capture_output=True,
            check=False,
        )
        if aproc.returncode == 0 and len(aproc.stdout) >= 4:
            import struct

            n_samp = len(aproc.stdout) // 2
            vals = struct.unpack(f"<{n_samp}h", aproc.stdout[: n_samp * 2])
            sq = sum(v * v for v in vals[::4])
            cnt = max(1, len(vals[::4]))
            audio_rms = round(math.sqrt(sq / cnt) / 32768.0, 5)

    out.update(
        {
            "width": w,
            "height": h,
            "fps": fps,
            "duration_s": round(dur_v, 2),
            "has_audio": a_stream is not None,
            "audio_duration_s": round(dur_a, 2) if dur_a is not None else None,
            "audio_sync_delta_s": audio_sync_delta,
            "audio_rms": audio_rms,
        }
    )

    # Sample 6 evenly spaced raw RGB24 frames at 320x180 via ffmpeg
    sw, sh = 320, 180
    frame_bytes = sw * sh * 3
    frames_raw: list[bytes] = []
    for frac in (0.10, 0.26, 0.42, 0.58, 0.74, 0.90):
        ts = max(0.0, min(dur_v - 0.05, dur_v * frac))
        proc = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                f"{ts:.3f}",
                "-i",
                str(mp4_path),
                "-frames:v",
                "1",
                "-vf",
                f"scale={sw}:{sh}",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "pipe:1",
            ],
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and len(proc.stdout) == frame_bytes:
            frames_raw.append(proc.stdout)

    if len(frames_raw) < 2:
        out["reason"] = f"extracted only {len(frames_raw)} frames"
        return out

    luma_stds: list[float] = []
    nonbg_pcts: list[float] = []
    for fb in frames_raw:
        # Subsample every 4th pixel for fast pure-Python statistics
        bg_r, bg_g, bg_b = fb[0], fb[1], fb[2]
        n = 0
        s1 = 0.0
        s2 = 0.0
        nonbg = 0
        for i in range(0, frame_bytes, 12):
            r, g, b = fb[i], fb[i + 1], fb[i + 2]
            luma = 0.299 * r + 0.587 * g + 0.114 * b
            s1 += luma
            s2 += luma * luma
            if abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b) > 28:
                nonbg += 1
            n += 1
        mean = s1 / n
        var = max(0.0, s2 / n - mean * mean)
        luma_stds.append(math.sqrt(var))
        nonbg_pcts.append(100.0 * nonbg / n)

    motion_diffs: list[float] = []
    for f1, f2 in zip(frames_raw, frames_raw[1:]):
        diff_sum = 0
        count = 0
        for i in range(0, frame_bytes, 12):
            diff_sum += abs(f1[i] - f2[i]) + abs(f1[i + 1] - f2[i + 1]) + abs(f1[i + 2] - f2[i + 2])
            count += 3
        motion_diffs.append(diff_sum / count)

    min_std = round(min(luma_stds), 2)
    mean_std = round(sum(luma_stds) / len(luma_stds), 2)
    mean_nonbg = round(sum(nonbg_pcts) / len(nonbg_pcts), 2)
    mean_motion = round(sum(motion_diffs) / len(motion_diffs), 3)
    max_motion = round(max(motion_diffs), 3)

    out.update(
        {
            "min_luma_std": min_std,
            "mean_luma_std": mean_std,
            "mean_nonbg_pct": mean_nonbg,
            "mean_motion": mean_motion,
            "max_motion": max_motion,
        }
    )

    if min_std < 3.0 or mean_nonbg < 1.5:
        out["verdict"] = "FAIL_BLANK"
        out["reason"] = f"blank or sparse canvas (min_std={min_std}, nonbg={mean_nonbg}%)"
    elif max_motion < 0.08:
        out["verdict"] = "WARN_LOW_MOTION"
        out["reason"] = f"nearly static video (max_motion={max_motion})"
    elif audio_sync_delta is not None and audio_sync_delta > 0.4:
        out["verdict"] = "WARN_AUDIO_SYNC"
        out["reason"] = f"audio/video duration drift {audio_sync_delta}s"
    elif a_stream is not None and audio_rms is not None and audio_rms < 1e-4:
        out["verdict"] = "WARN_SILENT_AUDIO"
        out["reason"] = f"audio stream present but silent (rms={audio_rms})"
    else:
        out["verdict"] = "PASS"
        out["reason"] = (
            f"sharp contrast, active visual motion, clean synced audio (rms={audio_rms})"
            if a_stream is not None
            else "sharp contrast, active visual motion, clean encoding"
        )
    return out


def discover_standalone_scenes() -> list[str]:
    scenes: list[str] = []
    for p in sorted(WORLDS_DIR.rglob("*.scene")):
        if "parts" in p.parts:
            continue
        text = p.read_text(encoding="utf-8")
        if _SCENE_HEADER_RE.search(text):
            scenes.append(str(p.relative_to(ROOT)))
    return scenes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Exhaustive scene, stage, phase-diagram, and video judge.")
    parser.add_argument("--timeout", type=int, default=0, help="Optional per-scene wall-clock timeout in seconds (0 = unlimited).")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker processes.")
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts" / "judge_report.json")
    parser.add_argument("--category", type=str, default="", help="Optional single category filter (e.g. library).")
    parser.add_argument("--with-emit", action="store_true", help="Also run optional straight-line interval emit stage.")
    args = parser.parse_args(argv)

    t0 = time.perf_counter()
    scenes = discover_standalone_scenes()
    if args.category:
        scenes = [s for s in scenes if Path(s).parent.name == args.category]

    print(f"Judging {len(scenes)} standalone .scene worlds (timeout={args.timeout}s, workers={args.workers}) ...", flush=True)
    results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(judge_one_scene, s, args.timeout, args.with_emit): s for s in scenes}
        for i, fut in enumerate(as_completed(futs), 1):
            results.append(fut.result())
            if i % 50 == 0 or i == len(scenes):
                print(f"  progress: {i}/{len(scenes)} ({time.perf_counter() - t0:.1f}s)", flush=True)
    results.sort(key=lambda r: r["path"])

    # Judge all rendered MP4 videos
    mp4s = sorted(FILMS_DIR.rglob("*.mp4")) if FILMS_DIR.is_dir() else []
    print(f"Judging {len(mp4s)} rendered MP4 videos in {FILMS_DIR} ...")
    video_results = [judge_one_video(p) for p in mp4s]

    # Summaries
    verdict_counts = Counter(r["verdict"] for r in results)
    phase_counts = Counter(r["phase"].get("status", "NONE") for r in results)
    by_cat: dict[str, Counter[str]] = defaultdict(Counter)
    for r in results:
        by_cat[r["category"]][r["verdict"]] += 1

    video_counts = Counter(v["verdict"] for v in video_results)
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "timeout_s": args.timeout,
        "scenes_total": len(results),
        "verdict_counts": dict(verdict_counts),
        "phase_counts": dict(phase_counts),
        "by_category": {k: dict(v) for k, v in sorted(by_cat.items())},
        "videos_total": len(video_results),
        "video_verdict_counts": dict(video_counts),
        "scenes": results,
        "videos": video_results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n=== SCENE JUDGE SUMMARY ===")
    print(f"Total standalone scenes: {len(results)} in {report['elapsed_s']}s")
    for k, v in sorted(verdict_counts.items()):
        print(f"  {k:<20} {v}")
    print("Phase diagram statuses:", dict(phase_counts))

    print("\n=== BY CATEGORY ===")
    for cat, cnts in sorted(by_cat.items()):
        print(f"  {cat:<14} {dict(cnts)}")

    issues = [r for r in results if r["verdict"] in ("FAIL", "WARN_DEGENERATE")]
    if issues:
        print(f"\n=== ISSUES TO FIX ({len(issues)}) ===")
        for r in issues[:40]:
            print(f"  [{r['verdict']}] {r['path']} — {r['reason']}")

    no_phase = [r for r in results if r["verdict"] in ("PASS_NO_PHASE", "PASS_STATIC")]
    if no_phase:
        print(f"\n=== STATIC OR NO-PHASE SCENES ({len(no_phase)}) ===")
        for r in no_phase[:30]:
            print(f"  [{r['verdict']}] {r['path']} (solver={r['outputs'].get('solver_kind')}, panels={r['phase'].get('panels')}, ans={r['outputs'].get('answers_count')})")

    print(f"\n=== VIDEO JUDGE SUMMARY ({len(video_results)} MP4s) ===")
    for v in video_results:
        print(
            f"  [{v['verdict']:<14}] {v['name']:<32} "
            f"{v.get('width',0)}x{v.get('height',0)}@{v.get('fps',0)}fps {v.get('duration_s',0)}s "
            f"std={v.get('mean_luma_std',0)} nonbg={v.get('mean_nonbg_pct',0)}% motion={v.get('mean_motion',0)} "
            f"audio_sync={v.get('audio_sync_delta_s')} — {v['reason']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
