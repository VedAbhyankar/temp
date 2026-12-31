"""Render the pure-.scene 4-level blind-contact cascade path-traced cinema bundle.

Drives `worlds/films/LONGFORM_MULTILEVEL_BLIND_CASCADE.scene` directly through
`solve_and_bundle` (stages 00..08, `phase.svg`, and full `analyze_phase_space` output),
captures live per-frame geometry from the compiled `UnifiedWorld`, renders a 30.0 s
C99/OpenMP Monte Carlo path-traced `film.mp4` (`crease_angle_deg=35.0`) with synchronized
44.1 kHz `microphone.wav` audio derived from `MicNear` and `MicFar`, and exports
`scene.usda`, `scene.glb`, `player.html`, `manifest.json`, `start.png`,
`mid_cascade.png`, and `final_wrap.png`.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from simulation.api.exec_bundle import solve_and_bundle
from simulation.api.exporters import export_mesh_dynamics_usda
from simulation.api.interop import export_glb_mesh
from simulation.epistemic import phase_analytics as pa_mod
from simulation.epistemic import phase_diagram
from simulation.language import pipeline
from simulation.language.analysis import answers as answers_mod
from simulation.language.analysis import run_core
from simulation.observables.audio import resample_signal, write_wav
from viz.film.path_tracer import Material, PathTracerScene, render_path_traced_c99

SCENE_PATH = REPO_ROOT / "worlds" / "films" / "LONGFORM_MULTILEVEL_BLIND_CASCADE.scene"
DEFAULT_OUT_DIR = Path(
    "/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_MULTILEVEL_BLIND_CASCADE"
)
Vec3 = tuple[float, float, float]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _arrival_time(times: list[float], pressures: list[float], frac: float = 0.05) -> float | None:
    if not times or not pressures:
        return None
    pk = max(abs(v) for v in pressures)
    if pk <= 1e-12:
        return None
    thr = frac * pk
    for tv, pv in zip(times, pressures):
        if abs(pv) >= thr:
            return float(tv)
    return None


def _simulate_from_scene(scene_path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Compile and step the pure `.scene` file while recording live entity snapshots."""
    source = scene_path.read_text(encoding="utf-8")
    checked = pipeline.check(source, file=str(scene_path), folder=scene_path.parent)
    if checked.errors or checked.form is None:
        raise RuntimeError(f"Failed to compile {scene_path}: {checked.errors}")

    made = run_core.make_calls(checked.form, scene_factory=phase_diagram.figure_scene)
    if made.failed is not None:
        raise RuntimeError(f"Failed to build {scene_path}: {made.failed.errors}")

    scene = made.scene
    arena_adapter = scene._general_solvers["Arena"]
    world = arena_adapter.world
    drape = scene._general_solvers["Drape"].entity
    drop_cube = scene._general_solvers["DropCube"].entity
    deflector = scene._general_solvers["Deflector"].entity
    ridge = scene._general_solvers["Ridge"].entity
    beam = scene._general_solvers["Beam"].entity
    lattice = scene._general_solvers["Lattice"].entity
    air_ent = scene._general_solvers["AirField"].entity
    ac_solver = air_ent.solver
    mic_near_ad = scene._general_solvers["MicNear"]
    mic_far_ad = scene._general_solvers["MicFar"]

    dt = float(scene.dt) if hasattr(scene, "dt") else 0.015
    stop_t = 1.50
    for call in checked.form.calls:
        if call.method == "stop_at_time" and "time" in call.args:
            val = call.args["time"].value
            stop_t = float(val.value if hasattr(val, "value") else val)
    n_steps = max(1, int(round(stop_t / dt)))

    # Ensure both microphones are attached before stepping.
    mic_near_ad._attach_if_ready()
    mic_far_ad._attach_if_ready()

    ox, oy, oz = air_ent.origin
    mic_near_world: Vec3 = (ox + mic_near_ad.x, oy, oz + mic_near_ad.y)
    mic_far_world: Vec3 = (ox + mic_far_ad.x, oy, oz + mic_far_ad.y)

    deflector_verts = deflector.live_positions()
    deflector_tris = deflector.live_triangles()
    ridge_verts = ridge.live_positions()
    ridge_tris = ridge.live_triangles()

    snapshots: list[dict[str, Any]] = []
    time_series: dict[str, list[float]] = {
        "t": [],
        "drape_mean_y": [],
        "drape_mean_vy": [],
        "drop_cube_mean_y": [],
        "beam_max_deflection_m": [],
        "step_impulse_Ns": [],
        "mic_near_Pa": [],
        "mic_far_Pa": [],
        "discrete_continuum_l2": [],
    }
    drape_frames_usd: list[tuple[int, list[Vec3], list[float]]] = []
    cube_frames_usd: list[tuple[int, list[Vec3], list[float]]] = []
    beam_frames_usd: list[tuple[int, list[Vec3], list[float]]] = []
    first_pair_contacts: dict[str, dict[str, Any]] = {}
    peak_pair_impulse: dict[str, float] = {}
    beam_peak_deflect = 0.0
    prev_ev_count = 0

    for fi in range(n_steps + 1):
        if fi > 0:
            target_t = min(stop_t, fi * dt)
            arena_adapter.advance(target_t)
            mic_near_ad.advance(target_t)
            mic_far_ad.advance(target_t)
            step_evs = world.contact_events[prev_ev_count:]
            prev_ev_count = len(world.contact_events)
        else:
            step_evs = []

        for ev in step_evs:
            pkey = f"{ev.src_entity}->{ev.dst_entity}"
            if pkey not in first_pair_contacts:
                first_pair_contacts[pkey] = {
                    "src": ev.src_entity,
                    "dst": ev.dst_entity,
                    "time_s": round(float(ev.t), 6),
                    "impulse_Ns": round(float(ev.impulse_Ns), 6),
                    "point": [round(float(c), 4) for c in ev.point],
                }
            if ev.impulse_Ns > peak_pair_impulse.get(pkey, 0.0):
                peak_pair_impulse[pkey] = float(ev.impulse_Ns)

        step_imp = sum(ev.impulse_Ns for ev in step_evs)
        drape_pos = drape.live_positions()
        cube_pos = drop_cube.live_positions()
        beam_pos = beam.live_positions()
        lat_pos = lattice.live_positions()
        drape_mean_y = sum(p[1] for p in drape_pos) / max(1, len(drape_pos))
        drape_mean_vy = sum(v[1] for v in drape.mesh.vel) / max(1, len(drape.mesh.vel))
        cube_mean_y = sum(p[1] for p in cube_pos) / max(1, len(cube_pos))
        beam_def = beam.max_deflection_m()
        if beam_def > beam_peak_deflect:
            beam_peak_deflect = beam_def

        p_copy = list(ac_solver.p)
        p_peak = max((abs(v) for v in p_copy), default=0.0)
        mn_ts, mn_ps = mic_near_ad.history()
        mf_ts, mf_ps = mic_far_ad.history()
        mn_p = float(mn_ps[-1]) if mn_ps else 0.0
        mf_p = float(mf_ps[-1]) if mf_ps else 0.0
        sparks = [ev.point for ev in step_evs if ev.impulse_Ns > 0.12][:8]

        snapshots.append(
            {
                "frame": fi,
                "t": float(world.t),
                "drape_pos": drape_pos,
                "cube_pos": cube_pos,
                "beam_pos": beam_pos,
                "lat_pos": lat_pos,
                "ac_p": p_copy,
                "ac_peak": p_peak,
                "mic_near_p": mn_p,
                "mic_far_p": mf_p,
                "step_impulse": float(step_imp),
                "beam_deflect": float(beam_def),
                "contact_points": sparks,
            }
        )
        time_series["t"].append(round(float(world.t), 6))
        time_series["drape_mean_y"].append(round(float(drape_mean_y), 6))
        time_series["drape_mean_vy"].append(round(float(drape_mean_vy), 6))
        time_series["drop_cube_mean_y"].append(round(float(cube_mean_y), 6))
        time_series["beam_max_deflection_m"].append(round(float(beam_def), 6))
        time_series["step_impulse_Ns"].append(round(float(step_imp), 6))
        time_series["mic_near_Pa"].append(round(mn_p, 6))
        time_series["mic_far_Pa"].append(round(mf_p, 6))
        time_series["discrete_continuum_l2"].append(round(float(world.discrete_continuum_l2), 6))

        drape_frames_usd.append((fi, drape_pos, drape.mesh.vertex_stress()))
        cube_frames_usd.append((fi, cube_pos, drop_cube.mesh.vertex_stress()))
        beam_frames_usd.append((fi, beam_pos, beam.mesh.vertex_stress()))

    mn_ts, mn_ps = mic_near_ad.history()
    mf_ts, mf_ps = mic_far_ad.history()
    arr_near = _arrival_time(mn_ts, mn_ps, frac=0.05)
    arr_far = _arrival_time(mf_ts, mf_ps, frac=0.05)
    lag_s = (arr_far - arr_near) if (arr_near is not None and arr_far is not None) else None

    timeline = sorted(first_pair_contacts.values(), key=lambda row: row["time_s"])
    for row in timeline:
        pkey = f"{row['src']}->{row['dst']}"
        row["peak_impulse_Ns"] = round(peak_pair_impulse.get(pkey, row["impulse_Ns"]), 6)

    # Evaluate declared .scene questions against the completed run state.
    run_view = run_core.Run(scene, made.names, made.returned, True, ())
    scene_answers: dict[str, float] = {}
    for q in checked.form.questions:
        ans = answers_mod.answer(run_view, q)
        scene_answers[q.label] = float(ans.value.value)

    ws = world.summary()
    ws["beam_max_deflection_m"] = round(float(beam_peak_deflect), 6)
    ws["drop_cube_max_displacement_m"] = round(float(drop_cube.max_deflection_m()), 6)
    ws["mic_near_peak_Pa"] = round(max((abs(v) for v in mn_ps), default=0.0), 6)
    ws["mic_far_peak_Pa"] = round(max((abs(v) for v in mf_ps), default=0.0), 6)
    ws["mic_near_arrival_5pct_s"] = round(arr_near, 6) if arr_near is not None else None
    ws["mic_far_arrival_5pct_s"] = round(arr_far, 6) if arr_far is not None else None
    ws["mic_arrival_lag_s"] = round(lag_s, 6) if lag_s is not None else None
    ws["first_pair_timeline"] = timeline
    ws["scene_answers"] = scene_answers

    # Confirm zero hardcoded obstacle lists on cloth/tet entities.
    ws["blindness_verified"] = bool(
        not drape.mesh.spheres
        and not drape.mesh.boxes
        and not drape.mesh._tri_obstacles
    )

    meta: dict[str, Any] = {
        "drape_tris": drape.live_triangles(),
        "cube_tris": drop_cube.live_triangles(),
        "beam_tris": beam.live_triangles(),
        "deflector_verts": deflector_verts,
        "deflector_tris": deflector_tris,
        "ridge_verts": ridge_verts,
        "ridge_tris": ridge_tris,
        "lat_links": list(lattice.links),
        "ac_nx": ac_solver.nx,
        "ac_ny": ac_solver.ny,
        "ac_lx": ac_solver.lx,
        "ac_ly": ac_solver.ly,
        "ac_origin": air_ent.origin,
        "ac_sound_speed": float(ac_solver.c_max),
        "mic_near_pos": mic_near_world,
        "mic_far_pos": mic_far_world,
        "mic_near_times": mn_ts,
        "mic_near_pressures": mn_ps,
        "mic_far_times": mf_ts,
        "mic_far_pressures": mf_ps,
        "time_series": time_series,
        "world_summary": ws,
        "drape_frames_usd": drape_frames_usd,
        "cube_frames_usd": cube_frames_usd,
        "beam_frames_usd": beam_frames_usd,
        "beam_span_x": (
            min(p[0] for p in beam.rest_positions),
            max(p[0] for p in beam.rest_positions),
        ),
        "beam_center_y": sum(p[1] for p in beam.rest_positions) / max(1, len(beam.rest_positions)),
        "deflector_center": tuple(deflector.translation),
        "ridge_center": (0.72, 1.56, -0.04),
    }
    return snapshots, meta


def _add_box_mesh(scene: PathTracerScene, bmin: Vec3, bmax: Vec3, mat_id: int) -> None:
    x0, y0, z0 = bmin
    x1, y1, z1 = bmax
    verts: list[Vec3] = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (3, 6, 2), (3, 7, 6),
        (0, 4, 7), (0, 7, 3),
        (1, 2, 6), (1, 6, 5),
    ]
    scene.add_mesh(verts, tris, mat_id, smooth_normals=False)


def _add_cylinder_y(
    scene: PathTracerScene,
    cx: float,
    cz: float,
    y0: float,
    y1: float,
    radius: float,
    mat_id: int,
    segments: int = 16,
) -> None:
    verts: list[Vec3] = []
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        ca, sa = math.cos(ang) * radius, math.sin(ang) * radius
        verts.append((cx + ca, y0, cz + sa))
        verts.append((cx + ca, y1, cz + sa))
    top_c = len(verts)
    verts.append((cx, y1, cz))
    bot_c = len(verts)
    verts.append((cx, y0, cz))
    tris: list[tuple[int, int, int]] = []
    for i in range(segments):
        j = (i + 1) % segments
        b0, t0 = 2 * i, 2 * i + 1
        b1, t1 = 2 * j, 2 * j + 1
        tris.append((b0, b1, t1))
        tris.append((b0, t1, t0))
        tris.append((top_c, t0, t1))
        tris.append((bot_c, b1, b0))
    scene.add_mesh(verts, tris, mat_id, smooth_normals=False)


def _add_rod(scene: PathTracerScene, a: Vec3, b: Vec3, r: float, mat_id: int) -> None:
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln <= 1e-6:
        return
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    if abs(uy) < 0.9:
        rx, ry, rz = -uz, 0.0, ux
    else:
        rx, ry, rz = 0.0, -uz, uy
    rl = math.sqrt(rx * rx + ry * ry + rz * rz)
    rx, ry, rz = rx / rl * r, ry / rl * r, rz / rl * r
    qx = uy * rz - uz * ry
    qy = uz * rx - ux * rz
    qz = ux * ry - uy * rx
    ql = math.sqrt(qx * qx + qy * qy + qz * qz)
    qx, qy, qz = qx / ql * r, qy / ql * r, qz / ql * r
    pts = [
        (a[0] + rx, a[1] + ry, a[2] + rz),
        (a[0] + qx, a[1] + qy, a[2] + qz),
        (a[0] - rx, a[1] - ry, a[2] - rz),
        (a[0] - qx, a[1] - qy, a[2] - qz),
        (b[0] + rx, b[1] + ry, b[2] + rz),
        (b[0] + qx, b[1] + qy, b[2] + qz),
        (b[0] - rx, b[1] - ry, b[2] - rz),
        (b[0] - qx, b[1] - qy, b[2] - qz),
    ]
    tris = []
    for k in range(4):
        k2 = (k + 1) % 4
        tris.append((k, k2, 4 + k2))
        tris.append((k, 4 + k2, 4 + k))
    scene.add_mesh(pts, tris, mat_id, smooth_normals=False)


def _add_mic_stand(
    scene: PathTracerScene,
    pos: Vec3,
    level: float,
    m_base: int,
    m_steel: int,
    m_cap: int,
    ring_rgb: tuple[float, float, float],
) -> None:
    mx, _my, mz = pos
    head_y = 0.88
    m_ring = scene.add_material(Material("lambertian", albedo=ring_rgb))
    _add_cylinder_y(scene, mx, mz, 0.0, 0.04, 0.22, m_base, segments=14)
    _add_cylinder_y(scene, mx, mz, 0.04, head_y - 0.08, 0.024, m_steel, segments=10)
    scene.add_sphere((mx, head_y, mz), 0.095, m_cap, stacks=8, slices=14)
    _add_cylinder_y(scene, mx, mz, head_y - 0.11, head_y - 0.06, 0.118 + 0.025 * level, m_ring, segments=14)


def _build_pt_scene(
    snap: dict[str, Any],
    meta: dict[str, Any],
    frame_idx: int,
    total_frames: int,
    global_p_scale: float,
) -> PathTracerScene:
    frac = frame_idx / max(1, total_frames - 1)
    scene = PathTracerScene(
        sky_enabled=True,
        sky_zenith=(0.05, 0.08, 0.15),
        sky_horizon=(0.11, 0.16, 0.24),
        sky_ground=(0.03, 0.04, 0.06),
        exposure=0.92,
    )
    # Slow orbital pan framing all 4 cascade levels and both microphone stands.
    ang = -0.34 + 0.66 * frac
    radius = 6.20 - 0.42 * math.sin(math.pi * frac)
    eye = (
        0.38 + radius * math.sin(ang),
        3.10 + 0.24 * math.sin(math.pi * frac),
        0.28 + radius * math.cos(ang),
    )
    target = (0.32, 1.08, 0.26)
    scene.set_camera(eye, target, fov_deg=41.0)

    m_floor = scene.add_material(Material("lambertian", albedo=(0.11, 0.13, 0.18)))
    m_drape = scene.add_material(Material("lambertian", albedo=(0.82, 0.20, 0.14)))
    m_cube = scene.add_material(Material("lambertian", albedo=(0.95, 0.68, 0.12)))
    m_deflector = scene.add_material(Material("ggx", albedo=(0.80, 0.84, 0.90), roughness=0.28, metallic=0.86))
    m_ridge = scene.add_material(Material("ggx", albedo=(0.74, 0.52, 0.34), roughness=0.30, metallic=0.70))
    m_beam = scene.add_material(Material("lambertian", albedo=(0.14, 0.60, 0.72)))
    m_clamp = scene.add_material(Material("lambertian", albedo=(0.14, 0.16, 0.21)))
    m_brass = scene.add_material(Material("ggx", albedo=(0.94, 0.74, 0.30), roughness=0.18, metallic=0.92))
    m_steel = scene.add_material(Material("ggx", albedo=(0.58, 0.62, 0.68), roughness=0.24, metallic=0.86))
    m_spark = scene.add_material(Material("lambertian", albedo=(1.00, 0.90, 0.42)))

    # Floor + studio softboxes
    scene.add_quad((-16.0, 0.0, -16.0), (16.0, 0.0, -16.0), (16.0, 0.0, 16.0), (-16.0, 0.0, 16.0), m_floor)
    scene.add_area_light((-1.4, 5.4, 2.6), 5.8, 4.8, (4.2, 3.9, 3.4), facing=(0.18, -1.0, -0.35))
    scene.add_area_light((5.0, 3.6, 3.2), 4.2, 3.4, (1.8, 2.5, 3.8), facing=(-0.78, -0.44, -0.46))

    # Level 2: external CAD flange_deflector.stl (35 deg crease normals) + sculpted ridge
    scene.add_mesh(
        meta["deflector_verts"],
        meta["deflector_tris"],
        m_deflector,
        smooth_normals=True,
        crease_angle_deg=35.0,
    )
    dx_c, _dy_c, dz_c = meta["deflector_center"]
    _add_cylinder_y(scene, dx_c, dz_c, 0.0, 1.32, 0.08, m_clamp, segments=12)

    scene.add_mesh(
        meta["ridge_verts"],
        meta["ridge_tris"],
        m_ridge,
        smooth_normals=True,
        crease_angle_deg=35.0,
    )
    rx_c, _ry_c, rz_c = meta["ridge_center"]
    _add_cylinder_y(scene, rx_c, rz_c, 0.0, 1.24, 0.068, m_clamp, segments=12)

    # Level 3: clamped deformable tetrahedral beam + anchor piers
    scene.add_mesh(
        snap["beam_pos"],
        meta["beam_tris"],
        m_beam,
        smooth_normals=False,
    )
    bxmin, bxmax = meta["beam_span_x"]
    by_top = meta["beam_center_y"] + 0.24
    _add_box_mesh(scene, (bxmin - 0.30, 0.0, -0.58), (bxmin + 0.02, by_top, 0.58), m_clamp)
    _add_box_mesh(scene, (bxmax - 0.02, 0.0, -0.58), (bxmax + 0.30, by_top, 0.58), m_clamp)

    # Level 1: blind falling cloth + free deformable tet DropCube
    scene.add_mesh(snap["drape_pos"], meta["drape_tris"], m_drape, smooth_normals=True, crease_angle_deg=180.0)
    scene.add_mesh(snap["cube_pos"], meta["cube_tris"], m_cube, smooth_normals=False)

    # Level 4: discrete mass-spring lattice
    lat_pos = snap["lat_pos"]
    for lp in lat_pos:
        scene.add_sphere(lp, 0.05, m_brass, stacks=6, slices=10)
    for a, b in meta["lat_links"]:
        _add_rod(scene, lat_pos[a], lat_pos[b], 0.013, m_steel)

    # Dual microphone stands (MicNear green ring, MicFar magenta/violet ring)
    near_lvl = min(1.0, abs(snap["mic_near_p"]) / max(1e-6, global_p_scale * 0.22))
    far_lvl = min(1.0, abs(snap["mic_far_p"]) / max(1e-6, global_p_scale * 0.16))
    _add_mic_stand(
        scene,
        meta["mic_near_pos"],
        near_lvl,
        m_clamp,
        m_steel,
        m_deflector,
        (0.18 + 0.45 * near_lvl, 0.72 + 0.28 * near_lvl, 0.34),
    )
    _add_mic_stand(
        scene,
        meta["mic_far_pos"],
        far_lvl,
        m_clamp,
        m_steel,
        m_deflector,
        (0.68 + 0.30 * far_lvl, 0.28 + 0.40 * far_lvl, 0.88),
    )

    # Smooth continuous acoustic pressure field sheet flush on studio floor
    nx, ny = meta["ac_nx"], meta["ac_ny"]
    lx, ly = meta["ac_lx"], meta["ac_ly"]
    ox, _oy, oz = meta["ac_origin"]
    dx, dz = lx / nx, ly / ny
    ac_p = snap["ac_p"]
    pos_bins = [
        scene.add_material(
            Material(
                "lambertian",
                albedo=(0.10 + 0.10 * t, 0.24 + 0.58 * t, 0.36 + 0.56 * t),
            )
        )
        for t in (0.18, 0.42, 0.68, 0.96)
    ]
    neg_bins = [
        scene.add_material(
            Material(
                "lambertian",
                albedo=(0.32 + 0.62 * t, 0.19 + 0.32 * t, 0.11 + 0.05 * t),
            )
        )
        for t in (0.18, 0.42, 0.68, 0.96)
    ]
    thresh = max(1e-5, global_p_scale * 0.04)
    hx = 0.495 * dx
    hz = 0.495 * dz
    for j in range(ny):
        cz = oz + (j + 0.5) * dz
        for i in range(nx):
            val = ac_p[j * nx + i]
            if abs(val) < thresh:
                continue
            cx = ox + (i + 0.5) * dx
            amp = min(1.0, abs(val) / max(1e-6, global_p_scale * 0.55))
            b_idx = min(3, int(amp * 4.0))
            y_hi = 0.004 + 0.016 * amp
            mat = pos_bins[b_idx] if val > 0.0 else neg_bins[b_idx]
            scene.add_quad(
                (cx - hx, y_hi, cz - hz),
                (cx + hx, y_hi, cz - hz),
                (cx + hx, y_hi, cz + hz),
                (cx - hx, y_hi, cz + hz),
                mat,
            )

    # Highlight newly discovered contact points
    for pt in snap["contact_points"][:6]:
        scene.add_sphere(pt, 0.036, m_spark, stacks=5, slices=8)

    return scene


def _write_microphone_wav(out_path: Path, meta: dict[str, Any], duration_s: float) -> None:
    sr = 44100
    near_sig = resample_signal(
        meta["mic_near_times"],
        meta["mic_near_pressures"],
        sample_rate=sr,
        duration=duration_s,
        fade_s=0.05,
        peak_level=0.72,
    )
    far_sig = resample_signal(
        meta["mic_far_times"],
        meta["mic_far_pressures"],
        sample_rate=sr,
        duration=duration_s,
        fade_s=0.05,
        peak_level=0.52,
    )
    n = min(len(near_sig), len(far_sig))
    env_max = max((abs(0.65 * near_sig[k] + 0.35 * far_sig[k]) for k in range(n)), default=1.0) or 1.0
    out: list[float] = []
    for k in range(n):
        t = k / sr
        raw = 0.65 * near_sig[k] + 0.35 * far_sig[k]
        env = abs(raw) / env_max
        carrier = 0.26 * math.sin(2.0 * math.pi * 196.0 * t) + 0.14 * math.sin(2.0 * math.pi * 293.66 * t)
        out.append(max(-0.95, min(0.95, 0.72 * raw + env * carrier * 0.42)))
    write_wav(out_path, out, sample_rate=sr)


def _write_player_html(out_path: Path, meta: dict[str, Any], duration_s: float) -> None:
    ws = meta["world_summary"]
    lag_str = f"{ws['mic_arrival_lag_s']:.3f} s" if ws.get("mic_arrival_lag_s") is not None else "n/a"
    rows = "\n".join(
        f"<tr><td>{r['src']}</td><td>{r['dst']}</td><td>{r['time_s']:.4f} s</td><td>{r['peak_impulse_Ns']:.3f} N&middot;s</td></tr>"
        for r in ws.get("first_pair_timeline", ())
    )
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Four-Level Blind-Contact Cascade</title>
<style>
  body {{ margin:0; padding:24px; background:#0b1017; color:#e6edf5; font-family:system-ui,sans-serif; }}
  .wrap {{ max-width:1060px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:24px; }}
  p.sub {{ margin:0 0 18px; color:#8b9bb0; font-size:14px; }}
  video {{ width:100%; border-radius:10px; border:1px solid #243244; background:#000; }}
  .grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:16px 0; }}
  .card {{ background:#131b26; border:1px solid #243244; border-radius:8px; padding:12px; }}
  .k {{ color:#8b9bb0; font-size:11px; text-transform:uppercase; }}
  .v {{ font-size:18px; font-weight:600; margin-top:4px; }}
  table {{ width:100%; border-collapse:collapse; margin:16px 0; background:#131b26; border:1px solid #243244; border-radius:8px; overflow:hidden; }}
  th, td {{ padding:8px 12px; border-bottom:1px solid #243244; text-align:left; font-size:13px; }}
  th {{ color:#8b9bb0; font-weight:600; }}
  img.phase {{ width:100%; border-radius:10px; border:1px solid #243244; margin-top:12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Four-Level Blind-Contact Cascade</h1>
  <p class="sub">Pure .scene &middot; External CAD flange_deflector.stl &middot; C99/OpenMP path tracer ({duration_s:.1f} s, 35&deg; crease normals) &middot; 44.1 kHz dual-microphone audio</p>
  <video controls preload="metadata" src="film.mp4"></video>
  <div class="grid">
    <div class="card"><div class="k">First Contact</div><div class="v">{ws["first_contact_target"]} @ {ws["first_contact_time_s"]:.3f} s</div></div>
    <div class="card"><div class="k">Total Contacts</div><div class="v">{sum(ws["discovered_contacts_by_target"].values())}</div></div>
    <div class="card"><div class="k">Beam Deflection</div><div class="v">{ws["beam_max_deflection_m"]:.4f} m</div></div>
    <div class="card"><div class="k">MicNear/MicFar Lag</div><div class="v">{lag_str}</div></div>
  </div>
  <table>
    <thead><tr><th>Source</th><th>Discovered Target</th><th>First Contact Time</th><th>Peak Impulse</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <img class="phase" src="phase.svg" alt="Phase-space portrait"/>
</div>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def _ffprobe_info(mp4_path: Path) -> dict[str, Any]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,bit_rate,format_name:stream=index,codec_name,codec_type,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,sample_rate,channels",
            "-of",
            "json",
            str(mp4_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def _merge_phase_analytics(
    out_dir: Path,
    meta: dict[str, Any],
    render_settings: dict[str, Any],
) -> dict[str, Any]:
    """Preserve full `analyze_phase_space` metrics and merge emergent cascade telemetry."""
    pa_path = out_dir / "phase_analytics.json"
    existing: dict[str, Any] = {}
    if pa_path.is_file():
        loaded = json.loads(pa_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            existing = loaded

    required_keys = (
        "principal_modes",
        "fixed_points",
        "poincare_section",
        "lyapunov",
        "action_integral",
        "spectrum",
    )
    if not all(k in existing for k in required_keys):
        ts = meta["time_series"]
        computed = pa_mod.analyze_phase_space(
            ts["t"],
            [ts["drape_mean_y"], ts["beam_max_deflection_m"], ts["mic_near_Pa"]],
            [ts["drape_mean_vy"], ts["step_impulse_Ns"], ts["mic_far_Pa"]],
            label="LONGFORM_MULTILEVEL_BLIND_CASCADE",
        )
        existing = {**computed, **existing}

    merged = dict(existing)
    merged["film"] = "LONGFORM_MULTILEVEL_BLIND_CASCADE"
    merged["scene_file"] = "worlds/films/LONGFORM_MULTILEVEL_BLIND_CASCADE.scene"
    merged["render_settings"] = render_settings
    merged["emergent_discoveries"] = meta["world_summary"]
    merged["time_series"] = meta["time_series"]
    pa_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return merged


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 4-level blind-contact cascade bundle.")
    parser.add_argument("--scene", type=Path, default=SCENE_PATH)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=360)
    parser.add_argument("--spp", type=int, default=16)
    parser.add_argument("--max-depth", type=int, default=5)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--omp-threads", type=int, default=4)
    parser.add_argument("--preview-only", action="store_true")
    parser.add_argument("--skip-bundle", action="store_true")
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "_frames_tmp"
    frames_dir.mkdir(parents=True, exist_ok=True)

    scene_path: Path = args.scene
    source = scene_path.read_text(encoding="utf-8")

    if not args.preview_only and not args.skip_bundle:
        t_b = time.perf_counter()
        print(f"[bundle] Running solve_and_bundle (stages 00..08, phase.svg, analytics) ...")
        b_res = solve_and_bundle(
            source,
            out_dir,
            file=str(scene_path),
            folder=scene_path.parent,
            video=False,
            verbose=True,
        )
        print(f"[bundle] ok={b_res.get('ok')} in {time.perf_counter() - t_b:.2f}s")

    t_sim = time.perf_counter()
    print(f"[sim] Stepping compiled scene {scene_path.name} ...")
    snapshots, meta = _simulate_from_scene(scene_path)
    ws = meta["world_summary"]
    print(
        f"[sim] {len(snapshots)} snapshots in {time.perf_counter() - t_sim:.2f}s | "
        f"first={ws['first_contact_target']} t={ws['first_contact_time_s']}s | "
        f"contacts={ws['discovered_contacts_by_target']} | "
        f"beam_def={ws['beam_max_deflection_m']:.4f}m | "
        f"lag={ws['mic_arrival_lag_s']}s"
    )

    global_p_scale = max((s["ac_peak"] for s in snapshots), default=1.0) or 1.0
    kf_map = {
        "start.png": 0,
        "mid_cascade.png": min(len(snapshots) - 1, int(len(snapshots) * 0.53)),
        "final_wrap.png": min(len(snapshots) - 1, int(len(snapshots) * 0.92)),
    }

    if args.preview_only:
        for name, fi in kf_map.items():
            sc = _build_pt_scene(snapshots[fi], meta, fi, len(snapshots), global_p_scale)
            res = render_path_traced_c99(
                sc,
                out_dir / name,
                width=args.width,
                height=args.height,
                samples_per_pixel=args.spp,
                max_depth=args.max_depth,
                openmp=True,
                seed=200 + fi,
                omp_threads=args.omp_threads,
            )
            print(
                f"[preview] {name} frame={fi} t={snapshots[fi]['t']:.3f}s "
                f"luma={res['mean_luma']:.1f} render={res['render_s']:.3f}s"
            )
        shutil.rmtree(frames_dir, ignore_errors=True)
        return

    def _render_one(fi: int) -> tuple[int, float, float]:
        sc = _build_pt_scene(snapshots[fi], meta, fi, len(snapshots), global_p_scale)
        png_path = frames_dir / f"frame_{fi:04d}.png"
        res = render_path_traced_c99(
            sc,
            png_path,
            width=args.width,
            height=args.height,
            samples_per_pixel=args.spp,
            max_depth=args.max_depth,
            openmp=True,
            seed=2000 + fi,
            omp_threads=args.omp_threads,
        )
        return fi, res["render_s"], res["mean_luma"]

    t_ren = time.perf_counter()
    print(f"[render] Path tracing {len(snapshots)} frames at {args.width}x{args.height} {args.spp} spp ...")
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for done_n, (fi, rs, luma) in enumerate(pool.map(_render_one, range(len(snapshots))), 1):
            if done_n == 1 or done_n % 20 == 0 or done_n == len(snapshots):
                print(f"[render] {done_n}/{len(snapshots)} (frame {fi}, render_s={rs:.3f}s, luma={luma:.1f})")
    print(f"[render] All frames finished in {time.perf_counter() - t_ren:.2f}s")

    for name, fi in kf_map.items():
        shutil.copy2(frames_dir / f"frame_{fi:04d}.png", out_dir / name)

    wav_path = out_dir / "microphone.wav"
    _write_microphone_wav(wav_path, meta, args.duration)

    mp4_path = out_dir / "film.mp4"
    src_fps = len(snapshots) / args.duration
    ff_cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        f"{src_fps:.6f}",
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-i",
        str(wav_path),
        "-vf",
        "framerate=fps=30:interp_start=0:interp_end=255:scene=100",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "19",
        "-preset",
        "medium",
        "-c:a",
        "aac",
        "-ar",
        "44100",
        "-b:a",
        "128k",
        "-t",
        f"{args.duration:.3f}",
        "-shortest",
        str(mp4_path),
    ]
    subprocess.run(ff_cmd, check=True)
    shutil.rmtree(frames_dir, ignore_errors=True)

    # Export OpenUSD animation and GLB snapshot.
    export_mesh_dynamics_usda(
        out_dir / "scene.usda",
        {
            "Drape": {
                "points": [(fi, p) for fi, p, _sc in meta["drape_frames_usd"]],
                "triangles": meta["drape_tris"],
                "scalar_name": "stress",
                "scalars": [(fi, sc) for fi, _p, sc in meta["drape_frames_usd"]],
            },
            "DropCube": {
                "points": [(fi, p) for fi, p, _sc in meta["cube_frames_usd"]],
                "triangles": meta["cube_tris"],
                "scalar_name": "stress",
                "scalars": [(fi, sc) for fi, _p, sc in meta["cube_frames_usd"]],
            },
            "Beam": {
                "points": [(fi, p) for fi, p, _sc in meta["beam_frames_usd"]],
                "triangles": meta["beam_tris"],
                "scalar_name": "stress",
                "scalars": [(fi, sc) for fi, _p, sc in meta["beam_frames_usd"]],
            },
            "Deflector": {
                "points": [(0, meta["deflector_verts"])],
                "triangles": meta["deflector_tris"],
                "scalar_name": "stress",
                "scalars": [(0, [0.0] * len(meta["deflector_verts"]))],
            },
            "Ridge": {
                "points": [(0, meta["ridge_verts"])],
                "triangles": meta["ridge_tris"],
                "scalar_name": "stress",
                "scalars": [(0, [0.0] * len(meta["ridge_verts"]))],
            },
        },
        fps=30,
        title="Four-Level Blind-Contact Cascade",
    )

    wrap_idx = kf_map["final_wrap.png"]
    export_glb_mesh(
        {
            "name": "MultilevelBlindCascadeWrap",
            "vertices": snapshots[wrap_idx]["drape_pos"],
            "triangles": meta["drape_tris"],
        },
        out_dir / "scene.glb",
    )

    _write_player_html(out_dir / "player.html", meta, args.duration)

    render_settings = {
        "width": args.width,
        "height": args.height,
        "spp": args.spp,
        "max_depth": args.max_depth,
        "crease_angle_deg": 35.0,
        "unique_frames": len(snapshots),
        "duration_s": args.duration,
        "acoustic_sound_speed_mps": meta["ac_sound_speed"],
    }
    _merge_phase_analytics(out_dir, meta, render_settings)

    probe = _ffprobe_info(mp4_path)
    files_manifest = [
        {"name": p.name, "bytes": p.stat().st_size, "sha256": _sha256_file(p)}
        for p in sorted(out_dir.iterdir())
        if p.is_file() and p.name != "manifest.json"
    ]
    manifest = {
        "film": "LONGFORM_MULTILEVEL_BLIND_CASCADE",
        "title": "Four-Level Blind-Contact Cascade (Pure .scene, Path Traced + Dual-Mic Audio)",
        "kind": "path_traced_multilevel_blind_cascade_film",
        "canonical_sources": [
            "worlds/films/LONGFORM_MULTILEVEL_BLIND_CASCADE.scene",
            "worlds/parts/flange_deflector.stl",
            "simulation/solvers/unified_world.py",
            "tools/film_scripts/render_multilevel_cascade_scene.py",
        ],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "emergent_discoveries": ws,
        "film_mp4": {
            "bytes": mp4_path.stat().st_size,
            "sha256": _sha256_file(mp4_path),
            "ffprobe": probe,
        },
        "files": files_manifest,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[done] Complete bundle written to {out_dir}")


if __name__ == "__main__":
    main()
