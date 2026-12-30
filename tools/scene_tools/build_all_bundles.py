"""Parallel batch materializer building unified bundles for every standalone `.scene` world under `worlds/`.

Produces, for every standalone `.scene` file (skipping `worlds/parts/*.scene` include fragments):
  - `00_source.scene` .. `08_solution.json` / `solution.json`
  - `05_principles.txt` (real symbolic/PDE formulation + registered assumptions)
  - `07_emitted.py` / `07_emitted.c` / `07_emitted_ir.txt`
  - `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, `README.md`
  - `film.mp4` (and `microphone.wav` when acoustic probes exist) when `--video` is enabled

Writes `INDEX.json` and `README.md` at the output root summarizing every category and world.

Usage:
    python3 tools/scene_tools/build_all_bundles.py --out artifacts/worlds --workers 8 --timeout 25 --fps 20 --size 480x270
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import signal
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class _WorldTimeout(BaseException):
    """Per-world SIGALRM timeout (inherits BaseException so inner try/except cannot swallow it)."""


def _on_alarm(_signum: int, _frame: Any) -> None:
    raise _WorldTimeout("per-world timeout exceeded")


def _process_one(job: tuple[str, str, int, bool, int, str]) -> dict[str, Any]:
    rel_s, out_root_s, timeout_s, do_video, fps, size = job
    from simulation.api import exec_bundle

    wp = ROOT / rel_s
    rel_path = Path(rel_s)
    cat = rel_path.parts[1] if len(rel_path.parts) > 2 else "root"
    sub = Path(*rel_path.parts[1:]).with_suffix("")
    out_dir = Path(out_root_s) / sub
    t0 = time.perf_counter()
    prev_handler = signal.getsignal(signal.SIGALRM)
    signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(max(1, int(timeout_s)))
    try:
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
        princ_txt = str(pr.get("text") or "")
        princ_reason = str(pr.get("reason") or "")
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir),
            "ok": bool(res.get("ok")),
            "princ_ok": bool(pr.get("ok")),
            "bad_princ": ("holds no variational" in princ_txt) or ("holds no variational" in princ_reason),
            "panels": int(res.get("phase_panels") or 0),
            "emitted": Path(em_path).name if em_path else None,
            "mp4_bytes": mp4.stat().st_size if mp4.is_file() else 0,
            "has_mic_wav": mic.is_file() and mic.stat().st_size > 44,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": None if res.get("ok") else str((res.get("run") or {}).get("diagnostics") or "")[:200],
        }
    except _WorldTimeout:
        signal.alarm(0)
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir),
            "ok": False,
            "princ_ok": False,
            "bad_princ": False,
            "panels": 0,
            "emitted": None,
            "mp4_bytes": 0,
            "has_mic_wav": False,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": "TIMEOUT",
        }
    except Exception as exc:  # noqa: BLE001
        signal.alarm(0)
        return {
            "world": rel_s,
            "category": cat,
            "bundle_dir": str(out_dir.relative_to(ROOT)) if out_dir.is_relative_to(ROOT) else str(out_dir),
            "ok": False,
            "princ_ok": False,
            "bad_princ": False,
            "panels": 0,
            "emitted": None,
            "mp4_bytes": 0,
            "has_mic_wav": False,
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "error": f"{type(exc).__name__}: {exc}"[:240],
        }
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, prev_handler)


def _write_index(out_root: Path, results: list[dict[str, Any]], elapsed_s: float) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    by_cat: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "ok": 0, "princ_ok": 0, "phase_ok": 0, "mp4": 0, "timeout": 0})
    em_counts: dict[str, int] = defaultdict(int)
    for r in results:
        c = by_cat[r["category"]]
        c["total"] += 1
        if r["ok"]:
            c["ok"] += 1
        if r["princ_ok"]:
            c["princ_ok"] += 1
        if r["panels"] >= 1:
            c["phase_ok"] += 1
        if r["mp4_bytes"] > 1000:
            c["mp4"] += 1
        if r.get("error") == "TIMEOUT":
            c["timeout"] += 1
        if r.get("emitted"):
            em_counts[r["emitted"]] += 1

    summary = {
        "total_worlds": len(results),
        "elapsed_s": round(elapsed_s, 1),
        "ok": sum(r["ok"] for r in results),
        "princ_ok": sum(r["princ_ok"] for r in results),
        "bad_princ": sum(r["bad_princ"] for r in results),
        "phase_ok": sum(r["panels"] >= 1 for r in results),
        "mp4_gt_1kb": sum(r["mp4_bytes"] > 1000 for r in results),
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
        f"- Total standalone worlds processed: **{summary['total_worlds']}** (in `{summary['elapsed_s']} s`)",
        f"- Solved `ok=True`: **{summary['ok']}**",
        f"- Principles `ok=True`: **{summary['princ_ok']}** (stale hits: **{summary['bad_princ']}**)",
        f"- Non-empty `phase.svg`: **{summary['phase_ok']}**",
        f"- Rendered `film.mp4` (> 1 KB): **{summary['mp4_gt_1kb']}**",
        f"- Calibrated `microphone.wav`: **{summary['mic_wav']}**",
        f"- Timeouts: **{summary['timeouts']}**",
        f"- `07_emitted` breakdown: `{json.dumps(summary['emitted_kinds'])}`",
        "",
        "## By Category",
        "",
        "| Category | Total | `ok` | `principles` | `phase.svg` | `film.mp4` | Timeouts |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cat, c in sorted(by_cat.items()):
        lines.append(
            f"| `{cat}` | {c['total']} | {c['ok']} | {c['princ_ok']} | {c['phase_ok']} | {c['mp4']} | {c['timeout']} |"
        )
    (out_root / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Build unified bundles for all standalone .scene worlds.")
    ap.add_argument("--out", default="artifacts/worlds", help="Output root directory")
    ap.add_argument("--workers", type=int, default=8, help="Parallel worker processes")
    ap.add_argument("--timeout", type=int, default=25, help="Per-world SIGALRM timeout in seconds")
    ap.add_argument("--fps", type=int, default=20, help="Standalone MP4 frame rate")
    ap.add_argument("--size", default="480x270", help="Standalone MP4 output resolution (WxH)")
    ap.add_argument("--no-video", action="store_true", help="Skip MP4 video rendering")
    ap.add_argument("--skip-existing", action="store_true", help="Skip worlds that already have solution.json")
    ap.add_argument("--also-refresh-films", action="store_true", help="Also refresh artifacts/films/ bundles (preserving cinema MP4s)")
    ap.add_argument("--category", default=None, help="Optional single category under worlds/ to process")
    args = ap.parse_args()

    out_root = (ROOT / args.out).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    do_video = not args.no_video

    all_scenes = sorted((ROOT / "worlds").rglob("*.scene"))
    jobs: list[tuple[str, str, int, bool, int, str]] = []
    skipped_parts = 0
    for wp in all_scenes:
        rel = wp.relative_to(ROOT)
        cat = rel.parts[1] if len(rel.parts) > 2 else "root"
        if cat == "parts":
            skipped_parts += 1
            continue
        if args.category and cat != args.category:
            continue
        if args.skip_existing:
            sub = Path(*rel.parts[1:]).with_suffix("")
            if (out_root / sub / "solution.json").is_file():
                continue
        jobs.append((rel.as_posix(), str(out_root), int(args.timeout), do_video, int(args.fps), str(args.size)))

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
                n_ok = sum(x["ok"] for x in results)
                n_pr = sum(x["princ_ok"] for x in results)
                n_mp4 = sum(x["mp4_bytes"] > 1000 for x in results)
                n_to = sum(x.get("error") == "TIMEOUT" for x in results)
                prog_path.write_text(
                    json.dumps({
                        "done": idx,
                        "total": len(jobs),
                        "ok": n_ok,
                        "princ_ok": n_pr,
                        "mp4": n_mp4,
                        "timeouts": n_to,
                        "elapsed_s": round(elapsed, 1),
                        "eta_s": round(eta_s, 1),
                        "last_world": r["world"],
                    }, indent=2) + "\n",
                    encoding="utf-8",
                )
            if idx % 50 == 0 or idx == len(jobs) or r["bad_princ"]:
                n_ok = sum(x["ok"] for x in results)
                n_mp4 = sum(x["mp4_bytes"] > 1000 for x in results)
                n_to = sum(x.get("error") == "TIMEOUT" for x in results)
                print(
                    f"  [{idx:4d}/{len(jobs)}] ok={n_ok} mp4={n_mp4} timeout={n_to} "
                    f"elapsed={time.perf_counter() - t0:.1f}s last={r['world']}",
                    flush=True,
                )

    results.sort(key=lambda x: x["world"])
    _write_index(out_root, results, time.perf_counter() - t0)
    print(f"Wrote {out_root / 'INDEX.json'} and {out_root / 'README.md'}", flush=True)

    if args.also_refresh_films:
        film_dirs = sorted(p.parent for p in (ROOT / "artifacts" / "films").rglob("00_source.scene"))
        print(f"Refreshing {len(film_dirs)} artifacts/films/ bundles (preserving cinema MP4s)...", flush=True)
        from simulation.api import exec_bundle

        world_by_stem = {wp.stem: wp for wp in all_scenes}
        refreshed = 0
        for fdir in film_dirs:
            match = world_by_stem.get(fdir.name)
            orig_file = str(match) if match else str(fdir / "00_source.scene")
            orig_folder = match.parent if match else fdir
            try:
                src = (fdir / "00_source.scene").read_text(encoding="utf-8")
                exec_bundle.solve_and_bundle(src, fdir, file=orig_file, folder=orig_folder, video=False, verbose=True)
                refreshed += 1
            except Exception as exc:  # noqa: BLE001
                print(f"  WARN film refresh failed {fdir}: {exc}", flush=True)
        print(f"Refreshed {refreshed}/{len(film_dirs)} artifacts/films/ bundles.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
