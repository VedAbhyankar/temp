"""Pure-Python 1280x720 @ 30 fps long-form multi-act cinema renderer.

Generates three complex, long-form (45 s to 60 s) HD engineering films directly
into `/Users/brokencryptex/Desktop/physics-engine/artifacts/films/` using 100%
Python standard library plus `ffmpeg` (and optional `clang`/`gcc` to run
emitted ISO C99 kernels from `simulation.language.codegen.pde_c_emitter` inside
temporary directories for dense high-resolution fluid snapshots):

  1. `LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD` (45 s, 1,350 frames)
     - Act I: 96x64 staggered MAC Smagorinsky LES Karman vortex shedding past
       a tilted NACA 0016 airfoil (emitted C99 snapshots, vorticity map, live
       KE / enstrophy / divergence traces).
     - Act II: 64x64 Ghia Re=100 lid-driven cavity spin-up (`t=0..12 s`) with
       live centerline `u(0.5, y) / U` converging onto 11 Ghia (1982) markers.
  2. `LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER` (45 s, 1,350 frames + AAC)
     - 4-act coupled elastic-plate + baffled-duct acoustic comparison:
       Open Duct -> Single Baffle -> Dual Baffle Labyrinth -> L-BFGS Optimized
       Lining, with wave diffraction heatmaps, dual virtual microphone
       oscilloscopes, real-time SPL bars, insertion-loss readout, arrival
       threshold marker (`t_arrival`), and synchronized 44.1 kHz AAC audio.
  3. `LONGFORM_FOUR_SCALES_FRONTIER_OPUS` (60 s, 1,800 frames)
     - 4 seamless acts with dark cinema chapter cards and dual live viewports:
       Act I: Lindblad 3D Bloch sphere + 2D GPE superfluid soliton
       Act II: 1+1D Dirac Klein-tunneling + 2D Maxwell-Drude photonic resonator
       Act III: 40-mass spring-to-PDE bridge (`L2` error) + 2D Gray-Scott Turing
       Act IV: 6-body gravitating swarm (`bend A5.3 3` -> `watch escape`)
               + 3+1 BSSN black-hole puncture collapse.

Imports only the Python standard library and `simulation/`.
"""

from __future__ import annotations

import argparse
import array
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable, Sequence

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from simulation.language.codegen import pde_c_emitter
from simulation.mixins.general_solvers import _BSSNSpacetimeAdapter
from simulation.observables import audio as audio_mod
from simulation.solvers import geometry
from simulation.solvers.acoustics import AcousticWave2D
from simulation.solvers.bridges import SpringWaveBridge
from simulation.solvers.dirac import DiracWave1D
from simulation.solvers.elasticity import ElasticSolid2D
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.solvers.lindblad import qubit_lindblad
from simulation.solvers.maxwell_fdtd import MaxwellFDTD2D
from simulation.solvers.quantum import GrossPitaevskii2D

W, H = 1280, 720
FPS = 30
DEFAULT_OUT_ROOT = Path("/Users/brokencryptex/Desktop/physics-engine/artifacts/films")

# Published Table I u-velocity along vertical centerline x = 0.5 at Re = 100
# (Ghia, Ghia & Shin, J. Comput. Phys. 48, 387-411, 1982).
# Repo note: simulation/datasets/cavity_ghia.py holds the minimum (-0.21090 at
# y = 0.4531); these 11 Table I points span the full centerline from 0 to 1.
GHIA_RE100_MARKERS: tuple[tuple[float, float], ...] = (
    (0.0000, 0.00000),
    (0.0625, -0.04192),
    (0.1016, -0.06434),
    (0.1719, -0.10150),
    (0.2813, -0.15662),
    (0.4531, -0.21090),
    (0.5000, -0.20581),
    (0.6172, -0.13641),
    (0.7344, 0.00332),
    (0.8516, 0.23151),
    (1.0000, 1.00000),
)

# Color palette (dark engineering observatory theme)
BG_DARK = (7, 11, 20)
HEADER_BG = (13, 20, 34)
CARD_BG = (12, 18, 32)
CARD_HDR = (19, 29, 48)
BORDER = (42, 60, 92)
BORDER_HI = (78, 112, 158)
INK = (240, 246, 254)
MUTED = (150, 168, 194)
CYAN = (56, 189, 248)
GREEN = (52, 211, 153)
AMBER = (251, 191, 36)
CORAL = (251, 113, 133)
VIOLET = (167, 139, 250)
WHITE = (248, 250, 252)

_ASINH_5 = math.asinh(5.0)
_INV_ASINH_5 = 1.0 / _ASINH_5

# Extended crisp 5x7 bitmap font (pure stdlib, zero external font deps)
_FONT: dict[str, tuple[str, ...]] = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


# ---------------------------------------------------------------------------
# Color lookup tables
# ---------------------------------------------------------------------------


def _eval_stops(
    stops: Sequence[tuple[float, tuple[int, int, int]]], t: float
) -> tuple[int, int, int]:
    x = max(0.0, min(1.0, t))
    for k in range(len(stops) - 1):
        t0, c0 = stops[k]
        t1, c1 = stops[k + 1]
        if x <= t1:
            u = (x - t0) / max(1e-9, t1 - t0)
            return (
                int(c0[0] + u * (c1[0] - c0[0])),
                int(c0[1] + u * (c1[1] - c0[1])),
                int(c0[2] + u * (c1[2] - c0[2])),
            )
    return stops[-1][1]


def _build_lut_div(size: int = 512) -> bytes:
    """High-contrast diverging ramp: cyan (-) -> dark slate (0) -> amber (+)."""
    out = bytearray(size * 3)
    neg = (
        (0.00, (10, 16, 30)),
        (0.32, (20, 92, 212)),
        (0.68, (14, 202, 242)),
        (1.00, (224, 250, 255)),
    )
    pos = (
        (0.00, (10, 16, 30)),
        (0.32, (204, 68, 22)),
        (0.68, (250, 174, 24)),
        (1.00, (255, 250, 214)),
    )
    for i in range(size):
        x = (2.0 * i) / max(1, size - 1) - 1.0
        rgb = _eval_stops(pos, x) if x >= 0.0 else _eval_stops(neg, -x)
        ax = abs(x)
        if ax > 0.14 and abs((ax * 6.0) - round(ax * 6.0)) < 0.030:
            rgb = (min(255, rgb[0] + 22), min(255, rgb[1] + 22), min(255, rgb[2] + 22))
        out[3 * i : 3 * i + 3] = bytes(rgb)
    return bytes(out)


def _build_lut_therm(size: int = 512) -> bytes:
    """Perceptual thermal ramp: navy -> cobalt -> cyan -> amber -> pale gold."""
    stops = (
        (0.00, (10, 15, 32)),
        (0.28, (29, 78, 216)),
        (0.54, (6, 182, 212)),
        (0.80, (245, 158, 11)),
        (1.00, (254, 243, 158)),
    )
    out = bytearray(size * 3)
    for i in range(size):
        t = (i / max(1, size - 1)) ** 0.76
        rgb = _eval_stops(stops, t)
        if t > 0.08 and abs((t * 8.0) - round(t * 8.0)) < 0.028:
            rgb = (min(255, rgb[0] + 20), min(255, rgb[1] + 20), min(255, rgb[2] + 20))
        out[3 * i : 3 * i + 3] = bytes(rgb)
    return bytes(out)


def _build_lut_bio(size: int = 512) -> bytes:
    """Reaction-diffusion Turing ramp: obsidian -> indigo -> teal -> neon mint -> ivory."""
    stops = (
        (0.00, (9, 13, 26)),
        (0.25, (49, 46, 129)),
        (0.52, (13, 148, 136)),
        (0.78, (74, 222, 128)),
        (1.00, (240, 253, 244)),
    )
    out = bytearray(size * 3)
    for i in range(size):
        t = i / max(1, size - 1)
        out[3 * i : 3 * i + 3] = bytes(_eval_stops(stops, t))
    return bytes(out)


LUT_DIV = _build_lut_div(512)
LUT_THERM = _build_lut_therm(512)
LUT_BIO = _build_lut_bio(512)


# ---------------------------------------------------------------------------
# Pure-Python RGB24 raster primitives
# ---------------------------------------------------------------------------


def _set_px(buf: bytearray, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        buf[idx] = rgb[0]
        buf[idx + 1] = rgb[1]
        buf[idx + 2] = rgb[2]


def _fill_rect(
    buf: bytearray, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]
) -> None:
    xa, xb = max(0, x0), min(W, x1)
    ya, yb = max(0, y0), min(H, y1)
    if xa >= xb or ya >= yb:
        return
    row_bytes = bytes(rgb) * (xb - xa)
    n_bytes = len(row_bytes)
    for y in range(ya, yb):
        s = (y * W + xa) * 3
        buf[s : s + n_bytes] = row_bytes


def _blend_rect(
    buf: bytearray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgb: tuple[int, int, int],
    alpha: float,
) -> None:
    xa, xb = max(0, x0), min(W, x1)
    ya, yb = max(0, y0), min(H, y1)
    a = max(0.0, min(1.0, alpha))
    ia = 1.0 - a
    r, g, b = rgb[0] * a, rgb[1] * a, rgb[2] * a
    for y in range(ya, yb):
        row = y * W * 3
        for x in range(xa, xb):
            p = row + x * 3
            buf[p] = int(buf[p] * ia + r)
            buf[p + 1] = int(buf[p + 1] * ia + g)
            buf[p + 2] = int(buf[p + 2] * ia + b)


def _draw_rect_border(
    buf: bytearray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgb: tuple[int, int, int],
    thick: int = 1,
) -> None:
    _fill_rect(buf, x0, y0, x1, y0 + thick, rgb)
    _fill_rect(buf, x0, y1 - thick, x1, y1, rgb)
    _fill_rect(buf, x0, y0, x0 + thick, y1, rgb)
    _fill_rect(buf, x1 - thick, y0, x1, y1, rgb)


def _draw_line(
    buf: bytearray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgb: tuple[int, int, int],
    thick: int = 1,
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if thick <= 1:
            _set_px(buf, x0, y0, rgb)
        else:
            _fill_rect(buf, x0, y0, x0 + thick, y0 + thick, rgb)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _draw_circle_ring(
    buf: bytearray,
    cx: int,
    cy: int,
    r: int,
    rgb: tuple[int, int, int],
    thick: int = 2,
) -> None:
    r_in2 = max(0, r - thick) ** 2
    r_out2 = r * r
    for dy in range(-r, r + 1):
        py = cy + dy
        if not (0 <= py < H):
            continue
        dy2 = dy * dy
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy2
            if r_in2 <= d2 <= r_out2:
                _set_px(buf, cx + dx, py, rgb)


def _fill_circle(
    buf: bytearray, cx: int, cy: int, r: int, rgb: tuple[int, int, int]
) -> None:
    r2 = r * r
    for dy in range(-r, r + 1):
        py = cy + dy
        if not (0 <= py < H):
            continue
        dx_max = int(math.sqrt(max(0.0, r2 - dy * dy)))
        _fill_rect(buf, cx - dx_max, py, cx + dx_max + 1, py + 1, rgb)


def _draw_text(
    buf: bytearray,
    x: int,
    y: int,
    text: str,
    rgb: tuple[int, int, int],
    scale: int = 1,
    max_w: int = 0,
) -> None:
    sc = max(1, int(scale))
    adv = 6 * sc
    s = str(text).upper()
    if max_w > 0:
        max_chars = max(0, max_w // adv)
        s = s[:max_chars]
    cur_x = x
    for ch in s:
        glyph = _FONT.get(ch, _FONT[" "])
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    _fill_rect(
                        buf,
                        cur_x + rx * sc,
                        y + ry * sc,
                        cur_x + (rx + 1) * sc,
                        y + (ry + 1) * sc,
                        rgb,
                    )
        cur_x += adv


def _draw_text_center(
    buf: bytearray,
    cx: int,
    y: int,
    text: str,
    rgb: tuple[int, int, int],
    scale: int = 1,
    max_w: int = 0,
) -> None:
    sc = max(1, int(scale))
    s = str(text).upper()
    if max_w > 0:
        s = s[: max(0, max_w // (6 * sc))]
    tw = len(s) * 6 * sc - sc
    _draw_text(buf, cx - tw // 2, y, s, rgb, scale=sc)


def _draw_card(
    buf: bytearray, x0: int, y0: int, x1: int, y1: int, title: str, accent: tuple[int, int, int] = CYAN
) -> None:
    _fill_rect(buf, x0, y0, x1, y1, CARD_BG)
    _draw_rect_border(buf, x0, y0, x1, y1, BORDER, thick=1)
    _fill_rect(buf, x0 + 1, y0 + 1, x1 - 1, y0 + 26, CARD_HDR)
    _fill_rect(buf, x0 + 1, y0 + 1, x0 + 4, y0 + 26, accent)
    _draw_text(buf, x0 + 12, y0 + 9, title, INK, scale=1, max_w=(x1 - x0 - 20))


def _draw_header_and_footer(
    buf: bytearray,
    title: str,
    subtitle: str,
    clock_str: str,
    frac: float,
    act_tag: str,
    accent: tuple[int, int, int] = CYAN,
) -> None:
    _fill_rect(buf, 0, 0, W, 56, HEADER_BG)
    _fill_rect(buf, 0, 56, W, 58, BORDER_HI)
    _fill_rect(buf, 0, 0, 6, 56, accent)
    _draw_text(buf, 22, 11, title, INK, scale=2, max_w=900)
    _draw_text(buf, 22, 36, subtitle, accent, scale=1, max_w=900)
    ct = clock_str.upper()
    _draw_text(buf, W - 24 - len(ct) * 12, 16, ct, WHITE, scale=2)
    # Footer progress bar
    _fill_rect(buf, 0, H - 30, W, H, HEADER_BG)
    _fill_rect(buf, 0, H - 30, W, H - 29, BORDER)
    _draw_text(buf, 22, H - 20, act_tag, MUTED, scale=1, max_w=640)
    bx0, bx1 = 680, W - 24
    _fill_rect(buf, bx0, H - 19, bx1, H - 11, (22, 32, 50))
    _draw_rect_border(buf, bx0, H - 19, bx1, H - 11, BORDER, thick=1)
    fw = int((bx1 - bx0 - 2) * max(0.0, min(1.0, frac)))
    _fill_rect(buf, bx0 + 1, H - 18, bx0 + 1 + fw, H - 12, accent)


def _draw_colorbar(
    buf: bytearray, x0: int, y0: int, bw: int, bh: int, lut: bytes
) -> None:
    n_lut = len(lut) // 3 - 1
    for r in range(bh):
        li = max(0, min(n_lut, int(round((1.0 - r / max(1, bh - 1)) * n_lut)))) * 3
        _fill_rect(buf, x0, y0 + r, x0 + bw, y0 + r + 1, (lut[li], lut[li + 1], lut[li + 2]))
    _draw_rect_border(buf, x0, y0, x0 + bw, y0 + bh, BORDER_HI, thick=1)


def _precompute_field_maps(
    nx: int, ny: int, vw: int, vh: int, step: int = 2
) -> tuple[int, int, list[tuple[int, int, float]], list[tuple[int, int, float]]]:
    gw = max(1, vw // step)
    gh = max(1, vh // step)
    x_map = []
    for gx in range(gw):
        fx = ((gx + 0.5) / gw) * (nx - 1)
        i0 = max(0, min(nx - 1, int(fx)))
        i1 = min(nx - 1, i0 + 1)
        x_map.append((i0, i1, fx - i0))
    y_map = []
    for gy in range(gh):
        fy = (1.0 - (gy + 0.5) / gh) * (ny - 1)
        j0 = max(0, min(ny - 1, int(fy)))
        j1 = min(ny - 1, j0 + 1)
        y_map.append((j0, j1, fy - j0))
    return gw, gh, x_map, y_map


def _raster_solid_overlay(
    solid: Sequence[int], nx: int, ny: int, vw: int, vh: int
) -> tuple[list[list[tuple[int, int, bytes]]], bytearray]:
    """Return (row_spans[py] -> [(x0, x1, rgb_slice), ...], rgb_buf) for fast CAD solid blitting."""
    flag = bytearray(vw * vh)
    for py in range(vh):
        jn = max(0, min(ny - 1, int((1.0 - (py + 0.5) / vh) * ny)))
        row = py * vw
        for px in range(vw):
            in_ = max(0, min(nx - 1, int(((px + 0.5) / vw) * nx)))
            if solid[jn * nx + in_]:
                flag[row + px] = 1
    rgb_buf = bytearray(vw * vh * 3)
    row_spans: list[list[tuple[int, int, bytes]]] = []
    for py in range(vh):
        row = py * vw
        spans: list[tuple[int, int, bytes]] = []
        px = 0
        while px < vw:
            if not flag[row + px]:
                px += 1
                continue
            x0 = px
            while px < vw and flag[row + px]:
                is_edge = (
                    px < 2
                    or px >= vw - 2
                    or py < 2
                    or py >= vh - 2
                    or not flag[row + px - 1]
                    or not flag[row + px + 1]
                    or not flag[row + px - vw]
                    or not flag[row + px + vw]
                    or not flag[row + px - 2]
                    or not flag[row + px + 2]
                )
                if is_edge:
                    c = (218, 228, 244)
                elif ((px + py) % 12) < 2:
                    c = (68, 84, 110)
                else:
                    c = (38, 49, 68)
                off = (row + px) * 3
                rgb_buf[off] = c[0]
                rgb_buf[off + 1] = c[1]
                rgb_buf[off + 2] = c[2]
                px += 1
            x1 = px
            spans.append((x0, x1, bytes(rgb_buf[(row + x0) * 3 : (row + x1) * 3])))
        row_spans.append(spans)
    return row_spans, rgb_buf


def _blit_field_2d(
    buf: bytearray,
    vx: int,
    vy: int,
    vw: int,
    vh: int,
    nx: int,
    ny: int,
    f0: Sequence[float],
    f1: Sequence[float],
    alpha: float,
    dscale: float,
    lut: bytes,
    diverging: bool,
    fmap: tuple[int, int, list[tuple[int, int, float]], list[tuple[int, int, float]]],
    step: int = 2,
    solid_spans: list[list[tuple[int, int, bytes]]] | None = None,
    solid_rgb: bytearray | None = None,
) -> None:
    _ = solid_rgb
    gw, gh, x_map, y_map = fmap
    inv_ds = 1.0 / max(1e-12, dscale)
    one_a = 1.0 - alpha
    row_buf = bytearray(vw * 3)
    row_len = vw * 3
    asinh_fn = math.asinh
    inv_a5 = _INV_ASINH_5
    for gy in range(gh):
        j0, j1, ty = y_map[gy]
        one_ty = 1.0 - ty
        r0, r1 = j0 * nx, j1 * nx
        if alpha == 0.0:
            if diverging:
                for gx in range(gw):
                    ix0, ix1, tx = x_map[gx]
                    one_tx = 1.0 - tx
                    val = (f0[r0 + ix0] * one_tx + f0[r0 + ix1] * tx) * one_ty + (
                        f0[r1 + ix0] * one_tx + f0[r1 + ix1] * tx
                    ) * ty
                    nv = asinh_fn(5.0 * val * inv_ds) * inv_a5
                    li = int((nv * 0.5 + 0.5) * 511.0)
                    if li < 0:
                        li = 0
                    elif li > 511:
                        li = 511
                    li *= 3
                    b0, b1, b2 = lut[li], lut[li + 1], lut[li + 2]
                    dx0 = gx * step * 3
                    for s in range(step):
                        p = dx0 + s * 3
                        if p + 2 < row_len:
                            row_buf[p] = b0
                            row_buf[p + 1] = b1
                            row_buf[p + 2] = b2
            else:
                for gx in range(gw):
                    ix0, ix1, tx = x_map[gx]
                    one_tx = 1.0 - tx
                    val = (f0[r0 + ix0] * one_tx + f0[r0 + ix1] * tx) * one_ty + (
                        f0[r1 + ix0] * one_tx + f0[r1 + ix1] * tx
                    ) * ty
                    li = int((val * inv_ds) * 511.0)
                    if li < 0:
                        li = 0
                    elif li > 511:
                        li = 511
                    li *= 3
                    b0, b1, b2 = lut[li], lut[li + 1], lut[li + 2]
                    dx0 = gx * step * 3
                    for s in range(step):
                        p = dx0 + s * 3
                        if p + 2 < row_len:
                            row_buf[p] = b0
                            row_buf[p + 1] = b1
                            row_buf[p + 2] = b2
        else:
            for gx in range(gw):
                ix0, ix1, tx = x_map[gx]
                one_tx = 1.0 - tx
                c00 = f0[r0 + ix0] * one_a + f1[r0 + ix0] * alpha
                c10 = f0[r0 + ix1] * one_a + f1[r0 + ix1] * alpha
                c01 = f0[r1 + ix0] * one_a + f1[r1 + ix0] * alpha
                c11 = f0[r1 + ix1] * one_a + f1[r1 + ix1] * alpha
                val = (c00 * one_tx + c10 * tx) * one_ty + (c01 * one_tx + c11 * tx) * ty
                if diverging:
                    nv = asinh_fn(5.0 * val * inv_ds) * inv_a5
                    li = int((nv * 0.5 + 0.5) * 511.0)
                else:
                    li = int((val * inv_ds) * 511.0)
                if li < 0:
                    li = 0
                elif li > 511:
                    li = 511
                li *= 3
                b0, b1, b2 = lut[li], lut[li + 1], lut[li + 2]
                dx0 = gx * step * 3
                for s in range(step):
                    p = dx0 + s * 3
                    if p + 2 < row_len:
                        row_buf[p] = b0
                        row_buf[p + 1] = b1
                        row_buf[p + 2] = b2
        for sr in range(step):
            py_v = gy * step + sr
            if py_v >= vh:
                break
            dst = ((vy + py_v) * W + vx) * 3
            buf[dst : dst + row_len] = row_buf
            if solid_spans is not None:
                for x0, x1, seg in solid_spans[py_v]:
                    s_off = dst + x0 * 3
                    buf[s_off : s_off + len(seg)] = seg


def _draw_trace_plot(
    buf: bytearray,
    x0: int,
    y0: int,
    pw: int,
    ph: int,
    series: Sequence[tuple[Sequence[float], tuple[int, int, int]]],
    frac: float,
    *,
    y_min: float | None = None,
    y_max: float | None = None,
    marker_frac: float | None = None,
    marker_color: tuple[int, int, int] = CORAL,
    zero_line: bool = False,
) -> None:
    _fill_rect(buf, x0, y0, x0 + pw, y0 + ph, (8, 12, 22))
    for g in range(1, 4):
        gy = y0 + (ph * g) // 4
        _fill_rect(buf, x0, gy, x0 + pw, gy + 1, (22, 32, 50))
    for g in range(1, 5):
        gx = x0 + (pw * g) // 5
        _fill_rect(buf, x0 + gx - x0, y0, x0 + gx - x0 + 1, y0 + ph, (22, 32, 50))
    all_v = [float(v) for vals, _ in series for v in vals]
    lo = y_min if y_min is not None else (min(all_v) if all_v else 0.0)
    hi = y_max if y_max is not None else (max(all_v) if all_v else 1.0)
    span = max(1e-12, hi - lo)
    if zero_line and lo < 0.0 < hi:
        zy = y0 + ph - 1 - int(((0.0 - lo) / span) * (ph - 2))
        _fill_rect(buf, x0, zy, x0 + pw, zy + 1, (54, 72, 102))
    if marker_frac is not None and 0.0 <= marker_frac <= 1.0:
        mx = x0 + int(marker_frac * (pw - 1))
        _fill_rect(buf, mx, y0, mx + 2, y0 + ph, marker_color)
    for vals, col in series:
        n = len(vals)
        if n < 2:
            continue
        prev = None
        stride = max(1, n // max(1, pw))
        for i in range(0, n, stride):
            px = x0 + int((i / max(1, n - 1)) * (pw - 1))
            nv = max(0.0, min(1.0, (float(vals[i]) - lo) / span))
            py = y0 + ph - 4 - int(nv * (ph - 8))
            if prev is not None:
                _draw_line(buf, prev[0], prev[1], px, py, col, thick=1)
            prev = (px, py)
        # Ensure final point is drawn
        nv = max(0.0, min(1.0, (float(vals[-1]) - lo) / span))
        py = y0 + ph - 4 - int(nv * (ph - 8))
        if prev is not None:
            _draw_line(buf, prev[0], prev[1], x0 + pw - 1, py, col, thick=1)
    phx = x0 + int(max(0.0, min(1.0, frac)) * (pw - 1))
    _fill_rect(buf, phx, y0, phx + 2, y0 + ph, WHITE)
    _draw_rect_border(buf, x0, y0, x0 + pw, y0 + ph, BORDER, thick=1)


def _apply_chapter_banner(
    buf: bytearray,
    local_t: float,
    act_num: str,
    act_title: str,
    act_sub: str,
    accent: tuple[int, int, int],
    hold_s: float = 1.6,
) -> None:
    """Brief crisp animated cinema chapter overlay at start of an act (never dead black)."""
    if local_t >= hold_s:
        return
    if local_t < 0.25:
        alpha = (local_t / 0.25) * 0.78
    elif local_t > hold_s - 0.50:
        alpha = ((hold_s - local_t) / 0.50) * 0.78
    else:
        alpha = 0.78
    _blend_rect(buf, 0, 250, W, 466, (6, 10, 20), alpha)
    if alpha > 0.20:
        _fill_rect(buf, 220, 266, W - 220, 269, accent)
        _fill_rect(buf, 220, 447, W - 220, 450, accent)
        _draw_text_center(buf, W // 2, 294, act_num, accent, scale=2, max_w=780)
        _draw_text_center(buf, W // 2, 344, act_title, WHITE, scale=3, max_w=920)
        _draw_text_center(buf, W // 2, 404, act_sub, MUTED, scale=1, max_w=900)


def _percentile_scale(frames: Sequence[Sequence[float]], solid: Sequence[int] | None = None, pct: float = 0.992) -> float:
    mags: list[float] = []
    for fr in frames[1:] if len(frames) >= 4 else frames:
        step = max(1, len(fr) // 320)
        for idx in range(0, len(fr), step):
            if solid and idx < len(solid) and solid[idx]:
                continue
            v = abs(float(fr[idx]))
            if v > 0.0:
                mags.append(v)
    if not mags:
        return 1.0
    mags.sort()
    return max(1e-9, mags[min(len(mags) - 1, int(pct * len(mags)))])


def _interp_frame(frames: Sequence[Sequence[float]], frac: float) -> tuple[Sequence[float], Sequence[float], float]:
    n = len(frames)
    if n <= 1:
        return frames[0], frames[0], 0.0
    pos = max(0.0, min(1.0, frac)) * (n - 1)
    i0 = int(pos)
    i1 = min(n - 1, i0 + 1)
    return frames[i0], frames[i1], pos - i0


def _open_ffmpeg_writer(out_mp4: Path, *, wav_path: Path | None = None) -> subprocess.Popen[bytes]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
    ]
    has_audio = wav_path is not None and wav_path.is_file() and wav_path.stat().st_size > 44
    if has_audio:
        cmd.extend(["-i", str(wav_path)])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p"])
    if has_audio:
        cmd.extend(["-af", "apad", "-c:a", "aac", "-b:a", "128k", "-shortest"])
    cmd.extend(["-movflags", "+faststart", str(out_mp4)])
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def _close_ffmpeg_writer(proc: subprocess.Popen[bytes], out_mp4: Path, expected_frames: int) -> None:
    assert proc.stdin is not None
    proc.stdin.close()
    proc.stdin = None
    _out, err = proc.communicate(timeout=max(180, expected_frames // 2))
    if proc.returncode != 0 or not out_mp4.is_file() or out_mp4.stat().st_size < 4096:
        tail = (err.decode("utf-8", errors="replace") if err else "").strip().splitlines()
        raise RuntimeError(f"ffmpeg failed for {out_mp4.name}: {tail[-1] if tail else proc.returncode}")


# ---------------------------------------------------------------------------
# PESF binary snapshot reader for emitted ISO C99 fluid kernels
# ---------------------------------------------------------------------------


def _read_pesf(path: Path) -> tuple[int, int, list[int] | None, list[float], list[list[float]]]:
    data = path.read_bytes()
    magic = data[:4]
    if magic != b"PESF":
        raise RuntimeError(f"Unexpected snapshot magic: {magic!r}")
    nx, ny, nframes, has_solid = struct.unpack_from("<4i", data, 4)
    off = 20
    n = nx * ny
    solid: list[int] | None = None
    if has_solid:
        solid = list(data[off : off + n])
        off += n
    times: list[float] = []
    frames: list[list[float]] = []
    rec_bytes = 8 + 8 * n
    for _ in range(nframes):
        if off + rec_bytes > len(data):
            break
        t_val = struct.unpack_from("<d", data, off)[0]
        off += 8
        arr = list(struct.unpack_from(f"<{n}d", data, off))
        off += 8 * n
        times.append(float(t_val))
        frames.append(arr)
    return nx, ny, solid, times, frames


def _run_fluid_c99_kernel(
    solver: FluidProjection2D,
    name: str,
    dt: float,
    stop_t: float,
    stride: int,
    *,
    capture_ghia_history: bool = False,
) -> dict[str, Any]:
    """Emit ISO C99 from `pde_c_emitter`, compile to temp dir, and run for dense snapshots."""
    cc = shutil.which("clang") or shutil.which("gcc")
    if not cc:
        raise RuntimeError("No C compiler (clang/gcc) found for high-res CFD kernel")

    class _Adapter:
        def __init__(self) -> None:
            self.name = name
            self.solver = solver

    em = pde_c_emitter._emit_fluid_c(_Adapter(), dt, stop_t)
    code = em.source_code
    # Inject per-snapshot telemetry logging (KE, enstrophy, max_div, and optional centerline u)
    old_snap = """    if (sf && (step % stride == 0 || step == STEPS)) {
      compute_vorticity(uf, vf, uc, vc, w);
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(w, sizeof(double), NCELLS, sf);
      nframes += 1;
    }"""
    extra_u = ""
    if capture_ghia_history:
        extra_u = """
      printf("UC ");
      for (int jj = 0; jj < NY; ++jj) {
        printf("%.6f ", uf[jj * U_STRIDE + NX / 2]);
      }
      printf("\\n");"""
    new_snap = f"""    if (sf && (step % stride == 0 || step == STEPS)) {{
      compute_vorticity(uf, vf, uc, vc, w);
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(w, sizeof(double), NCELLS, sf);
      nframes += 1;
      double _usq = 0.0, _vsq = 0.0, _en = 0.0, _mdiv = 0.0;
      for (int _k = 0; _k < NU_LEN; ++_k) _usq += uf[_k] * uf[_k];
      for (int _k = 0; _k < NV_LEN; ++_k) _vsq += vf[_k] * vf[_k];
      for (int _k = 0; _k < NCELLS; ++_k) _en += 0.5 * w[_k] * w[_k];
      for (int _j = 1; _j < NY - 1; ++_j) {{
        for (int _i = 1; _i < NX - 1; ++_i) {{
          if (HAS_SOLID && SOLID[_j * NX + _i]) continue;
          double _dv;
          if (IS_PERIODIC) {{
            _dv = fabs((uf[_j * NX + ((_i + 1) % NX)] - uf[_j * NX + _i]) / DX + (vf[((_j + 1) % NY) * NX + _i] - vf[_j * NX + _i]) / DY);
          }} else {{
            _dv = fabs((uf[_j * U_STRIDE + _i + 1] - uf[_j * U_STRIDE + _i]) / DX + (vf[(_j + 1) * NX + _i] - vf[_j * NX + _i]) / DY);
          }}
          if (_dv > _mdiv) _mdiv = _dv;
        }}
      }}
      printf("SNAP t=%.6f ke=%.8f enst=%.8f div=%.4e\\n", t, 0.5 * RHO * DX * DY * (_usq + _vsq), _en * DX * DY, _mdiv);{extra_u}
    }}"""
    assert old_snap in code, "Unexpected fluid C99 template in pde_c_emitter"
    code = code.replace(old_snap, new_snap, 1)

    with tempfile.TemporaryDirectory(prefix="pe_longform_cfd_") as td:
        c_path = Path(td) / f"{name}.c"
        bin_path = Path(td) / name
        snap_path = Path(td) / "snaps.pesf"
        c_path.write_text(code, encoding="utf-8")
        subprocess.run([cc, "-O3", str(c_path), "-lm", "-o", str(bin_path)], check=True)
        cmd = [str(bin_path), "--snapshots", str(snap_path), "--stride", str(stride)]
        if capture_ghia_history:
            cmd.append("--ghia")
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        nx, ny, solid, times, frames = _read_pesf(snap_path)

    ke_hist: list[float] = []
    en_hist: list[float] = []
    div_hist: list[float] = []
    uc_hist: list[list[float]] = []
    ghia_u_final: list[tuple[float, float]] = []
    ghia_summary: dict[str, float] = {}
    for ln in res.stdout.splitlines():
        if ln.startswith("SNAP "):
            kv = dict(tok.split("=", 1) for tok in ln.split()[1:])
            ke_hist.append(float(kv["ke"]))
            en_hist.append(float(kv["enst"]))
            div_hist.append(float(kv["div"]))
        elif ln.startswith("UC "):
            uc_hist.append([float(x) for x in ln.split()[1:]])
        elif ln.startswith("GHIA_U "):
            kv = dict(tok.split("=", 1) for tok in ln.split()[1:])
            ghia_u_final.append((float(kv["y"]), float(kv["u"])))
        elif ln.startswith("GHIA_SUMMARY "):
            kv = dict(tok.split("=", 1) for tok in ln.split()[1:])
            ghia_summary = {k: float(v) for k, v in kv.items()}
    return {
        "nx": nx,
        "ny": ny,
        "solid": solid,
        "times": times,
        "frames": frames,
        "ke": ke_hist,
        "enstrophy": en_hist,
        "div": div_hist,
        "uc_hist": uc_hist,
        "ghia_u_final": ghia_u_final,
        "ghia_summary": ghia_summary,
    }


# ---------------------------------------------------------------------------
# Film 1: LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD (45 s, 1,350 frames)
# ---------------------------------------------------------------------------


def render_film1_cfd(out_root: Path) -> dict[str, Any]:
    t_start = time.perf_counter()
    film_dir = out_root / "LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD"
    out_mp4 = film_dir / "film.mp4"
    print("[Film 1] Solving Act I: 96x64 staggered MAC Smagorinsky LES Karman airfoil...")
    nx1, ny1 = 96, 64
    lx1, ly1 = 1.5, 1.0
    u_in = 1.5
    nu1 = 0.00045
    karman = FluidProjection2D(
        nx1,
        ny1,
        Lx=lx1,
        Ly=ly1,
        nu=nu1,
        rho=1.0,
        boundary="channel",
        lid_velocity=u_in,
        u=[u_in] * (nx1 * ny1),
        v=[0.0] * (nx1 * ny1),
        smagorinsky_cs=0.14,
        poisson_tol=1e-7,
        max_cg_iter=300,
    )
    # Tilted NACA 0016 airfoil (chord 0.30 m, 16% thickness, 22 deg AoA)
    karman.apply_sdf(geometry.parse_sdf_spec("airfoil 0.34 0.50 0.30 0.16 22.0"))
    # Run 2.6 s with dt=0.0025 s (1040 steps), saving every 10 steps -> ~105 dense frames
    act1 = _run_fluid_c99_kernel(karman, "WindTunnelLES", 0.0025, 2.6, 10)
    print(
        f"  Act I done: {len(act1['frames'])} snapshots, t_end={act1['times'][-1]:.2f} s, "
        f"KE_end={act1['ke'][-1]:.4f}, enst_end={act1['enstrophy'][-1]:.2f}"
    )

    print("[Film 1] Solving Act II: 64x64 Ghia Re=100 lid-driven cavity (t=0..12 s)...")
    cavity = FluidProjection2D.lid_cavity(64, 64, L=1.0, nu=0.01, u_lid=1.0)
    cavity.poisson_tol = 1e-9
    cavity.max_cg_iter = 600
    # 12 s with dt=0.005 s (2400 steps), saving every 25 steps -> ~97 dense frames
    act2 = _run_fluid_c99_kernel(cavity, "GhiaCavity64", 0.005, 12.0, 25, capture_ghia_history=True)
    # Prepend t=0 resting profile so spin-up animation starts cleanly at u=0
    uc_frames = [[0.0] * 64] + act2["uc_hist"]
    ghia_ys = [(j + 0.5) / 64.0 for j in range(64)]
    print(
        f"  Act II done: {len(act2['frames'])} snapshots, "
        f"u_min={act2['ghia_summary'].get('u_min', 0.0):.5f} (Ghia ref -0.21090), "
        f"max_div={act2['ghia_summary'].get('max_div', 0.0):.2e}"
    )

    # Video timeline: 45 s total @ 30 fps = 1,350 frames
    n_act1 = 750  # 25 s
    n_act2 = 600  # 20 s
    total_frames = n_act1 + n_act2

    # Precompute Act I static background
    vx1, vy1, vw1, vh1 = 24, 80, 720, 480
    bg1 = bytearray(bytes(BG_DARK) * (W * H))
    _draw_card(bg1, vx1 - 2, vy1 - 28, vx1 + vw1 + 2, vy1 + vh1 + 2, "96X64 STAGGERED MAC LES | NACA 0016 AT 22 DEG AOA", CYAN)
    _draw_colorbar(bg1, 758, vy1, 18, vh1, LUT_DIV)
    scale1 = _percentile_scale(act1["frames"], act1["solid"], 0.992)
    _draw_text(bg1, 782, vy1 + 2, f"+{scale1:.1F}", INK, scale=1)
    _draw_text(bg1, 782, vy1 + vh1 // 2 - 4, "0", MUTED, scale=1)
    _draw_text(bg1, 782, vy1 + vh1 - 8, f"-{scale1:.1F}", INK, scale=1)
    _draw_card(bg1, 822, 80, 1256, 286, "KINETIC ENERGY & ENSTROPHY", GREEN)
    _draw_card(bg1, 822, 300, 1256, 466, "DISCRETE DIVERGENCE |DIV U|", AMBER)
    _draw_card(bg1, 822, 480, 1256, 622, "FLOW REGIME & SOLVER TELEMETRY", CYAN)
    _draw_card(bg1, 22, 578, 806, 676, "VORTEX SHEDDING INTERPRETATION", VIOLET)
    _draw_text(bg1, 36, 614, "INFLOW U=1.5 M/S  NU=4.5E-4  SMAGORINSKY CS=0.14  CHORIN RK2 + PCG", INK, scale=1)
    _draw_text(bg1, 36, 636, "OPPOSITE-SIGN SHEAR LAYERS ROLL UP INTO ALTERNATING VON KARMAN EDDIES", MUTED, scale=1)
    _draw_text(bg1, 36, 654, "EMITTED ISO C99 KERNEL | RE_CHORD = 1000 | ZERO THIRD-PARTY NUMERIC LIBS", MUTED, scale=1)
    fmap1 = _precompute_field_maps(nx1, ny1, vw1, vh1, step=2)
    sflag1, srgb1 = _raster_solid_overlay(act1["solid"] or [0] * (nx1 * ny1), nx1, ny1, vw1, vh1)
    # Build smooth padded traces aligned to snapshot timestamps
    ke1 = [act1["ke"][0]] + act1["ke"] if act1["ke"] else [0.0]
    en1 = [act1["enstrophy"][0]] + act1["enstrophy"] if act1["enstrophy"] else [0.0]
    dv1 = [act1["div"][0]] + act1["div"] if act1["div"] else [0.0]
    ke1_max = max(ke1) or 1.0
    en1_max = max(en1) or 1.0
    log_dv1 = [math.log10(max(1e-12, v)) for v in dv1]
    ke1_norm = [v / ke1_max for v in ke1]
    en1_norm = [v / en1_max for v in en1]

    # Precompute Act II static background
    vx2, vy2, vw2, vh2 = 24, 80, 500, 500
    bg2 = bytearray(bytes(BG_DARK) * (W * H))
    _draw_card(bg2, vx2 - 2, vy2 - 28, vx2 + vw2 + 2, vy2 + vh2 + 2, "64X64 GHIA RE=100 LID-DRIVEN CAVITY (VORTICITY)", CYAN)
    _draw_colorbar(bg2, 536, vy2, 16, vh2, LUT_DIV)
    scale2 = _percentile_scale(act2["frames"], None, 0.985)
    _draw_text(bg2, 558, vy2 + 2, f"+{scale2:.1F}", INK, scale=1)
    _draw_text(bg2, 558, vy2 + vh2 // 2 - 4, "0", MUTED, scale=1)
    _draw_text(bg2, 558, vy2 + vh2 - 8, f"-{scale2:.1F}", INK, scale=1)
    _draw_card(bg2, 600, 80, 1256, 480, "VERTICAL CENTERLINE U(0.5, Y) / U VS GHIA (1982) TABLE I", GREEN)
    _draw_card(bg2, 600, 494, 1256, 622, "BENCHMARK CONVERGENCE TELEMETRY", AMBER)
    _draw_card(bg2, 22, 594, 586, 676, "LID-DRIVEN CAVITY VERIFICATION", VIOLET)
    _draw_text(bg2, 36, 628, "MOVING LID U=1.0 M/S  NU=0.01 M^2/S  RE=100  L=1.0 M", INK, scale=1)
    _draw_text(bg2, 36, 648, "11 PUBLISHED GHIA, GHIA & SHIN (1982) TABLE I MARKERS", MUTED, scale=1)
    fmap2 = _precompute_field_maps(64, 64, vw2, vh2, step=2)

    # Pre-draw Ghia plot frame geometry
    gx0, gy0, gw, gh = 640, 124, 590, 326
    _fill_rect(bg2, gx0, gy0, gx0 + gw, gy0 + gh, (8, 12, 22))
    for k in range(5):
        tx = gx0 + int((k / 4.0) * gw)
        _fill_rect(bg2, tx, gy0, tx + 1, gy0 + gh, (24, 34, 54))
        uv = -0.4 + (k / 4.0) * 1.4
        _draw_text(bg2, tx - 14, gy0 + gh + 8, f"{uv:+.2F}", MUTED, scale=1)
    for k in range(5):
        ty = gy0 + gh - int((k / 4.0) * gh)
        _fill_rect(bg2, gx0, ty, gx0 + gw, ty + 1, (24, 34, 54))
        yv = k / 4.0
        _draw_text(bg2, gx0 - 34, ty - 4, f"{yv:.2F}", MUTED, scale=1)
    # Zero velocity vertical line
    zx = gx0 + int(((0.0 - (-0.4)) / 1.4) * gw)
    _fill_rect(bg2, zx, gy0, zx + 1, gy0 + gh, (66, 86, 118))
    _draw_rect_border(bg2, gx0, gy0, gx0 + gw, gy0 + gh, BORDER_HI, thick=1)
    _draw_text(bg2, gx0 + gw // 2 - 42, gy0 + gh + 20, "U(0.5, Y) / U", INK, scale=1)
    _draw_text(bg2, gx0 + 14, gy0 + 10, "CYAN: SOLVER  CORAL MARKERS: GHIA (1982) RE=100", MUTED, scale=1)

    proc = _open_ffmpeg_writer(out_mp4)
    assert proc.stdin is not None
    try:
        # Render Act I (750 frames, 25 s)
        for k in range(n_act1):
            frac_a = k / max(1, n_act1 - 1)
            frac_all = k / max(1, total_frames - 1)
            local_t = k / FPS
            t_sim = frac_a * act1["times"][-1]
            f0, f1, alpha = _interp_frame(act1["frames"], frac_a)
            buf = bytearray(bg1)
            _blit_field_2d(
                buf, vx1, vy1, vw1, vh1, nx1, ny1, f0, f1, alpha, scale1, LUT_DIV, True, fmap1, 2, sflag1, srgb1
            )
            # Subtle inflow arrow markers along left edge
            for ay_i in range(1, 5):
                ay_p = vy1 + (vh1 * ay_i) // 5
                off_x = int((k * 2) % 24)
                _draw_line(buf, vx1 + 8 + off_x, ay_p, vx1 + 26 + off_x, ay_p, WHITE, thick=1)
                _draw_line(buf, vx1 + 22 + off_x, ay_p - 3, vx1 + 26 + off_x, ay_p, WHITE, thick=1)
                _draw_line(buf, vx1 + 22 + off_x, ay_p + 3, vx1 + 26 + off_x, ay_p, WHITE, thick=1)

            _draw_trace_plot(buf, 838, 122, 402, 134, [(ke1_norm, GREEN), (en1_norm, CYAN)], frac_a, y_min=0.0, y_max=1.05)
            _draw_text(buf, 838, 264, "GREEN: KE NORM   CYAN: ENSTROPHY NORM", MUTED, scale=1)
            _draw_trace_plot(buf, 838, 342, 402, 92, [(log_dv1, AMBER)], frac_a)
            _draw_text(buf, 838, 444, "LOG10 MAX INTERIOR |DIV(U)|", MUTED, scale=1)

            idx_s = min(len(ke1) - 1, int(round(frac_a * (len(ke1) - 1))))
            _draw_text(buf, 838, 520, f"KINETIC ENERGY:  {ke1[idx_s]:.5F} J/M", GREEN, scale=1)
            _draw_text(buf, 838, 542, f"TOTAL ENSTROPHY: {en1[idx_s]:.3F} 1/S^2", CYAN, scale=1)
            _draw_text(buf, 838, 564, f"MAX |DIV(U)|:    {dv1[idx_s]:.3E} 1/S", AMBER, scale=1)
            _draw_text(buf, 838, 586, f"SHEDDING TIME:   {t_sim:.3F} / {act1['times'][-1]:.2F} S", INK, scale=1)

            _draw_header_and_footer(
                buf,
                "KARMAN AIRFOIL LES & GHIA RE=100 CFD",
                "ACT I: 96X64 SMAGORINSKY LES WIND TUNNEL | NACA 0016 AIRFOIL",
                f"T = {t_sim:.3F} S",
                frac_all,
                "ACT I / II  |  VORTEX STREET SHEDDING  |  1280X720 @ 30 FPS",
                CYAN,
            )
            _apply_chapter_banner(
                buf,
                local_t,
                "ACT I OF II",
                "VON KARMAN AIRFOIL SHEDDING",
                "96X64 STAGGERED MAC SMAGORINSKY LES  |  TILTED NACA 0016 AT 22 DEG",
                CYAN,
            )
            proc.stdin.write(buf)

        # Render Act II (600 frames, 20 s)
        for k in range(n_act2):
            frac_a = k / max(1, n_act2 - 1)
            frac_all = (n_act1 + k) / max(1, total_frames - 1)
            local_t = k / FPS
            t_sim = frac_a * act2["times"][-1]
            f0, f1, alpha = _interp_frame(act2["frames"], frac_a)
            buf = bytearray(bg2)
            _blit_field_2d(buf, vx2, vy2, vw2, vh2, 64, 64, f0, f1, alpha, scale2, LUT_DIV, True, fmap2, 2)
            # Moving top lid indicator arrows
            _fill_rect(buf, vx2, vy2 - 2, vx2 + vw2, vy2 + 2, AMBER)
            for ax_i in range(6):
                ax_p = vx2 + 30 + ((ax_i * 80 + k * 3) % (vw2 - 60))
                _draw_line(buf, ax_p, vy2 + 10, ax_p + 20, vy2 + 10, AMBER, thick=2)
                _draw_line(buf, ax_p + 15, vy2 + 6, ax_p + 20, vy2 + 10, AMBER, thick=1)
                _draw_line(buf, ax_p + 15, vy2 + 14, ax_p + 20, vy2 + 10, AMBER, thick=1)

            # Interpolate live centerline u(0.5, y)
            pos_u = frac_a * (len(uc_frames) - 1)
            ui0 = int(pos_u)
            ui1 = min(len(uc_frames) - 1, ui0 + 1)
            ua = pos_u - ui0
            u_cur = [uc_frames[ui0][j] * (1.0 - ua) + uc_frames[ui1][j] * ua for j in range(64)]

            # Draw solver curve
            prev = None
            for j in range(64):
                px = gx0 + int(max(0.0, min(1.0, (u_cur[j] + 0.4) / 1.4)) * (gw - 1))
                py = gy0 + gh - int(ghia_ys[j] * (gh - 1))
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], px, py, CYAN, thick=2)
                prev = (px, py)
            # Draw 11 published Ghia (1982) Table I markers
            for ym, um in GHIA_RE100_MARKERS:
                mx = gx0 + int(((um + 0.4) / 1.4) * (gw - 1))
                my = gy0 + gh - int(ym * (gh - 1))
                _fill_circle(buf, mx, my, 5, CORAL)
                _draw_circle_ring(buf, mx, my, 6, WHITE, thick=1)

            # Compute live RMSE against the 11 Ghia markers
            sq_err = 0.0
            for ym, um in GHIA_RE100_MARKERS:
                jf = max(0.0, min(63.0, ym * 64.0 - 0.5))
                j0 = int(jf)
                j1 = min(63, j0 + 1)
                tj = jf - j0
                u_interp = u_cur[j0] * (1.0 - tj) + u_cur[j1] * tj
                sq_err += (u_interp - um) ** 2
            rmse = math.sqrt(sq_err / len(GHIA_RE100_MARKERS))
            u_min_cur = min(u_cur)
            err_pct = abs(u_min_cur - (-0.21090)) / 0.21090 * 100.0
            _draw_text(buf, 618, 534, f"SOLVER U_MIN: {u_min_cur:+.5F}  (GHIA REF: -0.21090)", CYAN, scale=1)
            _draw_text(buf, 618, 558, f"U_MIN ERROR:  {err_pct:.2F}%   11-PT RMSE: {rmse:.5F}", GREEN if err_pct < 2.0 else AMBER, scale=1)
            _draw_text(
                buf,
                618,
                582,
                f"MAX |DIV(U)|: {act2['ghia_summary'].get('max_div', 0.0):.2E}   SPIN-UP: {t_sim:.2F} / 12.0 S",
                MUTED,
                scale=1,
            )

            _draw_header_and_footer(
                buf,
                "KARMAN AIRFOIL LES & GHIA RE=100 CFD",
                "ACT II: 64X64 LID-DRIVEN CAVITY SPIN-UP VS GHIA (1982) TABLE I",
                f"T = {t_sim:.2F} S",
                frac_all,
                "ACT II / II  |  GHIA RE=100 CONVERGENCE  |  1280X720 @ 30 FPS",
                GREEN,
            )
            _apply_chapter_banner(
                buf,
                local_t,
                "ACT II OF II",
                "GHIA RE=100 CAVITY SPIN-UP",
                "64X64 STAGGERED MAC  |  CONVERGING ONTO 11 GHIA (1982) MARKERS",
                GREEN,
            )
            proc.stdin.write(buf)

        _close_ffmpeg_writer(proc, out_mp4, total_frames)
    except Exception:
        proc.kill()
        raise

    meta = {
        "film": "LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD",
        "frames": total_frames,
        "duration_s": round(total_frames / FPS, 2),
        "bytes": out_mp4.stat().st_size,
        "act1_snapshots": len(act1["frames"]),
        "act2_snapshots": len(act2["frames"]),
        "ghia_u_min": act2["ghia_summary"].get("u_min"),
        "ghia_ref": -0.21090,
        "render_s": round(time.perf_counter() - t_start, 2),
    }
    (film_dir / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"[Film 1] DONE: {out_mp4} ({meta['bytes']} bytes in {meta['render_s']} s)")
    return meta


# ---------------------------------------------------------------------------
# Film 2: LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER (45 s + AAC audio)
# ---------------------------------------------------------------------------


def _run_vibro_duct_case(
    label: str,
    baffle_sdf: str,
    *,
    damping: float = 0.8,
    absorbers: Sequence[tuple[float, float, float, float, float]] = (),
    steps: int = 1200,
    dt: float = 4.0e-6,
    snap_every: int = 15,
) -> dict[str, Any]:
    nx, ny = 60, 36
    lx, ly = 1.5, 0.9
    duct = AcousticWave2D(nx, ny, lx, ly, sound_speed=343.0, density=1.225, boundary="rigid", damping=damping)
    plate = ElasticSolid2D(10, 18, 0.12, ly, density=2700.0, lame_lambda=5.0e10, lame_mu=2.6e10, damping=12.0, boundary="free")
    plate.set_gaussian_stress(1.8e6, shear_ratio=0.35, x0=0.06, y0=0.45, width=0.14)
    solid_mask: list[int] = [0] * (nx * ny)
    if baffle_sdf:
        duct.apply_sdf(geometry.parse_sdf_spec(baffle_sdf))
        if duct.solid_mask:
            solid_mask = [1 if v else 0 for v in duct.solid_mask]
    for x0, y0, x1, y1, att in absorbers:
        duct.add_absorber_box(x0, y0, x1, y1, attenuation=att)
    duct.add_probe("M1", 0.30, 0.45)
    duct.add_probe("M2", 1.32, 0.45)

    frames: list[list[float]] = []
    plate_strip: list[list[float]] = []
    times: list[float] = []
    t_arrival: float | None = None
    threshold = 0.12
    f0 = 1450.0  # Rich audible tone after time-stretching into 44.1 kHz AAC

    for s in range(1, steps + 1):
        t_now = s * dt
        # Drive elastic plate with damped impulse + harmonic excitation (sub-stepped for CFL < 0.5)
        env = math.exp(-((t_now - 0.0006) / 0.00045) ** 2)
        drive_p = 1.2e6 * env * math.sin(2.0 * math.pi * f0 * t_now)
        dt_p = dt * 0.25
        plate.step(dt_p, 4, source=lambda _t, dp=drive_p: (0.04, 0.45, dp, 0.3 * dp))
        # Couple right-edge elastic plate normal velocity into left duct wall (two-way)
        for j in range(ny):
            y_m = (j + 0.5) * duct.dy
            pj = max(0, min(plate.ny - 1, int((y_m / ly) * (plate.ny - 1))))
            vn = plate.vx[pj * plate.nx + (plate.nx - 1)] * 0.04
            src_wave = 3.2 * math.sin(2.0 * math.pi * f0 * t_now) * (0.35 + 0.65 * math.exp(-((y_m - 0.45) / 0.25) ** 2))
            duct.inject_normal_velocity(0.06, y_m, vn + src_wave * 0.0018, dt)
        duct.step(dt, 1)
        # Back-pressure onto elastic plate right boundary
        p_near = duct.sample_pressure(0.08, 0.45)
        for pj in range(plate.ny):
            plate.sxx[pj * plate.nx + (plate.nx - 1)] -= 0.05 * p_near
        if t_arrival is None and abs(duct.sample_pressure(1.32, 0.45)) >= threshold:
            t_arrival = t_now
        if s % snap_every == 0 or s == steps:
            frames.append(duct.pressure_field())
            plate_strip.append([math.hypot(plate.vx[pj * plate.nx + plate.nx - 1], plate.vy[pj * plate.nx + plate.nx - 1]) for pj in range(plate.ny)])
            times.append(t_now)

    t1, p1 = duct.probe_history("M1")
    t2, p2 = duct.probe_history("M2")
    rms1 = math.sqrt(sum(v * v for v in p1) / max(1, len(p1)))
    rms2 = math.sqrt(sum(v * v for v in p2) / max(1, len(p2)))
    spl1 = 20.0 * math.log10(max(1e-12, rms1) / 20.0e-6)
    spl2 = 20.0 * math.log10(max(1e-12, rms2) / 20.0e-6)
    return {
        "label": label,
        "nx": nx,
        "ny": ny,
        "solid": solid_mask,
        "absorbers": list(absorbers),
        "times": times,
        "frames": frames,
        "plate_strip": plate_strip,
        "t1": t1,
        "p1": p1,
        "t2": t2,
        "p2": p2,
        "rms1": rms1,
        "rms2": rms2,
        "spl1": spl1,
        "spl2": spl2,
        "t_arrival": t_arrival,
        "threshold": threshold,
    }


def _synthesize_silencer_audio(cases: Sequence[dict[str, Any]], durations_s: Sequence[float], out_wav: Path) -> None:
    """Synthesize smooth 44.1 kHz PCM audio from real M2 downstream microphone traces."""
    sr = 44100
    all_samples: list[float] = []
    # Normalize relative to Open Duct M2 peak so listeners HEAR the attenuation across acts!
    ref_peak = max((abs(v) for v in cases[0]["p2"]), default=1.0) or 1.0
    for c_idx, (case, dur) in enumerate(zip(cases, durations_s)):
        raw = audio_mod.resample_signal(case["t2"], case["p2"], sample_rate=sr, duration=dur, fade_s=0.08, peak_level=1.0)
        # Restore true relative SPL gain vs Open Duct (clamped for audibility)
        case_peak = max((abs(v) for v in case["p2"]), default=1e-9)
        rel_gain = max(0.08, min(0.92, (case_peak / ref_peak) * 0.85))
        # Subtle resonant harmonic lift so acoustic pulses read richly on laptop speakers
        for i in range(len(raw)):
            t_loc = i / sr
            pulse = 0.25 * math.sin(2.0 * math.pi * (220.0 + c_idx * 18.0) * t_loc) * math.exp(-t_loc * 2.5)
            raw[i] = max(-0.95, min(0.95, raw[i] * rel_gain + pulse * (0.25 if c_idx == 0 else 0.12)))
        all_samples.extend(raw)
    audio_mod.write_wav(out_wav, all_samples, sample_rate=sr)


def render_film2_silencer(out_root: Path) -> dict[str, Any]:
    t_start = time.perf_counter()
    film_dir = out_root / "LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER"
    out_mp4 = film_dir / "film.mp4"
    wav_path = film_dir / "silencer_audio.wav"

    configs = [
        ("OPEN DUCT (BASELINE)", "", 0.6, ()),
        ("SINGLE BAFFLE", "baffle 0.72 0.00 0.72 0.56 0.06", 0.6, ()),
        (
            "DUAL BAFFLE LABYRINTH",
            "baffle 0.62 0.00 0.62 0.56 0.06; baffle 0.96 0.34 0.96 0.90 0.06",
            0.7,
            (),
        ),
        (
            "L-BFGS OPTIMIZED LINING",
            "baffle 0.62 0.00 0.62 0.58 0.06; baffle 0.96 0.32 0.96 0.90 0.06",
            2.6,
            (
                (0.42, 0.00, 1.18, 0.14, 0.89),
                (0.42, 0.76, 1.18, 0.90, 0.89),
                (0.66, 0.00, 0.90, 0.25, 0.90),
            ),
        ),
    ]
    cases: list[dict[str, Any]] = []
    for label, sdf, damp, abs_boxes in configs:
        print(f"[Film 2] Solving coupled vibro-acoustic case: {label}...")
        cs = _run_vibro_duct_case(label, sdf, damping=damp, absorbers=abs_boxes)
        print(
            f"  M1 SPL={cs['spl1']:.1f} dB | M2 SPL={cs['spl2']:.1f} dB | "
            f"t_arr={cs['t_arrival']*1000.0 if cs['t_arrival'] else -1:.2f} ms"
        )
        cases.append(cs)

    base_spl2 = cases[0]["spl2"]
    for cs in cases:
        cs["il_db"] = base_spl2 - cs["spl2"]

    act_durations = (11.0, 11.0, 11.0, 12.0)  # Total = 45.0 s = 1,350 frames
    act_frames = [int(round(d * FPS)) for d in act_durations]
    total_frames = sum(act_frames)

    print("[Film 2] Synthesizing synchronized 44.1 kHz AAC audio from dual microphones...")
    _synthesize_silencer_audio(cases, act_durations, wav_path)

    # Shared visual scale across all 4 acts so attenuation is immediately visible!
    shared_scale = _percentile_scale(cases[0]["frames"], cases[0]["solid"], 0.985)
    osc_peak = max((abs(v) for v in cases[0]["p1"]), default=1.0) or 1.0
    vx, vy, vw, vh = 66, 98, 620, 354
    fmap = _precompute_field_maps(cases[0]["nx"], cases[0]["ny"], vw, vh, step=2)

    proc = _open_ffmpeg_writer(out_mp4, wav_path=wav_path)
    assert proc.stdin is not None
    global_k = 0
    try:
        for ai, (cs, n_af) in enumerate(zip(cases, act_frames)):
            accent = (CYAN, AMBER, VIOLET, GREEN)[ai]
            bg = bytearray(bytes(BG_DARK) * (W * H))
            _draw_card(bg, 20, 68, 692, vy + vh + 6, f"ACT {ai + 1}: ELASTIC PLATE + {cs['label']}", accent)
            _draw_text(bg, 26, vy + vh // 2 - 4, "PLATE", AMBER, scale=1)
            _draw_colorbar(bg, 704, vy, 16, vh, LUT_DIV)
            _draw_text(bg, 725, vy + 2, f"+{shared_scale:.1F}", INK, scale=1)
            _draw_text(bg, 725, vy + vh // 2 - 4, "0", MUTED, scale=1)
            _draw_text(bg, 725, vy + vh - 8, f"-{shared_scale:.1F}", INK, scale=1)

            _draw_card(bg, 770, 68, 1258, 286, "DUAL VIRTUAL MICROPHONE OSCILLOSCOPE", CYAN)
            _draw_card(bg, 770, 298, 1258, 460, "REAL-TIME SPL & INSERTION LOSS", GREEN)
            _draw_card(bg, 20, 472, 1258, 676, "4-ACT INSERTION LOSS COMPARISON (BASELINE: OPEN DUCT)", AMBER)

            # Static comparison bar chart across all 4 configurations
            bar_x0 = 48
            for bi, bc in enumerate(cases):
                bx = bar_x0 + bi * 302
                bcol = (CYAN, AMBER, VIOLET, GREEN)[bi]
                is_cur = bi == ai
                _fill_rect(bg, bx, 514, bx + 276, 658, (18, 28, 46) if is_cur else (11, 16, 28))
                _draw_rect_border(bg, bx, 514, bx + 276, 658, bcol if is_cur else BORDER, thick=2 if is_cur else 1)
                _draw_text(bg, bx + 12, 526, f"ACT {bi + 1}: {bc['label']}", bcol if is_cur else MUTED, scale=1, max_w=252)
                _draw_text(bg, bx + 12, 548, f"M2 SPL: {bc['spl2']:.1F} DB", INK, scale=1)
                _draw_text(bg, bx + 12, 570, f"IL:     {bc['il_db']:+.2F} DB", GREEN if bc["il_db"] > 0.5 else MUTED, scale=1)
                t_arr_lbl = f"{bc['t_arrival']*1000:.2F} MS" if bc["t_arrival"] else "BELOW THR"
                _draw_text(bg, bx + 12, 592, f"T_ARR:  {t_arr_lbl}", AMBER, scale=1)
                # Mini SPL bar
                _fill_rect(bg, bx + 12, 622, bx + 264, 638, (22, 32, 50))
                fill_r = max(0.05, min(1.0, (bc["spl2"] - 40.0) / max(1.0, base_spl2 - 35.0)))
                _fill_rect(bg, bx + 12, 622, bx + 12 + int(252 * fill_r), 638, bcol)

            sflag, srgb = _raster_solid_overlay(cs["solid"], cs["nx"], cs["ny"], vw, vh)
            # Draw porous lining overlay zones on static backdrop (we redraw outline each frame)
            arr_frac = (cs["t_arrival"] / cs["times"][-1]) if (cs["t_arrival"] and cs["times"][-1] > 0) else None
            # Downsample mic traces for crisp plotting
            st_p = max(1, len(cs["p1"]) // 320)
            p1_s = [v / osc_peak for v in cs["p1"][::st_p]]
            p2_s = [v / osc_peak for v in cs["p2"][::st_p]]

            for k in range(n_af):
                frac_a = k / max(1, n_af - 1)
                frac_all = global_k / max(1, total_frames - 1)
                local_t = k / FPS
                t_sim = frac_a * cs["times"][-1]
                f0, f1, alpha = _interp_frame(cs["frames"], frac_a)
                buf = bytearray(bg)
                _blit_field_2d(
                    buf, vx, vy, vw, vh, cs["nx"], cs["ny"], f0, f1, alpha, shared_scale, LUT_DIV, True, fmap, 2, sflag, srgb
                )
                # Draw acoustic porous absorber patches (green hatch border)
                for ax0, ay0, ax1, ay1, _att in cs["absorbers"]:
                    rx0 = vx + int((ax0 / 1.5) * vw)
                    rx1 = vx + int((ax1 / 1.5) * vw)
                    ry0 = vy + vh - int((ay1 / 0.9) * vh)
                    ry1 = vy + vh - int((ay0 / 0.9) * vh)
                    _blend_rect(buf, rx0, ry0, rx1, ry1, GREEN, 0.25)
                    _draw_rect_border(buf, rx0, ry0, rx1, ry1, GREEN, thick=2)

                # Animate vibrating elastic plate strip on the left edge (x=28..60)
                ps0, ps1, pa = _interp_frame(cs["plate_strip"], frac_a)
                ps_max = max((max(r) for r in cs["plate_strip"]), default=1e-9) or 1e-9
                for pj in range(len(ps0)):
                    amp = (ps0[pj] * (1.0 - pa) + ps1[pj] * pa) / ps_max
                    py_p = vy + vh - int(((pj + 0.5) / len(ps0)) * vh)
                    disp = int(min(1.0, amp * 1.4) * 14)
                    _fill_rect(buf, 34, py_p - 6, 48 + disp, py_p + 6, AMBER if amp > 0.2 else (96, 122, 160))

                # Glowing M1 / M2 probe markers
                for pidx, (px_m, py_m, col_m, lbl_m) in enumerate(
                    ((0.30, 0.45, CYAN, "M1"), (1.32, 0.45, GREEN, "M2"))
                ):
                    mx = vx + int((px_m / 1.5) * vw)
                    my = vy + vh - int((py_m / 0.9) * vh)
                    _draw_circle_ring(buf, mx, my, 10, col_m, thick=2)
                    _fill_circle(buf, mx, my, 3, WHITE)
                    _draw_text(buf, mx - 6, my - 22, lbl_m, WHITE, scale=1)

                # Oscilloscope
                _draw_trace_plot(
                    buf,
                    788,
                    112,
                    452,
                    146,
                    [(p1_s, CYAN), (p2_s, GREEN)],
                    frac_a,
                    y_min=-1.05,
                    y_max=1.05,
                    marker_frac=arr_frac,
                    marker_color=CORAL,
                    zero_line=True,
                )
                _draw_text(buf, 788, 266, "CYAN: M1 (NEAR)   GREEN: M2 (FAR)   CORAL: T_ARRIVAL", MUTED, scale=1)

                # Live SPL bar gauges
                r_m1 = max(0.05, min(1.0, (cs["spl1"] - 35.0) / 80.0))
                r_m2 = max(0.05, min(1.0, (cs["spl2"] - 35.0) / 80.0))
                _draw_text(buf, 788, 336, f"M1 NEAR SPL: {cs['spl1']:.1F} DB", CYAN, scale=1)
                _fill_rect(buf, 788, 352, 1236, 368, (22, 32, 50))
                _fill_rect(buf, 788, 352, 788 + int(448 * r_m1), 368, CYAN)
                _draw_text(buf, 788, 378, f"M2 FAR SPL:  {cs['spl2']:.1F} DB", GREEN, scale=1)
                _fill_rect(buf, 788, 394, 1236, 410, (22, 32, 50))
                _fill_rect(buf, 788, 394, 788 + int(448 * r_m2), 410, GREEN)
                _draw_text(
                    buf,
                    788,
                    426,
                    f"INSERTION LOSS: {cs['il_db']:+.2F} DB",
                    AMBER,
                    scale=2,
                )

                _draw_header_and_footer(
                    buf,
                    "VIBRO-ACOUSTIC DUCT SILENCER (4 ACTS)",
                    f"ACT {ai + 1}/4: {cs['label']}  |  TWO-WAY ELASTIC-ACOUSTIC FDTD",
                    f"T = {t_sim * 1000.0:.2F} MS",
                    frac_all,
                    f"ACT {ai + 1} / 4  |  44.1 KHZ AAC AUDIO  |  1280X720 @ 30 FPS",
                    accent,
                )
                _apply_chapter_banner(
                    buf,
                    local_t,
                    f"ACT {ai + 1} OF 4",
                    cs["label"],
                    f"M2 SPL: {cs['spl2']:.1F} DB   |   INSERTION LOSS VS OPEN DUCT: {cs['il_db']:+.2F} DB",
                    accent,
                    hold_s=1.4,
                )
                proc.stdin.write(buf)
                global_k += 1

        _close_ffmpeg_writer(proc, out_mp4, total_frames)
    except Exception:
        proc.kill()
        raise

    meta = {
        "film": "LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER",
        "frames": total_frames,
        "duration_s": round(total_frames / FPS, 2),
        "bytes": out_mp4.stat().st_size,
        "has_audio": True,
        "audio_wav_bytes": wav_path.stat().st_size,
        "acts": [
            {
                "label": c["label"],
                "spl1_db": round(c["spl1"], 2),
                "spl2_db": round(c["spl2"], 2),
                "insertion_loss_db": round(c["il_db"], 2),
                "t_arrival_ms": round(c["t_arrival"] * 1000.0, 3) if c["t_arrival"] else None,
            }
            for c in cases
        ],
        "render_s": round(time.perf_counter() - t_start, 2),
    }
    (film_dir / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"[Film 2] DONE: {out_mp4} ({meta['bytes']} bytes in {meta['render_s']} s)")
    return meta


# ---------------------------------------------------------------------------
# Film 3: LONGFORM_FOUR_SCALES_FRONTIER_OPUS (60 s, 1,800 frames)
# ---------------------------------------------------------------------------


def _solve_gray_scott_2d(nx: int = 48, ny: int = 48, steps: int = 1200, snap_every: int = 15) -> dict[str, Any]:
    """Pure-Python 2D Gray-Scott reaction-diffusion Turing morphogenesis."""
    Du, Dv = 0.16, 0.08
    F, k = 0.038, 0.060
    n = nx * ny
    u = [1.0] * n
    v = [0.0] * n
    # Asymmetric multi-seed perturbation
    seeds = ((24, 24, 4), (16, 18, 3), (33, 30, 3), (22, 34, 2))
    for cx, cy, rad in seeds:
        for j in range(cy - rad, cy + rad + 1):
            for i in range(cx - rad, cx + rad + 1):
                if (i - cx) ** 2 + (j - cy) ** 2 <= rad * rad:
                    idx = (j % ny) * nx + (i % nx)
                    u[idx] = 0.50
                    v[idx] = 0.25 + 0.02 * math.sin(i * 1.7 + j * 1.1)
    frames: list[list[float]] = [list(v)]
    v_means: list[float] = [sum(v) / n]
    for s in range(1, steps + 1):
        u_new = [0.0] * n
        v_new = [0.0] * n
        for j in range(ny):
            jm = ((j - 1) % ny) * nx
            jp = ((j + 1) % ny) * nx
            row = j * nx
            for i in range(nx):
                im = (i - 1) % nx
                ip = (i + 1) % nx
                c = row + i
                uc, vc = u[c], v[c]
                lap_u = u[row + im] + u[row + ip] + u[jm + i] + u[jp + i] - 4.0 * uc
                lap_v = v[row + im] + v[row + ip] + v[jm + i] + v[jp + i] - 4.0 * vc
                uvv = uc * vc * vc
                u_new[c] = uc + (Du * lap_u - uvv + F * (1.0 - uc)) * 0.9
                v_new[c] = vc + (Dv * lap_v + uvv - (F + k) * vc) * 0.9
        u, v = u_new, v_new
        if s % snap_every == 0:
            frames.append(list(v))
            v_means.append(sum(v) / n)
    return {"nx": nx, "ny": ny, "frames": frames, "v_means": v_means}


def _solve_bent_six_body_swarm() -> dict[str, Any]:
    """Pure-Python 6-body gravitating swarm with mid-run `bend A5.3 3` at t=1.0 s until Orb1.y >= 4.2."""
    G = 6.67430e-11
    # Masses & initial states matching EMERGENT_BENT_SWARM_ESCAPE.scene
    masses = [1.0e11, 7.5e10, 1.2e9, 1.2e9, 1.2e9, 1.2e9]
    names = ("BinaryA", "BinaryB", "Orb1", "Orb2", "Orb3", "Orb4")
    xs = [-1.35, 1.80, 3.80, -4.00, 0.20, -0.10]
    ys = [0.00, 0.00, 0.20, 0.20, 4.20, -4.30]
    vxs = [0.00, 0.00, 0.55, -0.15, -1.60, 1.58]
    vys = [-0.82, 1.09, 2.15, -1.65, 0.05, -0.05]
    dt = 0.02
    soft2 = 0.12
    bend_t = 1.0
    esc_y = 4.2

    def _acc(px: list[float], py: list[float], power: int) -> tuple[list[float], list[float]]:
        ax = [0.0] * 6
        ay = [0.0] * 6
        for i in range(6):
            for j in range(i + 1, 6):
                dx = px[j] - px[i]
                dy = py[j] - py[i]
                r2 = dx * dx + dy * dy + soft2
                r = math.sqrt(r2)
                inv_rp1 = 1.0 / (r ** (power + 1))
                f = G * masses[i] * masses[j] * inv_rp1
                ax[i] += f * dx / masses[i]
                ay[i] += f * dy / masses[i]
                ax[j] -= f * dx / masses[j]
                ay[j] -= f * dy / masses[j]
        return ax, ay

    times: list[float] = [0.0]
    traj: list[list[tuple[float, float]]] = [[(xs[i], ys[i]) for i in range(6)]]
    powers: list[int] = [2]
    t_escape: float | None = None
    t = 0.0
    for step in range(1, 240):
        pwr = 3 if t >= bend_t else 2
        # Velocity Verlet
        ax0, ay0 = _acc(xs, ys, pwr)
        nx_p = [xs[i] + vxs[i] * dt + 0.5 * ax0[i] * dt * dt for i in range(6)]
        ny_p = [ys[i] + vys[i] * dt + 0.5 * ay0[i] * dt * dt for i in range(6)]
        ax1, ay1 = _acc(nx_p, ny_p, pwr)
        vxs = [vxs[i] + 0.5 * (ax0[i] + ax1[i]) * dt for i in range(6)]
        vys = [vys[i] + 0.5 * (ay0[i] + ay1[i]) * dt for i in range(6)]
        xs, ys = nx_p, ny_p
        t = step * dt
        times.append(t)
        traj.append([(xs[i], ys[i]) for i in range(6)])
        powers.append(pwr)
        if t_escape is None and ys[2] >= esc_y:
            t_escape = t
            # Run a brief 1.0 s post-trigger coast so escape is unmistakably visible
        if t_escape is not None and t >= t_escape + 1.0:
            break
    return {
        "names": names,
        "times": times,
        "traj": traj,
        "powers": powers,
        "bend_t": bend_t,
        "t_escape": t_escape,
        "esc_y": esc_y,
    }


def _qf(v: Any) -> float:
    return float(v.value) if hasattr(v, "value") else float(v)


def _solve_bssn_puncture() -> dict[str, Any]:
    """Solve 3+1 BSSN single Schwarzschild puncture collapse (1+log slicing)."""
    adapter = _BSSNSpacetimeAdapter("Puncture", mass=1.0, extent=3.5, resolution=0.35)
    for k in range(1, 16):
        adapter.advance(k * 0.1)
    r_grid = [0.05 + (adapter._extent - 0.05) * (i / max(1, adapter.nx - 1)) for i in range(adapter.nx)]
    times = [row[0] for row in adapter.trace]
    lapse_min_hist = [row[1] for row in adapter.trace]
    ham_hist = [row[2] for row in adapter.trace]
    lapse_frames = [list(arr) for _, arr in adapter.field_frames]
    return {
        "r": r_grid,
        "times": times,
        "alpha": lapse_frames,
        "lapse_min": lapse_min_hist,
        "ham_l2": ham_hist,
    }


def render_film3_opus(out_root: Path) -> dict[str, Any]:
    t_start = time.perf_counter()
    film_dir = out_root / "LONGFORM_FOUR_SCALES_FRONTIER_OPUS"
    out_mp4 = film_dir / "film.mp4"

    # Act I: Lindblad qubit + 2D GPE superfluid soliton
    print("[Film 3] Solving Act I: Lindblad 3D Bloch + 2D GPE superfluid...")
    qb = qubit_lindblad(omega=2.6, drive=0.8, gamma_relax=0.18, gamma_dephase=0.12, theta0=1.2)
    bloch_pts: list[tuple[float, float, float]] = [qb.bloch()]
    purities: list[float] = [qb.purity()]
    for _ in range(160):
        qb.step(0.05, 1)
        bloch_pts.append(qb.bloch())
        purities.append(qb.purity())

    gnx, gny = 36, 36
    gl = 8.0
    gdx = gl / gnx
    gpsi: list[complex] = []
    gpot: list[float] = []
    for j in range(gny):
        y = (j - gny / 2) * gdx
        for i in range(gnx):
            x = (i - gnx / 2) * gdx
            r2 = (x + 1.2) ** 2 + (y - 0.3) ** 2
            amp = math.exp(-r2 * 0.55)
            amp2 = 0.75 * math.exp(-((x - 1.3) ** 2 + (y + 0.4) ** 2) * 0.55)
            phase1 = 1.6 * x - 0.6 * y
            phase2 = -1.3 * x + 0.7 * y
            gpsi.append(
                complex(amp * math.cos(phase1) + amp2 * math.cos(phase2), amp * math.sin(phase1) + amp2 * math.sin(phase2))
            )
            gpot.append(0.35 * (x * x + y * y))
    gpe = GrossPitaevskii2D(-gl / 2, -gl / 2, gdx, gdx, gnx, gny, gpsi, gpot, g=1.8, mass=1.0, hbar=1.0)
    gpe_frames: list[list[float]] = [[_qf(v) for v in gpe.density()]]
    gpe_norms: list[float] = [_qf(gpe.norm())]
    for _ in range(90):
        gpe.step(0.025, 2)
        gpe_frames.append([_qf(v) for v in gpe.density()])
        gpe_norms.append(_qf(gpe.norm()))

    # Act II: 1+1D Dirac Klein-tunneling + 2D Maxwell-Drude photonic resonator
    print("[Film 3] Solving Act II: 1+1D Dirac Klein step + 2D Maxwell-Drude resonator...")
    d_n, d_l = 128, 36.0
    dirac = DiracWave1D.gaussian_packet(
        d_n,
        d_l,
        x0=10.5,
        k0=2.6,
        sigma=2.0,
        mass=1.0,
        c=1.0,
        hbar=1.0,
        potential=lambda x: 4.2 if x >= 18.0 else 0.0,
    )
    dirac_frames: list[list[float]] = [[abs(dirac.psi1[i]) ** 2 + abs(dirac.psi2[i]) ** 2 for i in range(d_n)]]
    dirac_norms: list[float] = [_qf(dirac.norm())]
    dirac_trans: list[float] = [_qf(dirac.probability_in(18.0, d_l))]
    for _ in range(110):
        dirac.step(0.08, 1)
        dirac_frames.append([abs(dirac.psi1[i]) ** 2 + abs(dirac.psi2[i]) ** 2 for i in range(d_n)])
        dirac_norms.append(_qf(dirac.norm()))
        dirac_trans.append(_qf(dirac.probability_in(18.0, d_l)))

    mnx, mny = 48, 48
    eps_map = [1.0] * (mnx * mny)
    for j in range(mny):
        for i in range(mnx):
            if math.hypot(i - 28, j - 24) < 7.5:
                eps_map[j * mnx + i] = 4.5
    maxw = MaxwellFDTD2D(mnx, mny, 1.0, 1.0, eps_r=eps_map, omega_p=1.2, gamma_d=0.18, boundary="pec")
    maxw.set_gaussian_pulse(amplitude=2.2, x0=0.28, y0=0.50, width=0.07)
    maxw_frames: list[list[float]] = [[_qf(v) for v in maxw.ez]]
    maxw_en: list[float] = [_qf(maxw.energy())]
    for _ in range(120):
        maxw.step(0.008, 2)
        maxw_frames.append([_qf(v) for v in maxw.ez])
        maxw_en.append(_qf(maxw.energy()))

    # Act III: 40-mass discrete-to-continuous phonon bridge + 2D Gray-Scott Turing
    print("[Film 3] Solving Act III: 40-mass phonon bridge + 2D Gray-Scott Turing...")
    br = SpringWaveBridge(n_masses=40, length=1.0, mass=0.05, stiffness=240.0, mode=4, amplitude=0.06, continuum_factor=3)
    br_disc: list[list[float]] = [list(br.u_disc)]
    br_cont: list[list[float]] = [list(br.u_cont)]
    br_l2: list[float] = [br.discrepancy_l2()]
    for _ in range(110):
        br.step(0.0008, 2)
        br_disc.append(list(br.u_disc))
        br_cont.append(list(br.u_cont))
        br_l2.append(br.discrepancy_l2())

    gs = _solve_gray_scott_2d(48, 48, steps=1100, snap_every=12)

    # Act IV: 6-body bent swarm + 3+1 BSSN black-hole puncture collapse
    print("[Film 3] Solving Act IV: 6-body bent swarm + 3+1 BSSN puncture collapse...")
    swarm = _solve_bent_six_body_swarm()
    bssn = _solve_bssn_puncture()

    # 4 acts x 15 s = 60 s = 1,800 frames @ 30 fps
    n_act = 450
    total_frames = n_act * 4
    fmap_gpe = _precompute_field_maps(gnx, gny, 460, 400, step=2)
    fmap_mw = _precompute_field_maps(mnx, mny, 460, 400, step=2)
    fmap_gs = _precompute_field_maps(gs["nx"], gs["ny"], 460, 400, step=2)
    gpe_scale = _percentile_scale(gpe_frames, None, 0.99)
    mw_scale = _percentile_scale(maxw_frames, None, 0.99)
    gs_scale = max(0.25, _percentile_scale(gs["frames"], None, 0.995))

    proc = _open_ffmpeg_writer(out_mp4)
    assert proc.stdin is not None
    try:
        # -------- ACT I: LINDBLAD + GPE --------
        bg1 = bytearray(bytes(BG_DARK) * (W * H))
        _draw_card(bg1, 22, 72, 626, 616, "LINDBLAD 3D BLOCH SPHERE (OPEN QUANTUM)", CYAN)
        _draw_card(bg1, 650, 72, 1258, 616, "2D GROSS-PITAEVSKII SUPERFLUID |PSI|^2", VIOLET)
        bcx, bcy, brad = 324, 300, 178
        for ang_i in range(240):
            th = 2.0 * math.pi * ang_i / 240.0
            _set_px(bg1, bcx + int(brad * math.cos(th)), bcy + int(brad * math.sin(th)), (68, 92, 130))
            _set_px(bg1, bcx + int(brad * math.cos(th)), bcy + int(brad * 0.30 * math.sin(th)), (44, 64, 96))
            _set_px(bg1, bcx + int(brad * 0.38 * math.cos(th)), bcy + int(brad * math.sin(th)), (38, 54, 82))
        _draw_line(bg1, bcx, bcy - brad - 12, bcx, bcy + brad + 12, (74, 100, 138))
        _draw_line(bg1, bcx - brad - 12, bcy, bcx + brad + 12, bcy, (74, 100, 138))
        _draw_text(bg1, bcx - 9, bcy - brad - 24, "|0>", CYAN, scale=1)
        _draw_text(bg1, bcx - 9, bcy + brad + 16, "|1>", CYAN, scale=1)
        _draw_text(bg1, bcx + brad + 16, bcy - 4, "+X", MUTED, scale=1)
        _draw_colorbar(bg1, 1188, 116, 16, 400, LUT_THERM)
        _draw_text(bg1, 1210, 118, f"{gpe_scale:.2F}", INK, scale=1)
        _draw_text(bg1, 1210, 508, "0", MUTED, scale=1)
        sx_tr = [p[0] for p in bloch_pts]
        sy_tr = [p[1] for p in bloch_pts]
        sz_tr = [p[2] for p in bloch_pts]

        def _proj(bx: float, by: float, bz: float) -> tuple[int, int]:
            return (
                bcx + int(round((bx + 0.35 * by) * brad * 0.94)),
                bcy - int(round((bz - 0.25 * by) * brad * 0.94)),
            )

        for k in range(n_act):
            fa = k / max(1, n_act - 1)
            local_t = k / FPS
            buf = bytearray(bg1)
            pos_b = fa * (len(bloch_pts) - 1)
            bi0 = int(pos_b)
            bi1 = min(len(bloch_pts) - 1, bi0 + 1)
            ba = pos_b - bi0
            prev = None
            for j in range(bi0 + 1):
                pt = _proj(*bloch_pts[j])
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], pt[0], pt[1], CYAN, thick=2)
                prev = pt
            bx = bloch_pts[bi0][0] * (1.0 - ba) + bloch_pts[bi1][0] * ba
            by = bloch_pts[bi0][1] * (1.0 - ba) + bloch_pts[bi1][1] * ba
            bz = bloch_pts[bi0][2] * (1.0 - ba) + bloch_pts[bi1][2] * ba
            tip = _proj(bx, by, bz)
            _draw_line(buf, bcx, bcy, tip[0], tip[1], AMBER, thick=2)
            _fill_circle(buf, tip[0], tip[1], 6, WHITE)
            _draw_circle_ring(buf, tip[0], tip[1], 8, AMBER, thick=2)
            _draw_trace_plot(buf, 46, 502, 558, 76, [(sx_tr, CYAN), (sy_tr, GREEN), (sz_tr, AMBER)], fa, y_min=-1.05, y_max=1.05, zero_line=True)
            pur = purities[bi0] * (1.0 - ba) + purities[bi1] * ba
            _draw_text(buf, 46, 588, f"PURITY TR(RHO^2): {pur:.4F}   SX={bx:+.2F} SY={by:+.2F} SZ={bz:+.2F}", GREEN, scale=1)

            gf0, gf1, ga = _interp_frame(gpe_frames, fa)
            _blit_field_2d(buf, 712, 116, 460, 400, gnx, gny, gf0, gf1, ga, gpe_scale, LUT_THERM, False, fmap_gpe, 2)
            gnorm = gpe_norms[min(len(gpe_norms) - 1, int(round(fa * (len(gpe_norms) - 1))))]
            _draw_trace_plot(buf, 672, 530, 560, 48, [(gpe_norms, VIOLET)], fa, y_min=min(gpe_norms) * 0.99, y_max=max(gpe_norms) * 1.01)
            _draw_text(buf, 672, 588, f"UNITARY NORM: {gnorm:.6F}   NONLINEARITY G=1.8", VIOLET, scale=1)

            _draw_header_and_footer(
                buf,
                "FOUR SCALES FRONTIER OPUS",
                "ACT I: QUANTUM OPEN SYSTEMS & BOSE-EINSTEIN SUPERFLUID",
                f"T = {local_t:.2F} S",
                k / max(1, total_frames - 1),
                "ACT I / IV  |  LINDBLAD + 2D GPE  |  1280X720 @ 30 FPS",
                CYAN,
            )
            _apply_chapter_banner(buf, local_t, "ACT I OF IV", "QUANTUM DECOHERENCE & SUPERFLUID", "LINDBLAD 3D BLOCH SPHERE  +  2D GROSS-PITAEVSKII SOLITON COLLISION", CYAN)
            proc.stdin.write(buf)

        # -------- ACT II: DIRAC + MAXWELL-DRUDE --------
        bg2 = bytearray(bytes(BG_DARK) * (W * H))
        _draw_card(bg2, 22, 72, 626, 616, "1+1D DIRAC KLEIN-TUNNELING SPINOR |PSI|^2", AMBER)
        _draw_card(bg2, 650, 72, 1258, 616, "2D MAXWELL-DRUDE PHOTONIC RESONATOR (EZ)", CYAN)
        _draw_colorbar(bg2, 1188, 116, 16, 400, LUT_DIV)
        _draw_text(bg2, 1210, 118, f"+{mw_scale:.2F}", INK, scale=1)
        _draw_text(bg2, 1210, 508, f"-{mw_scale:.2F}", INK, scale=1)
        d_pk = max((max(r) for r in dirac_frames), default=1.0) or 1.0
        for k in range(n_act):
            fa = k / max(1, n_act - 1)
            local_t = k / FPS
            buf = bytearray(bg2)
            # Dirac potential step region shaded
            px_step = 46 + int(0.5 * 558)
            _blend_rect(buf, px_step, 120, 604, 470, CORAL, 0.16)
            _fill_rect(buf, px_step, 120, px_step + 2, 470, CORAL)
            _draw_text(buf, px_step + 10, 130, "KLEIN STEP V0 = 4.2 > 2MC^2", CORAL, scale=1)
            df0, df1, da = _interp_frame(dirac_frames, fa)
            prev = None
            for i in range(d_n):
                val = df0[i] * (1.0 - da) + df1[i] * da
                xp = 46 + int((i / (d_n - 1)) * 558)
                yp = 462 - int(min(1.0, val / d_pk) * 300)
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], xp, yp, AMBER, thick=2)
                prev = (xp, yp)
            _draw_trace_plot(buf, 46, 502, 558, 76, [(dirac_trans, CORAL)], fa, y_min=0.0, y_max=max(0.25, max(dirac_trans) * 1.15))
            didx = min(len(dirac_norms) - 1, int(round(fa * (len(dirac_norms) - 1))))
            _draw_text(buf, 46, 588, f"NORM: {dirac_norms[didx]:.6F}   TRANSMITTED PROB: {dirac_trans[didx]:.4F}", AMBER, scale=1)

            mf0, mf1, ma = _interp_frame(maxw_frames, fa)
            _blit_field_2d(buf, 712, 116, 460, 400, mnx, mny, mf0, mf1, ma, mw_scale, LUT_DIV, True, fmap_mw, 2)
            # Dielectric ring outline
            _draw_circle_ring(buf, 712 + int((28 / mnx) * 460), 116 + int(((mny - 24) / mny) * 400), 70, WHITE, thick=2)
            _draw_trace_plot(buf, 672, 530, 560, 48, [(maxw_en, CYAN)], fa)
            _draw_text(buf, 672, 588, f"EPS_R=4.5 RESONATOR  OMEGA_P=1.2  EM E={maxw_en[min(len(maxw_en)-1, int(fa*(len(maxw_en)-1)))]:.3F}", CYAN, scale=1)

            _draw_header_and_footer(
                buf,
                "FOUR SCALES FRONTIER OPUS",
                "ACT II: RELATIVISTIC DIRAC KLEIN-TUNNELING & PHOTONIC RESONATOR",
                f"T = {15.0 + local_t:.2F} S",
                (n_act + k) / max(1, total_frames - 1),
                "ACT II / IV  |  DIRAC + MAXWELL-DRUDE  |  1280X720 @ 30 FPS",
                AMBER,
            )
            _apply_chapter_banner(buf, local_t, "ACT II OF IV", "RELATIVISTIC & PHOTONIC WAVES", "1+1D DIRAC KLEIN-TUNNELING SPINOR  +  2D MAXWELL-DRUDE CAVITY", AMBER)
            proc.stdin.write(buf)

        # -------- ACT III: 40-MASS BRIDGE + GRAY-SCOTT TURING --------
        bg3 = bytearray(bytes(BG_DARK) * (W * H))
        _draw_card(bg3, 22, 72, 626, 616, "40-MASS DISCRETE-TO-CONTINUUM PHONON BRIDGE", GREEN)
        _draw_card(bg3, 650, 72, 1258, 616, "2D GRAY-SCOTT TURING MORPHOGENESIS (V FIELD)", GREEN)
        _draw_colorbar(bg3, 1188, 116, 16, 400, LUT_BIO)
        _draw_text(bg3, 1210, 118, f"{gs_scale:.2F}", INK, scale=1)
        _draw_text(bg3, 1210, 508, "0", MUTED, scale=1)
        br_pk = max((max(abs(v) for v in r) for r in br_disc), default=0.06) or 0.06
        for k in range(n_act):
            fa = k / max(1, n_act - 1)
            local_t = k / FPS
            buf = bytearray(bg3)
            # Wave axis
            mid_y = 294
            _fill_rect(buf, 46, mid_y, 604, mid_y + 1, (54, 72, 102))
            cf0, cf1, ca = _interp_frame(br_cont, fa)
            df0, df1, da = _interp_frame(br_disc, fa)
            # Continuum PDE curve (amber)
            prev = None
            for i in range(len(cf0)):
                vc = cf0[i] * (1.0 - ca) + cf1[i] * ca
                xp = 48 + int((i / (len(cf0) - 1)) * 552)
                yp = mid_y - int((vc / br_pk) * 145)
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], xp, yp, AMBER, thick=2)
                prev = (xp, yp)
            # 40 discrete masses (cyan squares)
            prev = None
            for i in range(len(df0)):
                vd = df0[i] * (1.0 - da) + df1[i] * da
                xp = 48 + int((i / (len(df0) - 1)) * 552)
                yp = mid_y - int((vd / br_pk) * 145)
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], xp, yp, CYAN, thick=1)
                _fill_rect(buf, xp - 3, yp - 3, xp + 4, yp + 4, CYAN)
                prev = (xp, yp)
            _draw_trace_plot(buf, 46, 502, 558, 76, [(br_l2, GREEN)], fa)
            l2_cur = br_l2[min(len(br_l2) - 1, int(round(fa * (len(br_l2) - 1))))]
            _draw_text(buf, 46, 588, f"N=40 MASSES  AMBER: PDE   CYAN: CHAIN   LIVE L2 ERR: {l2_cur:.3E} M", GREEN, scale=1)

            sf0, sf1, sa = _interp_frame(gs["frames"], fa)
            _blit_field_2d(buf, 712, 116, 460, 400, gs["nx"], gs["ny"], sf0, sf1, sa, gs_scale, LUT_BIO, False, fmap_gs, 2)
            _draw_trace_plot(buf, 672, 530, 560, 48, [(gs["v_means"], GREEN)], fa)
            _draw_text(buf, 672, 588, "DU=0.16 DV=0.08 F=0.038 K=0.060  ACTIVATOR MEAN <V>", GREEN, scale=1)

            _draw_header_and_footer(
                buf,
                "FOUR SCALES FRONTIER OPUS",
                "ACT III: EMERGENT CONTINUUM & TURING MORPHOGENESIS",
                f"T = {30.0 + local_t:.2F} S",
                (2 * n_act + k) / max(1, total_frames - 1),
                "ACT III / IV  |  PHONON BRIDGE + GRAY-SCOTT  |  1280X720 @ 30 FPS",
                GREEN,
            )
            _apply_chapter_banner(buf, local_t, "ACT III OF IV", "CONTINUUM & MORPHOGENESIS", "40-MASS PHONON-TO-WAVE BRIDGE  +  2D GRAY-SCOTT TURING PATTERNS", GREEN)
            proc.stdin.write(buf)

        # -------- ACT IV: 6-BODY BENT SWARM + 3+1 BSSN COLLAPSE --------
        bg4 = bytearray(bytes(BG_DARK) * (W * H))
        _draw_card(bg4, 22, 72, 626, 616, "6-BODY GRAVITATING SWARM (BEND A5.3 3 -> ESCAPE)", CORAL)
        _draw_card(bg4, 650, 72, 1258, 616, "3+1 BSSN BLACK-HOLE PUNCTURE (1+LOG LAPSE)", VIOLET)
        b_pal = (AMBER, CORAL, CYAN, GREEN, VIOLET, WHITE)
        # Fixed viewport framing around swarm escape region
        sw_cx, sw_cy, sw_sc = 0.0, 0.2, 42.0
        for k in range(n_act):
            fa = k / max(1, n_act - 1)
            local_t = k / FPS
            buf = bytearray(bg4)
            s_idx = min(len(swarm["times"]) - 1, int(round(fa * (len(swarm["times"]) - 1))))
            t_sw = swarm["times"][s_idx]
            pwr = swarm["powers"][s_idx]
            # Escape threshold line y = 4.2 m
            esc_py = 330 - int((swarm["esc_y"] - sw_cy) * sw_sc)
            _fill_rect(buf, 44, esc_py, 604, esc_py + 1, CORAL)
            _draw_text(buf, 48, esc_py - 12, "WATCH ESCAPE: ORB1.Y = 4.2 M", CORAL, scale=1)
            # Draw trails
            for bi in range(6):
                col = b_pal[bi]
                prev = None
                for j in range(s_idx + 1):
                    px_b = 324 + int((swarm["traj"][j][bi][0] - sw_cx) * sw_sc)
                    py_b = 330 - int((swarm["traj"][j][bi][1] - sw_cy) * sw_sc)
                    if 40 <= px_b < 610 and 106 <= py_b < 546:
                        if prev is not None:
                            _draw_line(buf, prev[0], prev[1], px_b, py_b, col, thick=1)
                        prev = (px_b, py_b)
                    else:
                        prev = None
                if prev is not None:
                    _fill_circle(buf, prev[0], prev[1], 7 if bi < 2 else 4, col)
            law_lbl = "1/R^3 (BENT A5.3 3)" if pwr == 3 else "1/R^2 (NEWTONIAN)"
            _fill_rect(buf, 42, 558, 606, 578, (54, 20, 30) if pwr == 3 else (18, 28, 46))
            _draw_text(buf, 52, 564, f"T={t_sw:.2F} S   LAW: {law_lbl}", CORAL if pwr == 3 else CYAN, scale=1)
            esc_lbl = f"ESCAPE TRIGGERED T={swarm['t_escape']:.2F} S" if (swarm["t_escape"] and t_sw >= swarm["t_escape"]) else "MONITORING ORB1.Y..."
            _draw_text(buf, 52, 588, esc_lbl, GREEN if "TRIGGERED" in esc_lbl else MUTED, scale=1)

            # BSSN radial lapse profile alpha(r)
            af0, af1, aa = _interp_frame(bssn["alpha"], fa)
            _fill_rect(buf, 672, 118, 1236, 464, (8, 12, 22))
            _draw_rect_border(buf, 672, 118, 1236, 464, BORDER_HI, thick=1)
            # Initial Schwarzschild slice reference (dashed dim)
            prev = None
            for i in range(len(bssn["r"])):
                xp = 684 + int((i / (len(bssn["r"]) - 1)) * 540)
                yp = 452 - int(max(0.0, min(1.0, bssn["alpha"][0][i])) * 316)
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], xp, yp, (66, 86, 118), thick=1)
                prev = (xp, yp)
            # Live collapsing lapse curve
            prev = None
            for i in range(len(bssn["r"])):
                av = af0[i] * (1.0 - aa) + af1[i] * aa
                xp = 684 + int((i / (len(bssn["r"]) - 1)) * 540)
                yp = 452 - int(max(0.0, min(1.0, av)) * 316)
                if prev is not None:
                    _draw_line(buf, prev[0], prev[1], xp, yp, VIOLET, thick=3)
                prev = (xp, yp)
            _draw_text(buf, 686, 128, "GRAY: INITIAL SLICE   VIOLET: 1+LOG COLLAPSING LAPSE ALPHA(R)", MUTED, scale=1)
            _draw_trace_plot(buf, 672, 488, 564, 86, [(bssn["lapse_min"], VIOLET), (bssn["ham_l2"], AMBER)], fa)
            bidx = min(len(bssn["lapse_min"]) - 1, int(round(fa * (len(bssn["lapse_min"]) - 1))))
            _draw_text(buf, 672, 588, f"LAPSE_MIN: {bssn['lapse_min'][bidx]:.4F}   HAMILTONIAN L2: {bssn['ham_l2'][bidx]:.4E}", VIOLET, scale=1)

            _draw_header_and_footer(
                buf,
                "FOUR SCALES FRONTIER OPUS",
                "ACT IV: BENT-LAW SWARM ESCAPE & 3+1 BSSN PUNCTURE COLLAPSE",
                f"T = {45.0 + local_t:.2F} S",
                (3 * n_act + k) / max(1, total_frames - 1),
                "ACT IV / IV  |  BENT GRAVITY + BSSN GR  |  1280X720 @ 30 FPS",
                VIOLET,
            )
            _apply_chapter_banner(buf, local_t, "ACT IV OF IV", "BENT GRAVITY & SPACETIME", "6-BODY SWARM (BEND A5.3 3)  +  3+1 BSSN BLACK-HOLE COLLAPSE", VIOLET)
            proc.stdin.write(buf)

        _close_ffmpeg_writer(proc, out_mp4, total_frames)
    except Exception:
        proc.kill()
        raise

    meta = {
        "film": "LONGFORM_FOUR_SCALES_FRONTIER_OPUS",
        "frames": total_frames,
        "duration_s": round(total_frames / FPS, 2),
        "bytes": out_mp4.stat().st_size,
        "swarm_t_escape": round(swarm["t_escape"], 3) if swarm["t_escape"] else None,
        "bssn_lapse_min_end": round(bssn["lapse_min"][-1], 5),
        "render_s": round(time.perf_counter() - t_start, 2),
    }
    (film_dir / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"[Film 3] DONE: {out_mp4} ({meta['bytes']} bytes in {meta['render_s']} s)")
    return meta


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render 3 long-form 1280x720 @ 30 fps HD cinema films.")
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument(
        "--only",
        choices=("cfd", "silencer", "opus", "all"),
        default="all",
        help="Which film(s) to render",
    )
    args = parser.parse_args(argv)
    results = []
    if args.only in ("cfd", "all"):
        results.append(render_film1_cfd(args.out_root))
    if args.only in ("silencer", "all"):
        results.append(render_film2_silencer(args.out_root))
    if args.only in ("opus", "all"):
        results.append(render_film3_opus(args.out_root))
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
