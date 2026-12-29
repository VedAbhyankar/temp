"""Render the showcase world of simulation/spacetime/black_hole_image.py as a film: frames in parallel, one exposure, mp4.

    python tools/numrel/render_black_hole.py OUTDIR [--spin 0.0] [--frames 240] [--width 640] [--height 360] [--workers 10]
                                             [--stills 0,60,120] [--only-stills]

Writes OUTDIR/frames/frame_NNNN.ppm, OUTDIR/film.mp4 (ffmpeg, H.264, 30 frames a second) and OUTDIR/log.txt.
"""

import argparse
import math
import os
import subprocess
import sys
import time
from array import array

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from simulation.spacetime.black_hole_image import World, blackbody_rgb, build, camera_start  # noqa: E402


def tone(raw, exposure, white=3.0):
    """Reinhard's extended operator on luminance (hue kept), then the sRGB transfer curve, to 8 bits."""
    out = bytearray(len(raw))
    for i in range(0, len(raw), 3):
        r, g, b = raw[i] * exposure, raw[i + 1] * exposure, raw[i + 2] * exposure
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if lum > 0:
            s = (1 + lum / (white * white)) / (1 + lum)
            r, g, b = r * s, g * s, b * s
        for k, v in enumerate((r, g, b)):
            v = min(1.0, max(0.0, v))
            v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
            out[i + k] = int(255 * v + 0.5)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--spin", type=float, default=0.0)
    ap.add_argument("--frames", type=int, default=300)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--supersample", type=int, default=2)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--stills", default="")
    ap.add_argument("--only-stills", action="store_true")
    args = ap.parse_args()
    world = World(spin=args.spin, frames=args.frames, width=args.width, height=args.height,
                  supersample=args.supersample)
    out = os.path.abspath(args.outdir)
    frames_dir = os.path.join(out, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    log = open(os.path.join(out, "log.txt"), "a")
    t0 = time.time()
    exe = build(world, os.path.join(out, "build"))
    cam = camera_start(world)
    log.write(f"world {world}\ncamera start {cam}\nbuilt in {time.time() - t0:.1f} s\n")
    log.flush()
    wanted = [int(x) for x in args.stills.split(",") if x] if args.only_stills else list(range(world.frames))
    procs = []
    if args.only_stills:
        for f in wanted:
            procs.append(subprocess.Popen([exe, str(world.width), str(world.height), str(world.supersample),
                                           str(world.fov), str(f), str(world.frames), str(f + 1), str(world.dtau),
                                           frames_dir] + [repr(v) for v in cam], stderr=log))
    else:
        for w in range(args.workers):
            procs.append(subprocess.Popen([exe, str(world.width), str(world.height), str(world.supersample),
                                           str(world.fov), str(w), str(args.workers), str(world.frames),
                                           str(world.dtau), frames_dir] + [repr(v) for v in cam], stderr=log))
    for p in procs:
        p.wait()
    # one exposure for the film: the hottest ring's own colour at luminance 0.55
    ref = blackbody_rgb(world.t_peak)
    exposure = 0.2 / (0.2126 * ref[0] + 0.7152 * ref[1] + 0.0722 * ref[2])
    for f in wanted:
        raw_path = os.path.join(frames_dir, f"frame_{f:04d}.raw")
        raw = array("f")
        with open(raw_path, "rb") as fh:
            raw.frombytes(fh.read())
        img = tone(raw, exposure)
        with open(os.path.join(frames_dir, f"frame_{f:04d}.ppm"), "wb") as fh:
            fh.write(f"P6 {world.width} {world.height} 255\n".encode() + bytes(img))
        os.remove(raw_path)
    if not args.only_stills:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i",
                        os.path.join(frames_dir, "frame_%04d.ppm"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "16", os.path.join(out, "film.mp4")], check=True)
    log.write(f"done in {time.time() - t0:.1f} s\n")


if __name__ == "__main__":
    main()
