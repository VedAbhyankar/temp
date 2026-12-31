"""Parallel batch materializer building unified bundles for every standalone `.scene` world under `worlds/`.

Targets the consolidated flat `worlds/` layout (`tier0`..`tier7`, `general`, `films`, `book`, `library`),
skipping non-standalone `worlds/parts/` include fragments. For each standalone world it writes:
  - `00_source.scene` .. `08_solution.json` / `solution.json`
  - `05_principles.txt` (real symbolic/PDE formulation + registered assumptions)
  - `07_emitted.py` / `07_emitted.c` / `07_emitted_ir.txt`
  - `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, `README.md`
  - `film.mp4` (and `microphone.wav` when acoustic probes exist) when `--video` is enabled

Each bundle is audited on disk with `tools/scene_tools/audit_bundle.py` helpers for stage files,
finite numbers, non-degenerate `phase.svg`, extra outputs (`trajectory.csv`, `video_input.json`,
`player.html`), and zero stale `'holds no variational'` text in `05_principles.txt`.

Writes `INDEX.json` and `README.md` at the output root summarizing every category and world.

Usage:
    python3 tools/scene_tools/build_all_bundles.py --out artifacts/worlds --workers 6 --timeout 60 --no-video --prune-stale
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONSOLIDATED_CATEGORIES = (
    "tier0",
    "tier1",
    "tier2",
    "tier3",
    "tier4",
    "tier5",
    "tier6",
    "tier7",
    "general",
    "films",
    "book",
    "library",
)

EXTRA_BUNDLE_FILES = ("trajectory.csv", "video_input.json", "player.html")


class _WorldTimeout(BaseException):
    """Per-world SIGALRM timeout (inherits BaseException so inner try/except cannot swallow it)."""


def _on_alarm(_signum: int, _frame: Any) -> None:
    raise _WorldTimeout("per-world timeout exceeded")


def _audit_written_bundle(out_dir: Path, princ_res: dict[str, Any]) -> dict[str, Any]:
    """Audit the written bundle directory without requiring film.mp4."""
    from tools.scene_tools import audit_bundle

    errors: list[str] = []
    stages_ok = True
    for fname in audit_bundle.REQUIRED_STAGE_FILES:
        fp = out_dir / fname
        if not fp.is_file():
            stages_ok = False
            errors.append(f"{fname}: missing")
            continue
        if fname.endswith(".json"):
            check = audit_bundle._check_json_file(fp)
            if not check["ok"]:
                stages_ok = False
                errors.append(f"{fname}: {check.get('reason', 'invalid')}")
        else:
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if len(txt.strip()) < 10:
                stages_ok = False
                errors.append(f"{fname}: too short")

    emitted = sorted(out_dir.glob("07_emitted*"))
    emitted_name: str | None = None
    if not emitted:
        stages_ok = False
        errors.append("07_emitted*: missing")
    else:
        emitted_name = emitted[0].name
        if len(emitted[0].read_text(encoding="utf-8", errors="replace").strip()) < 32:
            stages_ok = False
            errors.append(f"{emitted_name}: too short")

    extras_ok = True
    for fname in EXTRA_BUNDLE_FILES:
        fp = out_dir / fname
        if not fp.is_file() or fp.stat().st_size == 0:
            extras_ok = False
            errors.append(f"{fname}: missing or empty")
        elif fname.endswith(".json"):
            check = audit_bundle._check_json_file(fp)
            if not check["ok"]:
                extras_ok = False
                errors.append(f"{fname}: {check.get('reason', 'invalid')}")

    finite_ok = True
    for fname in ("08_solution.json", "video_input.json"):
        fp = out_dir / fname
        if fp.is_file():
            try:
                data = json.loads(fp.read_text(encoding="utf-8"))
                bad = audit_bundle._check_bad_numbers(data)
                if bad:
                    finite_ok = False
                    errors.append(f"{fname}: non-finite {bad[:3]}")
            except Exception as exc:  # noqa: BLE001
                finite_ok = False
                errors.append(f"{fname}: parse error {exc}")

    phase = audit_bundle._check_phase_svg(out_dir / "phase.svg")
    phase_ok = bool(phase.get("ok"))
    if not phase_ok:
        errors.append(f"phase.svg: {phase.get('reason', 'failed')}")

    princ_file = out_dir / "05_principles.txt"
    princ_disk = (
        princ_file.read_text(encoding="utf-8", errors="replace") if princ_file.is_file() else ""
    )
    princ_txt = str(princ_res.get("text") or "")
    princ_reason = str(princ_res.get("reason") or "")
    bad_princ = (
        ("holds no variational" in princ_disk)
        or ("holds no variational" in princ_txt)
        or ("holds no variational" in princ_reason)
    )
    if bad_princ:
        errors.append("05_principles.txt: stale 'holds no variational'")

    return {
        "emitted": emitted_name,
        "stages_ok": stages_ok,
        "extras_ok": extras_ok,
        "finite_ok": finite_ok,
        "phase_svg_ok": phase_ok,
        "bad_princ": bad_princ,
        "audit_ok": stages_ok and extras_ok and finite_ok and phase_ok and not bad_princ,
        "audit_errors": errors[:12],
    }


def _probe_mp4_ok(mp4_path: Path) -> dict[str, Any]:
    """Verify film.mp4 via ffprobe: valid video stream, duration > 0.1s, size > 4096 bytes."""
    if not mp4_path.is_file():
        return {"ok": False, "bytes": 0, "reason": "missing"}
    size = mp4_path.stat().st_size
    if size <= 4096:
        return {"ok": False, "bytes": size, "reason": f"too small ({size} bytes)"}
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"ok": size > 4096, "bytes": size, "reason": "ffprobe unavailable"}
    try:
        proc = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=codec_name,width,height,nb_frames:format=duration",
                "-of",
                "json",
                str(mp4_path),
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "bytes": size, "reason": f"ffprobe error: {exc}"}
    if proc.returncode != 0:
        return {
            "ok": False,
            "bytes": size,
            "reason": f"ffprobe failed: {proc.stderr.strip()[:120]}",
        }
    try:
        info = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "bytes": size, "reason": "ffprobe invalid json"}
    streams = info.get("streams") or []
    if not streams:
        return {"ok": False, "bytes": size, "reason": "no video stream"}
    duration = float((info.get("format") or {}).get("duration") or 0.0)
    if duration <= 0.1:
        return {"ok": False, "bytes": size, "reason": f"duration too short ({duration:.3f}s)"}
    vs = streams[0]
    return {
        "ok": True,
        "bytes": size,
        "width": vs.get("width"),
        "height": vs.get("height"),
        "duration_s": round(duration, 3),
        "reason": "",
    }


def _process_one(job: tuple[str, str, int, bool, int, str]) -> dict[str, Any]:
    rel_s, out_root_s, timeout_s, do_video, fps, size = job
    from simulation.api import exec_bundle
    from simulation.epistemic import phase_diagram
    from simulation.language import pipeline as lang_pipeline
    from simulation.language.analysis import run as lang_run

    wp = ROOT / rel_s
    rel_path = Path(rel_s)
    cat = rel_path.parts[1] if len(rel_path.parts) > 2 else "root"
    sub = Path(*rel_path.parts[1:]).with_suffix("")
    out_dir = Path(out_root_s) / sub
    t0 = time.perf_counter()
    prev_handler = signal.getsignal(signal.SIGALRM)
    signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(max(1, int(timeout_s)))

    # Reuse one check() and one figure_scene run() across run_scene, inspect_principles, and phase_svg
    # inside exec_bundle.solve_and_bundle so each world compiles and integrates once (not 3-4x).
    orig_check = lang_pipeline.check
    orig_run = lang_run.run
    check_cache: dict[tuple[str, str], Any] = {}
    run_cache: dict[tuple[str, tuple[str, ...]], Any] = {}

    def _cached_check(text: str, *args: Any, **kwargs: Any) -> Any:
        key = (text, str(kwargs.get("file", "")))
        hit = check_cache.get(key)
        if hit is not None:
            return hit
        res = orig_check(text, *args, **kwargs)
        check_cache[key] = res
        return res

    def _cached_run(form: Any, *args: Any, **kwargs: Any) -> Any:
        if "scene_factory" not in kwargs or kwargs["scene_factory"] is phase_diagram.figure_scene:
            cache_key = (
                str(getattr(form, "file", "")),
                tuple(getattr(c, "method", "") for c in getattr(form, "calls", ())),
            )
            hit = run_cache.get(cache_key)
            if hit is not None:
                return hit
            kwargs = {**kwargs, "scene_factory": phase_diagram.figure_scene}
            res = orig_run(form, *args, **kwargs)
            run_cache[cache_key] = res
            return res
        return orig_run(form, *args, **kwargs)

    lang_pipeline.check = _cached_check
    lang_run.run = _cached_run
    try:
        if do_video:
            stale_mp4 = out_dir / "film.mp4"
            if stale_mp4.is_file():
                stale_mp4.unlink()
        src = wp.read_text(encoding="utf-8")
        res = exec_bundle.solve_and_bundle(
            src,
            out_dir,
            file=rel_s,
            folder=wp.parent,
            video=do_video,
            fps=fps,
            size=size,
            verbose=True,
        )
        signal.alarm(0)
        pr = res.get("principles") or {}
        em_path = (res.get("artifacts") or {}).get("07_emitted")
        mp4 = out_dir / "film.mp4"
        mic = out_dir / "microphone.wav"
        mp4_probe = (
            _probe_mp4_ok(mp4) if mp4.is_file() else {"ok": False, "bytes": 0, "reason": "missing"}
        )
        audit = _audit_written_bundle(out_dir, pr)
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": (
                str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir)
            ),
            "ok": bool(res.get("ok")),
            "princ_ok": bool(pr.get("ok")),
            "bad_princ": audit["bad_princ"],
            "panels": int(res.get("phase_panels") or 0),
            "phase_svg_ok": audit["phase_svg_ok"],
            "stages_ok": audit["stages_ok"],
            "extras_ok": audit["extras_ok"],
            "finite_ok": audit["finite_ok"],
            "audit_ok": audit["audit_ok"],
            "audit_errors": audit["audit_errors"],
            "emitted": audit["emitted"] or (Path(em_path).name if em_path else None),
            "mp4_bytes": mp4_probe["bytes"],
            "mp4_ok": bool(mp4_probe["ok"]),
            "mp4_width": mp4_probe.get("width"),
            "mp4_height": mp4_probe.get("height"),
            "mp4_duration_s": mp4_probe.get("duration_s"),
            "mp4_error": mp4_probe.get("reason") or None,
            "has_mic_wav": mic.is_file() and mic.stat().st_size > 44,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": (
                None
                if res.get("ok")
                else str((res.get("run") or {}).get("diagnostics") or "")[:240]
            ),
        }
    except _WorldTimeout:
        signal.alarm(0)
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": (
                str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir)
            ),
            "ok": False,
            "princ_ok": False,
            "bad_princ": False,
            "panels": 0,
            "phase_svg_ok": False,
            "stages_ok": False,
            "extras_ok": False,
            "finite_ok": False,
            "audit_ok": False,
            "audit_errors": ["TIMEOUT"],
            "emitted": None,
            "mp4_bytes": 0,
            "mp4_ok": False,
            "mp4_error": "TIMEOUT",
            "has_mic_wav": False,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": "TIMEOUT",
        }
    except Exception as exc:  # noqa: BLE001
        signal.alarm(0)
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": (
                str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir)
            ),
            "ok": False,
            "princ_ok": False,
            "bad_princ": False,
            "panels": 0,
            "phase_svg_ok": False,
            "stages_ok": False,
            "extras_ok": False,
            "finite_ok": False,
            "audit_ok": False,
            "audit_errors": [f"{type(exc).__name__}: {exc}"[:240]],
            "emitted": None,
            "mp4_bytes": 0,
            "mp4_ok": False,
            "mp4_error": f"{type(exc).__name__}: {exc}"[:160],
            "has_mic_wav": False,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": f"{type(exc).__name__}: {exc}"[:240],
        }
    finally:
        lang_pipeline.check = orig_check
        lang_run.run = orig_run
        signal.alarm(0)
        signal.signal(signal.SIGALRM, prev_handler)


def _prune_stale_categories(out_root: Path, valid_bundle_rels: set[str] | None = None) -> list[str]:
    removed: list[str] = []
    allowed = set(CONSOLIDATED_CATEGORIES)
    if not out_root.is_dir():
        return removed
    for entry in sorted(out_root.iterdir()):
        if entry.is_dir() and entry.name not in allowed:
            shutil.rmtree(entry)
            removed.append(entry.name)
    if valid_bundle_rels is not None:
        ancestors: set[str] = set()
        for rel in valid_bundle_rels:
            parts = Path(rel).parts
            for i in range(1, len(parts)):
                ancestors.add(Path(*parts[:i]).as_posix())

        def _walk_prune(cur: Path) -> None:
            for child in sorted(cur.iterdir()):
                if not child.is_dir():
                    continue
                rel = child.relative_to(out_root).as_posix()
                if rel in valid_bundle_rels:
                    continue
                if rel in ancestors:
                    _walk_prune(child)
                    continue
                shutil.rmtree(child)
                removed.append(rel)

        for entry in sorted(out_root.iterdir()):
            if entry.is_dir() and entry.name in allowed:
                _walk_prune(entry)
    return removed


def _write_index(
    out_root: Path,
    results: list[dict[str, Any]],
    elapsed_s: float,
    *,
    total_scene_files: int,
    skipped_parts: int,
) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    by_cat: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "total": 0,
            "ok": 0,
            "princ_ok": 0,
            "bad_princ": 0,
            "stages_ok": 0,
            "extras_ok": 0,
            "finite_ok": 0,
            "phase_ok": 0,
            "audit_ok": 0,
            "mp4": 0,
            "mp4_ok": 0,
            "timeout": 0,
        }
    )
    em_counts: dict[str, int] = defaultdict(int)
    for r in results:
        c = by_cat[r["category"]]
        c["total"] += 1
        if r["ok"]:
            c["ok"] += 1
        if r["princ_ok"]:
            c["princ_ok"] += 1
        if r.get("bad_princ"):
            c["bad_princ"] += 1
        if r.get("stages_ok"):
            c["stages_ok"] += 1
        if r.get("extras_ok"):
            c["extras_ok"] += 1
        if r.get("finite_ok"):
            c["finite_ok"] += 1
        if r.get("phase_svg_ok") or r["panels"] >= 1:
            c["phase_ok"] += 1
        if r.get("audit_ok"):
            c["audit_ok"] += 1
        if r["mp4_bytes"] > 1000:
            c["mp4"] += 1
        if r.get("mp4_ok"):
            c["mp4_ok"] += 1
        if r.get("error") == "TIMEOUT":
            c["timeout"] += 1
        if r.get("emitted"):
            em_counts[r["emitted"]] += 1

    summary = {
        "layout": list(CONSOLIDATED_CATEGORIES),
        "total_scene_files": total_scene_files,
        "skipped_parts": skipped_parts,
        "total_worlds": len(results),
        "elapsed_s": round(elapsed_s, 1),
        "ok": sum(r["ok"] for r in results),
        "princ_ok": sum(r["princ_ok"] for r in results),
        "bad_princ": sum(r["bad_princ"] for r in results),
        "stages_ok": sum(bool(r.get("stages_ok")) for r in results),
        "extras_ok": sum(bool(r.get("extras_ok")) for r in results),
        "finite_ok": sum(bool(r.get("finite_ok")) for r in results),
        "phase_ok": sum(bool(r.get("phase_svg_ok")) for r in results),
        "audit_ok": sum(bool(r.get("audit_ok")) for r in results),
        "mp4_gt_1kb": sum(r["mp4_bytes"] > 1000 for r in results),
        "film_mp4_ok": sum(bool(r.get("mp4_ok")) for r in results),
        "mic_wav": sum(r["has_mic_wav"] for r in results),
        "timeouts": sum(r.get("error") == "TIMEOUT" for r in results),
        "emitted_kinds": dict(sorted(em_counts.items())),
        "by_category": dict(sorted(by_cat.items())),
    }
    (out_root / "INDEX.json").write_text(
        json.dumps({"summary": summary, "worlds": results}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# All Standalone `.scene` World Bundles Index",
        "",
        f"- Total `.scene` files under `worlds/`: **{summary['total_scene_files']}** "
        f"({summary['total_worlds']} standalone worlds, {summary['skipped_parts']} `worlds/parts/` include fragments skipped)",
        f"- Elapsed: `{summary['elapsed_s']} s`",
        f"- Solved `ok=True`: **{summary['ok']}**",
        f"- Principles `ok=True`: **{summary['princ_ok']}** (stale hits: **{summary['bad_princ']}**)",
        f"- Stage files `00..08`: **{summary['stages_ok']}**",
        f"- Extras (`trajectory.csv`, `video_input.json`, `player.html`): **{summary['extras_ok']}**",
        f"- Finite numbers: **{summary['finite_ok']}**",
        f"- Non-degenerate `phase.svg`: **{summary['phase_ok']}**",
        f"- Full bundle audit `ok`: **{summary['audit_ok']}**",
        f"- Rendered `film.mp4` (> 1 KB): **{summary['mp4_gt_1kb']}** (ffprobe verified: **{summary['film_mp4_ok']}**)",
        f"- Calibrated `microphone.wav`: **{summary['mic_wav']}**",
        f"- Timeouts: **{summary['timeouts']}**",
        f"- `07_emitted` breakdown: `{json.dumps(summary['emitted_kinds'])}`",
        "",
        "## By Category",
        "",
        "| Category | Total | `ok` | `principles` | `00..08` | `finite` | `phase.svg` | `audit` | `film.mp4` | Timeouts |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cat, c in sorted(by_cat.items()):
        lines.append(
            f"| `{cat}` | {c['total']} | {c['ok']} | {c['princ_ok']} | {c['stages_ok']} | "
            f"{c['finite_ok']} | {c['phase_ok']} | {c['audit_ok']} | {c['mp4']} | {c['timeout']} |"
        )
    (out_root / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Build unified bundles for all standalone .scene worlds."
    )
    ap.add_argument("--out", default="artifacts/worlds", help="Output root directory")
    ap.add_argument("--workers", type=int, default=6, help="Parallel worker processes")
    ap.add_argument("--timeout", type=int, default=60, help="Per-world SIGALRM timeout in seconds")
    ap.add_argument("--fps", type=int, default=20, help="Standalone MP4 frame rate")
    ap.add_argument("--size", default="480x270", help="Standalone MP4 output resolution (WxH)")
    ap.add_argument("--no-video", action="store_true", help="Skip MP4 video rendering")
    ap.add_argument(
        "--skip-existing", action="store_true", help="Skip worlds that already have solution.json"
    )
    ap.add_argument(
        "--prune-stale",
        action="store_true",
        help="Remove top-level directories under --out outside the consolidated worlds/ layout",
    )
    ap.add_argument(
        "--also-refresh-films",
        action="store_true",
        help="Also refresh artifacts/films/ bundles (preserving cinema MP4s)",
    )
    ap.add_argument(
        "--category",
        default=None,
        help=f"Optional single category under worlds/ ({', '.join(CONSOLIDATED_CATEGORIES)})",
    )
    args = ap.parse_args()

    out_root = (ROOT / args.out).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    do_video = not args.no_video

    all_scenes = sorted((ROOT / "worlds").rglob("*.scene"))
    valid_bundle_rels = {
        Path(*wp.relative_to(ROOT).parts[1:]).with_suffix("").as_posix()
        for wp in all_scenes
        if len(wp.relative_to(ROOT).parts) > 2 and wp.relative_to(ROOT).parts[1] != "parts"
    }
    if args.prune_stale and not args.category:
        removed = _prune_stale_categories(out_root, valid_bundle_rels)
        if removed:
            print(f"Pruned {len(removed)} stale dirs: {', '.join(removed)}", flush=True)

    jobs: list[tuple[str, str, int, bool, int, str]] = []
    skipped_parts = 0
    unknown_cats: set[str] = set()
    allowed = set(CONSOLIDATED_CATEGORIES)
    for wp in all_scenes:
        rel = wp.relative_to(ROOT)
        cat = rel.parts[1] if len(rel.parts) > 2 else "root"
        if cat == "parts":
            skipped_parts += 1
            continue
        if cat not in allowed:
            unknown_cats.add(cat)
        if args.category and cat != args.category:
            continue
        if args.skip_existing:
            sub = Path(*rel.parts[1:]).with_suffix("")
            if (out_root / sub / "solution.json").is_file():
                continue
        jobs.append(
            (
                rel.as_posix(),
                str(out_root),
                int(args.timeout),
                do_video,
                int(args.fps),
                str(args.size),
            )
        )

    if unknown_cats:
        print(
            f"WARN: discovered non-standard categories under worlds/: {', '.join(sorted(unknown_cats))}",
            flush=True,
        )

    print(
        f"Discovered {len(all_scenes)} .scene files ({skipped_parts} non-standalone worlds/parts/ fragments skipped); "
        f"processing {len(jobs)} worlds -> {out_root} (workers={args.workers}, timeout={args.timeout}s, video={do_video})",
        flush=True,
    )
    t0 = time.perf_counter()
    results: list[dict[str, Any]] = []
    prog_path = out_root / "build_progress.json"
    with ProcessPoolExecutor(max_workers=max(1, int(args.workers))) as ex:
        futs = [ex.submit(_process_one, j) for j in jobs]
        for idx, fut in enumerate(as_completed(futs), 1):
            r = fut.result()
            results.append(r)
            if idx % 10 == 0 or idx == len(jobs):
                elapsed = time.perf_counter() - t0
                rate = idx / max(1e-6, elapsed)
                eta_s = (len(jobs) - idx) / max(1e-6, rate)
                prog_path.write_text(
                    json.dumps(
                        {
                            "done": idx,
                            "total": len(jobs),
                            "ok": sum(x["ok"] for x in results),
                            "princ_ok": sum(x["princ_ok"] for x in results),
                            "audit_ok": sum(bool(x.get("audit_ok")) for x in results),
                            "phase_ok": sum(bool(x.get("phase_svg_ok")) for x in results),
                            "bad_princ": sum(bool(x.get("bad_princ")) for x in results),
                            "mp4": sum(x["mp4_bytes"] > 1000 for x in results),
                            "mp4_ok": sum(bool(x.get("mp4_ok")) for x in results),
                            "timeouts": sum(x.get("error") == "TIMEOUT" for x in results),
                            "elapsed_s": round(elapsed, 1),
                            "eta_s": round(eta_s, 1),
                            "last_world": r["world"],
                        },
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
            if idx % 50 == 0 or idx == len(jobs) or r["bad_princ"]:
                n_ok = sum(x["ok"] for x in results)
                n_aud = sum(bool(x.get("audit_ok")) for x in results)
                n_to = sum(x.get("error") == "TIMEOUT" for x in results)
                print(
                    f"  [{idx:4d}/{len(jobs)}] ok={n_ok} audit={n_aud} timeout={n_to} "
                    f"elapsed={time.perf_counter() - t0:.1f}s last={r['world']}",
                    flush=True,
                )

    results.sort(key=lambda x: x["world"])
    _write_index(
        out_root,
        results,
        time.perf_counter() - t0,
        total_scene_files=len(all_scenes),
        skipped_parts=skipped_parts,
    )
    print(f"Wrote {out_root / 'INDEX.json'} and {out_root / 'README.md'}", flush=True)

    if args.also_refresh_films:
        film_dirs = sorted(
            p.parent for p in (ROOT / "artifacts" / "films").rglob("00_source.scene")
        )
        print(
            f"Refreshing {len(film_dirs)} artifacts/films/ bundles (preserving cinema MP4s)...",
            flush=True,
        )
        from simulation.api import exec_bundle

        world_by_stem = {wp.stem: wp for wp in all_scenes}
        refreshed = 0
        for fdir in film_dirs:
            match = world_by_stem.get(fdir.name)
            orig_file = str(match) if match else str(fdir / "00_source.scene")
            orig_folder = match.parent if match else fdir
            try:
                src = (fdir / "00_source.scene").read_text(encoding="utf-8")
                exec_bundle.solve_and_bundle(
                    src, fdir, file=orig_file, folder=orig_folder, video=False, verbose=True
                )
                refreshed += 1
            except Exception as exc:  # noqa: BLE001
                print(f"  WARN film refresh failed {fdir}: {exc}", flush=True)
        print(f"Refreshed {refreshed}/{len(film_dirs)} artifacts/films/ bundles.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
