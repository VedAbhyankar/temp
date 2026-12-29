"""The World's trust check against Kepler's ellipses: for each integrator, eccentricity and step
count, the first step whose declared range misses the closed form and the step the flag rose.

A 1 kg body starts at periapsis, 10 (1 - e) m from 1e12 kg, at sqrt(G M (1 + e) / r), and is
stepped `steps` times a period for one period; the start's speed, the step and the period carry
G's range (tests/test_tier5_world_error.py, steps_outside). A run stops at its first miss.

    python3 tools/bench/trust_sweep.py [method ...] [--e 0,0.5,...] [--steps 25,50,...]

Each row: method, e, steps a period, the first miss (or "holds"), the step the flag rose and
why (turn or remainder), the largest turn h kappa, the steps whose turn passed the limit and
the largest share sigma read.
Derivation: docs/notes/tier_notes/tier5.md, "The step's turn" (A5.6, A5.32).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity, decimal
from mathematics.geometry.vector import Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import gravity, laws as integrators
from physics.gravitation.units import G
from simulation import world as world_module

ECCENTRICITIES = (0.0, 0.25, 0.5, 0.7, 0.8, 0.9, 0.95)
STEP_COUNTS = (25, 50, 100, 200, 400, 1000, 2000)
CENTRE_MASS = decimal("1e12", KILOGRAM)
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
SEMI_MAJOR = 10.0


def eccentric_anomaly(e, turned):
    """E with E - e sin E = `turned`, by Newton's method from pi, which converges for every e < 1."""
    mean = math.fmod(turned, 2.0 * math.pi)
    anomaly = math.pi
    for _ in range(100):
        anomaly -= (anomaly - e * math.sin(anomaly) - mean) / (1.0 - e * math.cos(anomaly))
    return anomaly + (turned - mean)


def closed_form(e, turned):
    """(place, velocity) on the ellipse after the mean anomaly `turned`, G at its middle, each
    component within 1e-12 of its unit for the float sines."""
    anomaly = eccentric_anomaly(e, turned)
    root = math.sqrt(1.0 - e * e)
    x = SEMI_MAJOR * (math.cos(anomaly) - e)
    y = SEMI_MAJOR * root * math.sin(anomaly)
    rate = math.sqrt(G.value * CENTRE_MASS.value / SEMI_MAJOR) / (1.0 - e * math.cos(anomaly))
    vx, vy = -rate * math.sin(anomaly), rate * root * math.cos(anomaly)
    ms = METRE_PER_SECOND
    return (
        Vector2(Quantity(x, METRE, 1e-12), Quantity(y, METRE, 1e-12)),
        Vector2(Quantity(vx, ms, 1e-12), Quantity(vy, ms, 1e-12)),
    )


def run(method, e, steps, stop_at_flag=False):
    """{"miss", "flag", "by", "turn", "share", "past"} for one period of the ellipse `e` at
    `steps`; "past" counts the steps whose own turn passed TURN_LIMIT (A5.32)."""
    semi_major = decimal("10", METRE)
    periapsis = semi_major * (1.0 - e)
    speed = gravity.circular_speed(CENTRE_MASS, periapsis) * math.sqrt(1.0 + e)
    moon = Particle(x=Vector2(periapsis, 0.0 * METRE), v=Vector2(0.0 * METRE_PER_SECOND, speed),
                    mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]), method)
    dt = gravity.period(CENTRE_MASS, semi_major) * (1.0 / steps)
    miss = None
    for k in range(1, steps + 1):
        world.step(dt)
        place, velocity = closed_form(e, 2.0 * math.pi * k / steps)
        if not (vectors_agree(moon.x, place) and vectors_agree(moon.v, velocity)):
            miss = k
            break
        if stop_at_flag and world.estimate_left is not None:
            break
    return {
        "miss": miss,
        "flag": world.estimate_left,
        "by": world.left_by,
        "turn": world.worst_turn,
        "share": world.worst_remainder_share,
        "past": world.steps_past_turn,
    }


def _numbers(text, kind):
    return tuple(kind(t) for t in text.split(","))


def main(argv):
    """Print one row a run, for the methods named (every integrator if none)."""
    methods, es, counts = [], ECCENTRICITIES, STEP_COUNTS
    args = iter(argv)
    for arg in args:
        if arg == "--e":
            es = _numbers(next(args), float)
        elif arg == "--steps":
            counts = _numbers(next(args), int)
        else:
            methods.append(arg)
    for method in methods or sorted(integrators.METHODS):
        for e in es:
            for steps in counts:
                found = run(method, e, steps)
                miss = "holds" if found["miss"] is None else found["miss"]
                flag = "down" if found["flag"] is None else f"{found['flag']} {found['by']}"
                sound = found["miss"] is None or (found["flag"] or math.inf) <= found["miss"]
                print(f"{method:16s} e={e:<5g} steps={steps:<5d} miss={miss!s:6s} "
                      f"flag={flag:16s} turn={found['turn']:.3f} past={found['past']:<4d} "
                      f"share={found['share']:.3f} "
                      f"{'' if sound else 'UNSOUND'}", flush=True)  # fmt: skip


if __name__ == "__main__":
    main(sys.argv[1:])
