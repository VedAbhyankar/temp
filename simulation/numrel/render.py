"""Pictures of the evolving spacetime, written by the standard library: slices as PNG (zlib), films by ffmpeg from
the PNG frames, waveforms and series as SVG. Dark marks on white. Reads the state; computes no physics beyond
sampling it.
"""

import ctypes
import math
import struct
import subprocess
import zlib
from pathlib import Path

# a light-to-dark sequential map (white, pale blue, blue, deep violet, near black), linear in each segment
STOPS = [(0.0, (255, 255, 255)), (0.25, (198, 219, 239)), (0.5, (66, 146, 198)), (0.75, (84, 39, 143)),
         (1.0, (20, 10, 30))]
# a diverging map for signed fields (blue, white, red)
DIVERGE = [(0.0, (33, 102, 172)), (0.5, (255, 255, 255)), (1.0, (178, 24, 43))]


def colour(t, stops=STOPS):
    t = min(1.0, max(0.0, t))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            u = (t - a) / (b - a) if b > a else 0.0
            return tuple(int(round(ca[k] + u * (cb[k] - ca[k]))) for k in range(3))
    return stops[-1][1]


def write_png(path, width, height, rgb):
    """rgb: bytes of width * height * 3."""
    raw = b"".join(b"\x00" + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    Path(path).write_bytes(png)


def sample(st, name, xs, ys, zs):
    """A variable at many points (C interpolation, reflected into the evolved region)."""
    v = st.var(name)
    n = len(xs)
    X = (ctypes.c_double * n)(*xs)
    Y = (ctypes.c_double * n)(*ys)
    Z = (ctypes.c_double * n)(*zs)
    out = (ctypes.c_double * n)()
    par = (ctypes.c_int * 3)(*[st._keep[3][3 * v + a] for a in range(3)])
    base = ctypes.cast(ctypes.addressof(st.U) + 8 * v * st.npt, ctypes.POINTER(ctypes.c_double))
    st.lib.nr_interp(base, ctypes.c_int(1), par, ctypes.c_long(n), X, Y, Z, out)
    return list(out)


def slice_png(st, path, name="alpha", half_width=6.0, pixels=480, plane="xz", lo=None, hi=None, signed=False,
              transform=None, marks=(), outlines=()):
    """The plane through the origin (xz: y = 0; xy: z = 0), half_width each way, as a PNG; marks are points drawn as
    small crosses, outlines lists of points drawn as dots (horizons)."""
    n = pixels
    xs, ys, zs = [], [], []
    for row in range(n):
        v = half_width * (1 - 2 * (row + 0.5) / n)
        for col in range(n):
            u = half_width * (2 * (col + 0.5) / n - 1)
            if plane == "xz":
                xs.append(u); ys.append(0.0); zs.append(v)
            else:
                xs.append(u); ys.append(v); zs.append(0.0)
    if st.axisymmetric and plane == "xz":
        vals = sample(st, name, [abs(x) for x in xs], ys, zs)
    else:
        vals = sample(st, name, xs, ys, zs)
    if transform:
        vals = [transform(x) for x in vals]
    lo = min(vals) if lo is None else lo
    hi = max(vals) if hi is None else hi
    span = hi - lo if hi > lo else 1.0
    stops = DIVERGE if signed else STOPS
    rgb = bytearray(n * n * 3)
    for i, val in enumerate(vals):
        c = colour((val - lo) / span, stops)
        rgb[3 * i:3 * i + 3] = bytes(c)

    def put(px, py, c):
        if 0 <= px < n and 0 <= py < n:
            k = 3 * (py * n + px)
            rgb[k:k + 3] = bytes(c)

    def to_px(p):
        a, b = (p[0], p[2]) if plane == "xz" else (p[0], p[1])
        return int((a / half_width + 1) * n / 2), int((1 - b / half_width) * n / 2)
    for p in marks:
        cx, cy = to_px(p)
        for d in range(-4, 5):
            put(cx + d, cy, (220, 30, 30)); put(cx, cy + d, (220, 30, 30))
    for line in outlines:
        for p in line:
            cx, cy = to_px(p)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    put(cx + dx, cy + dy, (0, 0, 0))
    write_png(path, n, n, bytes(rgb))
    return lo, hi


def film(frames_dir, out, fps=20):
    """frames_dir/frame_%05d.png into an H.264 film."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
                    str(Path(frames_dir) / "frame_%05d.png"), "-pix_fmt", "yuv420p", "-vf",
                    "pad=ceil(iw/2)*2:ceil(ih/2)*2", str(out)], check=True)


def series_svg(path, curves, xlabel, ylabel, title="", width=760, height=360):
    """curves: [(label, [(x, y)], colour)]; a plain SVG line chart with axes and ticks."""
    xs = [x for _, c, _ in curves for x, _ in c]
    ys = [y for _, c, _ in curves for _, y in c]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    if y1 == y0:
        y1 = y0 + 1
    pad = 0.06 * (y1 - y0)
    y0, y1 = y0 - pad, y1 + pad
    L, R, T, B = 70, 20, 30, 50
    W, H = width - L - R, height - T - B
    X = lambda x: L + (x - x0) / (x1 - x0) * W
    Y = lambda y: T + (1 - (y - y0) / (y1 - y0)) * H
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="sans-serif" '
           f'font-size="12"><rect width="100%" height="100%" fill="white"/>']
    out.append(f'<text x="{L}" y="18" font-size="14">{title}</text>')
    out.append(f'<line x1="{L}" y1="{T + H}" x2="{L + W}" y2="{T + H}" stroke="black"/>')
    out.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{T + H}" stroke="black"/>')
    for k in range(6):
        xv = x0 + k * (x1 - x0) / 5
        yv = y0 + k * (y1 - y0) / 5
        out.append(f'<text x="{X(xv):.1f}" y="{T + H + 18}" text-anchor="middle">{xv:.3g}</text>')
        out.append(f'<text x="{L - 6}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.3g}</text>')
    if y0 < 0 < y1:
        out.append(f'<line x1="{L}" y1="{Y(0):.1f}" x2="{L + W}" y2="{Y(0):.1f}" stroke="#bbb"/>')
    out.append(f'<text x="{L + W / 2}" y="{height - 10}" text-anchor="middle">{xlabel}</text>')
    out.append(f'<text x="16" y="{T + H / 2}" transform="rotate(-90 16 {T + H / 2})" text-anchor="middle">{ylabel}</text>')
    for k, (label, pts, col) in enumerate(curves):
        d = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in pts)
        out.append(f'<polyline fill="none" stroke="{col}" stroke-width="1.6" points="{d}"/>')
        out.append(f'<text x="{L + W - 8}" y="{T + 16 + 16 * k}" text-anchor="end" fill="{col}">{label}</text>')
    out.append("</svg>")
    Path(path).write_text("\n".join(out))
