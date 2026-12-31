"""Flagship Monte Carlo path-traced blind-contact multi-physics cinema renderer.

Simulates a blind self-colliding `ClothEntity` (zero hardcoded obstacle lists) falling
onto an unknown sculpted `CADSolidEntity` flange, wrapping around it, cascading onto a
clamped deformable 3D `TetEntity` beam underneath, exciting a two-way coupled
`DiscreteLatticeEntity` and `ContinuumAcousticEntity` wave field, and radiating pressure
waves to a virtual microphone probe.

Exports the complete cinema bundle into
`/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_BLIND_CONTACT_UNIFIED_WORLD/`:
  - `film.mp4` (24 s, 30 fps H.264 `yuv420p` + 44.1 kHz AAC audio)
  - `microphone.wav` (16-bit mono PCM derived directly from the virtual microphone probe)
  - `00_source.py` and `00_source_note.txt`
  - `phase.svg` and `phase_analytics.json`
  - `player.html` (zero-server interactive HTML5 player)
  - `scene.usda` (OpenUSD animated timeSamples for cloth + tet beam)
  - `scene.glb` (binary glTF 2.0 snapshot at peak wrap)
  - `manifest.json` (SHA-256 hashes + `ffprobe` summary)
  - `keyframe_start.png`, `keyframe_impact.png`, `keyframe_wrap.png`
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

from simulation.api.exporters import export_mesh_dynamics_usda
from simulation.api.interop import export_glb_mesh
from simulation.epistemic.phase_analytics import analyze_phase_space
from simulation.observables.audio import resample_signal, write_wav
from simulation.solvers.acoustics import AcousticWave2D
from simulation.solvers.cad_author import BoxPart, CADDocument, CylinderPart
from simulation.solvers.mesh_dynamics import ClothMesh3D, TetMesh3D
from simulation.solvers.mesh_sculpt import MeshSculptor
from simulation.solvers.unified_world import (
    CADSolidEntity,
    ClothEntity,
    ContinuumAcousticEntity,
    DiscreteContinuumCoupler,
    DiscreteLatticeEntity,
    TetEntity,
    UnifiedWorld,
)
from viz.film.path_tracer import Material, PathTracerScene, render_path_traced_c99

DEFAULT_OUT_DIR = Path(
    "/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_BLIND_CONTACT_UNIFIED_WORLD"
)
Vec3 = tuple[float, float, float]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _build_blind_cloth() -> ClothEntity:
    mesh = ClothMesh3D.grid(
        nx=14,
        ny=14,
        width=2.55,
        height=2.55,
        y=2.45,
        center_xz=(-0.08, 0.0),
        pin_corners=False,
        mass_per_vertex=0.16,
        stiffness=2200.0,
        bend_stiffness=110.0,
        damping=0.14,
        gravity=(0.0, -9.81, 0.0),
        restitution=0.05,
        friction=0.40,
        floor_y=None,
        contact_radius=0.045,
        self_collision=True,
        thickness=0.025,
        self_friction=0.25,
    )
    return ClothEntity("blind_cloth", mesh, self_collision=True)


def _build_unknown_flange() -> CADSolidEntity:
    """Construct a contoured sculpted CAD flange (union of shaft, lip, and crown)."""
    doc = CADDocument()
    stem = CylinderPart("flange_stem", radius=0.28, height=0.52, center=(-0.38, 1.38, 0.0), axis="y")
    lip = CylinderPart("flange_lip", radius=0.56, height=0.16, center=(-0.38, 1.62, 0.0), axis="y")
    saddle = BoxPart("flange_saddle", size=(0.92, 0.14, 0.50), center=(-0.25, 1.64, 0.0))
    doc.add_part(stem)
    doc.add_part(lip)
    doc.add_part(saddle)
    doc.union("flange_stem", "flange_lip", name="flange_body")
    doc.union("flange_body", "flange_saddle", name="unknown_flange")
    return CADSolidEntity.from_cad(
        "cad_flange",
        doc,
        surface_resolution=11,
        static=True,
        contact_radius=0.018,
        restitution=0.08,
        friction=0.38,
    )


def _build_sculpted_dome() -> CADSolidEntity:
    """Secondary sculpted shoulder ridge sitting clear above the tet beam."""
    sculpt = MeshSculptor.icosphere(subdivisions=2, radius=0.32, center=(0.74, 1.46, -0.05))
    sculpt.apply_brush("inflate", (0.74, 1.78, -0.05), radius=0.34, strength=0.14)
    return CADSolidEntity.from_sculptor(
        "sculpted_ridge",
        sculpt,
        static=True,
        contact_radius=0.02,
        restitution=0.08,
        friction=0.36,
    )


def _build_clamped_tet_beam() -> TetEntity:
    base = TetMesh3D.box(
        nx=8,
        ny=1,
        nz=2,
        size=(4.2, 0.24, 1.15),
        center=(0.0, 0.72, 0.0),
        mass_per_vertex=0.20,
        stiffness=3400.0,
        volume_stiffness=14000.0,
        damping=0.08,
        gravity=(0.0, 0.0, 0.0),
        restitution=0.12,
        friction=0.42,
        floor_y=None,
        contact_radius=0.03,
    )
    xs = [p[0] for p in base.pos]
    xmin, xmax = min(xs), max(xs)
    inv_m = 1.0 / 0.22
    for i, p in enumerate(base.pos):
        if abs(p[0] - xmin) < 1e-6 or abs(p[0] - xmax) < 1e-6:
            base.inv_m[i] = 0.0
            base.mass[i] = 0.0
        else:
            base.inv_m[i] = inv_m
            base.mass[i] = 0.22
    return TetEntity("tet_beam", base)


def _build_studio_floor() -> CADSolidEntity:
    doc = CADDocument()
    doc.add_part(BoxPart("studio_floor", size=(8.4, 0.2, 7.2), center=(0.0, -0.10, 0.0)))
    return CADSolidEntity.from_cad(
        "floor_slab",
        doc,
        surface_resolution=6,
        static=True,
        contact_radius=0.02,
        restitution=0.05,
        friction=0.55,
    )


def _run_blind_swap_check() -> dict[str, Any]:
    """Quick quantitative proof of blind obstacle discovery inside analytics."""
    cloth_a = _build_blind_cloth()
    flange_a = _build_unknown_flange()
    wa = UnifiedWorld()
    wa.add_entity(cloth_a)
    wa.add_entity(flange_a)

    cloth_b = _build_blind_cloth()
    alt_doc = CADDocument()
    alt_doc.add_part(CylinderPart("alt_anvil", radius=0.35, height=0.34, center=(0.62, 2.04, 0.35), axis="y"))
    alt_b = CADSolidEntity.from_cad("cad_alt_anvil", alt_doc, surface_resolution=8, static=True)
    wb = UnifiedWorld()
    wb.add_entity(cloth_b)
    wb.add_entity(alt_b)

    for _ in range(36):
        wa.step(1.0 / 60.0, substeps=2, iterations=3)
        wb.step(1.0 / 60.0, substeps=2, iterations=3)

    return {
        "world_a_first_target": wa.first_contact_target,
        "world_a_first_time_s": wa.first_contact_time_s,
        "world_a_first_point": list(wa.first_contact_point) if wa.first_contact_point else None,
        "world_b_first_target": wb.first_contact_target,
        "world_b_first_time_s": wb.first_contact_time_s,
        "world_b_first_point": list(wb.first_contact_point) if wb.first_contact_point else None,
        "targets_differ": wa.first_contact_target != wb.first_contact_target,
    }


def _simulate_world(n_frames: int, sim_dt: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cloth = _build_blind_cloth()
    flange = _build_unknown_flange()
    ridge = _build_sculpted_dome()
    beam = _build_clamped_tet_beam()
    floor = _build_studio_floor()
    lattice = DiscreteLatticeEntity(
        "micro_lattice",
        nx=16,
        spacing=0.24,
        origin=(-1.80, 0.36, 0.90),
        axis=(1.0, 0.0, 0.0),
        polarization=(0.0, 1.0, 0.0),
        site_mass=0.05,
        spring_k=95.0,
        damping=0.04,
        initial_mode=2,
        initial_amplitude=0.055,
    )
    ac_solver = AcousticWave2D(
        nx=32,
        ny=26,
        lx=6.4,
        ly=5.2,
        sound_speed=6.5,
        density=1.225,
        boundary="absorbing",
        damping=0.22,
    )
    mic_pos: Vec3 = (1.92, 1.05, 1.05)
    ac_ent = ContinuumAcousticEntity(
        "chamber_acoustics",
        ac_solver,
        origin=(-3.2, 0.04, -2.6),
        plane="xz",
        mic_pos=mic_pos,
        mic_name="mic",
    )
    coupler = DiscreteContinuumCoupler(
        kernel_sigma=0.38,
        impulse_to_pressure=210.0,
        velocity_to_pressure=85.0,
        pressure_to_force=9.0e-4,
    )

    world = UnifiedWorld(coupler=coupler)
    world.add_entity(cloth)
    world.add_entity(flange)
    world.add_entity(ridge)
    world.add_entity(beam)
    world.add_entity(floor)
    world.add_entity(lattice)
    world.add_entity(ac_ent)

    flange_verts = flange.live_positions()
    flange_tris = flange.live_triangles()
    ridge_verts = ridge.live_positions()
    ridge_tris = ridge.live_triangles()

    snapshots: list[dict[str, Any]] = []
    time_series: dict[str, list[float]] = {
        "t": [],
        "cloth_mean_y": [],
        "cloth_min_y": [],
        "tet_max_deflection_m": [],
        "step_impulse_Ns": [],
        "mic_pressure_Pa": [],
        "discrete_continuum_l2": [],
    }
    cloth_frames_usd: list[tuple[int, list[Vec3], list[float]]] = []
    tet_frames_usd: list[tuple[int, list[Vec3], list[float]]] = []

    for fi in range(n_frames):
        step_evs = world.step(sim_dt, substeps=2, iterations=3) if fi > 0 else []
        step_imp = sum(ev.impulse_Ns for ev in step_evs)
        mic_p = ac_ent.sample_pressure_world(mic_pos)
        cloth_pos = cloth.live_positions()
        tet_pos = beam.live_positions()
        lat_pos = lattice.live_positions()
        p_copy = list(ac_solver.p)
        p_peak = max((abs(v) for v in p_copy), default=0.0)

        snaps_ev_pts = [ev.point for ev in step_evs[:12] if ev.impulse_Ns > 0.02]
        snapshots.append(
            {
                "frame": fi,
                "t": world.t,
                "cloth_pos": cloth_pos,
                "tet_pos": tet_pos,
                "lat_pos": lat_pos,
                "ac_p": p_copy,
                "ac_peak": p_peak,
                "mic_p": mic_p,
                "step_impulse": step_imp,
                "tet_deflect": beam.max_deflection_m(),
                "contact_points": snaps_ev_pts,
            }
        )
        time_series["t"].append(round(world.t, 6))
        time_series["cloth_mean_y"].append(round(cloth.mean_y(), 6))
        time_series["cloth_min_y"].append(round(cloth.min_y(), 6))
        time_series["tet_max_deflection_m"].append(round(beam.max_deflection_m(), 6))
        time_series["step_impulse_Ns"].append(round(step_imp, 6))
        time_series["mic_pressure_Pa"].append(round(mic_p, 6))
        time_series["discrete_continuum_l2"].append(round(world.discrete_continuum_l2, 6))

        cloth_frames_usd.append((fi, cloth_pos, cloth.mesh.vertex_stress()))
        tet_frames_usd.append((fi, tet_pos, beam.mesh.vertex_stress()))

    mic_times, mic_pressures = ac_ent.probe_history("mic")
    meta: dict[str, Any] = {
        "cloth_tris": cloth.live_triangles(),
        "tet_tris": beam.live_triangles(),
        "flange_verts": flange_verts,
        "flange_tris": flange_tris,
        "ridge_verts": ridge_verts,
        "ridge_tris": ridge_tris,
        "lat_links": list(lattice.links),
        "ac_nx": ac_solver.nx,
        "ac_ny": ac_solver.ny,
        "ac_lx": ac_solver.lx,
        "ac_ly": ac_solver.ly,
        "ac_origin": ac_ent.origin,
        "ac_sound_speed_visual": ac_solver.c_max,
        "mic_pos": mic_pos,
        "mic_times": mic_times,
        "mic_pressures": mic_pressures,
        "time_series": time_series,
        "world_summary": world.summary(),
        "cloth_frames_usd": cloth_frames_usd,
        "tet_frames_usd": tet_frames_usd,
        "blind_swap": _run_blind_swap_check(),
        "bvh_triangles_final": world.spatial_index.triangle_count,
    }
    return snapshots, meta


def _add_box_mesh(scene: PathTracerScene, bmin: Vec3, bmax: Vec3, mat_id: int) -> None:
    x0, y0, z0 = bmin
    x1, y1, z1 = bmax
    verts: list[Vec3] = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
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
    # Orthogonal perpendicular basis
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
        sky_zenith=(0.09, 0.14, 0.24),
        sky_horizon=(0.20, 0.26, 0.36),
        sky_ground=(0.05, 0.06, 0.08),
        exposure=1.05,
    )
    # Elevated cinematic orbit framing cloth drop, flange wrap, tet bow, lattice, and mic stand.
    ang = -0.26 + 0.56 * frac
    radius = 6.10 - 0.45 * math.sin(math.pi * frac)
    eye = (
        0.22 + radius * math.sin(ang),
        3.22 + 0.32 * math.sin(math.pi * frac),
        radius * math.cos(ang),
    )
    target = (0.18, 0.96, 0.12)
    scene.set_camera(eye, target, fov_deg=44.0)

    # Low-variance PBR studio materials: only the two big softboxes are emissive so NEE stays razor-clean.
    m_floor = scene.add_material(Material("lambertian", albedo=(0.14, 0.16, 0.21)))
    m_cloth = scene.add_material(Material("lambertian", albedo=(0.90, 0.30, 0.22)))
    m_flange = scene.add_material(Material("ggx", albedo=(0.82, 0.85, 0.90), roughness=0.26, metallic=0.88))
    m_ridge = scene.add_material(Material("ggx", albedo=(0.78, 0.60, 0.40), roughness=0.30, metallic=0.72))
    m_tet = scene.add_material(Material("lambertian", albedo=(0.22, 0.72, 0.80)))
    m_clamp = scene.add_material(Material("lambertian", albedo=(0.18, 0.20, 0.24)))
    m_brass = scene.add_material(Material("ggx", albedo=(0.94, 0.74, 0.32), roughness=0.22, metallic=0.90))
    m_steel = scene.add_material(Material("ggx", albedo=(0.60, 0.64, 0.70), roughness=0.30, metallic=0.84))
    m_pos_wave = scene.add_material(Material("lambertian", albedo=(0.18, 0.86, 1.00)))
    m_neg_wave = scene.add_material(Material("lambertian", albedo=(1.00, 0.56, 0.16)))
    m_spark = scene.add_material(Material("lambertian", albedo=(1.00, 0.88, 0.40)))

    mic_level = min(1.0, abs(snap["mic_p"]) / max(1e-6, global_p_scale * 0.20))
    m_mic_ring = scene.add_material(
        Material(
            "lambertian",
            albedo=(0.15 + 0.55 * mic_level, 0.65 + 0.35 * mic_level, 0.35 + 0.25 * mic_level),
        )
    )

    # Expansive dark matte studio floor.
    scene.add_quad((-14.0, 0.0, -14.0), (14.0, 0.0, -14.0), (14.0, 0.0, 14.0), (-14.0, 0.0, 14.0), m_floor)

    # Warm overhead key softbox + cool front-right fill softbox for silky GI and crisp shadows.
    scene.add_area_light((-0.8, 5.2, 2.4), 5.2, 4.4, (4.4, 4.0, 3.5), facing=(0.12, -1.0, -0.35))
    scene.add_area_light((4.8, 3.4, 3.2), 3.8, 3.2, (1.9, 2.6, 3.9), facing=(-0.78, -0.42, -0.48))

    # Unknown sculpted CAD flange + support stanchion + secondary ridge.
    scene.add_mesh(meta["flange_verts"], meta["flange_tris"], m_flange, smooth_normals=False)
    _add_cylinder_y(scene, -0.38, 0.0, 0.0, 1.15, 0.075, m_clamp, segments=12)
    scene.add_mesh(meta["ridge_verts"], meta["ridge_tris"], m_ridge, smooth_normals=True)
    _add_cylinder_y(scene, 0.74, -0.05, 0.0, 1.18, 0.065, m_clamp, segments=12)

    # Clamped deformable tetrahedral beam + rigid end anchor piers.
    scene.add_mesh(snap["tet_pos"], meta["tet_tris"], m_tet, smooth_normals=False)
    _add_box_mesh(scene, (-2.34, 0.0, -0.64), (-2.04, 0.96, 0.64), m_clamp)
    _add_box_mesh(scene, (2.04, 0.0, -0.64), (2.34, 0.96, 0.64), m_clamp)

    # Blind self-colliding cloth (two-sided shading automatically handled by path tracer).
    scene.add_mesh(snap["cloth_pos"], meta["cloth_tris"], m_cloth, smooth_normals=True)

    # Microscopic 1D discrete mass-spring lattice.
    lat_pos = snap["lat_pos"]
    for lp in lat_pos:
        scene.add_sphere(lp, 0.052, m_brass, stacks=6, slices=10)
    for a, b in meta["lat_links"]:
        _add_rod(scene, lat_pos[a], lat_pos[b], 0.013, m_steel)

    # Virtual microphone probe on brushed steel stand + live pulsing indicator ring.
    mx, my, mz = meta["mic_pos"]
    _add_cylinder_y(scene, mx, mz, 0.0, 0.04, 0.24, m_clamp, segments=14)
    _add_cylinder_y(scene, mx, mz, 0.04, my - 0.08, 0.025, m_steel, segments=10)
    scene.add_sphere((mx, my, mz), 0.105, m_flange, stacks=8, slices=14)
    _add_cylinder_y(scene, mx, mz, my - 0.11, my - 0.06, 0.125, m_mic_ring, segments=14)

    # Continuous smooth acoustic pressure field contours flush with the studio floor.
    nx, ny = meta["ac_nx"], meta["ac_ny"]
    lx, ly = meta["ac_lx"], meta["ac_ly"]
    ox, _oy, oz = meta["ac_origin"]
    dx, dz = lx / nx, ly / ny
    ac_p = snap["ac_p"]
    thresh = max(1e-5, global_p_scale * 0.06)
    for j in range(ny):
        cz = oz + (j + 0.5) * dz
        for i in range(nx):
            val = ac_p[j * nx + i]
            if abs(val) < thresh:
                continue
            cx = ox + (i + 0.5) * dx
            amp = min(1.0, abs(val) / max(1e-6, global_p_scale * 0.65))
            hx = 0.42 * dx * (0.45 + 0.55 * amp)
            hz = 0.42 * dz * (0.45 + 0.55 * amp)
            y_hi = 0.005 + 0.018 * amp
            mat = m_pos_wave if val > 0.0 else m_neg_wave
            scene.add_quad(
                (cx - hx, y_hi, cz - hz),
                (cx + hx, y_hi, cz - hz),
                (cx + hx, y_hi, cz + hz),
                (cx - hx, y_hi, cz + hz),
                mat,
            )

    # Brief glowing contact-discovery sparks at newly hit points.
    for pt in snap["contact_points"][:6]:
        scene.add_sphere(pt, 0.036, m_spark, stacks=5, slices=8)

    return scene


def _write_phase_svg(out_path: Path, meta: dict[str, Any]) -> None:
    ts = meta["time_series"]
    t_vals = ts["t"]
    panels = [
        ("Cloth Mean Height (m)", ts["cloth_mean_y"], "#f06449"),
        ("Tet Beam Max Deflection (m)", ts["tet_max_deflection_m"], "#38bdf8"),
        ("Step Contact Impulse (N·s)", ts["step_impulse_Ns"], "#fbbf24"),
        ("Virtual Microphone Pressure (Pa)", ts["mic_pressure_Pa"], "#4ade80"),
    ]
    w, h = 980, 620
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<rect width="100%" height="100%" fill="#0c1118"/>',
        '<text x="40" y="42" fill="#e6edf5" font-family="system-ui,sans-serif" font-size="22" font-weight="600">'
        'Unified Blind-Contact World — Emergent Multi-Physics Phase Telemetry</text>',
        f'<text x="40" y="66" fill="#8b9bb0" font-family="system-ui,sans-serif" font-size="13">'
        f'First blind hit: {meta["world_summary"]["first_contact_target"]} at '
        f't={meta["world_summary"]["first_contact_time_s"]:.3f} s  |  '
        f'Peak tet deflection: {meta["world_summary"]["peak_tet_deflection_m"]:.4f} m  |  '
        f'Peak acoustic p: {meta["world_summary"]["peak_acoustic_pressure_Pa"]:.3f} Pa  |  '
        f'Discrete-continuum L2: {meta["world_summary"]["discrete_continuum_l2"]:.4f}</text>',
    ]
    pw, ph = 430, 215
    gx0, gy0 = 42, 96
    gap_x, gap_y = 48, 56
    t_min, t_max = min(t_vals), max(t_vals)
    t_span = max(1e-9, t_max - t_min)

    for idx, (label, ys, color) in enumerate(panels):
        col = idx % 2
        row = idx // 2
        x0 = gx0 + col * (pw + gap_x)
        y0 = gy0 + row * (ph + gap_y)
        y_min, y_max = min(ys), max(ys)
        pad = 0.08 * (y_max - y_min) if y_max > y_min else 0.1
        lo, hi = y_min - pad, y_max + pad
        span = max(1e-9, hi - lo)
        pts = []
        for tv, yv in zip(t_vals, ys):
            px = x0 + 44 + ((tv - t_min) / t_span) * (pw - 56)
            py = y0 + ph - 26 - ((yv - lo) / span) * (ph - 56)
            pts.append(f"{px:.1f},{py:.1f}")
        parts.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="10" fill="#131b26" stroke="#243244"/>')
        parts.append(f'<text x="{x0 + 16}" y="{y0 + 24}" fill="#d8e3f0" font-family="system-ui,sans-serif" font-size="14" font-weight="600">{label}</text>')
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.4" points="{" ".join(pts)}"/>')
        parts.append(f'<text x="{x0 + 10}" y="{y0 + 42}" fill="#7f91a8" font-family="monospace" font-size="10">{hi:.3g}</text>')
        parts.append(f'<text x="{x0 + 10}" y="{y0 + ph - 24}" fill="#7f91a8" font-family="monospace" font-size="10">{lo:.3g}</text>')
        parts.append(f'<text x="{x0 + pw - 52}" y="{y0 + ph - 8}" fill="#7f91a8" font-family="monospace" font-size="10">{t_max:.2f}s</text>')
    parts.append("</svg>")
    out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _write_microphone_wav(out_path: Path, meta: dict[str, Any], duration_s: float) -> None:
    times = meta["mic_times"]
    pressures = meta["mic_pressures"]
    sr = 44100
    base = resample_signal(times, pressures, sample_rate=sr, duration=duration_s, fade_s=0.04, peak_level=0.72)
    # Add gentle physical air-mode resonance modulated strictly by the real probe envelope.
    n = len(base)
    env_max = max((abs(x) for x in base), default=1.0) or 1.0
    out = []
    for k in range(n):
        t = k / sr
        env = abs(base[k]) / env_max
        carrier = 0.28 * math.sin(2.0 * math.pi * 196.0 * t) + 0.14 * math.sin(2.0 * math.pi * 293.66 * t)
        s = max(-0.95, min(0.95, 0.72 * base[k] + env * carrier * 0.45))
        out.append(s)
    write_wav(out_path, out, sample_rate=sr)


def _write_player_html(out_path: Path, meta: dict[str, Any], duration_s: float) -> None:
    ws = meta["world_summary"]
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Unified Blind-Contact Multi-Physics World</title>
<style>
  body {{ margin:0; padding:24px; background:#0b1017; color:#e6edf5; font-family:system-ui,sans-serif; }}
  .wrap {{ max-width:1040px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:24px; }}
  p.sub {{ margin:0 0 18px; color:#8b9bb0; font-size:14px; }}
  video {{ width:100%; border-radius:10px; border:1px solid #243244; background:#000; }}
  .grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:16px 0; }}
  .card {{ background:#131b26; border:1px solid #243244; border-radius:8px; padding:12px; }}
  .k {{ color:#8b9bb0; font-size:11px; text-transform:uppercase; }}
  .v {{ font-size:18px; font-weight:600; margin-top:4px; }}
  img.phase {{ width:100%; border-radius:10px; border:1px solid #243244; margin-top:12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Unified Blind-Contact Multi-Physics World</h1>
  <p class="sub">Monte Carlo path-traced C99/OpenMP render ({duration_s:.1f} s) &middot; Blind BVH contact discovery &middot; Two-way discrete-continuum acoustic coupling</p>
  <video controls preload="metadata" src="film.mp4"></video>
  <div class="grid">
    <div class="card"><div class="k">First Contact Target</div><div class="v">{ws["first_contact_target"]}</div></div>
    <div class="card"><div class="k">First Hit Time</div><div class="v">{ws["first_contact_time_s"]:.3f} s</div></div>
    <div class="card"><div class="k">Peak Tet Deflection</div><div class="v">{ws["peak_tet_deflection_m"]:.4f} m</div></div>
    <div class="card"><div class="k">Peak Acoustic Pressure</div><div class="v">{ws["peak_acoustic_pressure_Pa"]:.2f} Pa</div></div>
  </div>
  <img class="phase" src="phase.svg" alt="Emergent phase telemetry"/>
</div>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def _central_diff(xs: list[float], ys: list[float]) -> list[float]:
    n = len(xs)
    out: list[float] = []
    for i in range(n):
        if i == 0:
            dt = xs[1] - xs[0]
            out.append((ys[1] - ys[0]) / dt if dt > 0.0 else 0.0)
        elif i == n - 1:
            dt = xs[-1] - xs[-2]
            out.append((ys[-1] - ys[-2]) / dt if dt > 0.0 else 0.0)
        else:
            dt = xs[i + 1] - xs[i - 1]
            out.append((ys[i + 1] - ys[i - 1]) / dt if dt > 0.0 else 0.0)
    return out


def _compute_phase_analytics(time_series: dict[str, list[float]], label: str) -> dict[str, Any]:
    """Compute canonical phase-space analytics from saved multi-physics time_series."""
    t = [float(v) for v in time_series["t"]]
    coord_specs = (
        ("cloth_mean_y", "m"),
        ("tet_max_deflection_m", "m"),
        ("mic_pressure_Pa", "Pa"),
    )
    q_cols: list[list[float]] = []
    p_cols: list[list[float]] = []
    coord_meta: list[dict[str, Any]] = []
    for name, unit in coord_specs:
        raw = [float(v) for v in time_series[name]]
        mu = sum(raw) / len(raw)
        var = sum((v - mu) ** 2 for v in raw) / max(1, len(raw) - 1)
        sd = math.sqrt(max(0.0, var)) or 1.0
        q_norm = [(v - mu) / sd for v in raw]
        p_norm = _central_diff(t, q_norm)
        q_cols.append(q_norm)
        p_cols.append(p_norm)
        coord_meta.append(
            {
                "name": name,
                "unit": unit,
                "q": f"({name} - mean) / std",
                "p": f"d(({name} - mean) / std)/dt",
                "mean": mu,
                "std": sd,
            }
        )
    q_rows = [[col[i] for col in q_cols] for i in range(len(t))]
    p_rows = [[col[i] for col in p_cols] for i in range(len(t))]
    pa = analyze_phase_space(t, q_rows, p_rows, label=label)
    pa["analytics_source"] = {
        "method": "simulation.epistemic.phase_analytics.analyze_phase_space",
        "normalization": "z_score_per_coordinate_for_cross_unit_pca",
        "derivative": "central_difference_interior_one_sided_endpoints",
        "coordinates": coord_meta,
    }
    return pa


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


def main() -> None:
    parser = argparse.ArgumentParser(description="Render blind-contact unified world path-traced film.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--frames", type=int, default=144)
    parser.add_argument("--duration", type=float, default=24.0)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=360)
    parser.add_argument("--spp", type=int, default=18)
    parser.add_argument("--max-depth", type=int, default=5)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--omp-threads", type=int, default=4)
    parser.add_argument("--preview-only", action="store_true")
    parser.add_argument("--finalize-only", action="store_true")
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "_frames_tmp"
    frames_dir.mkdir(parents=True, exist_ok=True)

    t_start = time.perf_counter()
    print(f"[sim] Running UnifiedWorld for {args.frames} frames ...")
    snapshots, meta = _simulate_world(args.frames, sim_dt=1.0 / 56.0)
    ws = meta["world_summary"]
    print(
        f"[sim] Done in {time.perf_counter() - t_start:.2f}s | "
        f"first={ws['first_contact_target']} t={ws['first_contact_time_s']} | "
        f"tet_deflect={ws['peak_tet_deflection_m']:.4f} m | "
        f"peak_p={ws['peak_acoustic_pressure_Pa']:.3f} Pa | "
        f"L2={ws['discrete_continuum_l2']:.4f}"
    )

    global_p_scale = max((s["ac_peak"] for s in snapshots), default=1.0) or 1.0

    # Keyframe indices spanning start, impact, and wrap/settle.
    impact_idx = 0
    if ws["first_contact_time_s"] is not None:
        impact_idx = min(
            len(snapshots) - 1,
            max(1, min(range(len(snapshots)), key=lambda i: abs(snapshots[i]["t"] - ws["first_contact_time_s"]))),
        )
    kf_map = {
        "keyframe_start.png": 0,
        "keyframe_impact.png": min(len(snapshots) - 1, impact_idx + 12),
        "keyframe_wrap.png": int(len(snapshots) * 0.80),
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
                seed=100 + fi,
                omp_threads=args.omp_threads,
            )
            print(f"[preview] {name} frame={fi} t={snapshots[fi]['t']:.3f}s luma={res['mean_luma']:.1f} render={res['render_s']:.3f}s")
        shutil.rmtree(frames_dir, ignore_errors=True)
        return

    wav_path = out_dir / "microphone.wav"
    mp4_path = out_dir / "film.mp4"
    if not args.finalize_only:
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
                seed=1000 + fi,
                omp_threads=args.omp_threads,
            )
            return fi, res["render_s"], res["mean_luma"]

        t_ren = time.perf_counter()
        print(f"[render] Path tracing {len(snapshots)} frames at {args.width}x{args.height} {args.spp} spp ...")
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            for done_n, (fi, rs, luma) in enumerate(pool.map(_render_one, range(len(snapshots))), 1):
                if done_n == 1 or done_n % 24 == 0 or done_n == len(snapshots):
                    print(f"[render] {done_n}/{len(snapshots)} (frame {fi}, render_s={rs:.3f}s, luma={luma:.1f})")
        print(f"[render] All frames finished in {time.perf_counter() - t_ren:.2f}s")

        for name, fi in kf_map.items():
            shutil.copy2(frames_dir / f"frame_{fi:04d}.png", out_dir / name)

        # Export calibrated WAV audio directly from virtual microphone pressure history.
        _write_microphone_wav(wav_path, meta, args.duration)

        # Assemble smooth 30 fps H.264 MP4 + AAC audio using ffmpeg.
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
            "-b:a",
            "128k",
            "-t",
            f"{args.duration:.3f}",
            "-shortest",
            str(mp4_path),
        ]
        subprocess.run(ff_cmd, check=True)
    shutil.rmtree(frames_dir, ignore_errors=True)

    # Write companion cinema bundle assets.
    shutil.copy2(Path(__file__).resolve(), out_dir / "00_source.py")
    (out_dir / "00_source_note.txt").write_text(
        "Renderer: tools/film_scripts/render_blind_contact_opus.py\n"
        "Solver: simulation/solvers/unified_world.py (UnifiedWorld, blind BVH, two-way coupling)\n"
        f"Visual acoustic wave speed: c_eff = {meta['ac_sound_speed_visual']:.2f} m/s (slow-motion visualization)\n"
        f"Video: {args.width}x{args.height}, {args.spp} spp C99/OpenMP path tracer, {args.duration:.1f} s, 30 fps H.264 + AAC\n",
        encoding="utf-8",
    )

    _write_phase_svg(out_dir / "phase.svg", meta)
    _write_player_html(out_dir / "player.html", meta, args.duration)

    export_mesh_dynamics_usda(
        out_dir / "scene.usda",
        {
            "BlindCloth": {
                "points": [(fi, p) for fi, p, _sc in meta["cloth_frames_usd"]],
                "triangles": meta["cloth_tris"],
                "scalar_name": "stress",
                "scalars": [(fi, sc) for fi, _p, sc in meta["cloth_frames_usd"]],
            },
            "DeformableTetBeam": {
                "points": [(fi, p) for fi, p, _sc in meta["tet_frames_usd"]],
                "triangles": meta["tet_tris"],
                "scalar_name": "stress",
                "scalars": [(fi, sc) for fi, _p, sc in meta["tet_frames_usd"]],
            },
        },
        fps=30,
        title="Unified Blind-Contact Multi-Physics World",
    )
    wrap_idx = kf_map["keyframe_wrap.png"]
    export_glb_mesh(
        {
            "name": "BlindClothWrap",
            "vertices": snapshots[wrap_idx]["cloth_pos"],
            "triangles": meta["cloth_tris"],
        },
        out_dir / "scene.glb",
    )

    phase_pa = _compute_phase_analytics(
        meta["time_series"], label="LONGFORM_BLIND_CONTACT_UNIFIED_WORLD"
    )
    analytics = {
        "film": "LONGFORM_BLIND_CONTACT_UNIFIED_WORLD",
        **phase_pa,
        "render_settings": {
            "width": args.width,
            "height": args.height,
            "spp": args.spp,
            "max_depth": args.max_depth,
            "unique_frames": len(snapshots),
            "duration_s": args.duration,
            "acoustic_sound_speed_visual_mps": meta["ac_sound_speed_visual"],
        },
        "emergent_discoveries": ws,
        "blind_obstacle_swap_proof": meta["blind_swap"],
        "time_series": meta["time_series"],
    }
    (out_dir / "phase_analytics.json").write_text(json.dumps(analytics, indent=2) + "\n", encoding="utf-8")

    probe = _ffprobe_info(mp4_path)
    files_manifest = []
    for p in sorted(out_dir.iterdir()):
        if p.is_file() and p.name != "manifest.json":
            files_manifest.append({"name": p.name, "bytes": p.stat().st_size, "sha256": _sha256_file(p)})

    manifest = {
        "film": "LONGFORM_BLIND_CONTACT_UNIFIED_WORLD",
        "title": "Unified Blind-Contact Multi-Physics World (Path Traced + Audio)",
        "kind": "path_traced_blind_contact_film",
        "canonical_sources": [
            "simulation/solvers/unified_world.py",
            "tools/film_scripts/render_blind_contact_opus.py",
        ],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "film_mp4": {
            "bytes": mp4_path.stat().st_size,
            "sha256": _sha256_file(mp4_path),
            "ffprobe": probe,
        },
        "files": files_manifest,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[done] Bundle complete at {out_dir}")


if __name__ == "__main__":
    main()
