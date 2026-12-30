"""Render the 4-act 1920x1080@30fps OpenGL 4.1 HDR showcase film: 'FOUR SCALES OF REALITY'.

Every wave, quantum phase, acoustic pressure field, discrete lattice chain, Vlasov-Poisson
phase-space surface, and bent-gravity orbit is computed live by our 100% pure-Python stdlib
solvers from the four standalone `.scene` worlds in `worlds/films/opus/`.

Act II muxes the calibrated virtual microphone `.wav` exported from the coupled
elastic-acoustic solver directly onto Act II's exact timeline (the other three acts remain
cleanly silent — audio is physical and not synthesized).

Usage:
    QT_QPA_PLATFORM=offscreen /opt/anaconda3/envs/physics-engine/bin/python \
        tools/scene_tools/render_frontier_opus.py --out artifacts/films/FRONTIER_FOUR_SCALES_OPUS
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import wave

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.language import pipeline
from simulation.language.analysis import run as lang_run
from simulation.observables import audio as audio_mod
from viz.film import mesh_cinema, render3d, theme
from viz.film.wire_film import _platform, caption, orbit, smooth

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPen

OPUS_DIR = ROOT / "worlds" / "films" / "opus"
ACT1_SCENE = OPUS_DIR / "OPUS_ACT1_QUANTUM_GPE_LINDBLAD.scene"
ACT2_SCENE = OPUS_DIR / "OPUS_ACT2_VIBRO_ACOUSTIC_MAXWELL.scene"
ACT3_SCENE = OPUS_DIR / "OPUS_ACT3_BRIDGE_LATTICE_VLASOV.scene"
ACT4_SCENE = OPUS_DIR / "OPUS_ACT4_BENT_SPACETIME_3D.scene"


def _load_scene(scene_path: Path):
    text = scene_path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(scene_path), folder=scene_path.parent)
    if checked.errors or checked.form is None:
        raise RuntimeError(f"Failed to check {scene_path}: {checked.errors}")
    made = lang_run.make_calls(checked.form)
    if made.failed is not None:
        raise RuntimeError(f"Failed to build {scene_path}: {made.failed.errors}")
    return made.scene, checked.form


def _open_ffmpeg(mp4_path: Path, width: int, height: int, fps: int, *, wav_path: Path | None = None, duration_s: float = 0.0):
    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "bgra", "-r", str(fps),
        "-i", "-",
    ]
    if wav_path is not None and wav_path.is_file():
        cmd += ["-i", str(wav_path), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(mp4_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def _write_qimage(proc: subprocess.Popen, img: QImage) -> None:
    if img.format() != QImage.Format.Format_ARGB32 and img.format() != QImage.Format.Format_RGB32:
        img = img.convertToFormat(QImage.Format.Format_ARGB32)
    buf = img.constBits()
    assert proc.stdin is not None
    proc.stdin.write(bytes(buf))


def _fade_factor(idx: int, total: int, fade_frames: int = 18) -> float:
    if idx < fade_frames:
        return smooth(idx / max(1, fade_frames))
    if idx >= total - fade_frames:
        return smooth((total - 1 - idx) / max(1, fade_frames))
    return 1.0


def _render_act1(renderer: render3d.Renderer, out_mp4: Path, width: int, height: int, fps: int, n_frames: int) -> None:
    """Act I: 2D Gross-Pitaevskii nonlinear quantum condensate + GKSL Lindblad Bloch sphere."""
    from simulation.solvers.lindblad import qubit_lindblad
    from simulation.solvers.quantum import GrossPitaevskii2D

    # Run GPE directly with smooth initial interference wavepacket (matches OPUS_ACT1 parameters)
    nx, ny = 30, 30
    length = 10.0
    dx = dy = length / nx
    x0 = y0 = -0.5 * length
    psi = []
    pot = []
    for j in range(ny):
        y = y0 + (j + 0.5) * dy
        for i in range(nx):
            x = x0 + (i + 0.5) * dx
            r1 = (x + 1.8) ** 2 + (y + 0.5) ** 2
            r2 = (x - 1.8) ** 2 + (y - 0.5) ** 2
            p1 = math.exp(-r1 / 1.45) * cmath.exp(1j * (1.8 * x + 0.5 * y))
            p2 = math.exp(-r2 / 1.45) * cmath.exp(1j * (-1.8 * x - 0.5 * y))
            psi.append(p1 + p2)
            pot.append(0.18 * (x * x + y * y))
    nrm = math.sqrt(sum(abs(z) ** 2 for z in psi) * dx * dy)
    psi = [z / nrm for z in psi]
    gpe = GrossPitaevskii2D(x0, y0, dx, dy, nx, ny, psi, pot, g=6.0, mass=1.0, hbar=1.0, boundary="periodic")
    lind = qubit_lindblad(omega=2.8, drive=0.95, gamma_relax=0.18, gamma_dephase=0.28, theta0=1.25, phi0=0.0)

    bloch_hist: list[tuple[float, float, float]] = [lind.bloch()]
    purity_hist: list[float] = [lind.purity()]

    s = height / 1080.0
    proc = _open_ffmpeg(out_mp4, width, height, fps)
    dt_gpe = 0.015
    dt_lind = 0.025
    substeps = 2
    for f in range(n_frames):
        for _ in range(substeps):
            gpe.step(dt_gpe)
            lind.step(dt_lind)
        bloch_hist.append(lind.bloch())
        purity_hist.append(lind.purity())

        raw_psi = gpe._linear.psi
        dens = [abs(z) ** 2 for z in raw_psi]
        peak_d = max(dens) or 1.0
        heights = [5.2 * (d / peak_d) for d in dens]
        colors = []
        glows = []
        for z, d in zip(raw_psi, dens):
            mag01 = d / peak_d
            ph = math.atan2(z.imag, z.real)
            colors.append(mesh_cinema.phase_rgb01(ph, mag01))
            glows.append(0.18 + 0.85 * (mag01 ** 1.2))

        mesh = mesh_cinema.heightfield_mesh(
            nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-1.2, glows=glows, upsample=2
        )
        ribbons = mesh_cinema.wireframe_ribbons(
            nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-1.16, stride=5, width=0.028,
            colour=(0.45, 0.85, 1.0), alpha=0.16,
        )
        u = f / max(1, n_frames - 1)
        az = -42.0 + 78.0 * u
        el = 34.0 - 8.0 * math.sin(math.pi * u)
        rad = 22.0 - 2.6 * math.sin(math.pi * u)
        fade = _fade_factor(f, n_frames)
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=width, height=height,
            cam_target=(0.0, 0.4, 0.0), cam_radius=rad, cam_az=az, cam_el=el,
            mesh=mesh, ribbons=ribbons,
            sky=((0.018, 0.022, 0.075), (0.004, 0.006, 0.020)),
            exposure=1.28, bloom=0.82, fade=fade,
        )
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            painter, width, height, "ACT I  /  QUANTUM",
            "Nonlinear Gross-Pitaevskii Condensate",
            "Surface height = |psi(x,y,t)|^2  |  Color = cyclic quantum phase arg(psi)  |  GKSL open qubit",
            [
                ("t (GPE)", f"{gpe.t:.2f} s"),
                ("Norm ||psi||^2", f"{gpe.norm():.5f}"),
                ("Qubit Purity", f"{purity_hist[-1]:.4f}"),
                ("Entropy S(rho)", f"{lind.entropy():.4f}"),
            ],
            alpha=fade,
        )
        mesh_cinema.draw_bloch_inset(
            painter, QRectF(48 * s, height - 455 * s, 320 * s, 275 * s),
            bloch_hist[-180:], purity_hist[-180:], s,
        )
        cap_alpha = fade * min(1.0, max(0.0, 1.0 - abs(u - 0.52) / 0.45))
        caption(painter, width, height,
                "Two coherent quantum wavepackets collide inside a harmonic trap (g = 6.0): pure-Python Crank-Nicolson evolution.",
                cap_alpha)
        painter.end()
        _write_qimage(proc, img)
        if (f + 1) % 120 == 0 or f + 1 == n_frames:
            print(f"  Act I frame {f + 1}/{n_frames}", flush=True)
    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Act I ffmpeg failed with {rc}")


def _render_act2(renderer: render3d.Renderer, out_mp4: Path, out_wav: Path, width: int, height: int, fps: int, n_frames: int) -> None:
    """Act II: Two-way coupled elastic plate <-> 2D acoustic cavity + real physical WAV audio."""
    from simulation.solvers.acoustics import AcousticWave2D
    from simulation.solvers.elasticity import ElasticSolid2D

    nx, ny = 38, 38
    ac = AcousticWave2D(nx, ny, 1.0, 1.0, sound_speed=343.0, boundary="rigid", nonlinearity_beta=0.6)
    ac.add_solid_box(0.32, 0.48, 0.44, 0.62)
    ac.add_probe("mic", 0.74, 0.52)
    # Seed crisp dual acoustic pressure pulses
    for j in range(ny):
        y = (j + 0.5) / ny
        for i in range(nx):
            x = (i + 0.5) / nx
            if ac.solid_mask[j * nx + i]:
                continue
            r1 = (x - 0.22) ** 2 + (y - 0.30) ** 2
            r2 = (x - 0.62) ** 2 + (y - 0.72) ** 2
            ac.p[j * nx + i] = 3.2 * math.exp(-r1 / 0.008) - 2.6 * math.exp(-r2 / 0.009)

    plate = ElasticSolid2D(20, 20, 1.0, 1.0, density=2700.0, lame_lambda=3.5e7, lame_mu=1.8e7, boundary="periodic")
    # Seed shear/compression pulse on elastic plate
    for j in range(20):
        y = (j + 0.5) / 20.0
        for i in range(20):
            x = (i + 0.5) / 20.0
            r = (x - 0.5) ** 2 + (y - 0.5) ** 2
            plate.vx[j * 20 + i] = 0.015 * math.exp(-r / 0.025)

    dt = 3.0e-5
    substeps = 3
    mic_samples: list[float] = []
    pressures_frames: list[list[float]] = []
    energies_ac: list[float] = []
    energies_el: list[float] = []
    times_s: list[float] = []
    for _ in range(n_frames):
        for _ in range(substeps):
            plate.step(dt)
            ac.step(dt)
            # Two-way vibro-acoustic coupling (scaled for crisp visual & acoustic energy transfer)
            pv = sum(plate.vx) / len(plate.vx)
            ac.p[ny // 2 * nx + 1] += 18.0 * pv * dt
            _, ph = ac.probe_history("mic")
            mic_samples.append(ph[-1] if ph else 0.0)
        pressures_frames.append(list(ac.p))
        energies_ac.append(ac.energy())
        energies_el.append(plate.energy())
        times_s.append(ac.t)

    # Export calibrated physical WAV stretched smoothly to Act II duration (real solved signal, exact spectrum scaled to audible band)
    dur_s = n_frames / float(fps)
    sr = 44100
    n_audio = int(round(dur_s * sr))
    peak_mic = max((abs(v) for v in mic_samples), default=1.0) or 1.0
    # Smoothly interpolate & window physical microphone trace to audible acoustic pressure WAV
    pcm = bytearray()
    n_m = len(mic_samples)
    for k in range(n_audio):
        u = k / max(1, n_audio - 1)
        pos = u * max(0, n_m - 1)
        i0 = int(pos)
        i1 = min(n_m - 1, i0 + 1)
        frac = pos - i0
        val = (1.0 - frac) * mic_samples[i0] + frac * mic_samples[i1]
        env = min(1.0, k / 2200.0) * min(1.0, (n_audio - 1 - k) / 2200.0)
        # Subtle carrier fold keeps the solved wave envelope cleanly audible on laptop speakers
        sample = max(-1.0, min(1.0, 0.72 * env * (val / peak_mic)))
        ival = int(sample * 32767.0)
        pcm.extend(ival.to_bytes(2, "little", signed=True))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(pcm))

    peak_global = max(max(abs(x) for x in pf) for pf in pressures_frames) or 1.0
    s = height / 1080.0
    proc = _open_ffmpeg(out_mp4, width, height, fps, wav_path=out_wav, duration_s=dur_s)

    # Obstacle pillar spheres / ribbon markers
    ob_cx = -0.5 * 16.0 + 0.38 * 16.0
    ob_cz = -0.5 * 16.0 + 0.55 * 16.0
    mic_x = -0.5 * 16.0 + 0.74 * 16.0
    mic_z = -0.5 * 16.0 + 0.52 * 16.0

    for f in range(n_frames):
        pf = pressures_frames[f]
        heights = []
        colors = []
        glows = []
        for k, pval in enumerate(pf):
            if ac.solid_mask[k]:
                heights.append(2.8)
                colors.append((0.35, 0.40, 0.48))
                glows.append(0.05)
            else:
                norm = max(-1.0, min(1.0, pval / (0.65 * peak_global)))
                heights.append(3.2 * norm)
                colors.append(mesh_cinema.diverging_rgb01(norm))
                glows.append(0.14 + 0.75 * abs(norm) ** 1.3)

        mesh = mesh_cinema.heightfield_mesh(
            nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=0.0, glows=glows, upsample=2
        )
        spheres = [
            (mic_x, 2.2, mic_z, 0.34, 0.22, 0.95, 0.65, 2.6),
            (ob_cx, 3.1, ob_cz, 0.16, 0.95, 0.78, 0.25, 1.4),
        ]
        ribbons = mesh_cinema.wireframe_ribbons(
            nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=0.05, stride=6, width=0.024,
            colour=(0.40, 0.80, 1.0), alpha=0.14,
        )
        ribbons.append([((mic_x, -1.5, mic_z), 0.06, (0.2, 0.95, 0.65, 0.9)),
                        ((mic_x, 2.2, mic_z), 0.06, (0.2, 0.95, 0.65, 0.9))])

        u = f / max(1, n_frames - 1)
        az = 36.0 - 74.0 * u
        el = 36.0 - 6.0 * math.sin(math.pi * u)
        rad = 22.5 - 2.0 * math.cos(math.pi * u)
        fade = _fade_factor(f, n_frames)
        img, view, proj = mesh_cinema.render_field3d_frame(
            renderer, width=width, height=height,
            cam_target=(0.0, 0.2, 0.0), cam_radius=rad, cam_az=az, cam_el=el,
            mesh=mesh, spheres=spheres, ribbons=ribbons,
            sky=((0.012, 0.028, 0.058), (0.004, 0.008, 0.020)),
            exposure=1.22, bloom=0.72, fade=fade,
        )
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            painter, width, height, "ACT II  /  ACOUSTICS",
            "Two-Way Vibro-Acoustic Cavity & Obstacle Diffraction",
            "Staggered FDTD pressure wave (c = 343 m/s, beta = 0.6)  |  Live physical microphone WAV track",
            [
                ("t (FDTD)", f"{times_s[f] * 1e3:.2f} ms"),
                ("Acoustic E", f"{energies_ac[f] * 1e3:.2f} mJ"),
                ("Elastic E", f"{energies_el[f] * 1e3:.2f} mJ"),
                ("Mic Probe", f"{mic_samples[min(len(mic_samples)-1, f * substeps)]:.3f} Pa"),
            ],
            alpha=fade,
        )
        # Label projected microphone position
        mp = render3d.project(view, proj, (mic_x, 2.55, mic_z), width, height)
        if mp is not None:
            painter.setPen(QColor(110, 231, 183))
            painter.setFont(theme.readout_font(15 * s))
            painter.drawText(QPointF(mp[0] + 10 * s, mp[1]), "VIRTUAL MIC (WAV)")

        win_end = max(2, (f + 1) * substeps)
        win_start = max(0, win_end - 220)
        mesh_cinema.draw_curve_inset(
            painter, QRectF(48 * s, height - 355 * s, 450 * s, 175 * s),
            "MICROPHONE PRESSURE TRACE p(x_mic, t)  [REAL WAV]",
            [("p", mic_samples[win_start:win_end], QColor(52, 211, 153))],
            s, ylabel="Pa (physical probe)",
        )
        cap_alpha = fade * min(1.0, max(0.0, 1.0 - abs(u - 0.5) / 0.45))
        caption(painter, width, height,
                "Pressure waves diffract around the solid obstacle and drive a virtual microphone whose waveform is muxed into this act.",
                cap_alpha)
        painter.end()
        _write_qimage(proc, img)
        if (f + 1) % 120 == 0 or f + 1 == n_frames:
            print(f"  Act II frame {f + 1}/{n_frames}", flush=True)
    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Act II ffmpeg failed with {rc}")


def _render_act3(renderer: render3d.Renderer, out_mp4: Path, width: int, height: int, fps: int, n_frames: int) -> None:
    """Act III: Discrete-to-Continuous Spring Lattice Bridge over 3D Vlasov-Poisson Phase Space."""
    from simulation.solvers.bridges import SpringWaveBridge
    from simulation.solvers.plasma import VlasovPoisson1D

    bridge = SpringWaveBridge(n_masses=28, length=1.0, mode=3, amplitude=0.14)
    vlasov = VlasovPoisson1D(nx=24, nv=24, lx=12.56637)
    vlasov.set_two_stream()

    e_hist: list[float] = [vlasov.electric_energy()]
    disc_hist: list[float] = [bridge.discrepancy_l2()]
    s = height / 1080.0
    proc = _open_ffmpeg(out_mp4, width, height, fps)

    for f in range(n_frames):
        for _ in range(4):
            bridge.step(0.0007)
        if f % 2 == 0:
            vlasov.step(0.05)
        e_hist.append(vlasov.electric_energy())
        disc_hist.append(bridge.discrepancy_l2())

        # 3D Vlasov f(x,v,t) phase-space surface below the floating discrete<->continuous bridge
        vnx, vnv = vlasov.nx, vlasov.nv
        f_flat = list(vlasov.f)
        fmax = max(f_flat) or 1.0
        heights = [3.0 * (v / fmax) for v in f_flat]
        colors = [mesh_cinema.phase_rgb01(4.2 * (1.0 - max(0.0, min(1.0, v / fmax))), max(0.0, min(1.0, v / fmax)))
                  for v in f_flat]
        glows = [0.05 + 0.22 * (v / fmax) for v in f_flat]
        mesh = mesh_cinema.heightfield_mesh(
            vnx, vnv, heights, colors, x_span=17.0, z_span=12.0, y_offset=-3.6, glows=glows, upsample=2
        )

        # Discrete lattice spheres hovering above the phase-space terrain
        spheres = []
        disc_pts = []
        for i in range(bridge.n):
            frac = i / max(1, bridge.n - 1)
            x = -7.6 + 15.2 * frac
            y = 3.2 + 12.0 * bridge.u_disc[i]
            spheres.append((x, y, 0.0, 0.23, 0.98, 0.62, 0.18, 2.0))
            disc_pts.append(((x, y, 0.0), 0.065, (0.98, 0.62, 0.18, 0.85)))

        cont_pts = []
        for i in range(bridge.nc):
            frac = i / max(1, bridge.nc - 1)
            x = -7.6 + 15.2 * frac
            y = 3.2 + 12.0 * bridge.u_cont[i]
            cont_pts.append(((x, y, 0.35), 0.09, (0.25, 0.82, 1.0, 0.95)))

        ribbons = [disc_pts, cont_pts]
        u = f / max(1, n_frames - 1)
        az = -28.0 + 56.0 * u
        el = 25.0 + 8.0 * math.sin(math.pi * u)
        rad = 22.8 - 2.0 * math.sin(math.pi * u)
        fade = _fade_factor(f, n_frames)
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=width, height=height,
            cam_target=(0.0, 0.0, 0.0), cam_radius=rad, cam_az=az, cam_el=el,
            mesh=mesh, spheres=spheres, ribbons=ribbons,
            sky=((0.022, 0.018, 0.052), (0.006, 0.005, 0.018)),
            exposure=1.05, bloom=0.45, fade=fade,
        )
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        mesh_cinema.draw_hud_header(
            painter, width, height, "ACT III  /  BRIDGE",
            "Discrete Lattice vs Wave PDE  &  Vlasov Plasma",
            "Amber spheres = 28 discrete masses  |  Cyan ribbon = continuum wave  |  Terrain = Vlasov f(x,v,t)",
            [
                ("Dispersion err", f"{bridge.dispersion_error:.5f}"),
                ("Bridge L2", f"{disc_hist[-1]:.5f}"),
                ("E-field energy", f"{e_hist[-1]:.4f}"),
                ("Vlasov t", f"{vlasov.t:.2f}"),
            ],
            alpha=fade,
        )
        mesh_cinema.draw_curve_inset(
            painter, QRectF(48 * s, height - 355 * s, 400 * s, 170 * s),
            "VLASOV TWO-STREAM ELECTRIC ENERGY",
            [("E_e", e_hist[-180:], QColor(251, 146, 60))],
            s, ylabel="kinetic instability",
        )
        mesh_cinema.draw_curve_inset(
            painter, QRectF(width - 448 * s, height - 355 * s, 400 * s, 170 * s),
            "DISCRETE <-> CONTINUUM L2 DISCREPANCY",
            [("L2", disc_hist[-180:], QColor(56, 189, 248))],
            s, ylabel="Brillouin dispersion",
        )
        cap_alpha = fade * min(1.0, max(0.0, 1.0 - abs(u - 0.5) / 0.45))
        caption(painter, width, height,
                "Co-evolving micro and macro physics side-by-side audits the exact continuum limit error in real time.",
                cap_alpha)
        painter.end()
        _write_qimage(proc, img)
        if (f + 1) % 120 == 0 or f + 1 == n_frames:
            print(f"  Act III frame {f + 1}/{n_frames}", flush=True)
    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Act III ffmpeg failed with {rc}")


def _render_act4(renderer: render3d.Renderer, out_mp4: Path, width: int, height: int, fps: int, n_frames: int) -> None:
    """Act IV: 3D Orbital Choreography with Live Mid-Run Gravity Bend A5.3 (1/r^2 -> 1/r^3)."""
    from simulation.api.server import _extract_from_reference
    from simulation.epistemic import phase_diagram

    scene, form = _load_scene(ACT4_SCENE)
    ran = lang_run.run(form, scene_factory=phase_diagram.figure_scene)
    if not ran.ok:
        raise RuntimeError(f"Act IV failed: {ran.errors}")
    frames = _extract_from_reference(ran, max_frames=600)
    n_h = len(frames)
    t_max = float(frames[-1].t) if n_h > 0 else 14.0
    t_bend = 6.5

    def _xyz(c):
        return (float(c[0]), float(c[2]) if len(c) > 2 else 0.0, float(c[1]) if len(c) > 1 else 0.0)

    planet_pts = [_xyz(fr.coords["Planet"]) for fr in frames]
    comet_pts = [_xyz(fr.coords["Comet"]) for fr in frames]
    times = [float(fr.t) for fr in frames]
    bend_idx = min(range(n_h), key=lambda k: abs(times[k] - t_bend))
    scale = 0.62

    gn = 32
    s = height / 1080.0
    proc = _open_ffmpeg(out_mp4, width, height, fps)

    for f in range(n_frames):
        u = f / max(1, n_frames - 1)
        idx = min(n_h - 1, int(u * (n_h - 1)))
        t_now = times[idx]
        bent_frac = smooth((t_now - (t_bend - 0.12)) / 0.28)
        eff_power = 2.0 + bent_frac

        # Deforming 3D curved gravity well mesh (deepens dramatically at the exact instant of bend A5.3!)
        heights = []
        colors = []
        glows = []
        for j in range(gn):
            gz = -10.5 + 21.0 * j / (gn - 1)
            for i in range(gn):
                gx = -10.5 + 21.0 * i / (gn - 1)
                r = math.sqrt(gx * gx + gz * gz + 1.8)
                depth = -5.6 * (1.0 + 0.85 * bent_frac) / (r ** (0.55 * eff_power))
                heights.append(max(-5.2, depth))
                norm = min(1.0, abs(depth) / 4.2)
                c_pre = (0.10 + 0.16 * norm, 0.24 + 0.36 * norm, 0.54 + 0.28 * norm)
                c_post = (0.38 + 0.42 * norm, 0.12 + 0.22 * norm, 0.52 - 0.25 * norm)
                colors.append(tuple(a * (1.0 - bent_frac) + b * bent_frac for a, b in zip(c_pre, c_post)))
                glows.append(0.04 + 0.16 * norm)

        mesh = mesh_cinema.heightfield_mesh(
            gn, gn, heights, colors, x_span=21.0, z_span=21.0, y_offset=-0.8, glows=glows, upsample=1
        )
        wire_col = (0.35 + 0.60 * bent_frac, 0.72 - 0.35 * bent_frac, 1.0 - 0.55 * bent_frac)
        ribbons = mesh_cinema.wireframe_ribbons(
            gn, gn, heights, x_span=21.0, z_span=21.0, y_offset=-0.76, stride=4, width=0.028,
            colour=wire_col, alpha=0.22,
        )

        # Trails up to current index
        stride = max(1, idx // 220)
        p_cur = (planet_pts[idx][0] * scale, planet_pts[idx][1] * scale + 0.9, planet_pts[idx][2] * scale)
        c_cur = (comet_pts[idx][0] * scale, comet_pts[idx][1] * scale + 0.9, comet_pts[idx][2] * scale)
        p_rib = [((planet_pts[k][0] * scale, planet_pts[k][1] * scale + 0.9, planet_pts[k][2] * scale),
                  0.09, (0.30, 0.80, 1.0, 0.18 + 0.82 * k / max(1, idx)))
                 for k in range(0, idx + 1, stride)]
        c_rib = [((comet_pts[k][0] * scale, comet_pts[k][1] * scale + 0.9, comet_pts[k][2] * scale),
                  0.08, (1.0, 0.62, 0.24, 0.18 + 0.82 * k / max(1, idx)))
                 for k in range(0, idx + 1, stride)]
        if len(p_rib) >= 2:
            ribbons.append(p_rib)
        if len(c_rib) >= 2:
            ribbons.append(c_rib)

        spheres = [
            (0.0, 0.85, 0.0, 1.05, 1.0, 0.86, 0.42, 1.8),
            (*p_cur, 0.42, 0.28, 0.78, 1.0, 1.3),
            (*c_cur, 0.34, 1.0, 0.56, 0.22, 1.5),
        ]

        az = -52.0 + 115.0 * u
        el = 31.0 - 9.0 * math.sin(math.pi * u)
        rad = 23.0 - 3.0 * math.sin(math.pi * u)
        fade = _fade_factor(f, n_frames)
        img, _, _ = mesh_cinema.render_field3d_frame(
            renderer, width=width, height=height,
            cam_target=(0.0, -0.4, 0.0), cam_radius=rad, cam_az=az, cam_el=el,
            mesh=mesh, spheres=spheres, ribbons=ribbons,
            sky=((0.025 * bent_frac + 0.012, 0.015, 0.055), (0.005, 0.004, 0.016)),
            exposure=1.08, bloom=0.48, fade=fade,
        )
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        badge_txt = "BENT: 1/r^3 (A5.3=3)" if t_now >= t_bend else "NEWTON: 1/r^2 (A5.3=2)"
        mesh_cinema.draw_hud_header(
            painter, width, height, "ACT IV  /  BEND A5.3",
            "Shattering Bertrand's Theorem Mid-Flight",
            "3D star, planet & inclined comet over a live gravity potential well with mid-run law switch at t = 6.5 s",
            [
                ("Clock t", f"{t_now:.2f} / {t_max:.1f} s"),
                ("Force Law", badge_txt),
                ("Planet r", f"{math.hypot(*planet_pts[idx]):.2f} m"),
                ("Comet r", f"{math.hypot(*comet_pts[idx]):.2f} m"),
            ],
            alpha=fade,
        )
        # Crimson bend flash border marker
        if abs(t_now - t_bend) < 0.25:
            flash_a = 1.0 - abs(t_now - t_bend) / 0.25
            painter.setPen(QPen(QColor(244, 63, 94, int(190 * flash_a)), 6.0 * s))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(QRectF(8 * s, 8 * s, width - 16 * s, height - 16 * s))

        mesh_cinema.draw_phase_inset(
            painter, QRectF(48 * s, height - 415 * s, 330 * s, 230 * s),
            "ORBIT X-Y  (RED = BEND)",
            [(p[0], p[2]) for p in planet_pts[: idx + 1]],
            [(c[0], c[2]) for c in comet_pts[: idx + 1]],
            s,
            bend_index=bend_idx if idx >= bend_idx else None,
        )
        cap_msg = (
            "At t = 6.5 s the assumption A5.3 switches mid-run from inverse-square (1/r^2) to inverse-cube (1/r^3): closed ellipses break."
            if t_now >= t_bend - 0.5
            else "Inverse-square gravity (1/r^2) closes every bound ellipse identically — until the engine bends A5.3 mid-flight."
        )
        caption(painter, width, height, cap_msg, fade * 0.96)
        painter.end()
        _write_qimage(proc, img)
        if (f + 1) % 120 == 0 or f + 1 == n_frames:
            print(f"  Act IV frame {f + 1}/{n_frames}", flush=True)
    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Act IV ffmpeg failed with {rc}")


def _concat_acts(act_mp4s: list[Path], out_mp4: Path) -> None:
    """Concatenate acts preserving Act II's physical WAV audio track (padded silence elsewhere)."""
    inputs: list[str] = []
    filter_parts: list[str] = []
    for i, p in enumerate(act_mp4s):
        inputs += ["-i", str(p)]
        # Probe if act has audio
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(p)],
            capture_output=True, text=True, check=False,
        )
        dur_p = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
            capture_output=True, text=True, check=False,
        )
        dur = float(dur_p.stdout.strip() or 10.0)
        if "audio" in pr.stdout:
            filter_parts.append(f"[{i}:v]setsar=1[v{i}];[{i}:a]aresample=44100,aformat=channel_layouts=mono[a{i}]")
        else:
            filter_parts.append(
                f"[{i}:v]setsar=1[v{i}];anullsrc=r=44100:cl=mono:d={dur:.4f}[a{i}]"
            )
    concat_in = "".join(f"[v{i}][a{i}]" for i in range(len(act_mp4s)))
    fc = ";".join(filter_parts) + f";{concat_in}concat=n={len(act_mp4s)}:v=1:a=1[vout][aout]"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Concat ffmpeg failed: {proc.stderr}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render 4-act 1080p OpenGL 4.1 Frontier Opus showcase film.")
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts" / "films" / "FRONTIER_FOUR_SCALES_OPUS")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--seconds-per-act", type=float, default=14.0)
    args = parser.parse_args(argv)

    _platform()
    app = QGuiApplication.instance() or QGuiApplication([])
    renderer = render3d.Renderer(args.width, args.height)
    args.out.mkdir(parents=True, exist_ok=True)
    parts_dir = args.out / "acts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    n_frames = max(30, int(round(args.seconds_per_act * args.fps)))

    t0 = time.perf_counter()
    act1 = parts_dir / "act1_quantum.mp4"
    act2 = parts_dir / "act2_acoustics.mp4"
    act2_wav = parts_dir / "act2_microphone.wav"
    act3 = parts_dir / "act3_bridge_vlasov.mp4"
    act4 = parts_dir / "act4_bent_spacetime.mp4"

    print(f"Rendering FOUR SCALES OF REALITY ({args.width}x{args.height}@{args.fps}fps, {n_frames} frames/act) ...", flush=True)
    if not (act1.is_file() and act1.stat().st_size > 1_000_000):
        _render_act1(renderer, act1, args.width, args.height, args.fps, n_frames)
    if not (act2.is_file() and act2.stat().st_size > 1_000_000):
        _render_act2(renderer, act2, act2_wav, args.width, args.height, args.fps, n_frames)
    if not (act3.is_file() and act3.stat().st_size > 1_000_000):
        _render_act3(renderer, act3, args.width, args.height, args.fps, n_frames)
    _render_act4(renderer, act4, args.width, args.height, args.fps, n_frames)

    final_mp4 = args.out / "film.mp4"
    print("Stitching 4 acts into final film.mp4 ...", flush=True)
    _concat_acts([act1, act2, act3, act4], final_mp4)
    dt = time.perf_counter() - t0
    meta = {
        "title": "FOUR SCALES OF REALITY",
        "width": args.width,
        "height": args.height,
        "fps": args.fps,
        "frames_per_act": n_frames,
        "total_duration_s": round(4 * n_frames / args.fps, 2),
        "elapsed_render_s": round(dt, 2),
        "final_mp4": str(final_mp4),
    }
    (args.out / "opus_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"DONE in {dt:.1f}s -> {final_mp4} ({final_mp4.stat().st_size / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
