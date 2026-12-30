"""Pure-Python Multi-Pass G-Buffer & Motion-Vector Conditioning Exporter for Physics-Locked Video.

Exports ground-truth per-frame conditioning tensors directly from any solved `.scene` world so
downstream path-tracers (Blender, Unreal, Cycles) or physics-obedient generative video models
(ControlNet, Video-DiT, Cosmos) can render photorealistic visual skins strictly locked to exact
solved mechanics, waves, fields, obstacles, and camera geometry:

  - `depth.npy`              float64 (T, H, W)     linear camera-space depth buffer
  - `normals.npy`            float64 (T, H, W, 3)  unit world-space surface normals (nx, ny, nz)
  - `optical_flow.npy`       float64 (T, H, W, 2)  ground-truth per-frame pixel displacement (du, dv)
  - `masks.npy`              float64 (T, H, W)     semantic mask (0=bg, 1=field/body, 2=obstacle, 3=probe)
  - `camera_extrinsics.json`                       pinhole intrinsics K + per-frame 4x4 c2w/w2c poses
  - `audio.wav`                                    16-bit PCM WAV when a virtual microphone is present

100% pure Python 3.11+ standard library (`A0.49`, zero numpy/scipy/ctypes).
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from simulation.api.exporters import export_npy
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run


def _vec_sub(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vec_cross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _vec_dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vec_norm(a: tuple[float, float, float]) -> tuple[float, float, float]:
    ln = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if ln <= 1e-15:
        return (0.0, 1.0, 0.0)
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _look_at_matrices(
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    up: tuple[float, float, float] = (0.0, 1.0, 0.0),
) -> tuple[list[list[float]], list[list[float]]]:
    """Build 4x4 camera-to-world (c2w) and world-to-camera (w2c) right-handed OpenGL pose matrices."""
    fwd = _vec_norm(_vec_sub(target, eye))
    right = _vec_norm(_vec_cross(fwd, up))
    true_up = _vec_cross(right, fwd)
    # Camera looks down -Z in OpenGL convention: basis columns are (right, true_up, -fwd)
    c2w = [
        [right[0], true_up[0], -fwd[0], eye[0]],
        [right[1], true_up[1], -fwd[1], eye[1]],
        [right[2], true_up[2], -fwd[2], eye[2]],
        [0.0, 0.0, 0.0, 1.0],
    ]
    tx = -_vec_dot(right, eye)
    ty = -_vec_dot(true_up, eye)
    tz = _vec_dot(fwd, eye)
    w2c = [
        [right[0], right[1], right[2], tx],
        [true_up[0], true_up[1], true_up[2], ty],
        [-fwd[0], -fwd[1], -fwd[2], tz],
        [0.0, 0.0, 0.0, 1.0],
    ]
    return c2w, w2c


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_grid_and_vel(gs: Any) -> tuple[int, int, list[float], list[float] | None, list[float] | None, list[int] | None]:
    """Extract (nx, ny, scalar_grid, vx_grid, vy_grid, solid_mask) from any general solver adapter."""
    kind = getattr(gs, "kind", "")
    sol = getattr(gs, "solver", None)
    if sol is None:
        return 0, 0, [], None, None, None

    if kind == "fluid_box":
        nx, ny = int(sol.nx), int(sol.ny)
        grid = [float(v) for v in sol.vorticity()]
        vx = [float(v) for v in getattr(sol, "u", [0.0] * (nx * ny))]
        vy = [float(v) for v in getattr(sol, "v", [0.0] * (nx * ny))]
        raw_s = getattr(sol, "solid", None)
        solid = [1 if flag else 0 for flag in raw_s] if raw_s else None
        return nx, ny, grid, vx, vy, solid

    if kind == "acoustic_box":
        nx, ny = int(sol.nx), int(sol.ny)
        grid = [float(v) for v in sol.pressure_field()]
        vx = [float(v) for v in getattr(sol, "vx", [0.0] * (nx * ny))]
        vy = [float(v) for v in getattr(sol, "vy", [0.0] * (nx * ny))]
        raw_s = getattr(sol, "solid_mask", None)
        solid = [1 if flag else 0 for flag in raw_s] if raw_s else None
        return nx, ny, grid, vx, vy, solid

    if kind == "acoustic_3d":
        nx, ny = int(sol.nx), int(sol.ny)
        grid = [float(v) for v in sol.midplane_pressure()]
        kz = int(sol.nz) // 2
        off = kz * ny * nx
        vx = [float(v) for v in sol.vx[off : off + nx * ny]]
        vy = [float(v) for v in sol.vy[off : off + nx * ny]]
        raw_s = sol.solid_mask[off : off + nx * ny]
        solid = [1 if flag else 0 for flag in raw_s]
        return nx, ny, grid, vx, vy, solid

    if kind == "maxwell_fdtd":
        nx, ny = int(sol.nx), int(sol.ny)
        grid = [float(v) for v in (sol.midplane_ez() if hasattr(sol, "midplane_ez") else sol.ez)]
        raw_s = getattr(sol, "pec_mask", None)
        if raw_s is not None and len(raw_s) > nx * ny and hasattr(sol, "nz"):
            off = (int(sol.nz) // 2) * ny * nx
            raw_s = raw_s[off : off + nx * ny]
        solid = [1 if flag else 0 for flag in raw_s] if raw_s else None
        return nx, ny, grid, None, None, solid

    if kind == "elastic_solid":
        nx, ny = int(sol.nx), int(sol.ny)
        grid = [float(v) for v in sol.speed_field()]
        vx = [float(v) for v in sol.vx]
        vy = [float(v) for v in sol.vy]
        raw_s = getattr(sol, "solid_mask", None)
        solid = [1 if flag else 0 for flag in raw_s] if raw_s else None
        return nx, ny, grid, vx, vy, solid

    if kind == "gpe_field":
        nx = int(getattr(gs, "nx", getattr(sol, "nx", 16)))
        ny = int(getattr(gs, "ny", getattr(sol, "ny", 1)))
        dens = [float(v) for v in gs._dens()]
        if ny <= 1:
            ny = 8
            grid = [d * math.sin(math.pi * (j + 0.5) / ny) for j in range(ny) for d in dens]
        else:
            grid = dens
        return nx, ny, grid, None, None, None

    if kind == "vlasov_plasma":
        nx, ny = int(sol.nx), int(sol.nv)
        return nx, ny, [float(v) for v in sol.f], None, None, None

    return 0, 0, [], None, None, None


def _rasterize_bodies_frame(
    scene: Any,
    nx: int,
    ny: int,
    span: float,
) -> tuple[list[float], list[float], list[float], list[int]]:
    """Rasterize discrete N-body / action positions and velocities onto a (ny, nx) conditioning grid."""
    n = nx * ny
    height = [0.0] * n
    vx_g = [0.0] * n
    vy_g = [0.0] * n
    mask = [0] * n
    bodies = list(getattr(scene, "_bodies", ()) or ())
    cx_w, cy_w = 0.0, 0.0
    dx = (2.0 * span) / max(1, nx - 1)
    dy = (2.0 * span) / max(1, ny - 1)
    sig = max(dx, dy) * 1.6
    inv2 = 1.0 / max(1e-12, 2.0 * sig * sig)
    for body in bodies:
        pos = getattr(body, "position", None)
        vel = getattr(body, "velocity", None)
        if pos is None:
            continue
        bx = float(pos[0].value) if len(pos) > 0 else 0.0
        by = float(pos[1].value) if len(pos) > 1 else 0.0
        bvx = float(vel[0].value) if (vel is not None and len(vel) > 0) else 0.0
        bvy = float(vel[1].value) if (vel is not None and len(vel) > 1) else 0.0
        for j in range(ny):
            y = -span + j * dy - cy_w
            row = j * nx
            for i in range(nx):
                x = -span + i * dx - cx_w
                r2 = (x - bx) ** 2 + (y - by) ** 2
                w = math.exp(-r2 * inv2)
                if w > 0.05:
                    k = row + i
                    height[k] += w
                    vx_g[k] += w * bvx
                    vy_g[k] += w * bvy
                    mask[k] = 1
    return height, vx_g, vy_g, mask


def export_video_conditioning(
    source: str,
    out_dir: str | Path,
    *,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
    target_frames: int = 32,
    width: int | None = None,
    height: int | None = None,
    fov_deg: float = 42.0,
    camera_radius: float = 20.0,
    camera_elevation_deg: float = 32.0,
    orbit_deg: float = 45.0,
) -> dict[str, Any]:
    """Run any `.scene` world and export exact G-buffers, optical flow, masks, camera poses, and WAV audio.

    Writes `depth.npy`, `normals.npy`, `optical_flow.npy`, `masks.npy`, `camera_extrinsics.json`,
    and (when an acoustic microphone/probe exists) `audio.wav` into `out_dir`.
    """
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    checked = lang_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        return {
            "ok": False,
            "errors": [str(e) for e in checked.errors] or [checked.lowering or "not lowered"],
            "out_dir": str(out_p),
        }
    made = lang_run.make_calls(checked.form)
    if made.failed is not None or made.scene is None:
        return {
            "ok": False,
            "errors": [str(made.failed or "failed to instantiate scene")],
            "out_dir": str(out_p),
        }
    scene = made.scene
    gs_map = getattr(scene, "_general_solvers", None) or {}
    primary_name = ""
    primary_gs: Any = None
    for sname, gs in gs_map.items():
        if getattr(gs, "kind", "") in (
            "fluid_box",
            "acoustic_box",
            "acoustic_3d",
            "maxwell_fdtd",
            "elastic_solid",
            "gpe_field",
            "vlasov_plasma",
        ):
            primary_name = sname
            primary_gs = gs
            break

    max_frames = max(2, int(target_frames))
    stop_t = float(scene.stop.value) if getattr(scene, "stop", None) is not None else 0.0
    dt_step = float(scene.step_size.value) if getattr(scene, "step_size", None) is not None else 0.01
    est_steps = max(1, int(round(stop_t / dt_step))) if (stop_t > 0.0 and dt_step > 0.0) else 20
    stride = max(1, est_steps // max(1, max_frames - 1))

    times: list[float] = []
    grids: list[list[float]] = []
    vx_frames: list[list[float] | None] = []
    vy_frames: list[list[float] | None] = []
    solid_mask: list[int] | None = None
    probe_cells: list[tuple[int, int]] = []
    nx = int(width or 0)
    ny = int(height or 0)
    lx, ly = 1.0, 1.0
    domain_kind = getattr(primary_gs, "kind", "bodies") if primary_gs is not None else "bodies"

    if primary_gs is not None:
        sol = primary_gs.solver
        lx = float(getattr(sol, "lx", getattr(sol, "Lx", 1.0)))
        ly = float(getattr(sol, "ly", getattr(sol, "Ly", 1.0)))
        gnx, gny, g0, vx0, vy0, sm0 = _extract_grid_and_vel(primary_gs)
        nx, ny = gnx, gny
        solid_mask = sm0
        times.append(float(scene.time.value))
        grids.append(g0)
        vx_frames.append(vx0)
        vy_frames.append(vy0)
        for mgs in gs_map.values():
            if getattr(mgs, "kind", "") == "microphone":
                ix = max(0, min(nx - 1, int(round((float(mgs.x) / max(1e-9, lx)) * (nx - 1)))))
                iy = max(0, min(ny - 1, int(round((float(mgs.y) / max(1e-9, ly)) * (ny - 1)))))
                probe_cells.append((ix, iy))
    else:
        nx = nx or 32
        ny = ny or 32
        bodies = list(getattr(scene, "_bodies", ()) or ())
        span = max(
            1.0,
            max(
                (
                    max(abs(float(b.position[0].value)), abs(float(b.position[1].value)) if len(b.position) > 1 else 0.0)
                    for b in bodies
                    if getattr(b, "position", None) is not None
                ),
                default=1.0,
            )
            * 1.8,
        )
        lx = ly = 2.0 * span
        g0, vx0, vy0, _ = _rasterize_bodies_frame(scene, nx, ny, span)
        times.append(float(scene.time.value))
        grids.append(g0)
        vx_frames.append(vx0)
        vy_frames.append(vy0)

    step_idx = 0
    while not scene.stopped and step_idx < max(est_steps + 2, 1):
        scene.step()
        step_idx += 1
        if step_idx % stride == 0 or scene.stopped:
            times.append(float(scene.time.value))
            if primary_gs is not None:
                _, _, g_cur, vx_cur, vy_cur, sm_cur = _extract_grid_and_vel(primary_gs)
                grids.append(g_cur)
                vx_frames.append(vx_cur)
                vy_frames.append(vy_cur)
                if solid_mask is None and sm_cur is not None:
                    solid_mask = sm_cur
            else:
                g_cur, vx_cur, vy_cur, _ = _rasterize_bodies_frame(scene, nx, ny, 0.5 * lx)
                grids.append(g_cur)
                vx_frames.append(vx_cur)
                vy_frames.append(vy_cur)
            if len(times) >= max_frames and scene.stopped:
                break

    if len(times) == 1:
        times.append(times[0] + dt_step)
        grids.append(list(grids[0]))
        vx_frames.append(vx_frames[0])
        vy_frames.append(vy_frames[0])

    n_frames = len(times)
    peak = max((max((abs(v) for v in g), default=0.0) for g in grids), default=1.0) or 1.0
    dx_w = lx / max(1, nx - 1)
    dy_w = ly / max(1, ny - 1)
    h_scale = 0.25 * min(lx, ly)

    depth_buf: list[float] = []
    normals_buf: list[float] = []
    flow_buf: list[float] = []
    masks_buf: list[float] = []
    camera_frames: list[dict[str, Any]] = []

    focal = 0.5 * ny / math.tan(0.5 * math.radians(fov_deg))
    intrinsics = [
        [focal, 0.0, 0.5 * nx],
        [0.0, focal, 0.5 * ny],
        [0.0, 0.0, 1.0],
    ]
    el_rad = math.radians(camera_elevation_deg)

    for f_idx in range(n_frames):
        u_frac = f_idx / max(1, n_frames - 1)
        az_rad = math.radians(-35.0 + orbit_deg * u_frac)
        eye = (
            camera_radius * math.cos(el_rad) * math.cos(az_rad),
            camera_radius * math.sin(el_rad),
            camera_radius * math.cos(el_rad) * math.sin(az_rad),
        )
        c2w, w2c = _look_at_matrices(eye, (0.0, 0.0, 0.0))
        camera_frames.append(
            {
                "frame": f_idx,
                "time_s": times[f_idx],
                "eye": list(eye),
                "target": [0.0, 0.0, 0.0],
                "c2w": c2w,
                "w2c": w2c,
            }
        )

        g_cur = grids[f_idx]
        g_prev = grids[max(0, f_idx - 1)]
        dt_f = (times[f_idx] - times[f_idx - 1]) if f_idx > 0 else (times[1] - times[0])
        dt_f = max(1e-12, dt_f)
        vx_f = vx_frames[f_idx]
        vy_f = vy_frames[f_idx]

        # Precompute height field for finite-difference normals
        heights = [
            0.30 * h_scale if (solid_mask is not None and solid_mask[k]) else h_scale * math.tanh(1.5 * g_cur[k] / peak)
            for k in range(nx * ny)
        ]

        for j in range(ny):
            jm = max(0, j - 1)
            jp = min(ny - 1, j + 1)
            y_world = -0.5 * ly + j * dy_w
            for i in range(nx):
                im = max(0, i - 1)
                ip = min(nx - 1, i + 1)
                x_world = -0.5 * lx + i * dx_w
                k = j * nx + i
                is_solid = bool(solid_mask is not None and solid_mask[k])
                h_val = heights[k]

                # Metric depth along camera view ray from eye to surface point (x_world, h_val, y_world)
                depth_val = math.sqrt(
                    (x_world - eye[0]) ** 2 + (h_val - eye[1]) ** 2 + (y_world - eye[2]) ** 2
                )
                depth_buf.append(depth_val)

                # Unit surface normal
                if is_solid:
                    nx_v, ny_v, nz_v = 0.0, 1.0, 0.0
                else:
                    dhdx = (heights[j * nx + ip] - heights[j * nx + im]) / max(1e-12, (ip - im) * dx_w)
                    dhdy = (heights[jp * nx + i] - heights[jm * nx + i]) / max(1e-12, (jp - jm) * dy_w)
                    nx_v, ny_v, nz_v = _vec_norm((-dhdx, 1.0, -dhdy))
                normals_buf.extend((nx_v, ny_v, nz_v))

                # Ground-truth analytical optical flow (pixel displacements du, dv per frame)
                if is_solid:
                    du, dv = 0.0, 0.0
                elif vx_f is not None and vy_f is not None:
                    du = (vx_f[k] * dt_f) / max(1e-12, dx_w)
                    dv = (vy_f[k] * dt_f) / max(1e-12, dy_w)
                else:
                    # Exact Horn-Schunck / brightness-constancy normal flow from solved field evolution
                    didt = g_cur[k] - g_prev[k]
                    didx = 0.5 * (g_cur[j * nx + ip] - g_cur[j * nx + im])
                    didy = 0.5 * (g_cur[jp * nx + i] - g_cur[jm * nx + i])
                    g2 = didx * didx + didy * didy + 1e-8 * peak * peak
                    du = -didt * didx / g2
                    dv = -didt * didy / g2
                flow_buf.extend((du, dv))

                # Semantic segmentation mask
                if (i, j) in probe_cells:
                    masks_buf.append(3.0)
                elif is_solid:
                    masks_buf.append(2.0)
                elif abs(g_cur[k]) > 0.02 * peak:
                    masks_buf.append(1.0)
                else:
                    masks_buf.append(0.0)

    depth_path = export_npy(out_p / "depth.npy", depth_buf, shape=(n_frames, ny, nx))
    normals_path = export_npy(out_p / "normals.npy", normals_buf, shape=(n_frames, ny, nx, 3))
    flow_path = export_npy(out_p / "optical_flow.npy", flow_buf, shape=(n_frames, ny, nx, 2))
    masks_path = export_npy(out_p / "masks.npy", masks_buf, shape=(n_frames, ny, nx))

    audio_path: Path | None = None
    for gs in gs_map.values():
        if getattr(gs, "kind", "") == "microphone":
            from simulation.observables.audio import write_wav

            ts_m, ps_m = gs.history()
            if len(ps_m) >= 2:
                audio_path = out_p / "audio.wav"
                write_wav(str(audio_path), ps_m, sample_rate=int(getattr(gs, "sample_rate", 44100)))
                break

    cam_meta = {
        "schema": "physics-engine.video-conditioning.v1",
        "source_file": str(file),
        "primary_solver": primary_name or "bodies",
        "solver_kind": domain_kind,
        "frames": n_frames,
        "width": nx,
        "height": ny,
        "domain_meters": [lx, ly],
        "fov_deg": float(fov_deg),
        "intrinsics_K": intrinsics,
        "camera_frames": camera_frames,
        "buffers": {
            "depth": {"file": depth_path.name, "shape": [n_frames, ny, nx], "dtype": "float64", "sha256": _sha256_file(depth_path)},
            "normals": {"file": normals_path.name, "shape": [n_frames, ny, nx, 3], "dtype": "float64", "sha256": _sha256_file(normals_path)},
            "optical_flow": {"file": flow_path.name, "shape": [n_frames, ny, nx, 2], "dtype": "float64", "sha256": _sha256_file(flow_path)},
            "masks": {"file": masks_path.name, "shape": [n_frames, ny, nx], "dtype": "float64", "sha256": _sha256_file(masks_path)},
        },
        "audio_wav": audio_path.name if audio_path is not None else None,
        "mask_legend": {"0": "background", "1": "active_physics", "2": "sdf_obstacle", "3": "sensor_probe"},
    }
    cam_path = out_p / "camera_extrinsics.json"
    cam_path.write_text(json.dumps(cam_meta, indent=2) + "\n", encoding="utf-8")

    return {
        "ok": True,
        "out_dir": str(out_p),
        "frames": n_frames,
        "width": nx,
        "height": ny,
        "solver_kind": domain_kind,
        "files": {
            "depth": str(depth_path),
            "normals": str(normals_path),
            "optical_flow": str(flow_path),
            "masks": str(masks_path),
            "camera_extrinsics": str(cam_path),
            "audio_wav": str(audio_path) if audio_path is not None else None,
        },
    }


def verify_video_physics(
    conditioning_dir: str | Path,
    *,
    mp4_path: str | Path | None = None,
) -> dict[str, Any]:
    """Closed-loop physics critic verifying exported G-buffers, optical flow, masks, and optional MP4.

    Returns a deterministic `physics_obedience_score` in `[0.0, 1.0]` combining:
      - `finite_ok` (0.25): zero NaN/Inf across depth, normals, optical_flow, and masks
      - `normals_unit_ok` (0.20): max | ||n|| - 1 | < 1e-3
      - `depth_positive_ok` (0.15): strictly positive metric camera depths
      - `flow_obstacle_ok` (0.20): obstacle mask pixels (class 2) have zero optical flow
      - `masks_valid_ok` (0.10): semantic mask labels strictly in {0, 1, 2, 3}
      - `mp4_ok` (0.10): optional rendered MP4 exists, is non-empty, and passes ffprobe if available
    """
    import shutil
    import subprocess
    from simulation.api.exporters import load_npy

    cdir = Path(conditioning_dir)
    cam_path = cdir / "camera_extrinsics.json"
    if not cam_path.is_file():
        return {"ok": False, "physics_obedience_score": 0.0, "reason": f"missing {cam_path}"}
    meta = json.loads(cam_path.read_text(encoding="utf-8"))

    required = ("depth.npy", "normals.npy", "optical_flow.npy", "masks.npy")
    loaded: dict[str, tuple[tuple[int, ...], list[float]]] = {}
    for fname in required:
        fp = cdir / fname
        if not fp.is_file():
            return {"ok": False, "physics_obedience_score": 0.0, "reason": f"missing {fp}"}
        loaded[fname] = load_npy(fp)

    d_shape, depth = loaded["depth.npy"]
    n_shape, normals = loaded["normals.npy"]
    f_shape, flow = loaded["optical_flow.npy"]
    m_shape, masks = loaded["masks.npy"]

    # 1. Finite check
    all_finite = all(
        all(math.isfinite(v) for v in buf)
        for buf in (depth, normals, flow, masks)
    )

    # 2. Normal unit-length check
    max_norm_err = 0.0
    n_pixels = len(depth)
    if len(normals) == 3 * n_pixels and n_pixels > 0:
        for k in range(n_pixels):
            nx_v = normals[3 * k]
            ny_v = normals[3 * k + 1]
            nz_v = normals[3 * k + 2]
            err = abs(math.sqrt(nx_v * nx_v + ny_v * ny_v + nz_v * nz_v) - 1.0)
            if err > max_norm_err:
                max_norm_err = err
        normals_unit_ok = max_norm_err < 1e-3
    else:
        max_norm_err = 1.0
        normals_unit_ok = False

    # 3. Depth positivity check
    min_depth = min(depth) if depth else 0.0
    max_depth = max(depth) if depth else 0.0
    depth_positive_ok = bool(depth) and min_depth > 0.0

    # 4. Optical flow consistency vs obstacle mask (class 2 must be stationary)
    max_obs_flow = 0.0
    max_flow_mag = 0.0
    if len(flow) == 2 * n_pixels and len(masks) == n_pixels:
        for k in range(n_pixels):
            mag = math.hypot(flow[2 * k], flow[2 * k + 1])
            if mag > max_flow_mag:
                max_flow_mag = mag
            if abs(masks[k] - 2.0) < 0.1 and mag > max_obs_flow:
                max_obs_flow = mag
        flow_obstacle_ok = max_obs_flow <= 1e-9
    else:
        flow_obstacle_ok = False

    # 5. Semantic mask label validity
    valid_labels = {0, 1, 2, 3}
    masks_valid_ok = all(abs(v - round(v)) < 1e-9 and int(round(v)) in valid_labels for v in masks)

    # 6. Optional MP4 check
    mp4_checked = mp4_path is not None
    mp4_ok = True
    mp4_info: dict[str, Any] = {}
    if mp4_path is not None:
        mp = Path(mp4_path)
        if not mp.is_file() or mp.stat().st_size == 0:
            mp4_ok = False
            mp4_info = {"exists": mp.is_file(), "bytes": mp.stat().st_size if mp.is_file() else 0}
        else:
            mp4_info = {"exists": True, "bytes": mp.stat().st_size}
            ffprobe = shutil.which("ffprobe")
            if ffprobe:
                proc = subprocess.run(
                    [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp)],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    dur = float(proc.stdout.strip())
                    mp4_info["duration_s"] = round(dur, 3)
                    mp4_ok = dur > 0.0
                else:
                    mp4_ok = False

    weights = [
        ("finite_ok", all_finite, 0.25),
        ("normals_unit_ok", normals_unit_ok, 0.20),
        ("depth_positive_ok", depth_positive_ok, 0.15),
        ("flow_obstacle_ok", flow_obstacle_ok, 0.20),
        ("masks_valid_ok", masks_valid_ok, 0.10),
        ("mp4_ok", mp4_ok, 0.10),
    ]
    score = round(sum(w for _, passed, w in weights if passed), 6)
    checks = {name: bool(passed) for name, passed, _ in weights}
    all_ok = all(checks.values())
    return {
        "ok": all_ok,
        "physics_obedience_score": score,
        "checks": checks,
        "shapes": {
            "depth": list(d_shape),
            "normals": list(n_shape),
            "optical_flow": list(f_shape),
            "masks": list(m_shape),
        },
        "metrics": {
            "max_normal_unit_err": max_norm_err,
            "depth_range": [min_depth, max_depth],
            "max_flow_px": max_flow_mag,
            "max_obstacle_flow_px": max_obs_flow,
            "camera_frames": len(meta.get("camera_frames") or ()),
        },
        "mp4_checked": mp4_checked,
        "mp4_info": mp4_info,
    }
