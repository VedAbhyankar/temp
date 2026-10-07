"""Tier 12: Einstein's relation, D = μ k T, read in the hard-disc gas (EINSTEINS_RELATION)."""

import math
import random

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier12_thermodynamics import einstein, kinetic
from engine.tier12_thermodynamics.gas import Disc, HardDiscGas

MPS = METRE / SECOND
K = 1.380649e-23


def _lone(arithmetic):
    disc = Disc(Quantity(2.0, KILOGRAM), Quantity(0.1, METRE),
                Vector(Quantity(5.0, METRE), Quantity(5.0, METRE)),
                Vector(Quantity(0.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    far = Vector(Quantity(10.0, METRE), Quantity(10.0, METRE))
    gas = HardDiscGas([disc], Vector(Quantity(0.0, METRE), Quantity(0.0, METRE)), far,
                      arithmetic=arithmetic)  # fmt: skip
    return gas, disc


@pytest.mark.parametrize("arithmetic", ["ranges", "binary64"])
def test_a_train_of_impulses_at_the_steps_middles_is_a_steady_force_at_every_step(arithmetic):
    """A12.101: J = F Δ at (j + 1/2) Δ gives x = F t² / (2m) at every t = k Δ, exactly."""
    gas, disc = _lone(arithmetic)
    force, step, mass = 0.3, 0.1, 2.0
    impulse = Vector(Quantity(force * step, NEWTON_SECOND), Quantity(0.0, NEWTON_SECOND))
    for k in range(1, 21):
        gas.advance_to((k - 0.5) * step)
        gas.push(disc, impulse)
        gas.advance_to(k * step)
        t = k * step
        x = list(disc.nominal_place(gas.now))[0] - 5.0
        assert x == pytest.approx(force * t * t / (2.0 * mass), rel=1e-12)
    with pytest.raises(ValueError, match="axes"):  # A12.101: the gas's own axes
        gas.push(disc, Vector(Quantity(1.0, NEWTON_SECOND)))


def test_a_pushed_disc_chooses_its_next_meeting_again():
    """A12.101: a push changes the course, and the meeting the old course promised is gone."""
    a = Disc(Quantity(1.0, KILOGRAM), Quantity(0.1, METRE),
             Vector(Quantity(2.0, METRE), Quantity(5.0, METRE)),
             Vector(Quantity(1.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    b = Disc(Quantity(1.0, KILOGRAM), Quantity(0.1, METRE),
             Vector(Quantity(6.0, METRE), Quantity(5.0, METRE)),
             Vector(Quantity(0.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    far = Vector(Quantity(10.0, METRE), Quantity(10.0, METRE))
    gas = HardDiscGas([a, b], Vector(Quantity(0.0, METRE), Quantity(0.0, METRE)), far,
                      arithmetic="binary64", cell_width=1.0)  # fmt: skip
    gas.advance_to(1.0)
    gas.push(a, Vector(Quantity(0.0, NEWTON_SECOND), Quantity(1.0, NEWTON_SECOND)))
    gas.advance_to(4.0)  # without the push a would have met b at t = 3.8
    assert gas.pair_events == 0
    assert list(b.nominal_place(gas.now)) == [6.0, 5.0]


def _quadrature_drag(speed, s=1.0, n=4000):
    """A plane's specular drag per 2 m n a by quadrature over the rim: ∮ cos θ I(V cos θ) dθ,
    I(μ) = ∫ over u < μ of (u − μ)² φ(u) du, a Gaussian of spread s."""

    def inner(mu, m=4000):
        low, h = -12.0, (mu + 12.0) / m
        total = 0.0
        for j in range(m):
            u = low + (j + 0.5) * h
            total += (u - mu) ** 2 * math.exp(-u * u / 2.0) / math.sqrt(2.0 * math.pi)
        return total * h

    h = 2.0 * math.pi / n
    return sum(math.cos((k + 0.5) * h) * inner(speed * math.cos((k + 0.5) * h), 400)
               for k in range(n)) * h  # fmt: skip


def test_epsteins_drag_in_a_plane_is_the_rims_integral_and_rises_as_v_squared_over_8():
    """A12.104: ζ = 2 √(2π) n a √(m k T) from the rim's integral at small V; the rise V²/8."""
    for v in (0.05, 0.3):
        found = _quadrature_drag(v, n=400) / (v * math.sqrt(2.0 * math.pi))
        assert found - 1.0 == pytest.approx(kinetic.drag_rise(v, 1.0, 1.0, 1.0), abs=2e-5)
    m, t, n, a = 6.6335e-26, 273.15, 1.1e18, 1.02e-9
    zeta = kinetic.epstein_drag(2, n, a, m, t, K)
    assert zeta == pytest.approx(2.0 * math.sqrt(2.0 * math.pi) * n * a * math.sqrt(m * K * t))
    space = kinetic.epstein_drag(3, n, a, m, t, K)
    assert space == pytest.approx(4.0 / 3.0 * math.pi * n * m * a * a
                                  * math.sqrt(8.0 * K * t / (math.pi * m)))  # fmt: skip
    with pytest.raises(ValueError):  # A12.104
        kinetic.epstein_drag(1, n, a, m, t, K)


def _walks(count, drift, spread, steps, seed):
    draws = random.Random(seed)
    runs = []
    for _ in range(count):
        x, y, run = 0.0, 0.0, [[0.0, 0.0]]
        for _ in range(steps):
            x += drift + draws.gauss(0.0, spread)
            y += draws.gauss(0.0, spread)
            run.append([x, y])
        runs.append(run)
    return runs


def test_the_relation_reads_d_and_mu_from_walks_made_to_obey_it():
    """A12.102: walks with D = σ²/2 and a drift μ F = D F / k T read back D / (μ k T) = 1."""
    step, spread, force, temperature = 1.0, 1.0, 0.2, 1.0 / K
    d = spread**2 / (2.0 * step)
    drift = d * force / (K * temperature) * step
    times = [k * step for k in range(41)]
    free = _walks(400, 0.0, spread, 40, 1)
    driven = _walks(400, drift, spread, 40, 2)
    found = einstein.relation(times, free, driven, force, (10.0, 40.0), temperature, K)
    value, error = found["ratio"]
    assert abs(value - 1.0) < 3.0 * error < 0.5
    assert abs(found["diffusion"][0] - d) < 3.0 * found["diffusion"][1]
    with pytest.raises(ValueError):  # A12.102: three pairs at least
        einstein.relation(times, free[:2], driven[:2], force, (10.0, 40.0), temperature, K)
