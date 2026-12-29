"""Tier 11a in the Scene: charges, sources of E and B, the Boris step and the readings."""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.electromagnetism.charge import lorentz
from physics.electromagnetism.charge.units import COULOMB, ELEMENTARY_CHARGE, PROTON_MASS, TESLA
from physics.electromagnetism.charge.units import VOLT_PER_METRE
from simulation.observables import charge_readings
from simulation.epistemic.assumptions import TIER11A_ASSUMPTIONS
from simulation.scene import Scene, ValidationError
from tests.registry_checks import missing_tests, numbered, uncited_enforcers


def _m(x, y):
    return Vector2(Quantity(x, METRE), Quantity(y, METRE))


def _v(x, y):
    return Vector2(Quantity(x, METRE_PER_SECOND), Quantity(y, METRE_PER_SECOND))


def _cyclotron():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1.04397e-10", SECOND))  # Omega dt = 0.01
    proton = scene.add_body("proton", _m(0.0, 0.0), _v(1e6, 0.0), PROTON_MASS).id
    scene.set_charge(proton, ELEMENTARY_CHARGE)
    scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
    return scene, proton


def test_a_proton_across_one_tesla_runs_the_cyclotron_circle_within_borises_errors():
    scene, proton = _cyclotron()
    body = scene.get_object(proton)
    zero = Quantity(0.0, VOLT_PER_METRE)
    e = Vector2(zero, zero)
    half = lorentz.boris_velocity(
        body.particle.v, ELEMENTARY_CHARGE, PROTON_MASS, e, decimal("1", TESLA),
        0.5 * scene.step_size,
    )  # fmt: skip
    for _ in range(100):
        scene.step()
    place, _ = lorentz.boris_orbit(
        _m(0.0, 0.0), half, ELEMENTARY_CHARGE, PROTON_MASS, decimal("1", TESLA),
        scene.step_size, 100,
    )  # fmt: skip
    assert vectors_agree(body.particle.x, place)  # the scene's Boris is the closed form's
    speed = body.particle.v.magnitude()
    assert agrees(speed, Quantity(1e6, METRE_PER_SECOND, 1.0))  # B does no work
    found = charge_readings.cyclotron(scene, proton)
    assert agrees(found["radius"], Quantity(0.0104397, METRE, 1e-7))
    assert agrees(found["boris phase lag a turn"], Quantity(5.236e-5, DIMENSIONLESS, 1e-8))
    assert agrees(found["newtonian phase a turn"], Quantity(3.4955e-5, DIMENSIONLESS, 1e-8))
    laws = scene.laws()
    assert laws["energy"][0] and not laws["momentum"][0]  # A11.17
    assert charge_readings.charge_rows(scene)[0]["power agrees with zero"]


def test_a_source_added_mid_run_begins_a_new_stretch_and_a_charge_on_a_spring_is_refused():
    scene, proton = _cyclotron()
    for _ in range(3):
        scene.step()
    field = Vector2(Quantity(1e3, VOLT_PER_METRE), Quantity(0.0, VOLT_PER_METRE))
    scene.add_uniform_electric_field("plates", field)
    assert scene.laws_since()["time"] is scene.time  # A11.15: a new stretch begins now
    assert "plates" in scene.sources()
    scene.remove_source("plates")
    scene.add_spring("spring", proton, decimal("1", NEWTON / METRE), anchor=_m(0.0, 1.0))
    with pytest.raises(ValidationError):
        scene.step()


def test_two_like_charges_part_keeping_momentum_and_energy():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    q = decimal("1e-6", COULOMB)
    a = scene.add_body("a", _m(-0.5, 0.0), _v(0.0, 0.0), decimal("1", KILOGRAM)).id
    b = scene.add_body("b", _m(0.5, 0.0), _v(0.0, 0.0), decimal("1", KILOGRAM)).id
    scene.set_charge(a, q)
    scene.set_charge(b, q)
    push, _, _ = scene.charge_forces(b)
    assert agrees(push.components[0], Quantity(8.98755e-3, NEWTON, 1e-8))
    for _ in range(50):
        scene.step()
    laws = scene.laws()
    assert laws["energy"][0] and laws["momentum"][0]
    assert scene.law_breaks() == {}


def test_the_layers_keep_ranges_on_a_coarse_grid_and_lines_leave_plus_for_minus():
    scene = Scene(axes=2)
    plus = scene.add_body("+", _m(-0.1, 0.0), _v(0.0, 0.0), decimal("1", KILOGRAM)).id
    minus = scene.add_body("-", _m(0.1, 0.0), _v(0.0, 0.0), decimal("1", KILOGRAM)).id
    scene.set_charge(plus, decimal("1e-9", COULOMB))
    scene.set_charge(minus, decimal("-1e-9", COULOMB))
    region = (_m(-0.3, -0.3), _m(0.3, 0.3))
    coarse = charge_readings.field_layers(scene, region, 4)
    assert all(s["ranged"] for s in coarse) and isinstance(coarse[0]["phi"], Quantity)
    fine = charge_readings.field_layers(scene, region, 20)
    assert not fine[0]["ranged"] and isinstance(fine[0]["phi"], float)
    line = charge_readings.field_line(scene, (-0.09, 0.001), step=0.002, count=1000)
    end = line[-1]
    assert abs(end[0] - 0.1) < 0.005 and abs(end[1]) < 0.005  # it ends on the - charge
    rings = charge_readings.equipotentials(scene, region, 12, [10.0, -10.0])
    assert rings and all(abs(level) == 10.0 for level, _, _ in rings)


def test_a_magnetic_force_along_v_does_work_and_is_flagged():
    scene, proton = _cyclotron()
    scene.set_lorentz_what_if(0.01)
    for _ in range(50):
        scene.step()
    speed = scene.get_object(proton).particle.v.magnitude()
    assert speed.lower > 1e6
    assert not scene.laws()["energy"][0]
    assert charge_readings.charge_rows(scene)[0]["what if"]


def test_the_charges_assumptions_are_registered_cited_and_tested():
    ids = [a.id for a in TIER11A_ASSUMPTIONS]
    assert ids == ["A11.15", "A11.16", "A11.17", "A11.18", "A11.88", "A11.89"] and numbered(ids, 11)
    assert uncited_enforcers(TIER11A_ASSUMPTIONS) == []
    assert missing_tests(TIER11A_ASSUMPTIONS) == []


def test_the_electrical_units_are_printed_by_name():
    from physics.electromagnetism.charge.units import FARAD, HENRY, OHM, VOLT, WEBER
    from viz.chrome.formatting import figure_text, unit_symbol

    named = [unit_symbol(str(u)) for u in (COULOMB, VOLT, VOLT_PER_METRE, TESLA, WEBER, HENRY,
                                          FARAD, OHM)]  # fmt: skip
    assert named == ["C", "V", "V/m", "T", "Wb", "H", "F", "Ω"]
    from simulation.observables.readings import figure

    assert figure_text(figure(decimal("1", TESLA))).endswith(" T")


def test_two_moving_charges_feel_magnetic_forces_that_are_no_pair():
    # Feynman's example: q2 at the origin moving along y, q1 at (-1, 0) m moving along x.
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1e-9", SECOND))
    first = scene.add_body("q1", _m(-1.0, 0.0), _v(1e6, 0.0), decimal("1", KILOGRAM)).id
    second = scene.add_body("q2", _m(0.0, 0.0), _v(0.0, 1e6), decimal("1", KILOGRAM)).id
    for k in (first, second):
        scene.set_charge(k, decimal("1e-6", COULOMB))
    scene.set_magnetism_between_charges(True)
    _, on_first, _ = scene.charge_forces(first)
    _, on_second, _ = scene.charge_forces(second)
    assert on_second.magnitude().upper == 0.0  # q1's field at q2 is zero: v1 is along the line
    assert on_first.magnitude().lower > 0.0  # q2's field at q1 pushes it sideways
    assert not scene.laws()["momentum"][0]  # A11.13, A2.18
