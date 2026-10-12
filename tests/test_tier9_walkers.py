"""Tier 9's walkers as phase oscillators on a deck (the stretch Q10; A9.29), scenario by scenario.

The deck is the south span's first lateral mode: 160 t at 0.80 Hz, damping 0.6% of critical, started 1 cm to
the side. Walkers have stepping frequencies from a seeded Lorentzian with the mean on the mode (mu = 0) and
half-width 0.072 Omega; each pushes with 25 N and couples with beta = 1.75 s/m (Eckhardt et al. 2007, as
Abdulrehem and Ott write them). The closed form gives N_c = 63.5 at 0.6% (eqs. 20, 21).
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier9_oscillation import walkers as model
from engine.tier9_oscillation.units import DAMPING, PER_SECOND, STIFFNESS
from simulation.scene import Scene, ValidationError

MASS = 160000.0
FREQUENCY = 0.80
OMEGA = 2 * math.pi * FREQUENCY
ZETA = 0.006
FORCE = 25.0
COUPLING = 1.75
SPREAD = 0.072 * OMEGA
START = 0.01


def _deck_scene(count, coupling=COUPLING, zeta=ZETA, seconds=60.0, seed=1):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    deck = scene.add_body(
        "Deck",
        x=Vector2(decimal(str(START), METRE), decimal("0", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(str(MASS), KILOGRAM),
    )
    anchor = Vector2(decimal("-1", METRE), decimal("0", METRE))
    scene.add_spring("Deck stiffness", deck.id, decimal(str(MASS * OMEGA**2), STIFFNESS),
                     anchor=anchor, rest_length=decimal("1", METRE))  # fmt: skip
    scene.add_dashpot("Deck damping", deck.id, decimal(str(2 * zeta * MASS * OMEGA), DAMPING),
                      anchor=anchor)  # fmt: skip
    scene.add_walkers("W", deck.id, count, decimal(str(OMEGA), PER_SECOND),
                      decimal(str(SPREAD), PER_SECOND), decimal(str(FORCE), NEWTON),
                      decimal(str(coupling), SECOND / METRE), seed=seed)  # fmt: skip
    scene.stop_at_time(decimal(str(seconds), SECOND))
    return scene, deck


def _sway(scene, deck):
    """The deck's amplitude sqrt(x^2 + (v / omega)^2) now, in metres."""
    body = scene.get_object(deck.id)
    x, v = body.particle.x[0].value, body.particle.v[0].value
    return math.hypot(x, v / OMEGA)


def test_a_lorentzian_crowd_is_seeded_and_truncated():
    first = model.lorentzian_frequencies(500, OMEGA, SPREAD, seed=7)
    again = model.lorentzian_frequencies(500, OMEGA, SPREAD, seed=7)
    assert first == again
    assert all(abs(w - OMEGA) <= 20.0 * SPREAD * (1 + 1e-12) for w in first)
    inside = sum(1 for w in first if abs(w - OMEGA) <= SPREAD) / len(first)
    assert 0.4 < inside < 0.6  # half the Lorentzian's mass lies within one half-width


def test_the_closed_forms_give_the_critical_crowd_and_the_dashpot_check():
    # The paper's north span check (M = 1.13e5 kg, 1.03 Hz, Delta/Omega = 0.072, eps/Omega = 0.0075): 72.2
    north = model.critical_walkers(1.13e5, 2 * math.pi * 1.03, 0.0075, 0.072, FORCE, COUPLING)
    assert north == pytest.approx(72.2, abs=0.1)
    # The south span at 0.6% and 0.8% damping: N_c = 63.5 and 84.7 (the design's figures)
    assert model.critical_walkers(MASS, OMEGA, 0.006, 0.072, FORCE, COUPLING) == pytest.approx(63.5, abs=0.05)
    assert model.critical_walkers(MASS, OMEGA, 0.008, 0.072, FORCE, COUPLING) == pytest.approx(84.7, abs=0.05)
    # The dashpot model's N_L, Dallard's 8 pi f M zeta / 300: the phase model's damping F beta / (2 Delta~)
    # is 303.8 N s/m, and the two thresholds agree within 2%
    assert FORCE * COUPLING / (2 * 0.072) == pytest.approx(300.0, rel=0.02)
    dashpot = model.dashpot_limiting_number(FREQUENCY, MASS, ZETA)
    assert dashpot == pytest.approx(64.34, abs=0.01)
    assert dashpot == pytest.approx(63.5, rel=0.02)


def test_a_walker_crowd_past_the_reduction_is_refused():
    # beta |y''| / omega_bar is about 5 at the first step, past the bound of A9.29
    scene, _ = _deck_scene(20, coupling=100.0, seconds=0.05)
    with pytest.raises(ValidationError, match="A9.29"):
        scene.run()


def test_below_the_critical_crowd_the_sway_dies():
    scene, deck = _deck_scene(40, seconds=60.0)
    assert scene.run()
    assert _sway(scene, deck) < START  # the sway dies: 5.5 mm from 10 mm, at N = 40 < N_c
    assert scene.walker_order("W") < 0.5  # the phases stay near random and out of step


def test_above_the_critical_crowd_the_sway_grows():
    scene, deck = _deck_scene(90, seconds=60.0)
    assert scene.run()
    assert _sway(scene, deck) > START  # 17.2 mm from 10 mm, at N = 90 > N_c
    assert scene.walker_order("W") > 0.3  # the walkers fall into step with the deck


def test_the_emergent_threshold_lies_within_ten_percent_of_the_closed_form():
    # The sway's growth rate, ln(amplitude / 10 mm) / 60 s, at 56 and 72 walkers, interpolated to zero.
    rates = {}
    for count in (56, 72):
        scene, deck = _deck_scene(count, seconds=60.0)
        assert scene.run()
        rates[count] = math.log(_sway(scene, deck) / START) / 60.0
    assert rates[56] < 0.0 < rates[72]
    emergent = 56 + 16 * (-rates[56]) / (rates[72] - rates[56])
    closed = model.critical_walkers(MASS, OMEGA, ZETA, 0.072, FORCE, COUPLING)
    assert closed == pytest.approx(63.5, abs=0.05)
    assert emergent == pytest.approx(closed, rel=0.10)
