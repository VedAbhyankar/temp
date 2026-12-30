"""Audit every stage artifact, phase diagram, and MP4 video of a scene bundle.

Pure Python stdlib plus ffmpeg/ffprobe subprocesses. Checks actual contents of
stages 00..08, phase.svg geometry, and film.mp4 motion and telemetry frames.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


REQUIRED_STAGE_FILES = (
    "00_source.scene",
    "01_tokens.json",
    "02_ast.json",
    "03_linked.json",
    "04_checked.json",
    "05_principles.txt",
    "06_lowered.json",
    "08_solution.json",
)


def _check_json_file(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if not raw.strip():
        return {"ok": False, "bytes": len(raw), "reason": "empty"}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {"ok": False, "bytes": len(raw), "reason": f"invalid json: {exc}"}
    summary: dict[str, Any] = {"ok": True, "bytes": len(raw)}
    if isinstance(data, list):
        summary["count"] = len(data)
    elif isinstance(data, dict):
        summary["keys"] = len(data)
    return summary


def _check_bad_numbers(obj: Any, limit: int = 200) -> list[str]:
    bad: list[str] = []
    stack: list[tuple[str, Any]] = [("$", obj)]
    visited = 0
    while stack and visited < 50000 and len(bad) < limit:
        path, cur = stack.pop()
        visited += 1
        if isinstance(cur, float):
            if math.isnan(cur) or math.isinf(cur):
                bad.append(f"{path}={cur}")
        elif isinstance(cur, dict):
            for k, v in cur.items():
                stack.append((f"{path}.{k}", v))
        elif isinstance(cur, list):
            for i, v in enumerate(cur[:500]):
                stack.append((f"{path}[{i}]", v))
    return bad


def _check_phase_svg(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"ok": False, "reason": "missing"}
    txt = path.read_text(encoding="utf-8", errors="replace")
    if "<svg" not in txt or "</svg>" not in txt:
        return {"ok": False, "bytes": len(txt), "reason": "not valid svg"}
    xs: list[float] = []
    ys: list[float] = []
    poly_points = re.findall(r'points="([^"]+)"', txt)
    for group in poly_points:
        for pair in re.findall(r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", group):
            xs.append(float(pair[0]))
            ys.append(float(pair[1]))
    path_ds = re.findall(r'<path[^>]*\bd="([^"]+)"', txt)
    path_coords = 0
    for d in path_ds:
        pts = re.findall(r"(-?\d+(?:\.\d+)?)[ ,](-?\d+(?:\.\d+)?)", d)
        path_coords += len(pts)
        for px, py in pts:
            xs.append(float(px))
            ys.append(float(py))
    n_pts = len(xs)
    if n_pts < 4:
        return {
            "ok": False,
            "bytes": len(txt),
            "polylines": len(poly_points),
            "paths": len(path_ds),
            "points": n_pts,
            "reason": "degenerate geometry (fewer than 4 points)",
        }
    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    ok = (span_x > 1.0) and (span_y > 1.0)
    return {
        "ok": ok,
        "bytes": len(txt),
        "polylines": len(poly_points),
        "paths": len(path_ds),
        "points": n_pts,
        "path_coords": path_coords,
        "bbox_span": [round(span_x, 2), round(span_y, 2)],
        "reason": "" if ok else "zero-span degenerate curve",
    }


def _read_ppm(path: Path) -> tuple[int, int, bytes]:
    data = path.read_bytes()
    # P6\nwidth height\n255\n<binary>
    idx = 0
    tokens: list[bytes] = []
    while len(tokens) < 4:
        while idx < len(data) and data[idx] in b" \t\r\n":
            idx += 1
        if idx < len(data) and data[idx : idx + 1] == b"#":
            while idx < len(data) and data[idx] != 10:
                idx += 1
            continue
        start = idx
        while idx < len(data) and data[idx] not in b" \t\r\n":
            idx += 1
        tokens.append(data[start:idx])
    if tokens[0] != b"P6":
        raise ValueError(f"Unsupported PPM format: {tokens[0]!r}")
    # Skip single whitespace byte after maxval
    if idx < len(data) and data[idx] in b" \t\r\n":
        idx += 1
    w, h = int(tokens[1]), int(tokens[2])
    return w, h, data[idx:]


def _rms_diff(a: bytes, b: bytes, stride: int = 3) -> float:
    n = min(len(a), len(b))
    if n <= 0:
        return 0.0
    total = 0.0
    count = 0
    for i in range(0, n, stride):
        d = a[i] - b[i]
        total += d * d
        count += 1
    return math.sqrt(total / max(1, count))


def _panel_stats(w: int, h: int, rgb: bytes) -> dict[str, float]:
    # Right-side 24% strip (telemetry panel region for HD layouts)
    x0 = int(w * 0.76)
    y0 = int(h * 0.10)
    y1 = int(h * 0.90)
    lum_sum = 0.0
    lum_sq = 0.0
    bright = 0
    count = 0
    for y in range(y0, y1, 2):
        row = y * w * 3
        for x in range(x0, w, 2):
            pos = row + x * 3
            if pos + 2 >= len(rgb):
                continue
            r, g, b = rgb[pos], rgb[pos + 1], rgb[pos + 2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            lum_sum += lum
            lum_sq += lum * lum
            if lum > 45.0:
                bright += 1
            count += 1
    if count == 0:
        return {"mean": 0.0, "std": 0.0, "bright_frac": 0.0}
    mean = lum_sum / count
    var = max(0.0, lum_sq / count - mean * mean)
    return {
        "mean": round(mean, 2),
        "std": round(math.sqrt(var), 2),
        "bright_frac": round(bright / count, 4),
    }


def _check_film_mp4(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"ok": False, "reason": "missing"}
    size = path.stat().st_size
    if size < 4096:
        return {"ok": False, "bytes": size, "reason": "file too small"}
    probe_cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate",
        "-of",
        "json",
        str(path),
    ]
    pr = subprocess.run(probe_cmd, capture_output=True, text=True, check=False)
    if pr.returncode != 0:
        return {"ok": False, "bytes": size, "reason": f"ffprobe failed: {pr.stderr.strip()}"}
    info = json.loads(pr.stdout)
    streams = info.get("streams", [])
    vstreams = [s for s in streams if s.get("codec_type") == "video"]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]
    if not vstreams:
        return {"ok": False, "bytes": size, "reason": "no video stream"}
    vs = vstreams[0]
    duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
    if duration <= 0.1:
        return {"ok": False, "bytes": size, "duration_s": duration, "reason": "duration too short"}
    fracs = (0.15, 0.50, 0.85)
    frames: list[tuple[int, int, bytes]] = []
    with tempfile.TemporaryDirectory(prefix="pe_audit_") as tmpdir:
        for i, frac in enumerate(fracs):
            ts = max(0.0, min(duration - 0.05, duration * frac))
            out_ppm = Path(tmpdir) / f"f{i}.ppm"
            cmd = [
                "ffmpeg",
                "-y",
                "-ss",
                f"{ts:.3f}",
                "-i",
                str(path),
                "-frames:v",
                "1",
                "-vf",
                "scale=320:180",
                str(out_ppm),
            ]
            rr = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if rr.returncode != 0 or not out_ppm.is_file():
                return {
                    "ok": False,
                    "bytes": size,
                    "reason": f"ffmpeg frame extract failed at {ts:.2f}s",
                }
            frames.append(_read_ppm(out_ppm))
    d12 = _rms_diff(frames[0][2], frames[1][2])
    d23 = _rms_diff(frames[1][2], frames[2][2])
    d13 = _rms_diff(frames[0][2], frames[2][2])
    max_diff = max(d12, d23, d13)
    panel = _panel_stats(*frames[1])
    motion_ok = max_diff > 0.5
    panel_ok = (panel["std"] > 5.0) or (panel["bright_frac"] > 0.01)
    ok = motion_ok and panel_ok
    reasons: list[str] = []
    if not motion_ok:
        reasons.append(f"static video (max_rms_diff={max_diff:.3f})")
    if not panel_ok:
        reasons.append(
            f"blank right telemetry panel (std={panel['std']}, bright={panel['bright_frac']})"
        )
    return {
        "ok": ok,
        "bytes": size,
        "width": vs.get("width"),
        "height": vs.get("height"),
        "codec": vs.get("codec_name"),
        "duration_s": round(duration, 3),
        "nb_frames": vs.get("nb_frames"),
        "has_audio": bool(astreams),
        "rms_diffs": [round(d12, 3), round(d23, 3), round(d13, 3)],
        "max_rms_diff": round(max_diff, 3),
        "right_panel_mid": panel,
        "reason": "; ".join(reasons),
    }


def audit_bundle(bundle_dir: Path, *, require_stages: bool = True) -> dict[str, Any]:
    report: dict[str, Any] = {
        "bundle": str(bundle_dir),
        "name": bundle_dir.name,
        "ok": True,
        "stages": {},
        "errors": [],
    }
    if not bundle_dir.is_dir():
        report["ok"] = False
        report["errors"].append("bundle directory missing")
        return report

    if require_stages:
        for fname in REQUIRED_STAGE_FILES:
            fp = bundle_dir / fname
            if not fp.is_file():
                report["stages"][fname] = {"ok": False, "reason": "missing"}
                report["errors"].append(f"{fname}: missing")
                continue
            if fname.endswith(".json"):
                res = _check_json_file(fp)
            else:
                txt = fp.read_text(encoding="utf-8", errors="replace")
                res = {
                    "ok": len(txt.strip()) >= 10,
                    "bytes": len(txt),
                    "reason": "" if len(txt.strip()) >= 10 else "too short",
                }
            report["stages"][fname] = res
            if not res["ok"]:
                report["errors"].append(f"{fname}: {res.get('reason', 'failed')}")

        emitted = sorted(bundle_dir.glob("07_emitted*"))
        if not emitted:
            report["stages"]["07_emitted*"] = {"ok": False, "reason": "missing"}
            report["errors"].append("07_emitted*: missing")
        else:
            ep = emitted[0]
            etxt = ep.read_text(encoding="utf-8", errors="replace")
            ok_em = len(etxt.strip()) >= 32
            report["stages"][ep.name] = {
                "ok": ok_em,
                "bytes": len(etxt),
                "reason": "" if ok_em else "too short",
            }
            if not ok_em:
                report["errors"].append(f"{ep.name}: too short")

        sol_path = bundle_dir / "08_solution.json"
        if sol_path.is_file():
            try:
                sol = json.loads(sol_path.read_text(encoding="utf-8"))
                bad = _check_bad_numbers(sol)
                sol_ok = bool(sol.get("ok", True)) and not bad
                report["solution_summary"] = {
                    "ok": sol_ok,
                    "steps": sol.get("steps"),
                    "stopped": sol.get("stopped"),
                    "answers_count": (
                        len(sol.get("answers", []))
                        if isinstance(sol.get("answers"), list)
                        else None
                    ),
                    "bad_numbers": bad[:5],
                }
                if not sol_ok:
                    report["errors"].append(f"08_solution.json: ok={sol.get('ok')} bad={bad[:3]}")
            except Exception as exc:
                report["errors"].append(f"08_solution.json parse error: {exc}")

        phase = _check_phase_svg(bundle_dir / "phase.svg")
        report["phase_svg"] = phase
        if not phase["ok"]:
            report["errors"].append(f"phase.svg: {phase.get('reason', 'failed')}")

    film = _check_film_mp4(bundle_dir / "film.mp4")
    report["film_mp4"] = film
    if not film["ok"]:
        report["errors"].append(f"film.mp4: {film.get('reason', 'failed')}")

    report["ok"] = len(report["errors"]) == 0
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit scene bundle stage artifacts, phase.svg, and film.mp4"
    )
    parser.add_argument("bundles", nargs="+", help="One or more bundle directories")
    parser.add_argument(
        "--film-only", action="store_true", help="Audit film.mp4 only (for classic cinema scripts)"
    )
    parser.add_argument("--json-out", default="", help="Optional path to write JSON audit report")
    args = parser.parse_args(argv)

    reports = [audit_bundle(Path(b), require_stages=not args.film_only) for b in args.bundles]
    all_ok = all(r["ok"] for r in reports)
    for r in reports:
        status = "PASS" if r["ok"] else "FAIL"
        fm = r.get("film_mp4", {})
        ph = r.get("phase_svg", {})
        print(
            f"[{status}] {r['name']}: "
            f"mp4={fm.get('width', '?')}x{fm.get('height', '?')} "
            f"dur={fm.get('duration_s', '?')}s "
            f"rms={fm.get('max_rms_diff', '?')} "
            f"audio={fm.get('has_audio', '?')} "
            f"phase_pts={ph.get('points', 'n/a')}"
        )
        for err in r["errors"]:
            print(f"   ERR: {err}")

    if args.json_out:
        outp = Path(args.json_out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(json.dumps({"ok": all_ok, "reports": reports}, indent=2), encoding="utf-8")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
