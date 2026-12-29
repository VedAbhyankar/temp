"""Showcase decisions S1 to S3 (docs/project/plans/action_language.md): `gravitation on` over the action's
particles, the post-Newtonian theory a gravitating adaptive world hands a particle to, and the reach of a bent
law."""

from __future__ import annotations

import math
from pathlib import Path

from simulation.language import pipeline
from simulation.language.analysis import run as language_run

ROOT = Path(__file__).resolve().parents[1]
G = 6.6743e-11

WORLD = """scene "a probe past a star"
  description "t"
  no_evidence "t"

tier 10

axes 3
step 10 s
theory {theory}
{extra}gravitation on
{reach}
body Star
  mass 2.8e30 kg
  place = (0 m, 0 m, 0 m)
body Probe
  mass 1000 kg
  place ({x} m, 2e8 m, 0 m)
  velocity (-700000 m/s, 0 m/s, 0 m/s)

stop at {stop} s
"""


def _run(theory="newtonian", extra="", reach="", x="1.2e9", stop="20", bend=""):
    text = WORLD.format(theory=theory, extra=extra, reach=reach, x=x, stop=stop)
    if bend:
        text = text.replace("tier 10\n", f"tier 10\n\n{bend}\n")
    checked = pipeline.check(text, file="gravitation.scene")
    assert not checked.errors, checked.errors
    made = language_run.run(checked.form)
    return made.scene.lagrangian_component().records["world"]


def test_gravitation_on_pulls_the_particles_by_newtons_law():
    record = _run()
    system = record.system
    q, v = system.start
    a = [float(x.value) if hasattr(x, "value") else float(x) for x in system.accelerations(list(q), list(v), 0.0)]
    r = math.hypot(1.2e9, 2e8)
    expected = G * 2.8e30 / r**2
    assert abs(math.hypot(*a) / expected - 1.0) < 1e-6


def test_an_adaptive_world_with_gravitation_hands_the_probe_to_post_newtonian_gravity():
    # G M/(r c^2) = 2079 m / 1.216e9 m = 1.7e-6 at the start, below the share 2e-6; the probe falls in and crosses
    record = _run(theory="adaptive", extra="  precision 0.000002\n", x="1.2e9", stop="400")
    ups = [h for h in record.handovers if h["to"] == "post_newtonian"]
    assert ups and ups[0]["from"] == "newtonian" and ups[0]["margins"][0] > 1.0 >= ups[0]["margins"][1]
    assert record.system.kinds[1] == "post_newtonian" and record.system.method == "implicit-midpoint"
    # p carries over; v solves p = dL_1PN/dv and differs from p/m by order v^2/c^2 and G M/(r c^2)
    assert abs(ups[0]["v_after"] / ups[0]["v_before"] - 1.0) < 1e-4


def test_a_bent_power_reads_its_reach():
    near = _run(bend="bend A5.3 3", reach="  reach 1e9 m\n")
    system = near.system
    q, v = system.start
    a = [float(x.value) if hasattr(x, "value") else float(x) for x in system.accelerations(list(q), list(v), 0.0)]
    r = math.hypot(1.2e9, 2e8)
    expected = G * 2.8e30 / r**2 * (1e9 / r)  # F = G M m / r^2 (R / r)^(n - 2), R = 1e9 m
    assert abs(math.hypot(*a) / expected - 1.0) < 1e-6
