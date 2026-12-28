"""Readings of a scene of wave planes (Tier 14a, A14a.17 to A14a.21) over a run, as plain data a film draws: for each
run at its hbar, each wave plane's theory (the tree's edge hbar t/(m L^2) against its share), the map of a hand-over to
Newton, and every SAMPLE seconds its reading (the norm, <H> and its drift, <r>, <p>, the spreads, a coarse |psi|^2, the
share past the table's cushion line), or the ball's place and momentum.

Derivation: docs/notes/tier_notes/tier14a.md, "The plane grid".
"""

import hashlib
import json
import math
from pathlib import Path

SAMPLES = 96  # readings kept a run, evenly spread over it (a picture's frame rate, not the step)


def _key(scene, hbar, end):
    planes = [(s.name, s.mass, s.size, s.walls, s.start, s.per_wavelength, s.tick, s.extent, s.horizon, s.share)
              for s in scene.systems() if getattr(s, "kind", "") == "wave plane"]
    return hashlib.sha256(repr((planes, hbar, end, SAMPLES)).encode()).hexdigest()


def cushion_line(plane):
    """The x of the far face of the walls across the table (the cushion a packet passes), or None with no wall."""
    return max((w[2] for w in plane.walls), default=None)


def plane_wave_check(plane):
    """The check beside a run: the plane-wave transmission (physics/quantum/waves/plane.barrier_transmission) of the
    wall that the packet's centre line meets, at the packet's mean momentum, or None where the line meets no wall
    or the mean energy is not below the wall's height. A labelled estimate: a packet holds a spread of
    momenta and of sideways places, which the formula has not."""
    from physics.quantum.waves import plane as grid_plane

    (cx, cy), width, (px, py) = plane.start
    energy = (px * px + py * py) / (2.0 * plane.mass)
    ahead = [w for w in plane.walls if w[1] <= cy <= w[3] and w[0] > cx]
    if not ahead:
        return None
    x_low, _, x_high, _, height = min(ahead, key=lambda w: w[0])
    if not 0.0 < energy < height:
        return None
    return {"transmission": grid_plane.barrier_transmission(energy, height, x_high - x_low, plane.mass, plane.hbar),
            "height": height, "thickness": x_high - x_low, "energy": energy,
            "momentum_spread": plane.hbar / (2.0 * width) / max(math.hypot(px, py), 1e-300)}


def run_record(scene, end, hbar=None, cache=None, log=print):
    """The run of a scene's wave planes to the clock `end` (s) at `hbar` (the program's own where None, A14a.20),
    as plain data; read back from `cache` (a json file) when its key matches, written there after a run."""
    if hbar is not None:
        from mathematics.quantity import Quantity
        from simulation.mixins.wave_plane import ACTION
        scene.set_hbar(Quantity(hbar, ACTION))
    key = _key(scene, scene.hbar_value, end)
    if cache is not None and Path(cache).exists():
        kept = json.loads(Path(cache).read_text())
        if kept.get("key") == key:
            log(f"planes: the run at hbar = {scene.hbar_value:.4g} J s read back from {cache}")
            return kept
    planes = [s for s in scene.systems() if getattr(s, "kind", "") == "wave plane"]
    record = {"key": key, "hbar": scene.hbar_value, "end": end, "planes": {}}
    from mathematics.quantity import Quantity, SECOND

    for k in range(SAMPLES + 1):
        t = end * k / SAMPLES
        for p in planes:
            p.advance_to(Quantity(t, SECOND))
            r = p.reading(cushion_line(p)).__dict__
            kept = record["planes"].setdefault(p.name, {"head": {n: r[n] for n in (
                "theory", "handover", "hbar", "mass", "wavelength", "frame", "walls", "tick", "spacing", "points",
                "sampling_error")}, "samples": []})
            kept["head"].setdefault("check", plane_wave_check(p))
            sample = {n: r.get(n) for n in ("time", "place", "momentum", "spread", "norm", "energy", "kinetic",
                                             "drift", "past", "stride")}
            sample["t"] = t
            if "density" in r:
                sample["density"] = [[round(v, 3 - int(math.floor(math.log10(v))) if v > 0 else 0) for v in row]
                                     for row in r["density"]]
            kept["samples"].append(sample)
        if k % 16 == 0:
            log(f"planes: hbar {scene.hbar_value:.4g} J s, t = {t:.3f} s of {end} s")
    if cache is not None:
        Path(cache).write_text(json.dumps(record))
    return record


def summary(record):
    """Per plane: its theory, the edge and its share, the norm's and <H>'s largest departures, and the share past the
    cushion at the end (each a labelled estimate)."""
    out = {}
    for name, kept in record["planes"].items():
        s = kept["samples"]
        out[name] = {"theory": kept["head"]["theory"], "edge": kept["head"]["handover"]["parameter"],
                     "share": kept["head"]["handover"]["share"], "wavelength": kept["head"]["wavelength"],
                     "norm_drift": max(abs(x["norm"] - s[0]["norm"]) for x in s),
                     "energy_drift": max(abs(x["drift"]) for x in s), "past": s[-1].get("past"),
                     "plane_wave": (kept["head"].get("check") or {}).get("transmission")}
    return out
