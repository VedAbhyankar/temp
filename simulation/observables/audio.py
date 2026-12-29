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


def sonify_scene(
    scene,
    path: str | Path,
    *,
    duration: float = 6.0,
    sample_rate: int = 44100,
    base_freq: float = 220.0,
) -> Path:
    """Synthesize a physics-driven `.wav` soundtrack from a completed `Scene` trajectory.

    Maps instantaneous kinetic speed / generalized velocity into harmonic FM pitch and amplitude
    modulation over `duration` seconds so oscillators, orbits, and impacts produce an audible cue
    synchronized with the rendered film clock.
    """
    # Collect nominal (t, speed) series from either Scene traces or Lagrangian histories
    ts: list[float] = []
    speeds: list[float] = []
    traces = getattr(scene, "_traces", {})
    if traces:
        first = next(iter(traces.values()))
        ts = [float(x) for x in first.time]
        for k in range(len(ts)):
            v2 = 0.0
            for tr in traces.values():
                if k < len(tr.time):
                    for a in range(int(tr.axes)):
                        vc = float(tr.column("v", a)[k])
                        v2 += vc * vc
            speeds.append(math.sqrt(v2))
    else:
        lagr = getattr(scene, "_lagrangian", None)
        records = getattr(lagr, "records", {}) if lagr is not None else {}
        if records:
            rec = next(iter(records.values()))
            for t_i, phase, _ in getattr(rec, "history", ()):
                ts.append(float(t_i))
                p_norm = math.sqrt(sum(float(getattr(c, "value", c)) ** 2 for c in phase.p))
                speeds.append(p_norm)

    n_out = max(2, int(round(float(duration) * sample_rate)))
    if len(ts) < 2:
        return write_wav(path, [0.0] * n_out, sample_rate=sample_rate)

    v_max = max(speeds) or 1.0
    t0, t1 = ts[0], ts[-1]
    span = (t1 - t0) or 1.0
    samples = [0.0] * n_out
    phase_acc = 0.0
    j = 0
    dt_audio = 1.0 / float(sample_rate)
    for k in range(n_out):
        t_sim = t0 + (k / float(n_out - 1)) * span
        while j + 2 < len(ts) and ts[j + 1] < t_sim:
            j += 1
        ta, tb = ts[j], ts[j + 1]
        w = (t_sim - ta) / (tb - ta) if tb > ta else 0.0
        v_norm = ((1.0 - w) * speeds[j] + w * speeds[j + 1]) / v_max
        freq = base_freq * (0.75 + 1.5 * v_norm)
        phase_acc += 2.0 * math.pi * freq * dt_audio
        amp = 0.15 + 0.65 * min(1.0, v_norm)
        samples[k] = amp * (0.8 * math.sin(phase_acc) + 0.2 * math.sin(2.0 * phase_acc))

    fade_n = min(n_out // 6, int(round(0.05 * sample_rate)))
    for k in range(fade_n):
        env = 0.5 * (1.0 - math.cos(math.pi * k / float(fade_n)))
        samples[k] *= env
        samples[n_out - 1 - k] *= env
    return write_wav(path, samples, sample_rate=sample_rate)
