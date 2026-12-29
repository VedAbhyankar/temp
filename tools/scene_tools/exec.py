"""`exec FILE [--out DIR] [--no-video] [--audio] [--fps N] [--size WxH]`: turnkey compile, solve, export, and render."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from simulation.api.exec_bundle import solve_and_bundle


def run(argv) -> int:
    parser = argparse.ArgumentParser(
        prog="world.py exec",
        description="Compile and execute a .scene file, writing solved answers, CSV, mandatory phase.svg, player.html, and MP4.",
    )
    parser.add_argument("file", metavar="FILE", help="Path to a .scene file")
    parser.add_argument("--out", metavar="DIR", default=None, help="Output directory (default: <stem>_out)")
    parser.add_argument("--no-video", action="store_true", help="Skip MP4 rendering (still writes player.html + phase.svg)")
    parser.add_argument("--audio", action="store_true", help="Mux physics-driven PCM audio into film.mp4")
    parser.add_argument("--fps", type=int, default=30, help="Video frame rate (default 30)")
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
    )
    if args.json:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    else:
        status = "SOLVED" if manifest["ok"] else "FAULT"
        print(f"{status} {path.name} -> {out_dir}")
        print(f"  solution.json   ({len(manifest['run'].get('answers') or [])} answers)")
        print(f"  trajectory.csv  ({manifest['trajectory_rows']} frames)")
        print(f"  phase.svg       ({manifest['phase_panels']} panels)")
        print(f"  player.html     (interactive Canvas player + WebM capture)")
        print(f"  video           ({manifest['video_status']})")
    return 0 if manifest["ok"] else 1
