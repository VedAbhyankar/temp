"""A wire seen from two frames (the film "Magnetism is relativity"): the magnetic pull of the lab is the electric pull
of the moving charge's frame, F' = gamma F, worked from the charges' own fields with proven ranges."""

import pytest

from physics.relativity.special import wire as relativity_wire
from simulation.observables import wire_readings
from simulation.mechanics.charged_wire import Wire
from simulation.language.analysis import run as language

PROGRAM = """scene "A short wire"
tier 13b
axes 3
step 2e-12 s
bend A13.25 30000 m/s
field_formulation retarded

lattice_wire "Wire"
  charge 1.602176634e-19 C
  spacing 1e-06 m
  rings 41
  around 4
  radius 4e-07 m
  drift 20000 m/s

body "Muon"
  sources off
  charge -1.602176634e-19 C
  mass 1.883531627e-28 kg
  place (0 m, 3.2e-06 m, 0 m)
  velocity (20000 m/s, 0 m/s, 0 m/s)

stop at 2e-11 s
"""


def test_a_wire_holds_as_many_electrons_as_ions():
    wire = Wire("W", 1.6e-19, 1e-6, 5, 4, 4e-7, 2e4, (0.0, 0.0, 0.0))
    charges = wire.charges()
    assert abs(sum(q for q, _, _ in charges)) < 1e-32
    assert len(wire.ions) == len(wire.electrons0) == 20


def test_the_pull_is_magnetic_in_the_lab_and_electric_in_the_charges_frame():
    built = language.build(PROGRAM, file="short_wire.scene")
    assert not built.errors
    built.scene.run()
    check = wire_readings.frame_check(built.scene, "Wire", "Muon")
    ratio = check["ratio"]
    assert ratio.lower <= 1.0 <= ratio.upper and ratio.radius < 1e-6
    assert check["lab"][1].value < 0.0  # pulled in toward the wire
    assert check["along"].lower <= 0.0 <= check["along"].upper  # F'_x = F_x
    history = built.scene.moving_fields.test_charges["Muon"].history
    assert history[-1][1][1] < history[0][1][1]


def test_a_copper_wire_contracts_by_three_parts_in_a_million_million_million_million():
    copper = wire_readings.copper_wire()
    assert 2.9e-24 < copper["contraction"].lower < copper["contraction"].upper < 3.2e-24
    ratio = copper["rest"] / (relativity_wire.gamma(copper["V"], wire_readings.LIGHT) * copper["lab"])
    assert ratio.lower <= 1.0 <= ratio.upper


@pytest.mark.parametrize("speed", [2e4, 7e-4])
def test_the_net_charge_needs_no_cancellation(speed):
    net = relativity_wire.net_line_density(1.0, speed, 299792458.0)
    beta2 = (speed / 299792458.0) ** 2
    assert net.lower <= beta2 * relativity_wire.gamma(speed, 299792458.0).upper
    assert net.value == pytest.approx(beta2, rel=1e-8)
