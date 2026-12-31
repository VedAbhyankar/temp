"""`exec FILE [--out DIR] [--quiet] [--no-video] [--audio] [--fps N] [--duration SEC] [--size WxH]`: turnkey compile, solve, export, and render."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from simulation.api.exec_bundle import solve_and_bundle


def run(argv) -> int:
    parser = argparse.ArgumentParser(
        prog="world.py exec",
        description="Compile and execute a .scene file, writing all stage artifacts (00..08), CSV, video_input.json, mandatory phase.svg, player.html, and MP4.",
    )
    parser.add_argument("file", metavar="FILE", help="Path to a .scene file")
    parser.add_argument("--out", metavar="DIR", default=None, help="Output directory (default: <stem>_out)")
    parser.add_argument("--quiet", action="store_true", help="Skip 01..07 stage files (still writes solution, phase.svg, video_input.json)")
    parser.add_argument("--no-video", action="store_true", help="Skip MP4 rendering (still writes player.html + phase.svg)")
    parser.add_argument("--audio", action="store_true", help="Mux physics-driven PCM audio into film.mp4")
    parser.add_argument("--fps", type=int, default=30, help="Video frame rate (default 30)")
    parser.add_argument("--duration", type=float, default=None, help="Target video duration in seconds (overrides default 120-frame cap)")
    parser.add_argument("--size", default="1280x720", help="Video frame size WxH (default 1280x720)")
    parser.add_argument("--json", action="store_true", help="Print full JSON manifest")
    args = parser.parse_intermixed_args(argv)

    path = Path(args.file)
    if not path.is_file():
        print(f"exec: {args.file}: no such file.", file=sys.stderr)
        return 2
    out_dir = Path(args.out) if args.out else path.with_name(f"{path.stem}_out")
    manifest = solve_and_bundle(
        path.read_text(encoding="utf-8"),
        out_dir,
        file=str(path),
        folder=path.parent,
        video=not args.no_video,
        audio=args.audio,
        fps=args.fps,
        size=args.size,
        target_duration_s=args.duration,
        verbose=not args.quiet,
    )
    if args.json:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    else:
        status = "SOLVED" if manifest["ok"] else "FAULT"
        print(f"{status} {path.name} -> {out_dir}")
        print(f"  stages          (00_source.scene .. 08_solution.json, verbose={manifest['verbose']})")
        print(f"  08_solution     ({len(manifest['run'].get('answers') or [])} answers)")
        print(f"  phase.svg       ({manifest['phase_panels']} panels)")
        print(f"  trajectory.csv  ({manifest['trajectory_rows']} frames)")
        print("  video_input.json (exact player/video frame payload)")
        print("  player.html     (interactive Canvas player + stage inspector + WebM capture)")
        print(f"  video           ({manifest['video_status']})")
    return 0 if manifest["ok"] else 1
