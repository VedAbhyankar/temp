"""Tier 11a's presets of currents and moving charges: the bottle, Ørsted's needle, Biot and
Savart's 1/d, Ampère's parallel currents and the third law, each explainer's numbers from a run."""

import math

from mathematics.core.quantity import METRE, Quantity, agrees
from mathematics.geometry.vector import Vector3
from physics.electromagnetism.charge.units import AMPERE, MU0, PROTON_MASS
from simulation import presets
from simulation.observables import readings

from range_checks import assert_zero_within


def _at(x, y, z):
    return Vector3(*(Quantity(v, METRE) for v in (x, y, z)))


def _load(key):
    return presets.load(presets.find_preset(key))


def test_oersteds_needle_turns_45_degrees_at_three_quarters_of_an_inch_and_follows_one_over_d():
    scene = _load("OERSTEDS_NEEDLE")
    tangents = []
    for z in (0.0, -0.01905, -0.05715):
        field = scene.magnetic_field_at(_at(0.0, 0.0, z))
        tangents.append(-field[0].value / field[1].value)
    assert [round(t, 5) for t in tangents] == [0.99985, 0.49992, 0.24996]
    assert abs(math.degrees(math.atan(tangents[0])) - 44.996) < 1e-3  # D11a.7: about 45 degrees


def test_the_wires_field_times_the_distance_is_constant_to_two_in_a_hundred_thousand():
    scene = _load("WIRE_FIELD_FALLS_AS_ONE_OVER_R")
    expected = 10.0 * MU0.value / (2.0 * math.pi)
    for d in (0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64):
        field = scene.magnetic_field_at(_at(d, 0.0, 0.0))
        assert abs(field[1].value * d / expected - 1.0) < 2.1e-5
        assert field[1].radius < 1e-12 and field[0].value == 0.0
    # a wire of 1 m, its ends in view: B d falls to 0.6156 of mu0 I / 2 pi at 0.64 m
    scene.remove_source("Long wire, 10 A")
    scene.add_wire(
        "Short wire", _at(0.0, 0.0, -0.5), _at(0.0, 0.0, 0.5), Quantity(10.0, AMPERE),
        Quantity(0.001, METRE),
    )  # fmt: skip
    field = scene.magnetic_field_at(_at(0.64, 0.0, 0.0))
    assert abs(field[1].value * 0.64 / expected - 0.615644) < 1e-6


def test_a_proton_moving_with_the_current_is_pulled_to_the_wire_and_one_against_it_pushed_away():
    scene = _load("PARALLEL_CURRENTS_ATTRACT")
    along, against = scene.objects()
    for body, side in ((along, 1.0), (against, -1.0)):
        _, magnetic_force, power = scene.charge_forces(body.id)
        size = Quantity(-3.20435e-19, magnetic_force[0].dimension, 1e-24)
        assert agrees(magnetic_force[0], size)
        assert agrees(power, 0.0 * power)
        assert (magnetic_force[0].value * side < 0.0) == (body is along)  # toward the wire or not


def test_two_moving_charges_feel_a_magnetic_force_and_none_and_momentum_is_not_promised():
    scene = _load("THIRD_LAW_FAILS")
    first, second = scene.objects()
    electric_first, magnetic_first, _ = scene.charge_forces(first.id)
    electric_second, magnetic_second, _ = scene.charge_forces(second.id)
    assert agrees(magnetic_first[1], Quantity(-1e-7, magnetic_first[1].dimension, 1e-15))
    assert agrees(magnetic_second[0], 0.0 * magnetic_second[0])
    assert agrees(magnetic_second[1], 0.0 * magnetic_second[1])
    assert agrees(electric_first[0], -electric_second[0])  # the Coulomb pair is equal and opposite
    law = {row["law"]: row for row in readings.snapshot(scene)["laws"]}
    assert law["momentum"]["expected"] is False
    assert "magnetic forces between moving charges" in law["momentum"]["reason"]


def test_the_bottles_mirror_ratio_is_four_and_a_trapped_proton_keeps_mu_and_its_speed():
    scene = _load("MAGNETIC_BOTTLE")
    middle = scene.magnetic_field_at(_at(1e-3, 0.0, 0.0))[2].value
    coil = scene.magnetic_field_at(_at(1e-3, 0.0, 0.8577))[2].value
    assert abs(coil / middle - 4.0) < 1e-3  # the loss cone is asin(1/2) = 30 degrees
    trapped, _ = scene.objects()
    mu, speed2 = [], 0.0
    for _ in range(21):
        x, v = trapped.particle.x, trapped.particle.v
        field = scene.magnetic_field_at(_at(*(c.value for c in x)))
        size = math.sqrt(sum(c.value**2 for c in field))
        along = sum(a.value * b.value for a, b in zip(v, field)) / size
        speed2 = sum(c.value**2 for c in v)
        mu.append(PROTON_MASS.value * (speed2 - along * along) / (2.0 * size))
        for _ in range(5):
            scene.step()
    assert max(mu) / min(mu) - 1.0 < 3e-4
    assert abs(math.sqrt(speed2) - 1e5) < 1.0  # B does no work


def test_a_proton_in_a_twisted_field_keeps_its_speed_and_the_force_does_no_work():
    scene = _load("MAGNETIC_FORCE_DOES_NO_WORK")
    [proton] = scene.objects()
    _, magnetic_force, power = scene.charge_forces(proton.id)
    for found, wanted in zip(magnetic_force, (-1.92261e-17, 4.80653e-17, -3.20435e-17)):
        assert agrees(found, Quantity(wanted, found.dimension, 1e-22))
    assert agrees(power, 0.0 * power)
    start = proton.particle.v.magnitude().value
    for _ in range(100):
        scene.step()
    assert abs(proton.particle.v.magnitude().value / start - 1.0) < 1e-12  # the nominal run
    assert agrees(
        proton.particle.v.magnitude(), Quantity(start, proton.particle.v.magnitude().dimension)
    )


def test_a_proton_in_a_dipoles_field_gyrates_and_climbs_toward_its_mirror():
    scene = _load("AURORA")
    [proton] = scene.objects()
    equator = scene.magnetic_field_at(_at(1.0, 0.0, 0.0))
    assert abs(equator[2].value + 0.022) < 1e-6  # B0 = 0.022 T
    assert_zero_within(equator[0].value, 1e-12, 0.022, 1e-6)  # the bound against the field's B0
    for _ in range(300):  # 9 microseconds, half way to the mirror in time
        scene.step()
    place = proton.particle.x
    assert 0.25 < place[2].value < 0.3558  # climbing, below the calculator's mirror, z = 0.3558 m
    assert abs(proton.particle.v.magnitude().value / 5e4 - 1.0) < 1e-7  # B does no work


def test_the_proton_crosses_the_equator_after_a_half_bounce_2_7_percent_above_the_guiding_centre():
    # Guiding centre at 40 degrees: 36.8415 us mirror to mirror (2 int ds / v_par). The proton
    # starts at its circle's outermost point moving with the curvature drift, 3 (rho/L) v_par^2
    # / v_perp = 2088.5 m/s, so its guiding centre's pitch angle is 36.94 degrees: to first order
    # the half bounce is 1.597 rho/L = 2.44% longer, and the second order adds about 0.25%.
    scene = _load("AURORA")
    [proton] = scene.objects()
    dt = 3e-8
    z = proton.particle.x[2].value
    step = 0
    while True:
        scene.step()
        step += 1
        before, z = z, proton.particle.x[2].value
        if step > 700 and before > 0.0 >= z:  # past the northern mirror, crossing south
            break
    crossing = (step - 1 + before / (before - z)) * dt
    assert abs(crossing - 37.8449e-6) < 2e-9  # the run's half bounce, read from z unsmoothed
    gap = crossing / 36.8415e-6 - 1.0
    rho_over_l = 0.015251
    assert 1.597 * rho_over_l < gap < 1.597 * rho_over_l + 0.004  # first order, plus 0.27%


def test_the_systems_energy_holds_the_charges_pair_energy_where_only_charges_act():
    # A9.18's early return once gave kinetic energy alone where no field or spring acted, so a
    # scene of charges alone dropped k q1 q2 / r and read its energy as broken (A11.3).
    from physics.electromagnetism.charge.units import COULOMB_CONSTANT

    scene = _load("LIKE_AND_UNLIKE")
    pair = COULOMB_CONSTANT.value * 1e-6 * 1e-6 / 1.0  # two 1 uC charges 1 m apart: 8.98755 mJ
    for _ in range(20):
        scene.step()
    found = readings.system(scene)
    assert found["potential"] is not None
    start = found["mechanical_start"]
    assert abs(start["value"] - pair) <= start["radius"] + 1e-12 * pair
    assert found["energy_kept"] is True
    saddle = _load("EARNSHAWS_SADDLE")
    for _ in range(20):
        saddle.step()
    found = readings.system(saddle)
    assert found["potential"] is not None and found["energy_kept"] is True
