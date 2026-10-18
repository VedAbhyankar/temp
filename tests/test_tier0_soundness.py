"""The kinematics' soundness against exact references (Tier 0 sprint P1, audit section 1).

Each function's range must hold the exact value for every input in the exact box that its
inputs' ranges describe. The references are exact: rationals (Fraction) for the polynomial
closed forms and the particle step, and 80-digit decimals for the exponential of the rate law.
Each box is a float centre and a float radius; its exact interval is [c - r, c + r]. Samples
are the corners of the box, its centre and random rational points inside it.

Ids: A0.8 (a range holds the exact value), A0.16 (Euler's declared error), A0.45 (the rate
law's declared error).
"""

import itertools
import random
from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar import closed_form, rate_law
from engine.tier0_kinematics_scalar.particle import Particle1D
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
)

PER_SECOND = SECOND**-1
SEED = 20261019


def _box(centre, radius, dimension):
    """A Quantity with a float centre and radius, and the exact interval it stands for."""
    lo, hi = Fraction(centre) - Fraction(radius), Fraction(centre) + Fraction(radius)
    return Quantity(centre, dimension, radius=radius), lo, hi


def _samples(intervals, rng):
    """Corners, the centre and 20 random rational points of an exact box."""
    corners = [
        [lo if pick == 0 else hi for (lo, hi), pick in zip(intervals, bits)]
        for bits in itertools.product((0, 1), repeat=len(intervals))
    ]
    centre = [(lo + hi) / 2 for lo, hi in intervals]
    randoms = []
    for _ in range(20):
        point = []
        for lo, hi in intervals:
            k = rng.randrange(1 << 20)
            point.append(lo + (hi - lo) * Fraction(k, 1 << 20))
        randoms.append(point)
    return corners + [centre] + randoms


def _holds(result, exact):
    """Whether the exact value lies within the result's range (A0.8)."""
    return Fraction(result.lower) <= exact <= Fraction(result.upper)


def _radius(rng):
    """A radius from 1e-8 to 1e-1, or none, one time in ten."""
    if rng.random() < 0.1:
        return 0.0
    return 10.0 ** rng.uniform(-8.0, -1.0)


def _boxes(rng, specs):
    """The Quantities of a list of (centre, dimension, radius cap or None), and their intervals."""
    quantities, intervals = [], []
    for centre, dimension, cap in specs:
        radius = _radius(rng)
        if cap is not None:
            radius = min(radius, cap(centre))
        q, lo, hi = _box(centre, radius, dimension)
        quantities.append(q)
        intervals.append((lo, hi))
    return quantities, intervals


def _run_boxes(boxes, seed=SEED):
    """Count the checks run and return the failures, one list per function."""
    rng = random.Random(seed)
    failures = {"position": [], "velocity": [], "particle": [], "rate": []}
    for _ in range(boxes):
        # x(t) = x0 + v0 t + a t^2 / 2, over the four inputs of its box
        qs, iv = _boxes(rng, [(rng.uniform(-10, 10), METRE, None),
                              (rng.uniform(-10, 10), METRE_PER_SECOND, None),
                              (rng.uniform(-10, 10), METRE_PER_SECOND_SQUARED, None),
                              (rng.uniform(-5, 5), SECOND, None)])  # fmt: skip
        result = closed_form.position_at(*qs)
        for x0, v0, a, t in _samples(iv, rng):
            if not _holds(result, x0 + v0 * t + Fraction(1, 2) * a * t * t):
                failures["position"].append((qs, x0, v0, a, t))
                break
        # v(t) = v0 + a t
        qs, iv = _boxes(rng, [(rng.uniform(-10, 10), METRE_PER_SECOND, None),
                              (rng.uniform(-10, 10), METRE_PER_SECOND_SQUARED, None),
                              (rng.uniform(-5, 5), SECOND, None)])  # fmt: skip
        result = closed_form.velocity_at(*qs)
        for v0, a, t in _samples(iv, rng):
            if not _holds(result, v0 + a * t):
                failures["velocity"].append((qs, v0, a, t))
                break
        # one forward Euler step of the particle, with its declared error (A0.16)
        qs, iv = _boxes(rng, [(rng.uniform(-10, 10), METRE, None),
                              (rng.uniform(-10, 10), METRE_PER_SECOND, None),
                              (rng.uniform(-10, 10), METRE_PER_SECOND_SQUARED, None),
                              (abs(rng.uniform(-0.5, 0.5)) + 0.01, SECOND,
                               lambda c: c / 2)])  # fmt: skip
        particle = Particle1D(qs[0], qs[1], qs[2])
        particle.step(qs[3])
        for x0, v0, a, dt in _samples(iv, rng):
            exact_x = x0 + v0 * dt + Fraction(1, 2) * a * dt * dt
            if not (_holds(particle.x, exact_x) and _holds(particle.v, v0 + a * dt)):
                failures["particle"].append((qs, x0, v0, a, dt))
                break
        # one step of the rate law, x e^(k dt), with its declared error (A0.45)
        qs, iv = _boxes(rng, [(rng.uniform(-10, 10), METRE, None),
                              (rng.uniform(-0.5, 0.5), PER_SECOND, None),
                              (abs(rng.uniform(-0.5, 0.5)) + 0.01, SECOND,
                               lambda c: c / 2)])  # fmt: skip
        particle = rate_law.RateParticle1D(qs[0], qs[1])
        particle.step(qs[2])
        for x0, k, dt in _samples(iv, rng):
            w = Decimal(k.numerator) / Decimal(k.denominator)
            w *= Decimal(dt.numerator) / Decimal(dt.denominator)
            exact = Decimal(x0.numerator) / Decimal(x0.denominator) * w.exp()
            if not _holds(particle.x, Fraction(exact)):
                failures["rate"].append((qs, x0, k, dt))
                break
    return failures


@pytest.fixture(autouse=True)
def _precision():
    """Decimal at 80 digits for the rate law's exact exponential, restored after the test."""
    saved = getcontext().prec
    getcontext().prec = 80
    yield
    getcontext().prec = saved


def test_kinematics_hold_their_exact_values_on_twenty_boxes():
    assert _run_boxes(20) == {"position": [], "velocity": [], "particle": [], "rate": []}


@pytest.mark.slow
def test_kinematics_hold_their_exact_values_on_three_hundred_boxes():
    assert _run_boxes(300) == {"position": [], "velocity": [], "particle": [], "rate": []}
