"""Tier 12's trigger to leave, written in Tier 12's vocabulary: a gas of electrons at 10⁹ K.

Nothing in Tier 12's mechanics knows that the speed of light is a limit. Maxwell and
Boltzmann's distribution in a plane gives a share e^(-m c^2 / 2kT) of the electrons a speed
above c: at 10⁹ K, m c^2 / k = 5.9299 × 10⁹ K and the share is e^(-2.96495) = 5.157 percent,
516 of 10 000. Bertozzi (1964) timed electrons up to 15 MeV over 8.4 m and found every one
slower than light. The test asks that none be faster, and fails: Tier 13b's reason to exist.
"""

import math

import pytest

from physics.electromagnetism.charge.units import ELECTRON_MASS, SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN
from simulation.observables import gas_readings
from simulation import presets


def hot_gas():
    scene = presets.load(presets.find_preset("HOT_ELECTRON_GAS"))
    return scene, gas_readings.faster_than_light(scene, "Electrons at 1e9 K")


def test_the_newtonian_gas_holds_maxwell_and_boltzmanns_share_above_c():
    scene, found = hot_gas()
    share = math.exp(-0.5 * ELECTRON_MASS.value * SPEED_OF_LIGHT.value**2
                     / (BOLTZMANN.value * 1e9))  # fmt: skip
    assert share == pytest.approx(0.05157, rel=1e-3)
    assert found["expected"] == pytest.approx(10_000 * share, rel=1e-12)
    assert abs(found["faster"] - found["expected"]) < 3 * found["spread"]


@pytest.mark.xfail(strict=True, reason="Tier 12's mechanics has no speed limit: Tier 13b")
def test_no_electron_in_a_hot_gas_moves_faster_than_light():
    _, found = hot_gas()
    assert found["faster"] == 0
