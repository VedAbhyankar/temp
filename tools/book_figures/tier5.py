"""Tier 5's lesson figures, each drawn from a run of the tier's presets: here THREE_BODY_CAPTURE's
saved run (simulation/presets/saved/THREE_BODY_CAPTURE.json), read frame by frame.

Derivations: docs/notes/tier_notes/tier5.md, "Capture into orbit".
"""

import math

from book_figures._draw import SERIES, Frame, clipped, label, legend, line, svg, ticks

DAY = 86400.0


def _pair_energy(frame, first, second, gm_first, gm_second):
    """eps = v.v/2 - mu/|r| of `second` about `first` at a saved frame, from its nominal places
    and velocities (A5.51), mu = G M + G m."""
    (x1, _), (y1, _) = frame["x"][first]
    (x2, _), (y2, _) = frame["x"][second]
    (u1, _), (w1, _) = frame["v"][first]
    (u2, _), (w2, _) = frame["v"][second]
    r = math.hypot(x2 - x1, y2 - y1)
    return 0.5 * ((u2 - u1) ** 2 + (w2 - w1) ** 2) - (gm_first + gm_second) / r


def energy_exchange():
    """The visitor's two-body energy about the Earth, m eps, and the Earth-Moon pair's, mu_EM
    eps_EM (mu_EM the pair's reduced mass), each as its change from the start, in units of
    10^25 J, against time in days; and their sum, which differs from zero by the change of the
    visitor's energy of interaction with the Moon, large only at the meeting, and of the term
    from the Earth's motion about the pair's centre, -m (v - V).u - m u.u/2 (the lesson's
    derivation)."""
    from physics.gravitation.units import EARTH_GM, G, MOON_GM
    from simulation.presets import saved_runs

    found = saved_runs.load("THREE_BODY_CAPTURE")
    frames = found["frames"]
    earth, moon, visitor = EARTH_GM.value, MOON_GM.value, G.value * 1e20
    reduced = earth * moon / (earth + moon) / G.value  # kg: the Earth-Moon pair's reduced mass
    first_v = _pair_energy(frames[0], "Earth", "Visitor", earth, visitor)
    first_p = _pair_energy(frames[0], "Earth", "Moon", earth, moon)
    rows = []
    for frame in frames:
        dv = 1e20 * (_pair_energy(frame, "Earth", "Visitor", earth, visitor) - first_v) / 1e25
        dp = reduced * (_pair_energy(frame, "Earth", "Moon", earth, moon) - first_p) / 1e25
        rows.append((frame["t"] / DAY, dv, dp))
    plot = Frame(80, 24, 540, 260, (0, 45), (-12, 12))
    parts = [plot.axes(ticks(0, 45, 5, " d"), ticks(-12, 12, 4), "time, days",
                       "change of energy, 10²⁵ J")]  # fmt: skip
    marks = [
        line(plot, [(t, dv) for t, dv, _ in rows], SERIES[0], 2.0),
        line(plot, [(t, dp) for t, _, dp in rows], SERIES[1], 2.0),
        line(plot, [(t, dv + dp) for t, dv, dp in rows], SERIES[6], 1.4, "5 4"),
    ]
    parts.append(clipped(plot, "exchange", "".join(marks)))
    parts.append(label(plot.x(20.4), plot.y(11), "the meeting, 4000 km from the Moon", "start",
                       size=10))  # fmt: skip
    parts.append(legend(plot.x(23), plot.y(-5), [
        (SERIES[0], "the visitor about the Earth, 10²⁰ kg × ε"),
        (SERIES[1], "the Moon about the Earth, reduced mass × ε"),
        (SERIES[6], "their sum, dashed"),
    ]))  # fmt: skip
    return svg(680, 340, "The energy the visitor gives the Earth and the Moon", "".join(parts))
