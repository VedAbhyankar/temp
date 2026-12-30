"""Render 6 signature 1080p companion films for the JK Zero Quantum Mechanics Volume II series.

Each film uses our pure-Python solvers and OpenGL 4.1 / HDR cinema renderer (`viz/film/mesh_cinema.py`
and `viz/film/render3d.py`) to visualize a landmark historical breakthrough from first principles:
  1. QM_01_PLANCK_BLACKBODY             — Planck quantized modes vs Rayleigh-Jeans UV catastrophe
  2. QM_10_SOMMERFELD_FINE_STRUCTURE    — Relativistic precessing Bohr-Sommerfeld rosette (A5.3 bend)
  3. QM_12_STERN_GERLACH_BEAM_SPLIT     — 3D Stern-Gerlach inhomogeneous magnet splitting silver atoms
  4. QM_16_DE_BROGLIE_PILOT_WAVE        — 3D OpenGL de Broglie standing matter wave interference
  5. QM_25_HEISENBERG_UMDEUTUNG_OSC     — Heisenberg 1925 quartic anharmonic oscillator phase space
  6. QM_38_SPIN_ZEEMAN_BLOCH_PRECESSION — 3D glowing Bloch sphere spin-1/2 precession & decoherence

Usage:
    QT_QPA_PLATFORM=offscreen /opt/anaconda3/envs/physics-engine/bin/python \
        tools/scene_tools/render_qm_films.py --out artifacts/films/qm_series
"""

from __future__ import annotations

import argparse
import cmath
import math
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.solvers.eigen_solver import EigenSolver1D
from simulation.solvers.lindblad import qubit_lindblad
from simulation.solvers.quantum import GrossPitaevskii2D
from viz.film import mesh_cinema, render3d, theme
from viz.film.wire_film import _platform, caption, smooth

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPen


def _open_ff(out_mp4: Path, width: int, height: int, fps: int) -> subprocess.Popen:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{width}x{height}", "-pix_fmt", "bgra", "-r", str(fps),
            "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )


def _write_frame(proc: subprocess.Popen, img: QImage) -> None:
    if img.format() != QImage.Format.Format_ARGB32 and img.format() != QImage.Format.Format_RGB32:
        img = img.convertToFormat(QImage.Format.Format_ARGB32)
    assert proc.stdin is not None
    proc.stdin.write(bytes(img.constBits()))


def _fade(f: int, n: int) -> float:
    if f < 14:
        return smooth(f / 14.0)
    if f >= n - 14:
        return smooth((n - 1 - f) / 14.0)
    return 1.0


def _render_qm01(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """Blackbody temperature sweep from 2800 K to 6500 K: Planck vs Rayleigh-Jeans."""
    s = h / 1080.0
    proc = _open_ff(out_mp4, w, h, fps)
    hc_k = 1.438776877e7  # nm * K
    for f in range(n):
        u = f / max(1, n - 1)
        temp = 2800.0 + 3700.0 * u
        img = QImage(w, h, QImage.Format.Format_ARGB32)
        img.fill(QColor(8, 12, 24))
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 01  /  1900",
            "Planck Blackbody Radiation vs UV Catastrophe",
            "Energy quantization h*nu suppresses the divergent classical Rayleigh-Jeans tail",
            [("Temperature T", f"{temp:.0f} K"), ("Wien peak", f"{2.8978e6 / temp:.0f} nm"), ("Modes", "8*pi*nu^2 / c^3")],
            alpha=_fade(f, n),
        )
        pl = QRectF(140 * s, 210 * s, w - 280 * s, h - 380 * s)
        p.setBrush(QColor(12, 18, 34))
        p.setPen(QPen(QColor(100, 116, 139, 140), 1.5 * s))
        p.drawRect(pl)
        pts_p, pts_rj = [], []
        h_p = 6.62607015e-34
        c_v = 2.99792458e8
        k_b = 1.380649e-23
        max_b = 4.2e13
        for k in range(1, 160):
            lam_nm = 120.0 + k * 14.0
            lam = lam_nm * 1e-9
            x = (h_p * c_v) / (lam * k_b * temp)
            bp = (2.0 * h_p * c_v * c_v / lam**5) / (math.exp(min(x, 60.0)) - 1.0)
            brj = 2.0 * c_v * k_b * temp / lam**4
            px = pl.left() + pl.width() * k / 160.0
            pts_p.append(QPointF(px, pl.bottom() - pl.height() * min(1.0, bp / max_b)))
            pts_rj.append(QPointF(px, pl.bottom() - pl.height() * min(1.0, brj / max_b)))
        for pts, col, dash in ((pts_rj, QColor(251, 146, 60), True), (pts_p, QColor(56, 189, 248), False)):
            pen = QPen(col, 3.6 * s)
            if dash:
                pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            for a, b in zip(pts, pts[1:]):
                p.drawLine(a, b)
        p.setPen(QColor(56, 189, 248))
        p.setFont(theme.readout_font(18 * s))
        p.drawText(QPointF(pl.right() - 280 * s, pl.top() + 38 * s), "— Planck (quantized)")
        p.setPen(QColor(251, 146, 60))
        p.drawText(QPointF(pl.right() - 280 * s, pl.top() + 68 * s), "-- Rayleigh-Jeans")
        caption(p, w, h, f"At T = {temp:.0f} K, Planck's quantized curve peaks near {2.8978e6 / temp:.0f} nm while classical theory diverges.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def _render_qm10(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """Sommerfeld relativistic precessing rosette in 3D OpenGL."""
    r, pr, phi = 1.0, 0.0, 0.0
    l_ang, rel, dt = 0.72, 0.048, 0.018
    trail = []
    for _ in range(n * 3):
        trail.append((r * math.cos(phi) * 5.0, 0.0, r * math.sin(phi) * 5.0))
        ir = 1.0 / max(r, 0.22)
        pr += ((l_ang * l_ang) * ir**3 - ir**2 - 3.0 * rel * (l_ang * l_ang) * ir**4) * dt
        r += pr * dt
        phi += l_ang * ir * ir * dt
    proc = _open_ff(out_mp4, w, h, fps)
    for f in range(n):
        u = f / max(1, n - 1)
        idx = max(2, int(u * (len(trail) - 1)))
        sub = trail[: idx + 1]
        st = max(1, len(sub) // 260)
        rib = [((sub[k][0], 0.0, sub[k][2]), 0.08, (0.30, 0.80, 1.0, 0.18 + 0.82 * k / len(sub))) for k in range(0, len(sub), st)]
        spheres = [(0.0, 0.0, 0.0, 0.65, 1.0, 0.80, 0.35, 2.0), (*sub[-1], 0.30, 0.28, 0.88, 1.0, 1.6)]
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=w, height=h, cam_target=(0.0, 0.0, 0.0), cam_radius=20.0,
            cam_az=-25.0 + 70.0 * u, cam_el=46.0 - 12.0 * u, spheres=spheres, ribbons=[rib],
            ground=(-1.5, 2.0, (0.14, 0.22, 0.38), (0.0, 0.0, 0.0)), exposure=1.08, bloom=0.5, fade=_fade(f, n),
        )
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 10  /  1916",
            "Sommerfeld Relativistic Fine Structure",
            "Special-relativistic mass variation shifts perihelion into a precessing rosette",
            [("Precession", f"{math.degrees(phi):.0f} deg"), ("Order", "(Z*alpha)^4")],
            alpha=_fade(f, n),
        )
        caption(p, w, h, "Closed Kepler ellipses open into rosettes under special relativity — lifting orbital degeneracy.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def _render_qm12(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """3D Stern-Gerlach beam splitting through inhomogeneous magnetic gradient."""
    proc = _open_ff(out_mp4, w, h, fps)
    for f in range(n):
        u = f / max(1, n - 1)
        x_head = -8.0 + 16.0 * u
        t_in = max(0.0, min(1.0, (x_head + 4.0) / 8.0))
        y_up = 2.6 * t_in * t_in
        y_dn = -2.6 * t_in * t_in
        spheres = [
            (x_head, y_up, 0.0, 0.36, 0.32, 0.85, 1.0, 2.0),
            (x_head, y_dn, 0.0, 0.36, 1.0, 0.45, 0.25, 2.0),
        ]
        rib_up, rib_dn = [], []
        for k in range(60):
            s_u = k / 59.0 * u
            xk = -8.0 + 16.0 * s_u
            tk = max(0.0, min(1.0, (xk + 4.0) / 8.0))
            rib_up.append(((xk, 2.6 * tk * tk, 0.0), 0.07, (0.32, 0.85, 1.0, 0.85)))
            rib_dn.append(((xk, -2.6 * tk * tk, 0.0), 0.07, (1.0, 0.45, 0.25, 0.85)))
        # Pole markers
        rib_pole_t = [((-4.0, 4.0, -1.2), 0.08, (0.85, 0.88, 0.95, 0.6)), ((4.0, 4.0, -1.2), 0.08, (0.85, 0.88, 0.95, 0.6))]
        rib_pole_b = [((-4.0, -4.0, -1.2), 0.08, (0.85, 0.88, 0.95, 0.6)), ((4.0, -4.0, -1.2), 0.08, (0.85, 0.88, 0.95, 0.6))]
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=w, height=h, cam_target=(0.0, 0.0, 0.0), cam_radius=20.0,
            cam_az=-22.0 + 44.0 * u, cam_el=14.0, spheres=spheres, ribbons=[rib_up, rib_dn, rib_pole_t, rib_pole_b],
            ground=(-4.6, 2.0, (0.12, 0.20, 0.34), (0.0, 0.0, 0.0)), exposure=1.08, bloom=0.52, fade=_fade(f, n),
        )
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 12  /  1922",
            "Stern-Gerlach Space Quantization",
            "Inhomogeneous magnetic gradient splits neutral silver atoms into m_s = +1/2 and -1/2",
            [("Spin projections", "2 (no center)"), ("Magnet", "dB_z / dz > 0")],
            alpha=_fade(f, n),
        )
        caption(p, w, h, "Zero intensity at the center: two crisp spin-1/2 spots replace the classical continuous smear.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def _render_qm16(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """3D OpenGL de Broglie standing matter wave in harmonic trap."""
    nx, ny = 24, 24
    length = 8.0
    dx = dy = length / nx
    x0 = y0 = -0.5 * length
    psi = []
    pot = []
    for j in range(ny):
        y = y0 + (j + 0.5) * dy
        for i in range(nx):
            x = x0 + (i + 0.5) * dx
            psi.append(math.exp(-((x - 0.8) ** 2 + y * y) / 1.1) * cmath.exp(1j * 1.6 * y))
            pot.append(0.35 * (x * x + y * y))
    nrm = math.sqrt(sum(abs(z) ** 2 for z in psi) * dx * dy)
    psi = [z / nrm for z in psi]
    gpe = GrossPitaevskii2D(x0, y0, dx, dy, nx, ny, psi, pot, g=0.0, mass=1.0, hbar=1.0, boundary="periodic")
    proc = _open_ff(out_mp4, w, h, fps)
    for f in range(n):
        gpe.step(0.03)
        raw = gpe._linear.psi
        dens = [abs(z) ** 2 for z in raw]
        pk = max(dens) or 1.0
        heights = [4.6 * d / pk for d in dens]
        cols = [mesh_cinema.phase_rgb01(math.atan2(z.imag, z.real), d / pk) for z, d in zip(raw, dens)]
        glows = [0.06 + 0.42 * (d / pk) for d in dens]
        mesh = mesh_cinema.heightfield_mesh(nx, ny, heights, cols, x_span=15.0, z_span=15.0, y_offset=-1.2, glows=glows, upsample=2)
        u = f / max(1, n - 1)
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=w, height=h, cam_target=(0.0, 0.2, 0.0), cam_radius=21.0,
            cam_az=-35.0 + 70.0 * u, cam_el=34.0, mesh=mesh, exposure=1.08, bloom=0.48, fade=_fade(f, n),
        )
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 16  /  1924",
            "de Broglie Matter-Wave Interference",
            "Confined 2D quantum wavepacket: height = |psi|^2, color = phase arg(psi)",
            [("Norm ||psi||^2", f"{gpe.norm():.5f}"), ("t", f"{gpe.t:.2f} s")],
            alpha=_fade(f, n),
        )
        caption(p, w, h, "Self-interference of de Broglie phase waves quantizes closed atomic orbits naturally.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def _render_qm25(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """Heisenberg 1925 Umdeutung: anharmonic phase space + EigenSolver1D discrete spectrum."""
    s = h / 1080.0
    h_vals, _ = EigenSolver1D(-5.5, 5.5, 100, lambda x: 0.5 * x * x).solve(n_states=6)
    a_vals, _ = EigenSolver1D(-5.5, 5.5, 100, lambda x: 0.5 * x * x + 0.35 * x**4).solve(n_states=6)
    x, v = 1.4, 0.0
    dt = 0.025
    pts = []
    proc = _open_ff(out_mp4, w, h, fps)
    for f in range(n):
        pts.append((x, v))
        a = -4.0 * x - 6.0 * x**3
        v += 0.5 * a * dt
        x += v * dt
        v += 0.5 * (-4.0 * x - 6.0 * x**3) * dt
        img = QImage(w, h, QImage.Format.Format_ARGB32)
        img.fill(QColor(8, 12, 24))
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 25  /  1925",
            "Heisenberg Umdeutung: Anharmonic Oscillator",
            "Left: classical nonlinear phase space  |  Right: discrete EigenSolver1D levels",
            [("Harmonic E_0", f"{h_vals[0]:.3f}"), ("Anharm E_0", f"{a_vals[0]:.3f}")],
            alpha=_fade(f, n),
        )
        mesh_cinema.draw_phase_inset(p, QRectF(72 * s, 210 * s, 780 * s, 600 * s), "PHASE SPACE (q, p)", pts, [], s)
        # Spectrum bars
        sr = QRectF(940 * s, 210 * s, 880 * s, 600 * s)
        p.setBrush(QColor(12, 18, 34))
        p.setPen(QPen(QColor(100, 116, 139, 130), 1.4 * s))
        p.drawRoundedRect(sr, 12 * s, 12 * s)
        emax = max(a_vals) * 1.1
        for k in range(len(h_vals)):
            yh = sr.bottom() - 40 * s - (sr.height() - 100 * s) * (h_vals[k] / emax)
            ya = sr.bottom() - 40 * s - (sr.height() - 100 * s) * (a_vals[k] / emax)
            p.setPen(QPen(QColor(56, 189, 248), 3.2 * s))
            p.drawLine(QPointF(sr.left() + 80 * s, yh), QPointF(sr.center().x() - 40 * s, yh))
            p.setPen(QPen(QColor(251, 146, 60), 3.2 * s))
            p.drawLine(QPointF(sr.center().x() + 40 * s, ya), QPointF(sr.right() - 80 * s, ya))
        p.setPen(QColor(56, 189, 248))
        p.setFont(theme.readout_font(18 * s))
        p.drawText(QPointF(sr.left() + 100 * s, sr.top() + 44 * s), "Harmonic E_n = n+1/2")
        p.setPen(QColor(251, 146, 60))
        p.drawText(QPointF(sr.center().x() + 60 * s, sr.top() + 44 * s), "Quartic (lambda=0.35)")
        caption(p, w, h, "Discarding classical orbits for transition arrays born from the anharmonic oscillator produced matrix mechanics.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def _render_qm38(renderer, out_mp4: Path, w: int, h: int, fps: int, n: int) -> None:
    """3D Bloch sphere precession and GKSL decoherence for electron spin-1/2."""
    sol = qubit_lindblad(omega=3.2, drive=1.0, gamma_relax=0.18, gamma_dephase=0.25, theta0=1.45, phi0=0.0)
    bloch_hist = [sol.bloch()]
    pur_hist = [sol.purity()]
    s = h / 1080.0
    proc = _open_ff(out_mp4, w, h, fps)
    for f in range(n):
        sol.step(0.04)
        bloch_hist.append(sol.bloch())
        pur_hist.append(sol.purity())
        bx, by, bz = bloch_hist[-1]
        rib = [((p[0] * 5.0, p[2] * 5.0, p[1] * 5.0), 0.08, (0.30, 0.85, 1.0, 0.15 + 0.85 * k / len(bloch_hist)))
               for k, p in enumerate(bloch_hist)]
        vec = [((0.0, 0.0, 0.0), 0.11, (1.0, 0.80, 0.25, 0.95)), ((bx * 5.0, bz * 5.0, by * 5.0), 0.11, (1.0, 0.80, 0.25, 0.95))]
        spheres = [
            (0.0, 0.0, 0.0, 0.22, 0.9, 0.9, 0.95, 0.8),
            (bx * 5.0, bz * 5.0, by * 5.0, 0.40, 1.0, 0.78, 0.22, 2.2),
        ]
        # Equator ring
        eq = [((5.0 * math.cos(2 * math.pi * k / 64), 0.0, 5.0 * math.sin(2 * math.pi * k / 64)), 0.04, (0.45, 0.58, 0.78, 0.5)) for k in range(65)]
        u = f / max(1, n - 1)
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=w, height=h, cam_target=(0.0, 0.0, 0.0), cam_radius=16.5,
            cam_az=-30.0 + 90.0 * u, cam_el=22.0, spheres=spheres, ribbons=[rib, vec, eq],
            exposure=1.08, bloom=0.52, fade=_fade(f, n),
        )
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            p, w, h, "QM EP 38  /  1925",
            "Electron Spin-1/2 & GKSL Decoherence",
            "3D Bloch vector spiraling inward under coherent Larmor drive, T1 relaxation, and T2 dephasing",
            [("Purity Tr(rho^2)", f"{pur_hist[-1]:.4f}"), ("Entropy S(rho)", f"{sol.entropy():.4f}"), ("<sigma_z>", f"{bz:+.3f}")],
            alpha=_fade(f, n),
        )
        mesh_cinema.draw_curve_inset(
            p, QRectF(48 * s, h - 355 * s, 400 * s, 170 * s),
            "PURITY DECAY Tr(rho^2)",
            [("purity", pur_hist, QColor(52, 211, 153))],
            s, ylabel="1.0 pure -> 0.5 mixed",
        )
        caption(p, w, h, "Intrinsic electron spin (g = 2) completes the leap from classical planetary orbits to SU(2) Hilbert space.", _fade(f, n))
        p.end()
        _write_frame(proc, img)
    proc.stdin.close()
    assert proc.wait() == 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render 6 signature 1080p QM Volume II companion films.")
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts" / "films" / "qm_series")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--seconds", type=float, default=6.0)
    args = parser.parse_args(argv)

    _platform()
    app = QGuiApplication.instance() or QGuiApplication([])
    renderer = render3d.Renderer(args.width, args.height)
    n_frames = max(24, int(round(args.seconds * args.fps)))
    args.out.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("QM_01_PLANCK_BLACKBODY", _render_qm01),
        ("QM_10_SOMMERFELD_FINE_STRUCTURE", _render_qm10),
        ("QM_12_STERN_GERLACH_BEAM_SPLIT", _render_qm12),
        ("QM_16_DE_BROGLIE_PILOT_WAVE", _render_qm16),
        ("QM_25_HEISENBERG_UMDEUTUNG_OSCILLATOR", _render_qm25),
        ("QM_38_SPIN_ZEEMAN_BLOCH_PRECESSION", _render_qm38),
    ]
    t0 = time.perf_counter()
    for name, fn in jobs:
        out_mp4 = args.out / f"{name}.mp4"
        print(f"Rendering {name} ...", flush=True)
        fn(renderer, out_mp4, args.width, args.height, args.fps, n_frames)
    print(f"ALL 6 QM COMPANION FILMS DONE in {time.perf_counter() - t0:.1f}s -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
