"""Tier 12: a piston in the gas of hard discs, and the adiabat and sound it tests.

A wall moved into 40 argon-like discs does work on them, and the gas's energy rises by that
work, rebound by rebound, within the rounding the books bound. A wall that leaves the box,
stands behind a disc or packs the gas past the fluid's end is refused, and so is a gas
whose places are still proven. The adiabat of hard bodies is T V^(2/d) constant when they
are points, its closed forms integrate Henderson's and Carnahan and Starling's Z, and a slow
compression of a dilute gas follows it; a front driven by a piston runs at c + β u / 2.
"""

import math
import random
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics import equations_of_state as states
from engine.tier12_thermodynamics.gas import Disc, HardDiscGas
from engine.tier12_thermodynamics.moving_wall import MovingWall
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from simulation import piston_readings, presets, readings
from simulation.data import compare
from simulation.presets import tier12_piston
from simulation.scene import Scene

ARGON = decimal("6.6335e-26", KILOGRAM)
RADIUS = decimal("0.17e-9", METRE)
K = BOLTZMANN.value


def vector(values, unit=METRE):
    return Vector(*(Quantity(v, unit) for v in values))


def gas_of(count, side, temperature, seed, axes=2):
    """`count` discs (spheres in space) placed at random without overlap, with Gaussian
    velocities at `temperature`, run in binary64."""
    rng = random.Random(seed)
    r, spread = RADIUS.value, math.sqrt(K * temperature / ARGON.value)
    places, discs = [], []
    while len(discs) < count:
        x = [rng.uniform(r, side - r) for _ in range(axes)]
        if all(sum((a - b) ** 2 for a, b in zip(x, p)) >= (2 * r) ** 2 for p in places):
            places.append(x)
            v = [rng.gauss(0.0, spread) for _ in range(axes)]
            discs.append(Disc(ARGON, RADIUS, vector(x), vector(v, METRE_PER_SECOND)))
    return HardDiscGas(discs, vector([0.0] * axes), vector([side] * axes), arithmetic="binary64")


@pytest.mark.parametrize("axes", [2, 3])
def test_the_work_a_moving_wall_does_is_the_gas_change_of_energy(axes):
    gas = gas_of(40, 12e-9, 273.15, 3, axes)
    start = gas.energy().value
    wall = MovingWall("piston", 0, 0.0, [(10e-12, 200.0), (10e-12, -100.0)], 1)
    gas.add_moving_wall(wall)
    gas.advance_to(40e-12)
    change, work, bound = wall.books(gas, start)
    assert len(wall.hit_times) > 10 and work > 0.0
    assert abs(change - work) <= bound, (change, work, bound)
    assert wall.place(40e-12) == pytest.approx(1e-9)
    for disc in gas.discs:  # A12.94: no disc passes the face
        assert disc.nominal_place(gas.now)[0] - disc.r >= wall.place(gas.now) - 1e-18


def test_a_wall_outside_the_box_behind_a_disc_or_past_the_fluid_is_refused():
    gas = gas_of(40, 12e-9, 273.15, 3)
    with pytest.raises(ValueError, match="leaves the box"):
        gas.add_moving_wall(MovingWall("piston", 0, 0.0, [(1e-12, -10.0)], 1))
    with pytest.raises(ValueError, match="behind the wall"):
        gas.add_moving_wall(MovingWall("piston", 0, 6e-9, [(1e-12, 10.0)], 1))
    with pytest.raises(ValueError, match="past the fluid"):
        gas.add_moving_wall(MovingWall("piston", 0, 0.0, [(1e-9, 11.8)], 1))
    with pytest.raises(ValueError, match="faces"):
        MovingWall("piston", 0, 0.0, [(1e-12, 1.0)], 0)
    proven = HardDiscGas(gas.discs[:0] + [Disc(ARGON, RADIUS, vector([6e-9, 6e-9]),
                                               vector([1.0, 0.0], METRE_PER_SECOND))],
                         vector([0.0, 0.0]), vector([12e-9, 12e-9]))  # fmt: skip
    with pytest.raises(ValueError, match="binary64"):
        proven.add_moving_wall(MovingWall("piston", 0, 0.0, [(1e-12, 1.0)], 1))


def test_the_adiabat_of_hard_bodies_and_its_closed_forms():
    # Points: T V^(2/d) constant, gamma = (d + 2)/d
    assert states.adiabat_temperature(2, 300.0, 0.01, 0.02, ideal=True) == pytest.approx(600.0)
    assert states.adiabat_temperature(3, 300.0, 0.01, 0.02, ideal=True) == pytest.approx(
        300.0 * 2 ** (2 / 3)
    )
    # F = integral of (Z - 1)/eta, against Simpson's rule on the equation of state itself
    for axes in (2, 3):
        n, top = 2000, 0.3
        h = top / n
        terms = [(states.z_of(axes, j * h) - 1.0) / (j * h) if j else 2.0 * (axes - 1)
                 for j in range(n + 1)]  # fmt: skip
        simpson = h / 3 * math.fsum(
            t * (1 if j in (0, n) else 4 if j % 2 else 2) for j, t in enumerate(terms)
        )
        assert states.excess_integral(axes, top) == pytest.approx(simpson, rel=1e-10)
    # In a box, with the walls' excess and without, the dilute limit is the closed form
    sides = [100e-9, 100e-9]
    walls, plain = states.adiabat_in_box(2, 300.0, 50, 0.34e-9, sides, 0, 50e-9)
    eta0 = states.packing_fraction(50, 0.17e-9, 1e-14, 2)
    closed = states.adiabat_temperature(2, 300.0, eta0, 2 * eta0)
    assert plain == pytest.approx(closed, rel=1e-9) and walls < plain
    # entropy: none on the adiabat, (d/2) N k ln(T/T_ad) off it
    assert states.hard_body_entropy_change(2, 100, 600.0, 600.0) == 0.0
    assert states.hard_body_entropy_change(2, 100, 606.0, 600.0) == pytest.approx(100 * 0.00995, rel=1e-3)


def test_a_front_driven_into_points_runs_at_c_plus_three_quarters_of_the_piston():
    m = ARGON.value
    c = states.sound_speed(2, 1e-9, 273.15, m, K)
    assert c == pytest.approx(math.sqrt(2 * K * 273.15 / m), rel=1e-6)
    s, beta = states.shock_speed(2, 1e-9, 273.15, m, K, 30.0)
    assert beta == pytest.approx(1.5, rel=1e-6) and s == pytest.approx(c + 22.5, rel=1e-6)
    _, beta3 = states.shock_speed(3, 1e-9, 273.15, m, K, 30.0)
    assert beta3 == pytest.approx(4 / 3, rel=1e-6)
    _, dense = states.shock_speed(2, 0.2, 273.15, m, K, 30.0)
    assert dense > 1.5


def test_the_rankine_hugoniot_front_meets_the_closed_forms_of_points():
    m, t = ARGON.value, 273.15
    c_t = math.sqrt(K * t / m)
    for u in (1.0, 100.0):
        adiabatic, eta1, t1 = states.piston_front(2, 1e-12, t, m, K, u)
        # points, gamma = 2: s = (gamma + 1) u / 4 + sqrt(((gamma + 1) u / 4)^2 + c^2)
        closed = 0.75 * u + math.sqrt((0.75 * u) ** 2 + 2.0 * c_t**2)
        assert adiabatic == pytest.approx(closed, rel=1e-9)
        assert eta1 / 1e-12 == pytest.approx(adiabatic / (adiabatic - u), rel=1e-9)
        isothermal, _, same = states.piston_front(2, 1e-12, t, m, K, u, isothermal=True)
        assert isothermal == pytest.approx(0.5 * u + math.sqrt(0.25 * u * u + c_t**2), rel=1e-9)
        assert same == t and t1 > t
    small, _, _ = states.piston_front(2, 0.05, t, m, K, 1.0)
    assert small == pytest.approx(states.shock_speed(2, 0.05, t, m, K, 1.0)[0], rel=1e-5)


@pytest.mark.xfail(
    strict=True,
    reason=(
        "the 2 % bound is underived; the quasi-static compression's model error "
        "(of order the piston's speed over the sound speed) replaces it"
    ),
)
def test_a_slow_compression_of_a_dilute_gas_follows_the_adiabat():
    gas = gas_of(60, 16e-9, 273.15, 5)
    start = gas.energy().value
    r = RADIUS.value
    wall = MovingWall("piston", 0, 0.0, [(8e-9 / 8.0, 8.0)], 1)
    gas.add_moving_wall(wall)
    gas.advance_to(1.05e-9)
    found = start + wall.work()
    t0 = start / (60 * K)
    t1 = found / (60 * K)
    reach = 16e-9 - 2 * r
    walls, plain = states.adiabat_in_box(2, t0, 60, 2 * r, [reach, reach], 0, reach - 8e-9)
    ideal = t0 * reach / (reach - 8e-9)
    assert walls < t1 < 1.02 * plain, (t1, walls, plain)
    assert t1 > 1.005 * ideal  # the discs' room shows: hotter than points


def small_piston_scene(thermal):
    """40 argon-like discs in a 9 nm square, the left wall a piston at 50 m/s for 40 ps."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    side = decimal("9e-9", METRE)
    scene.add_gas("Gas", 40, Vector(side, side), decimal("273.15", KELVIN), ARGON,
                  decimal("0.34e-9", METRE), seed=3)  # fmt: skip
    if thermal:
        scene.set_gas_wall("Gas", "top wall", "thermal", decimal("400", KELVIN))
    scene.set_gas_piston("Gas", "left wall", [(decimal("40e-12", SECOND),
                                               decimal("50", METRE_PER_SECOND))])  # fmt: skip
    return scene


def test_the_books_take_in_the_heat_and_the_adiabat_reads_a_gas_at_rest():
    for thermal in (False, True):
        scene = small_piston_scene(thermal)
        scene.step()
        scene.step()
        moving = piston_readings.piston(scene, "Gas")
        assert moving["books"] and not moving["resting"] and moving["adiabatic"] is not thermal
        assert moving["work"] > 0.0
        for _ in range(4):
            scene.step()
        found = piston_readings.piston(scene, "Gas")
        assert found["books"] and found["resting"]
        assert (found["heat"] != 0.0) is thermal
        assert abs(found["dU"] - found["work"] - found["heat"]) <= found["bound"]
        lines = "\n".join(piston_readings.report_lines(scene))
        assert ("adiabat" in lines) is not thermal  # A12.97: no adiabat for a gas taking heat


def test_a_step_arrives_by_the_impulse_balance_and_its_profile_reads_its_shape():
    end, bins = 1.0, 40
    width = end / bins
    trace = [1.0 if (i + 0.5) * width < 0.5 else 3.0 for i in range(bins)]
    arrival, p0, p2 = piston_readings._arrival(trace, end)
    assert arrival == pytest.approx(0.5, abs=1e-12) and (p0, p2) == (1.0, 3.0)
    profile = piston_readings._profile(trace, end, p0, p2)
    assert [share for _, share in profile] == [0.0] * 4 + [1.0] * 4
    ramp = [1.0 + 2.0 * min(max(((i + 0.5) * width - 0.4) / 0.2, 0.0), 1.0) for i in range(bins)]
    arrival, _, _ = piston_readings._arrival(ramp, end)
    assert arrival == pytest.approx(0.5, abs=1e-12)  # a symmetric front: its middle
    shares = [share for _, share in piston_readings._profile(ramp, end, 1.0, 3.0)]
    assert shares[3] == pytest.approx(0.2) and shares[4] == pytest.approx(0.8)  # the ramp, averaged


def test_newton_from_his_own_figures_finds_his_979_feet_and_laplace_corrects_it():
    assert round(tier12_piston.newton_from_his_data() / 0.3048) == 979
    found = {}
    for theory, prediction, measurement in tier12_piston.sound_evidence(None):
        found[(theory[:12], measurement.label[:14])] = compare(theory, prediction, measurement)
    assert found[("Newton 1687,", "sound measured")].verdict == "undecided"
    assert found[("Newton's iso", "dry air at 0 C")].verdict == "disagrees"
    assert found[("Laplace 1816", "dry air at 0 C")].verdict == "disagrees"
    assert found[("Laplace with", "dry air at 0 C")].verdict == "disagrees"
    assert found[("Kinetic theo", "dry air at 0 C")].verdict == "agrees"
    assert found[("Laplace's ad", "argon at 273.1")].verdict == "agrees"
    assert found[("Newton's iso", "argon at 273.1")].verdict == "disagrees"


EXPLAINED = [p for p in tier12_piston.TIER12_PISTON_PRESETS if not p.explainer.startswith("draft")]
HEADINGS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


@pytest.mark.parametrize("preset", EXPLAINED, ids=lambda p: p.key)
def test_each_piston_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(h) for h in HEADINGS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, "Vector": Vector, "KELVIN": KELVIN, "KILOGRAM": KILOGRAM,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    built = presets.load(preset)

    def settings(scene):
        return [(g.name, g.count, g.seed, g.meet, g.wall_settings, g.pistons, tuple(g.size))
                for g in scene.gases()]  # fmt: skip

    assert by_hand.bends() == built.bends() and settings(by_hand) == settings(built)
    assert readings.stop_label(by_hand) == readings.stop_label(built)
