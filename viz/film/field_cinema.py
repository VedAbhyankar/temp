"""Universal cinema layout for all continuum PDE, fluid, acoustic, quantum, plasma, lattice, and bridge worlds.

Draws crisp 1280x720+ frames on the dark scientific ground (`theme.NIGHT`) directly from `simulation/`
objects attached to a `Scene` (`_general_solvers`, `_field_worlds`, `_equation_worlds`, `_systems_held`):
  - 2D / 3D-midplane grids: diverging blue-white-amber heatmaps (for signed waves/vorticity/Ez) or
    perceptually uniform magma/cyan heatmaps (for densities |psi|^2, speed, f(x,v)), with solid
    obstacle masks, calibrated colorbar, and animated microphone oscilloscope strip when a virtual
    microphone or acoustic probe is present.
  - Discrete <-> Continuous bridges: synchronized split-screen (microscopic sites/bodies vs
    continuum field) with live discrepancy, dispersion error, or Knudsen HUD.
  - Open quantum Lindblad systems: Bloch-sphere projection with live spin trajectory + purity/entropy strip.
  - 1D fields, Dirac spinors, MHD, Sturm-Liouville eigenfunctions, RG flows, and MC chains: anti-aliased
    multi-curve plots with live energy/norm/coupling HUD.

Drawing only: imports PySide6, stdlib, and `viz/film/theme` (zero imports from `mathematics/` or `physics/`).
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainterPath, QPen

from viz.film import theme

NOTES = (
    "The field_cinema layout draws 2D/3D-slice heatmaps, 1D wavefunctions/fields, Bloch spheres, "
    "discrete-vs-continuous bridge splits, and synchronized virtual microphone waveforms directly "
    "from the pure-Python solver arrays on the scene clock.",
)


def _diverging_rgb(val: float) -> tuple[int, int, int]:
    """Map normalized value in [-1, 1] to a clean dark-ground diverging cyan-navy-amber colormap."""
    v = max(-1.0, min(1.0, val))
    if v >= 0.0:
        r = int(14 + 241 * (v ** 0.75))
        g = int(20 + 170 * (v ** 1.1))
        b = int(38 + 40 * (1.0 - v) + 30 * (v ** 2.0))
        return r, min(255, g), min(255, b)
    a = -v
    r = int(14 + 45 * (a ** 1.3))
    g = int(20 + 175 * (a ** 0.85))
    b = int(38 + 217 * (a ** 0.7))
    return min(255, r), min(255, g), min(255, b)


def _density_rgb(val: float) -> tuple[int, int, int]:
    """Map normalized non-negative density in [0, 1] to a clean dark-to-cyan-to-gold ramp."""
    v = max(0.0, min(1.0, val))
    if v < 0.5:
        u = v * 2.0
        return int(10 + 30 * u), int(18 + 145 * u), int(42 + 195 * u)
    u = (v - 0.5) * 2.0
    return int(40 + 215 * u), int(163 + 82 * u), int(237 - 140 * u)


def _draw_heatmap(
    painter,
    rect: QRectF,
    data: list[float],
    nx: int,
    ny: int,
    *,
    signed: bool = True,
    solid_mask=None,
    title: str = "",
) -> None:
    if nx < 2 or ny < 2 or len(data) < nx * ny:
        return
    peak = max((abs(x) for x in data[: nx * ny]), default=0.0)
    scale = peak if peak > 1e-12 else 1.0
    img = QImage(nx, ny, QImage.Format.Format_RGB32)
    for j in range(ny):
        row = j * nx
        # Flip vertical so y increases upward
        py = ny - 1 - j
        for i in range(nx):
            k = row + i
            if solid_mask is not None and k < len(solid_mask) and solid_mask[k]:
                img.setPixelColor(i, py, QColor(95, 102, 118))
                continue
            norm = data[k] / scale
            r, g, b = _diverging_rgb(norm) if signed else _density_rgb(max(0.0, norm))
            img.setPixelColor(i, py, QColor(r, g, b))
    scaled = img.scaled(
        int(rect.width()),
        int(rect.height()),
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    painter.drawImage(rect.topLeft(), scaled)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(148, 163, 184, 150), 1.5))
    painter.drawRect(rect)
    if title:
        painter.setPen(theme.INK)
        painter.setFont(theme.sans(15))
        painter.drawText(QRectF(rect.left(), rect.top() - 26, rect.width(), 22), Qt.AlignmentFlag.AlignLeft, title)


def _draw_curve_panel(
    painter,
    rect: QRectF,
    series_list: list[tuple[str, list[float], QColor]],
    *,
    title: str = "",
    xlabel: str = "",
) -> None:
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.fillRect(rect, QColor(11, 16, 28))
    painter.setPen(QPen(QColor(148, 163, 184, 120), 1.2))
    painter.drawRect(rect)
    # Subtle grid
    painter.setPen(QPen(QColor(255, 255, 255, 22), 1.0))
    for k in range(1, 5):
        y = rect.top() + rect.height() * k / 5.0
        painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        x = rect.left() + rect.width() * k / 5.0
        painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))

    all_vals = [v for _, ys, _ in series_list for v in ys if math.isfinite(v)]
    if all_vals:
        lo = min(all_vals)
        hi = max(all_vals)
        span = max(hi - lo, 1e-9)
        lo -= 0.1 * span
        hi += 0.1 * span
        pad_x = 12.0
        pad_y = 14.0
        pw = max(10.0, rect.width() - 2 * pad_x)
        ph = max(10.0, rect.height() - 2 * pad_y)
        # Zero baseline if inside range
        if lo < 0.0 < hi:
            zy = rect.bottom() - pad_y - (0.0 - lo) / (hi - lo) * ph
            painter.setPen(QPen(QColor(148, 163, 184, 90), 1.0, Qt.PenStyle.DashLine))
            painter.drawLine(QPointF(rect.left() + pad_x, zy), QPointF(rect.right() - pad_x, zy))
        for idx, (lbl, ys, col) in enumerate(series_list):
            if len(ys) < 2:
                continue
            path = QPainterPath()
            n = len(ys)
            for k, v in enumerate(ys):
                px = rect.left() + pad_x + (k / float(n - 1)) * pw
                py = rect.bottom() - pad_y - ((v - lo) / (hi - lo)) * ph
                if k == 0:
                    path.moveTo(px, py)
                else:
                    path.lineTo(px, py)
            painter.setPen(QPen(col, 2.4))
            painter.drawPath(path)
            painter.setPen(col)
            painter.setFont(theme.readout_font(12))
            painter.drawText(int(rect.left() + 14 + idx * 180), int(rect.top() + 20), lbl)
    if title:
        painter.setPen(theme.INK)
        painter.setFont(theme.sans(14))
        painter.drawText(QRectF(rect.left(), rect.top() - 26, rect.width(), 22), Qt.AlignmentFlag.AlignLeft, title)
    if xlabel:
        painter.setPen(theme.DIM)
        painter.setFont(theme.readout_font(11))
        painter.drawText(QRectF(rect.left(), rect.bottom() + 6, rect.width(), 18), Qt.AlignmentFlag.AlignCenter, xlabel)


def _draw_bloch(painter, rect: QRectF, history: list[tuple[float, float, float, float, float]]) -> None:
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.fillRect(rect, QColor(11, 16, 28))
    painter.setPen(QPen(QColor(148, 163, 184, 120), 1.2))
    painter.drawRect(rect)
    cx = rect.center().x()
    cy = rect.center().y()
    rad = min(rect.width(), rect.height()) * 0.38
    painter.setPen(QPen(QColor(148, 163, 184, 120), 1.4))
    painter.drawEllipse(QPointF(cx, cy), rad, rad)
    painter.drawLine(QPointF(cx - rad, cy), QPointF(cx + rad, cy))
    painter.drawLine(QPointF(cx, cy - rad), QPointF(cx, cy + rad))
    painter.setPen(theme.DIM)
    painter.setFont(theme.readout_font(12))
    painter.drawText(int(cx - 16), int(cy - rad - 8), "|0>")
    painter.drawText(int(cx - 16), int(cy + rad + 18), "|1>")
    if len(history) >= 2:
        path = QPainterPath()
        for k, (_, sx, _sy, sz, _p) in enumerate(history):
            px = cx + sx * rad
            py = cy - sz * rad
            if k == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        painter.setPen(QPen(QColor(96, 165, 250), 2.4))
        painter.drawPath(path)
    if history:
        _, sx, sy, sz, pur = history[-1]
        px, py = cx + sx * rad, cy - sz * rad
        painter.setPen(QPen(QColor(251, 191, 36), 2.0))
        painter.drawLine(QPointF(cx, cy), QPointF(px, py))
        painter.setBrush(QColor(251, 191, 36))
        painter.drawEllipse(QPointF(px, py), 6.0, 6.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(theme.INK)
        painter.drawText(int(rect.left() + 14), int(rect.bottom() - 14),
                         f"Bloch = ({sx:+.3f}, {sy:+.3f}, {sz:+.3f})   Purity = {pur:.4f}")


def _draw_hud(painter, width: int, height: int, title: str, t_val: float, metrics: list[str]) -> None:
    painter.setPen(theme.INK)
    painter.setFont(theme.sans(max(16, int(0.025 * height))))
    painter.drawText(QRectF(42, 18, width - 320, 32), Qt.AlignmentFlag.AlignLeft, title)
    painter.setPen(QColor(147, 197, 253))
    painter.setFont(theme.readout_font(max(13, int(0.02 * height))))
    painter.drawText(QRectF(width - 280, 20, 238, 28), Qt.AlignmentFlag.AlignRight, f"t = {t_val:.5g} s")
    if metrics:
        painter.setPen(theme.DIM)
        painter.setFont(theme.readout_font(max(12, int(0.017 * height))))
        painter.drawText(QRectF(42, height - 34, width - 84, 24), Qt.AlignmentFlag.AlignLeft, "   |   ".join(metrics[:4]))


def draw(painter, scene, shot, context):
    """Draw one frame of any continuum PDE, acoustic, fluid, quantum, plasma, lattice, or bridge scene."""
    width, height = context["size"]
    t_val = float(getattr(getattr(scene, "time", 0.0), "value", getattr(scene, "time", 0.0)))
    gs_map = getattr(scene, "_general_solvers", None) or {}
    fw_map = getattr(scene, "_field_worlds", None) or {}
    eq_map = getattr(scene, "_equation_worlds", None) or {}

    # Detect any virtual microphone waveform on the scene
    mic_wave: list[float] = []
    mic_name = ""
    for gname, gs in gs_map.items():
        if getattr(gs, "kind", "") == "microphone":
            _, ps = gs.history()
            if len(ps) >= 2:
                mic_wave = ps
                mic_name = gname
                break

    # Pick primary solver adapter (preferring acoustic target when a virtual microphone is active)
    primary = None
    if mic_wave:
        for gs in gs_map.values():
            if getattr(gs, "kind", "") in ("acoustic_box", "acoustic_3d"):
                primary = gs
                break
    if primary is None:
        for gs in gs_map.values():
            if getattr(gs, "kind", "") not in ("microphone", "couple"):
                primary = gs
                break

    top = 92.0
    bottom_pad = 54.0
    side_pad = 44.0
    usable_h = height - top - bottom_pad
    usable_w = width - 2 * side_pad

    if primary is not None:
        kind = getattr(primary, "kind", "")
        sol = getattr(primary, "solver", None)
        metrics = [f"solver: {kind}"]
        if hasattr(primary, "trace") and primary.trace:
            _, qv, pv = primary.trace[-1]
            ql, pl, qu, pu = getattr(primary, "labels", ("q", "p", "", ""))
            metrics.append(f"{ql} = {qv:.4g} {qu}".strip())
            metrics.append(f"{pl} = {pv:.4g} {pu}".strip())

        if kind in ("acoustic_box", "acoustic_3d"):
            arr = sol.pressure_field() if kind == "acoustic_box" else sol.midplane_pressure()
            nx, ny = sol.nx, sol.ny
            solid = getattr(sol, "solid_mask", None) if kind == "acoustic_box" else None
            if not mic_wave and hasattr(sol, "probe_history"):
                try:
                    _, mic_wave = sol.probe_history("_default")
                    mic_name = "probe"
                except Exception:  # noqa: BLE001
                    pass
            hm_w = usable_w * (0.56 if mic_wave else 0.78)
            hm_s = min(hm_w, usable_h)
            hm_rect = QRectF(side_pad, top + 0.5 * (usable_h - hm_s), hm_s, hm_s)
            _draw_heatmap(painter, hm_rect, arr, nx, ny, signed=True, solid_mask=solid, title=f"{primary.name}: Pressure Field p(x,y)")
            if mic_wave:
                wave_rect = QRectF(hm_rect.right() + 34, top + 24, width - side_pad - (hm_rect.right() + 34), usable_h - 48)
                _draw_curve_panel(painter, wave_rect, [(f"Mic {mic_name} p(t)", mic_wave[-300:], QColor(96, 165, 250))],
                                  title="Live Virtual Microphone Waveform (PCM Audio)", xlabel="time samples")
            _draw_hud(painter, width, height, f"Acoustics Cinema — {primary.name}", t_val, metrics)
            return

        if kind == "fluid_box":
            vort = sol.vorticity() if hasattr(sol, "vorticity") else [0.0] * (sol.nx * sol.ny)
            hm_s = min(usable_w * 0.56, usable_h)
            hm_rect = QRectF(side_pad, top + 0.5 * (usable_h - hm_s), hm_s, hm_s)
            _draw_heatmap(painter, hm_rect, list(vort), sol.nx, sol.ny, signed=True, title=f"{primary.name}: Vorticity Field")
            ke_series = [row[1] for row in primary.trace]
            ens_series = [row[2] for row in primary.trace]
            cr = QRectF(hm_rect.right() + 34, top + 24, width - side_pad - (hm_rect.right() + 34), usable_h - 48)
            _draw_curve_panel(painter, cr, [("Kinetic Energy", ke_series, QColor(96, 165, 250)), ("Enstrophy", ens_series, QColor(251, 146, 60))],
                              title="Flow Invariants", xlabel="steps")
            _draw_hud(painter, width, height, f"Navier-Stokes 2D — {primary.name}", t_val, metrics)
            return

        if kind in ("maxwell_fdtd", "elastic_solid", "vlasov_plasma"):
            if kind == "maxwell_fdtd":
                arr = sol.midplane_ez() if hasattr(sol, "midplane_ez") else list(sol.ez)
                nx, ny, signed, lbl = sol.nx, sol.ny, True, f"{primary.name}: Electric Field Ez"
            elif kind == "elastic_solid":
                arr = sol.speed_field()
                nx, ny, signed, lbl = sol.nx, sol.ny, False, f"{primary.name}: Elastic Wave Speed |v|"
            else:
                arr = list(sol.f)
                nx, ny, signed, lbl = sol.nx, sol.nv, False, f"{primary.name}: Phase-Space Density f(x, v)"
            hm_s = min(usable_w * 0.56, usable_h)
            hm_rect = QRectF(side_pad, top + 0.5 * (usable_h - hm_s), hm_s, hm_s)
            _draw_heatmap(painter, hm_rect, arr, nx, ny, signed=signed, title=lbl)
            tr_q = [row[1] for row in primary.trace]
            tr_p = [row[2] for row in primary.trace]
            cr = QRectF(hm_rect.right() + 34, top + 24, width - side_pad - (hm_rect.right() + 34), usable_h - 48)
            _draw_curve_panel(painter, cr, [(primary.labels[0], tr_q, QColor(52, 211, 153)), (primary.labels[1], tr_p, QColor(251, 191, 36))],
                              title="Time Evolution", xlabel="steps")
            _draw_hud(painter, width, height, f"Field Cinema — {primary.name}", t_val, metrics)
            return

        if kind == "gpe_field":
            dens = primary._dens()
            if getattr(primary, "ny", 1) > 1 or getattr(primary, "nz", 1) > 1:
                hm_s = min(usable_w * 0.56, usable_h)
                hm_rect = QRectF(side_pad, top + 0.5 * (usable_h - hm_s), hm_s, hm_s)
                _draw_heatmap(painter, hm_rect, dens, primary.nx, max(2, primary.ny), signed=False, title=f"{primary.name}: |psi|^2 Density")
                tr = [row[1] for row in primary.trace]
                cr = QRectF(hm_rect.right() + 34, top + 24, width - side_pad - (hm_rect.right() + 34), usable_h - 48)
                _draw_curve_panel(painter, cr, [("Peak |psi|^2", tr, QColor(96, 165, 250))], title="Condensate Peak")
            else:
                rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
                _draw_curve_panel(painter, rect, [("|psi(x, t)|^2", dens, QColor(96, 165, 250))],
                                  title=f"{primary.name}: Gross-Pitaevskii Wavepacket Density", xlabel="x grid")
            _draw_hud(painter, width, height, f"Quantum Wavepacket — {primary.name}", t_val, metrics)
            return

        if kind == "dirac_field":
            up = [abs(z) ** 2 for z in sol.psi_up] if hasattr(sol, "psi_up") else []
            dn = [abs(z) ** 2 for z in sol.psi_dn] if hasattr(sol, "psi_dn") else []
            tot = [a + b for a, b in zip(up, dn)]
            rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
            _draw_curve_panel(painter, rect, [("Total |psi|^2", tot, QColor(96, 165, 250)), ("Spinor up", up, QColor(52, 211, 153)), ("Spinor down", dn, QColor(244, 114, 182))],
                              title=f"{primary.name}: 1+1D Relativistic Dirac Spinor", xlabel="x grid")
            _draw_hud(painter, width, height, f"Dirac Spinor — {primary.name}", t_val, metrics)
            return

        if kind == "lindblad_system":
            half_w = usable_w * 0.48
            left_r = QRectF(side_pad, top + 16, half_w, usable_h - 32)
            right_r = QRectF(left_r.right() + 30, top + 16, usable_w - half_w - 30, usable_h - 32)
            _draw_bloch(painter, left_r, getattr(primary, "bloch_history", []))
            pur = [row[4] for row in getattr(primary, "bloch_history", [])]
            sz = [row[3] for row in getattr(primary, "bloch_history", [])]
            _draw_curve_panel(painter, right_r, [("Purity Tr(rho^2)", pur, QColor(52, 211, 153)), ("Bloch sz", sz, QColor(251, 191, 36))],
                              title="Open Quantum Decoherence", xlabel="steps")
            _draw_hud(painter, width, height, f"Lindblad Master Equation — {primary.name}", t_val, metrics)
            return

        if kind == "plasma_mhd":
            rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
            _draw_curve_panel(painter, rect, [("By(x)", list(sol.by), QColor(96, 165, 250)), ("Density rho(x)", list(sol.rho), QColor(251, 146, 60))],
                              title=f"{primary.name}: 1D Conservative MHD", xlabel="x cells")
            _draw_hud(painter, width, height, f"Plasma MHD — {primary.name}", t_val, metrics)
            return

        if kind == "bridge":
            bkind = getattr(primary, "bridge_kind", "spring_wave")
            half_w = usable_w * 0.48
            left_r = QRectF(side_pad, top + 24, half_w, usable_h - 48)
            right_r = QRectF(left_r.right() + 30, top + 24, usable_w - half_w - 30, usable_h - 48)
            if bkind == "spring_wave":
                _draw_curve_panel(painter, left_r, [("Discrete N-Mass Chain", list(sol.u_disc), QColor(251, 191, 36))],
                                  title="Microscopic Discrete Lattice")
                _draw_curve_panel(painter, right_r, [("Continuum Wave PDE", list(sol.u_cont), QColor(96, 165, 250))],
                                  title="Macroscopic Continuum Limit")
            elif bkind == "charge_pic":
                _draw_heatmap(painter, left_r, list(sol.field.ez), sol.field.nx, sol.field.ny, signed=True, title="Maxwell Ez + Moving Charge")
                tr = [row[2] for row in primary.trace]
                _draw_curve_panel(painter, right_r, [("Total Energy", tr, QColor(52, 211, 153))], title="PIC Energy Conservation")
            elif bkind == "lattice_field":
                _draw_heatmap(painter, left_r, [float(s) for s in sol.spins], sol.size, sol.size, signed=True, title="2D Discrete Spin Lattice")
                _draw_curve_panel(painter, right_r, [("Magnetization |M|", list(sol.magnetization_history), QColor(96, 165, 250))], title="Monte Carlo vs Onsager")
            else:
                u_g, _ = sol.coarse_grained_velocity()
                _draw_heatmap(painter, left_r, u_g, sol.nx, sol.ny, signed=True, title="Coarse-Grained Molecular Gas u(x,y)")
                vort = sol.fluid.vorticity() if hasattr(sol.fluid, "vorticity") else u_g
                _draw_heatmap(painter, right_r, list(vort), sol.nx, sol.ny, signed=True, title="Continuum Navier-Stokes Vorticity")
            _draw_hud(painter, width, height, f"Discrete <-> Continuous Bridge ({bkind}) — {primary.name}", t_val, metrics)
            return

        # Generic fallback for eigen_well, rg_flow, bssn_spacetime
        rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
        qs = [row[1] for row in primary.trace]
        ps = [row[2] for row in primary.trace]
        _draw_curve_panel(painter, rect, [(primary.labels[0], qs, QColor(96, 165, 250)), (primary.labels[1], ps, QColor(251, 146, 60))],
                          title=f"{primary.name} ({kind})")
        _draw_hud(painter, width, height, f"Physics Engine — {primary.name}", t_val, metrics)
        return

    # FieldWorld / FieldEquations / FieldEnsemble / GaugeEnsemble fallback
    if fw_map:
        wname, fw = next(iter(fw_map.items()))
        rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
        if getattr(fw, "actions", None):
            _draw_curve_panel(painter, rect, [("Wilson Action", [float(x) for x in fw.actions], QColor(96, 165, 250))],
                              title=f"Lattice Gauge Monte Carlo — {wname}", xlabel="sweeps")
        elif getattr(fw, "f", None) is not None:
            n = int(getattr(fw, "N", len(fw.f)) or len(fw.f))
            vals = [float(x) for x in list(fw.f)[:n]]
            _draw_curve_panel(painter, rect, [("Field f(x)", vals, QColor(96, 165, 250))],
                              title=f"Continuum Field Evolution — {wname}", xlabel="grid sites")
        elif getattr(fw, "y", None) is not None:
            n = int(getattr(fw, "N", len(fw.y)) or len(fw.y))
            vals = [float(x) for x in list(fw.y)[:n]]
            _draw_curve_panel(painter, rect, [("PDE u(x)", vals, QColor(52, 211, 153))],
                              title=f"Method-of-Lines PDE — {wname}", xlabel="grid sites")
        _draw_hud(painter, width, height, f"Field Solver — {wname}", t_val, [f"type: {type(fw).__name__}"])
        return

    # EquationWorld fallback
    if eq_map:
        wname, ew = next(iter(eq_map.items()))
        rect = QRectF(side_pad, top + 24, usable_w, usable_h - 48)
        trace = getattr(ew, "trace", None) or []
        names = list(getattr(ew, "diff", None) or ())
        series = []
        pal = (QColor(96, 165, 250), QColor(251, 146, 60), QColor(52, 211, 153), QColor(244, 114, 182))
        if trace and names:
            for idx, vname in enumerate(names[:4]):
                series.append((vname, [float(row[1][idx]) for row in trace], pal[idx % len(pal)]))
        _draw_curve_panel(painter, rect, series, title=f"Differential-Algebraic System — {wname}", xlabel="samples")
        _draw_hud(painter, width, height, f"Equation Solver — {wname}", t_val, [f"variables: {', '.join(names[:4])}"])
        return

    _draw_hud(painter, width, height, "Physics Engine Cinema", t_val, [])
