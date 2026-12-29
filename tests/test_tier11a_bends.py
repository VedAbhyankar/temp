"""Tier 11a's alternate universes as bends (A0.43): Coulomb's exponent (A11.3), the sign of
Coulomb's law (A11.81), a magnetic force along v (A11.6), a leak (A11.1) and a pole (A11.9),
each refused in our universe where it is enforced and allowed where the scene bends it."""

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2, Vector3
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import (
    AMPERE_METRE,
    COULOMB,
    ELEMENTARY_CHARGE,
    PROTON_MASS,
)
from physics.electromagnetism.charge.units import TESLA
from simulation.observables import readings
from simulation.scene import Scene


def _pair(scene, second=1e-6):
    left = scene.add_body("Left", Vector2(decimal("-0.5", METRE), decimal("0", METRE)),
                          Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)),
                          decimal("1", KILOGRAM)).id  # fmt: skip
    right = scene.add_body("Right", Vector2(decimal("0.5", METRE), decimal("0", METRE)),
                           Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)),
                           decimal("1", KILOGRAM)).id  # fmt: skip
    scene.set_charge(left, decimal("1e-6", COULOMB))
    scene.set_charge(right, decimal(str(second), COULOMB))
    return left, right


def test_coulombs_exponent_bends_within_its_range_and_only_before_a_run():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    left, right = _pair(scene)
    ours, _, _ = scene.charge_forces(right)
    scene.bend("A11.3", decimal("0.5", DIMENSIONLESS))
    bent, _, _ = scene.charge_forces(right)
    # at r = 1 m the bent law agrees with Coulomb's: (1 m / r)^delta = 1
    assert abs(bent[0].value - ours[0].value) <= 1e-12 * abs(ours[0].value)
    assert "Coulomb's exponent is 2 + 0.5" in scene.what_ifs()
    with pytest.raises(ValueError, match="A11.3"):
        scene.bend("A11.3", decimal("1.5", DIMENSIONLESS))  # outside -0.5 to 1
    scene.step()
    with pytest.raises(ValueError, match="before a run"):
        scene.bend("A11.3", decimal("0", DIMENSIONLESS))
    scene.reset()
    scene.unbend("A11.3")
    assert scene.bends() == {} and scene.what_ifs() == []


def test_like_charges_attract_only_in_a_universe_that_bends_a11_81():
    scene = Scene(axes=2)
    left, right = _pair(scene)
    push, _, _ = scene.charge_forces(right)
    assert push[0].lower > 0.0  # ours: the right body is pushed away, to +x
    scene.bend("A11.81", False)
    pull, _, _ = scene.charge_forces(right)
    assert pull[0].upper < 0.0 and abs(pull[0].value + push[0].value) <= 1e-12 * push[0].value
    assert scene.universe.rule("A11.81").startswith("like charges pull together")
    row = [r for r in readings.universe(scene) if r["id"] == "A11.81"][0]
    assert row["bent"]


def _proton(scene, speed):
    zero = decimal("0", METRE)
    proton = scene.add_body("Proton", Vector3(decimal("0.01", METRE), zero, zero),
                            Vector3(decimal("0", METRE_PER_SECOND), decimal(speed, METRE_PER_SECOND),
                                    decimal("0", METRE_PER_SECOND)), PROTON_MASS).id  # fmt: skip
    scene.set_charge(proton, ELEMENTARY_CHARGE)
    return proton


def test_a_leak_and_a_pole_are_refused_in_our_universe_and_allowed_in_one_that_bends_them():
    scene = Scene(axes=3)
    scene.set_step_size(decimal("1e-10", SECOND))
    proton = _proton(scene, "1e5")
    at = Vector3(decimal("0", METRE), decimal("0", METRE), decimal("0", METRE))
    with pytest.raises(ValueError, match="A11.9"):
        scene.add_monopole("Pole", at, decimal("1000", AMPERE_METRE))
    with pytest.raises(ValueError, match="A11.1"):
        scene.set_leak(proton, decimal("1", DIMENSIONLESS / SECOND))
    scene.bend("A11.9", False)
    scene.bend("A11.1", False)
    scene.add_monopole("Pole", at, decimal("1000", AMPERE_METRE))
    scene.set_leak(proton, decimal("1e6", DIMENSIONLESS / SECOND))
    with pytest.raises(ValueError, match="A11.9"):
        scene.unbend("A11.9")  # the scene holds a pole our universe would refuse
    with pytest.raises(ValueError, match="A11.1"):
        scene.unbend("A11.1")  # a charge still leaks
    energy = scene.laws()["energy"]
    assert not energy[0] and energy[1].endswith("(A11.1 bent)")
    assert {"charge leaks away", "a magnetic pole"} <= set(scene.what_ifs())


def test_a_share_of_the_magnetic_force_along_v_is_named_where_energy_is_withheld():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1.04397e-10", SECOND))
    proton = scene.add_body("Proton", Vector2(decimal("0", METRE), decimal("0", METRE)),
                            Vector2(decimal("1e6", METRE_PER_SECOND),
                                    decimal("0", METRE_PER_SECOND)), PROTON_MASS).id  # fmt: skip
    scene.set_charge(proton, ELEMENTARY_CHARGE)
    scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
    assert scene.laws()["energy"][0]
    scene.step()
    scene.bend("A11.6", decimal("0.01", DIMENSIONLESS))  # at any moment
    energy = scene.laws()["energy"]
    assert not energy[0] and energy[1].endswith("(A11.6 bent)")
    assert scene.law_bends() == {"energy": ["A11.6"]}
