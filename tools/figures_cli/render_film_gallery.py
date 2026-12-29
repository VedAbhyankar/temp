"""Batch-render flagship 60fps 1080p (and secondary 30fps 720p) films into gitignored artifacts/films/.

Usage:
    python3 tools/figures_cli/render_film_gallery.py --list
    python3 tools/figures_cli/render_film_gallery.py --only FLAGSHIP_KEPLER_ELLIPSE --audio
    python3 tools/figures_cli/render_film_gallery.py --flagship --audio
    python3 tools/figures_cli/render_film_gallery.py --all --audio --fps 30 --size 1280x720
"""

from __future__ import annotations

import argparse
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


def discover_films(flagship_only: bool = False) -> list[Path]:
    paths = sorted(FILMS_DIR.glob("*.scene"))
    if flagship_only:
        paths = [p for p in paths if p.stem.startswith("FLAGSHIP_")]
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch-render curated .scene films into artifacts/films/.")
    parser.add_argument("--list", action="store_true", help="List available film .scene programs and exit.")
    parser.add_argument("--only", nargs="+", help="Render only films matching these stems.")
    parser.add_argument("--flagship", action="store_true", help="Render all FLAGSHIP_*.scene programs.")
    parser.add_argument("--all", action="store_true", help="Render every .scene program in worlds/films/.")
    parser.add_argument("--audio", action="store_true", help="Synthesize PCM WAV soundtrack and mux into film.mp4.")
    parser.add_argument("--fps", type=int, default=None, help="Optional FPS override (e.g. 60 or 30).")
    parser.add_argument("--size", default=None, help="Optional WxH override (e.g. 1920x1080 or 1280x720).")
    parser.add_argument("--seconds", type=float, default=None, help="Optional total duration override.")
    args = parser.parse_args(argv)

    films = discover_films(flagship_only=args.flagship)
    if args.only:
        wanted = set(args.only)
        films = [p for p in discover_films(False) if p.stem in wanted or p.name in wanted]
    if args.list or (not args.only and not args.flagship and not args.all):
        for p in films:
            print(p.relative_to(ROOT).as_posix())
        return 0

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    failures = []
    for path in films:
        out_dir = OUT_ROOT / path.stem
        cmd = [str(path), "--out", str(out_dir)]
        if args.audio:
            cmd.append("--audio")
        if args.fps is not None:
            cmd += ["--fps", str(args.fps)]
        if args.size is not None:
            cmd += ["--size", args.size]
        if args.seconds is not None:
            cmd += ["--seconds", str(args.seconds)]
        print(f"=== Rendering {path.stem} -> {out_dir.relative_to(ROOT)} ===", flush=True)
        rc = render_cmd.run(cmd)
        if rc != 0:
            failures.append((path.stem, rc))
    if failures:
        print(f"Film gallery finished with {len(failures)} failure(s): {failures}", file=sys.stderr)
        return 1
    print(f"Rendered {len(films)} film(s) cleanly into {OUT_ROOT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
