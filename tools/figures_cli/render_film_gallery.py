"""Batch-render flagship 60fps 1080p (and secondary 30fps 720p) films into gitignored artifacts/films/.

Usage:
    python3 tools/figures_cli/render_film_gallery.py --list
    python3 tools/figures_cli/render_film_gallery.py --only FLAGSHIP_KEPLER_ELLIPSE --audio
    python3 tools/figures_cli/render_film_gallery.py --flagship --audio
    python3 tools/figures_cli/render_film_gallery.py --all --audio --fps 30 --size 1280x720
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from scene_tools import render as render_cmd  # noqa: E402

FILMS_DIR = ROOT / "worlds" / "films"
OUT_ROOT = ROOT / "artifacts" / "films"

# Only attach a soundtrack where acoustic / oscillatory sonification matches the physics.
AUDIO_APPROPRIATE_FILMS = frozenset({
    "FLAGSHIP_COUPLED_SPRINGS_BEATS",
    "FLAGSHIP_DAMPED_RESONANCE",
    "FLAGSHIP_LISSAJOUS_HARMONIC",
    "FLAGSHIP_NEWTON_CRADLE",
})


def discover_films(flagship_only: bool = False) -> list[Path]:
    paths = sorted(FILMS_DIR.glob("*.scene"))
    if flagship_only:
        paths = [p for p in paths if p.stem.startswith("FLAGSHIP_")]
    return paths


def _render_one(args_tuple: tuple[str, list[str], str]) -> tuple[str, int]:
    stem, cmd, mode = args_tuple
    print(f"=== Rendering {stem} ({mode}) -> artifacts/films/{stem} ===", flush=True)
    rc = render_cmd.run(cmd)
    return stem, rc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch-render curated .scene films into artifacts/films/.")
    parser.add_argument("--list", action="store_true", help="List available film .scene programs and exit.")
    parser.add_argument("--only", nargs="+", help="Render only films matching these stems.")
    parser.add_argument("--flagship", action="store_true", help="Render all FLAGSHIP_*.scene programs.")
    parser.add_argument("--all", action="store_true", help="Render every .scene program in worlds/films/.")
    parser.add_argument(
        "--audio",
        action="store_true",
        help="Attach synchronized WAV soundtrack for oscillatory/impact films only.",
    )
    parser.add_argument(
        "--force-audio",
        action="store_true",
        help="Attach synchronized WAV soundtrack to every selected film regardless of whitelist.",
    )
    parser.add_argument("--fps", type=int, default=None, help="Optional FPS override (e.g. 60 or 30).")
    parser.add_argument("--size", default=None, help="Optional WxH override (e.g. 1920x1080 or 1280x720).")
    parser.add_argument("--seconds", type=float, default=None, help="Optional total duration override.")
    parser.add_argument("--jobs", type=int, default=1, help="Number of films to render in parallel.")
    args = parser.parse_args(argv)

    films = discover_films(flagship_only=args.flagship)
    if args.only:
        wanted = set(args.only)
        films = [p for p in discover_films(False) if p.stem in wanted or p.name in wanted]
    if args.list or (not args.only and not args.flagship and not args.all):
        for p in films:
            tag = " [audio]" if p.stem in AUDIO_APPROPRIATE_FILMS else " [silent]"
            print(p.relative_to(ROOT).as_posix() + tag)
        return 0

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[str, list[str], str]] = []
    for path in films:
        out_dir = OUT_ROOT / path.stem
        cmd = [str(path), "--out", str(out_dir)]
        use_audio = args.force_audio or (args.audio and path.stem in AUDIO_APPROPRIATE_FILMS)
        if use_audio:
            cmd.append("--audio")
        if args.fps is not None:
            cmd += ["--fps", str(args.fps)]
        if args.size is not None:
            cmd += ["--size", args.size]
        if args.seconds is not None:
            cmd += ["--seconds", str(args.seconds)]
        jobs.append((path.stem, cmd, "audio" if use_audio else "silent"))

    failures = []
    workers = max(1, int(args.jobs))
    if workers == 1 or len(jobs) <= 1:
        for job in jobs:
            stem, rc = _render_one(job)
            if rc != 0:
                failures.append((stem, rc))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_render_one, job) for job in jobs]
            for fut in as_completed(futs):
                stem, rc = fut.result()
                if rc != 0:
                    failures.append((stem, rc))
    if failures:
        print(f"Film gallery finished with {len(failures)} failure(s): {failures}", file=sys.stderr)
        return 1
    print(f"Rendered {len(films)} film(s) cleanly into {OUT_ROOT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
