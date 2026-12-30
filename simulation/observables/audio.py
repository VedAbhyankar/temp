"""Zero-dependency PCM `.wav` physics sonification for acoustic probes, oscillators, and films.

Converts physical time series (acoustic pressure probes p(x0, t), vibrating strings, oscillators,
gravitational-wave strains h+(t), or completed Scene trajectories) into calibrated 16-bit PCM WAV
audio using Python's standard `wave`, `struct`, and `math` modules alone.
"""

from __future__ import annotations

import math
from pathlib import Path
import struct
from typing import Sequence
import wave


def resample_signal(
    times: Sequence[float],
    values: Sequence[float],
    *,
    sample_rate: int = 44100,
    duration: float | None = None,
    time_scale: float = 1.0,
    fade_s: float = 0.015,
    peak_level: float = 0.88,
) -> list[float]:
    """Interpolate an arbitrary physical time series onto a uniform normalized [-1, 1] audio stream.

    `time_scale` maps simulation seconds to audio seconds (e.g. `time_scale=1.0` keeps real time;
    `time_scale=100.0` slows down ultrasonic/microsecond waves into the audible band).
    """
    if len(times) < 2 or len(times) != len(values):
        raise ValueError("resample_signal needs at least 2 matching (times, values) samples")
    t0, t1 = float(times[0]), float(times[-1])
    sim_span = t1 - t0
    if sim_span <= 0.0:
        raise ValueError("times must span a strictly positive interval")
    audio_dur = float(duration) if duration is not None else sim_span * float(time_scale)
    if audio_dur <= 0.0:
        raise ValueError("audio duration must be positive")
    n_out = max(2, int(round(audio_dur * sample_rate)))

    # Remove DC offset so speakers do not thump
    mean_v = sum(float(v) for v in values) / len(values)
    centered = [float(v) - mean_v for v in values]

    out = [0.0] * n_out
    j = 0
    n_in = len(times)
    for k in range(n_out):
        frac = k / float(n_out - 1)
        t_sim = t0 + frac * sim_span
        while j + 2 < n_in and times[j + 1] < t_sim:
            j += 1
        ta, tb = float(times[j]), float(times[j + 1])
        w = (t_sim - ta) / (tb - ta) if tb > ta else 0.0
        w = 0.0 if w < 0.0 else (1.0 if w > 1.0 else w)
        out[k] = (1.0 - w) * centered[j] + w * centered[j + 1]

    peak = max((abs(x) for x in out), default=0.0)
    if peak > 0.0:
        scale = float(peak_level) / peak
        out = [x * scale for x in out]

    # Smooth cosine attack/release fade envelope
    fade_n = min(n_out // 4, int(round(fade_s * sample_rate)))
    if fade_n > 1:
        for k in range(fade_n):
            env = 0.5 * (1.0 - math.cos(math.pi * k / float(fade_n)))
            out[k] *= env
            out[n_out - 1 - k] *= env
    return out


def write_wav(path: str | Path, samples: Sequence[float], *, sample_rate: int = 44100) -> Path:
    """Write normalized float samples in [-1, 1] to a 16-bit mono PCM `.wav` file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    pcm = bytearray()
    pack = struct.pack
    for s in samples:
        clamped = -1.0 if s < -1.0 else (1.0 if s > 1.0 else float(s))
        pcm.extend(pack("<h", int(round(clamped * 32767.0))))
    with wave.open(str(target), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(bytes(pcm))
    return target


def sonify_probe(
    times: Sequence[float],
    values: Sequence[float],
    path: str | Path,
    *,
    sample_rate: int = 44100,
    duration: float | None = None,
    time_scale: float = 1.0,
) -> Path:
    """Resample and write a physical probe time series directly to a 16-bit PCM `.wav` file."""
    samples = resample_signal(
        times,
        values,
        sample_rate=sample_rate,
        duration=duration,
        time_scale=time_scale,
    )
    return write_wav(path, samples, sample_rate=sample_rate)


def _extract_scene_speeds(scene) -> tuple[list[float], list[float]]:
    """Extract a unified `(times, drive_signal)` series across traces, action worlds, general solvers, and FieldWorlds."""
    from simulation.observables import film_readings

    traces = film_readings.plane_traces(scene)
    if traces:
        first = traces[0][1]
        ts = [float(x) for x in first.time]
        n = len(ts)
        axes = int(getattr(scene, "axes", 2))
        speeds: list[float] = []
        for k in range(n):
            v2 = 0.0
            for _, tr in traces:
                if k < len(tr.time):
                    for a in range(axes):
                        vc = float(tr.column("v", a)[k])
                        v2 += vc * vc
            speeds.append(math.sqrt(v2))
        if len(ts) >= 2 and ts[-1] > ts[0]:
            return ts, speeds

    # General PDE / multi-physics solver adapters (`scene._general_solvers`)
    gs_map = getattr(scene, "_general_solvers", None) or {}
    priority = (
        "elastic_solid",
        "fluid_box",
        "bridge",
        "acoustic_box",
        "acoustic_3d",
        "maxwell_fdtd",
        "gpe_field",
        "plasma_mhd",
        "vlasov_plasma",
        "fem_domain",
    )
    candidates = sorted(
        gs_map.values(),
        key=lambda g: priority.index(getattr(g, "kind", "")) if getattr(g, "kind", "") in priority else 99,
    )
    for gs in candidates:
        tr = list(getattr(gs, "trace", None) or ())
        if len(tr) >= 2 and float(tr[-1][0]) > float(tr[0][0]):
            ts = [float(row[0]) for row in tr]
            qs = [float(row[1]) for row in tr if math.isfinite(float(row[1]))]
            ps = [float(row[2]) for row in tr if len(row) >= 3 and math.isfinite(float(row[2]))]
            q_max = max((abs(v) for v in qs), default=1.0) or 1.0
            p_max = max((abs(v) for v in ps), default=1.0) or 1.0
            sig = [
                abs(float(row[1])) / q_max + 0.5 * (abs(float(row[2])) / p_max if len(row) >= 3 else 0.0)
                for row in tr
            ]
            return ts, sig

    # Variational FieldWorld coupled body speeds (`scene._field_worlds`)
    fw_map = getattr(scene, "_field_worlds", None) or {}
    for fw in fw_map.values():
        fw_ts = [float(t) for t in (getattr(fw, "times", None) or ())]
        fw_st = list(getattr(fw, "states", None) or ())
        if len(fw_ts) >= 2 and len(fw_st) == len(fw_ts) and fw_ts[-1] > fw_ts[0]:
            sig = [
                math.sqrt(sum(float(v) * float(v) for v in st[1])) if st[1] else 0.0
                for st in fw_st
            ]
            if max(sig, default=0.0) > 0.0:
                return fw_ts, sig

    return [], []


def _synthesize_window(
    ts: Sequence[float],
    speeds: Sequence[float],
    t_start: float,
    t_end: float,
    n_out: int,
    *,
    sample_rate: int,
    base_freq: float,
    v_max: float,
    fade_s: float = 0.04,
) -> list[float]:
    """Synthesize `n_out` samples synchronized to simulation clock `[t_start, t_end]`."""
    if n_out <= 0:
        return []
    if len(ts) < 2 or t_end <= t_start:
        return [0.0] * n_out
    span = t_end - t_start
    samples = [0.0] * n_out
    phase_acc = 0.0
    j = 0
    n_in = len(ts)
    dt_audio = 1.0 / float(sample_rate)
    denom = v_max if v_max > 0.0 else 1.0
    for k in range(n_out):
        frac = k / float(n_out - 1) if n_out > 1 else 0.0
        t_sim = t_start + frac * span
        while j + 2 < n_in and ts[j + 1] < t_sim:
            j += 1
        while j > 0 and ts[j] > t_sim:
            j -= 1
        ta, tb = ts[j], ts[j + 1]
        w = (t_sim - ta) / (tb - ta) if tb > ta else 0.0
        w = 0.0 if w < 0.0 else (1.0 if w > 1.0 else w)
        v_norm = ((1.0 - w) * speeds[j] + w * speeds[j + 1]) / denom
        freq = base_freq * (0.75 + 1.25 * min(1.5, v_norm))
        phase_acc += 2.0 * math.pi * freq * dt_audio
        amp = 0.12 + 0.68 * min(1.0, v_norm)
        samples[k] = amp * (0.8 * math.sin(phase_acc) + 0.2 * math.sin(2.0 * phase_acc))

    fade_n = min(n_out // 6, int(round(fade_s * sample_rate)))
    for k in range(fade_n):
        env = 0.5 * (1.0 - math.cos(math.pi * k / float(fade_n)))
        samples[k] *= env
        samples[n_out - 1 - k] *= env
    return samples


def sonify_scene(
    scene,
    path: str | Path,
    *,
    duration: float = 6.0,
    sample_rate: int = 44100,
    base_freq: float = 220.0,
    clock_start: float | None = None,
    clock_end: float | None = None,
    lead_silence: float = 0.0,
    tail_silence: float = 0.0,
) -> Path:
    """Synthesize a physics-driven `.wav` soundtrack synchronized to `[clock_start, clock_end]`.

    Prepends `lead_silence` seconds (for title cards) and appends `tail_silence` seconds (for end
    cards) so audio begins on frame 0 of the active shot and ends on the shot's final frame.
    """
    ts, speeds = _extract_scene_speeds(scene)
    n_lead = max(0, int(round(float(lead_silence) * sample_rate)))
    n_tail = max(0, int(round(float(tail_silence) * sample_rate)))
    n_body = max(2, int(round(float(duration) * sample_rate)))
    if len(ts) < 2:
        return write_wav(path, [0.0] * (n_lead + n_body + n_tail), sample_rate=sample_rate)

    t0 = ts[0] if clock_start is None else float(clock_start)
    t1 = ts[-1] if clock_end is None else float(clock_end)
    v_max = max(speeds) or 1.0
    body = _synthesize_window(
        ts,
        speeds,
        t0,
        t1,
        n_body,
        sample_rate=sample_rate,
        base_freq=base_freq,
        v_max=v_max,
    )
    full = ([0.0] * n_lead) + body + ([0.0] * n_tail)
    return write_wav(path, full, sample_rate=sample_rate)


def sonify_shots(
    scene,
    shots: Sequence[dict],
    path: str | Path,
    *,
    fps: int = 60,
    sample_rate: int = 44100,
    base_freq: float = 220.0,
    lead_silence: float = 0.0,
    tail_silence: float = 0.0,
) -> Path:
    """Synthesize a multi-shot film soundtrack aligned to exact frame counts at `fps`."""
    ts, speeds = _extract_scene_speeds(scene)
    lead_sec = round(float(lead_silence) * fps) / float(fps) if lead_silence > 0.0 else 0.0
    tail_sec = round(float(tail_silence) * fps) / float(fps) if tail_silence > 0.0 else 0.0
    out: list[float] = [0.0] * max(0, int(round(lead_sec * sample_rate)))
    v_max = max(speeds) if speeds else 1.0
    for shot in shots:
        shot_frames = round(float(shot["seconds"]) * fps)
        shot_sec = shot_frames / float(fps)
        n_shot = max(0, int(round(shot_sec * sample_rate)))
        c0, c1 = float(shot["clock"][0]), float(shot["clock"][1])
        out.extend(
            _synthesize_window(
                ts,
                speeds,
                c0,
                c1,
                n_shot,
                sample_rate=sample_rate,
                base_freq=base_freq,
                v_max=v_max,
            )
        )
    out.extend([0.0] * max(0, int(round(tail_sec * sample_rate))))
    if len(out) < 2:
        out = [0.0, 0.0]
    return write_wav(path, out, sample_rate=sample_rate)


def extract_microphone_signal(scene) -> tuple[str, list[float], list[float], int] | None:
    """Return `(name, times, pressures, sample_rate)` from a scene's virtual microphone or acoustic probe."""
    gs_map = getattr(scene, "_general_solvers", None) or {}
    for gname, gs in gs_map.items():
        if getattr(gs, "kind", "") == "microphone":
            ts, ps = gs.history()
            if len(ts) >= 2 and ts[-1] > ts[0]:
                return gname, ts, ps, int(getattr(gs, "sample_rate", 44100))
    for gname, gs in gs_map.items():
        if getattr(gs, "kind", "") in ("acoustic_box", "acoustic_3d"):
            sol = getattr(gs, "solver", None)
            if sol is not None and hasattr(sol, "probe_history"):
                try:
                    ts, ps = sol.probe_history("_default")
                    if len(ts) >= 2 and ts[-1] > ts[0]:
                        return gname, ts, ps, 44100
                except Exception:  # noqa: BLE001
                    pass
    return None


def export_scene_microphone_wav(
    scene,
    path: str | Path,
    *,
    duration: float | None = None,
    sample_rate: int | None = None,
    lead_silence: float = 0.0,
    tail_silence: float = 0.0,
) -> Path | None:
    """Write calibrated PCM `.wav` directly from a scene's solved acoustic pressure microphone probe."""
    found = extract_microphone_signal(scene)
    if found is None:
        return None
    _name, ts, ps, sr_default = found
    sr = int(sample_rate) if sample_rate is not None else sr_default
    dur = float(duration) if duration is not None else max(0.5, float(ts[-1] - ts[0]))
    core = resample_signal(ts, ps, sample_rate=sr, duration=dur, fade_s=min(0.02, 0.1 * dur))
    lead_n = max(0, int(round(lead_silence * sr)))
    tail_n = max(0, int(round(tail_silence * sr)))
    full = ([0.0] * lead_n) + core + ([0.0] * tail_n)
    return write_wav(path, full, sample_rate=sr)
