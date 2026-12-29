"""Tier 11a's presets: charges pushing and pulling by Coulomb's law, and charges turned by
magnetic fields, each stepped by Boris (A11.12), and the alternate universes beside ours.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.geometry.vector import Vector2, Vector3
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from physics.electromagnetism.charge.units import (
    AMPERE,
    AMPERE_METRE,
    AMPERE_METRE_SQUARED,
    ATOMIC_MASS_UNIT,
    COULOMB,
    ELECTRON_MASS,
    ELEMENTARY_CHARGE,
    PROTON_MASS,
    TESLA,
    VOLT_PER_METRE,
)
from simulation.datasets import find
from simulation.presets.preset import Preset

M, MS = METRE, METRE_PER_SECOND


def _place(*values):
    """A place from decimal texts, in metres: two numbers for a plane, three for space."""
    made = [decimal(v, M) for v in values]
    return Vector2(*made) if len(made) == 2 else Vector3(*made)


def _field(*values):
    return Vector3(*[decimal(v, TESLA) for v in values])


def _speed(*values):
    made = [decimal(v, MS) for v in values]
    return Vector2(*made) if len(made) == 2 else Vector3(*made)


def like_and_unlike(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    left = scene.add_body("Left, +1 μC", _place("-0.5", "0"), _speed("0", "0"),
                          decimal("1", KILOGRAM))  # fmt: skip
    right = scene.add_body("Right, +1 μC", _place("0.5", "0"), _speed("0", "0"),
                           decimal("1", KILOGRAM))  # fmt: skip
    scene.set_charge(left.id, decimal("1e-6", COULOMB))
    scene.set_charge(right.id, decimal("1e-6", COULOMB))
    scene.stop_at_time(decimal("10", SECOND))


def cyclotron_orbit(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1.04397e-10", SECOND))  # Omega dt = 0.01
    proton = scene.add_body("Proton", _place("0", "0"), _speed("1e6", "0"), PROTON_MASS)
    scene.set_charge(proton.id, ELEMENTARY_CHARGE)
    scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
    scene.stop_at_time(decimal("6.5665e-8", SECOND))  # 629 steps, one turn and a little


def dipole_field_lines(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    plus = scene.add_body("+1 nC", _place("-0.1", "0"), _speed("0", "0"), decimal("1", KILOGRAM))
    minus = scene.add_body("-1 nC", _place("0.1", "0"), _speed("0", "0"), decimal("1", KILOGRAM))
    scene.set_charge(plus.id, decimal("1e-9", COULOMB))
    scene.set_charge(minus.id, decimal("-1e-9", COULOMB))
    scene.stop_at_time(decimal("1", SECOND))


def opposite_curves(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1.04397e-10", SECOND))
    scene.set_electrostatics(False)  # two protons at one place: no Coulomb push between them
    ahead = scene.add_body("Proton going right", _place("0", "0"), _speed("1e6", "0"),
                           PROTON_MASS)  # fmt: skip
    behind = scene.add_body("Proton going left", _place("0", "0"), _speed("-1e6", "0"),
                            PROTON_MASS)  # fmt: skip
    scene.set_charge(ahead.id, ELEMENTARY_CHARGE)
    scene.set_charge(behind.id, ELEMENTARY_CHARGE)
    scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
    scene.stop_at_time(decimal("3.2832e-8", SECOND))  # half a turn


def drift_in_crossed_fields(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("2.8428e-11", SECOND))  # Omega dt = 0.05 for the electron
    electron = scene.add_body("Electron", _place("0", "0"), _speed("0", "0"), ELECTRON_MASS)
    scene.set_charge(electron.id, -ELEMENTARY_CHARGE)
    scene.add_uniform_electric_field(
        "Plates", Vector2(decimal("0", VOLT_PER_METRE), decimal("1000", VOLT_PER_METRE))
    )
    scene.add_uniform_magnetic_field("B", decimal("0.01", TESLA))
    scene.stop_at_time(decimal("1.0716e-8", SECOND))  # three turns


def mass_spectrometer(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("2.0729e-8", SECOND))  # Omega dt = 0.01 for neon 20
    scene.set_electrostatics(False)  # the ions pass one at a time
    for name, number in (("Neon 20", 20), ("Neon 22", 22)):
        ion = scene.add_body(name, _place("0", "0"), _speed("0", "1e5"),
                             float(number) * ATOMIC_MASS_UNIT)  # fmt: skip
        scene.set_charge(ion.id, ELEMENTARY_CHARGE)
    scene.add_uniform_magnetic_field("B", decimal("0.1", TESLA))
    scene.stop_at_time(decimal("7.1642e-6", SECOND))  # half a turn of neon 22


def thomsons_tube(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("5e-11", SECOND))
    electron = scene.add_body("Electron", _place("0", "0"), _speed("1e7", "0"), ELECTRON_MASS)
    scene.set_charge(electron.id, -ELEMENTARY_CHARGE)
    scene.add_uniform_electric_field(
        "Plates", Vector2(decimal("0", VOLT_PER_METRE), decimal("1e4", VOLT_PER_METRE))
    )
    scene.add_uniform_magnetic_field("Coils", decimal("1e-3", TESLA))  # B = E / v
    scene.stop_at_time(decimal("5e-9", SECOND))  # 5 cm of tube


DROP_MASS = decimal("3.7699e-15", KILOGRAM)  # a 1 micrometre drop of oil of 900 kg/m^3, chosen
DROP_CHARGE = 3.0 * ELEMENTARY_CHARGE


def millikans_drop(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    drop = scene.add_body("Oil drop, 3 e", _place("0", "0"), _speed("0", "0"), DROP_MASS)
    scene.set_charge(drop.id, DROP_CHARGE)
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the pull at the ground below the origin
    scene.add_uniform_electric_field(
        "Plates", Vector2(decimal("0", VOLT_PER_METRE), DROP_MASS * g / DROP_CHARGE)
    )
    scene.stop_at_time(decimal("1", SECOND))


def millikan_evidence(scene):
    measured = find("ELECTRON").measurements["Millikan's e"]
    return [("the SI's e, exact since 2019", ELEMENTARY_CHARGE, measured)]


SHELL_RADIUS = decimal("0.1", M)


def _shell_scene(scene, excess):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    if excess is not None:  # Coulomb's exponent 2 + delta, a bend of A11.3
        scene.bend("A11.3", decimal(excess, DIMENSIONLESS))
    scene.add_shell("Shell, +1 μC", _place("0", "0"), SHELL_RADIUS, decimal("1e-6", COULOMB))
    probe = scene.add_body("Test charge, +1 nC", _place("0.05", "0"), _speed("0", "0"),
                           decimal("0.001", KILOGRAM))  # fmt: skip
    scene.set_charge(probe.id, decimal("1e-9", COULOMB))
    scene.stop_at_time(decimal("1", SECOND))


def cavendishs_shell(scene):
    _shell_scene(scene, None)


def coulomb_exponent_bent(scene):
    _shell_scene(scene, "0.02")


def _bounds(prediction, label):
    dataset = find("INVERSE_SQUARE").measurements
    return [
        (label, prediction, dataset[key])
        for key in (
            "Cavendish's bound on |delta|",
            "Maxwell and MacAlister's bound on |delta|",
            "Plimpton and Lawton's bound on |delta|",
        )
    ]


def shell_evidence(scene):
    return _bounds(Quantity(0.0, DIMENSIONLESS), "Coulomb's law, delta = 0")


def bent_evidence(scene):
    return _bounds(Quantity(0.02, DIMENSIONLESS), "this universe, delta = 1/50")


def like_charges_attract(scene):
    like_and_unlike(scene)
    scene.bend("A11.81", False)  # like charges no longer repel
    scene.stop_at_time(decimal("6", SECOND))


def magnetic_force_does_work(scene):
    cyclotron_orbit(scene)
    scene.bend("A11.6", decimal("0.01", DIMENSIONLESS))  # 1% of the force along v
    scene.stop_at_time(decimal("1.3133e-7", SECOND))  # two turns


def monopole_cone(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("1.04397e-10", SECOND))
    scene.set_electrostatics(False)
    scene.bend("A11.9", False)  # B's lines need not close: a pole may exist
    scene.add_monopole("Pole", _place("0", "0", "0"), decimal("1000", AMPERE_METRE))
    proton = scene.add_body("Proton", _place("0.01", "0", "0"), _speed("0", "1e5", "0"),
                            PROTON_MASS)  # fmt: skip
    scene.set_charge(proton.id, ELEMENTARY_CHARGE)
    scene.stop_at_time(decimal("1.04397e-7", SECOND))  # 1000 steps


def earnshaws_saddle(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_electrostatics(False)  # the two probes feel the corners alone
    for n, (x, y) in enumerate((("0.1", "0.1"), ("-0.1", "0.1"), ("-0.1", "-0.1"),
                                ("0.1", "-0.1"))):  # fmt: skip
        scene.add_point_charge(f"Corner {n + 1}, +1 μC", _place(x, y, "0"),
                               decimal("1e-6", COULOMB))  # fmt: skip
    along = scene.add_body("Probe moved along x", _place("0.001", "0", "0"),
                           _speed("0", "0", "0"), decimal("0.001", KILOGRAM))  # fmt: skip
    across = scene.add_body("Probe moved along z", _place("0", "0", "0.001"),
                            _speed("0", "0", "0"), decimal("0.001", KILOGRAM))  # fmt: skip
    scene.set_charge(along.id, decimal("1e-9", COULOMB))
    scene.set_charge(across.id, decimal("1e-9", COULOMB))
    scene.stop_at_time(decimal("0.6", SECOND))


def magnetic_bottle(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("1e-8", SECOND))  # Omega dt = 0.0461 at the middle
    scene.set_electrostatics(False)  # the two protons pass one at a time
    for name, z in (("Coil 1", "-0.8577"), ("Coil 2", "0.8577")):  # 1.7154 a either side
        scene.add_loop(name, _place("0", "0", z), decimal("0.5", M), decimal("150000", AMPERE),
                       Vector3(*(decimal(v, DIMENSIONLESS) for v in ("0", "0", "1"))))  # a direction, no unit
    trapped = scene.add_body("Trapped, 45°", _place("-0.015329", "0", "0"),
                             _speed("0", "70710.678", "70710.678"), PROTON_MASS)  # fmt: skip
    leaking = scene.add_body("Leaking, 25°", _place("-0.0091617", "0", "0"),
                             _speed("0", "42261.826", "90630.779"), PROTON_MASS)  # fmt: skip
    scene.set_charge(trapped.id, ELEMENTARY_CHARGE)
    scene.set_charge(leaking.id, ELEMENTARY_CHARGE)
    scene.stop_at_time(decimal("1.9e-5", SECOND))  # 1900 steps


def oersteds_needle(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_uniform_magnetic_field("Earth, horizontal", _field("0", "17e-6", "0"))  # north is +y
    scene.add_wire("Wire above the needles", _place("0", "-100", "0.01905"),
                   _place("0", "100", "0.01905"), decimal("1.619", AMPERE),
                   decimal("0.0005", M))  # fmt: skip
    for name, z in (("Needle at 3/4 inch", "0"), ("Needle at 1 1/2 inch", "-0.01905"),
                    ("Needle at 3 inches", "-0.05715")):  # fmt: skip
        scene.add_body(name, _place("0", "0", z), _speed("0", "0", "0"),
                       decimal("0.001", KILOGRAM))  # fmt: skip
    scene.stop_at_time(decimal("0.1", SECOND))


def wire_field_falls_as_one_over_r(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_wire("Long wire, 10 A", _place("0", "0", "-100"), _place("0", "0", "100"),
                   decimal("10", AMPERE), decimal("0.001", M))  # fmt: skip
    for d in ("0.01", "0.02", "0.04", "0.08", "0.16", "0.32", "0.64"):
        scene.add_body(f"Probe at {d} m", _place(d, "0", "0"), _speed("0", "0", "0"),
                       decimal("0.001", KILOGRAM))  # fmt: skip
    scene.stop_at_time(decimal("0.1", SECOND))


def parallel_currents_attract(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("1e-9", SECOND))
    scene.set_electrostatics(False)  # the two protons are 0.2 m apart: their push is left out
    scene.add_wire("Wire, 1000 A", _place("0", "0", "-100"), _place("0", "0", "100"),
                   decimal("1000", AMPERE), decimal("0.001", M))  # fmt: skip
    along = scene.add_body("Proton along the current", _place("0.1", "0", "0"),
                           _speed("0", "0", "1000"), PROTON_MASS)  # fmt: skip
    against = scene.add_body("Proton against the current", _place("-0.1", "0", "0"),
                             _speed("0", "0", "-1000"), PROTON_MASS)  # fmt: skip
    scene.set_charge(along.id, ELEMENTARY_CHARGE)
    scene.set_charge(against.id, ELEMENTARY_CHARGE)
    scene.stop_at_time(decimal("5e-8", SECOND))  # 50 steps


def third_law_fails(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("1e-8", SECOND))
    scene.set_magnetism_between_charges(True)  # A11.13: each moving charge's slow-speed field
    approaching = scene.add_body("q1, approaching along x", _place("-1", "0", "0"),
                                 _speed("1e6", "0", "0"), decimal("1e6", KILOGRAM))  # fmt: skip
    crossing = scene.add_body("q2, moving along y", _place("0", "0", "0"),
                              _speed("0", "1e6", "0"), decimal("1e6", KILOGRAM))  # fmt: skip
    scene.set_charge(approaching.id, decimal("1e-6", COULOMB))
    scene.set_charge(crossing.id, decimal("1e-6", COULOMB))
    scene.stop_at_time(decimal("1e-7", SECOND))  # 10 steps


def aurora(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("3e-8", SECOND))  # Omega dt = 0.063 at the equator
    moment = decimal("2.2e5", AMPERE_METRE_SQUARED)
    scene.add_magnet("Dipole, 2.2e5 A m²", _place("0", "0", "0"),
                     Vector3(0.0 * moment, 0.0 * moment, moment))  # fmt: skip
    proton = scene.add_body("Proton", _place("1.015251", "0", "0"),
                            _speed("0", "32139.38", "38302.22"), PROTON_MASS)  # fmt: skip
    scene.set_charge(proton.id, ELEMENTARY_CHARGE)
    # 2567 steps: a bounce, the run's 75.66 us, the guiding centre's 73.68 us and 2.7% more for
    # the start at the circle's outermost point, rho/L = 1.5% (the explainer derives it)
    scene.stop_at_time(decimal("7.7e-5", SECOND))


def magnetic_force_does_no_work(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("5e-8", SECOND))  # Omega dt = 0.05 to 0.07
    scene.add_wire("Wire, 2000 A", _place("0", "0", "-100"), _place("0", "0", "100"),
                   decimal("2000", AMPERE), decimal("0.001", M))  # fmt: skip
    scene.add_uniform_magnetic_field("B, 10 mT along x", _field("0.01", "0", "0"))
    proton = scene.add_body("Proton", _place("0.1", "0", "0"), _speed("0", "20000", "30000"),
                            PROTON_MASS)  # fmt: skip
    scene.set_charge(proton.id, ELEMENTARY_CHARGE)
    scene.stop_at_time(decimal("5e-5", SECOND))  # 1000 steps


def _preset(key, name, description, build, focus, view="plane", evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="11a",
                  evidence=evidence)  # fmt: skip


TIER11A_PRESETS = [
    _preset("LIKE_AND_UNLIKE", "Like charges push apart",
            "Two 1 kg bodies of +1 μC, 1 m apart, pushed apart by 8.98755 mN: Coulomb's law, "
            "momentum and energy kept as they part.", like_and_unlike, "Right, +1 μC"),
    _preset("CYCLOTRON_ORBIT", "A proton turned by one tesla",
            "A proton at 10⁶ m/s across 1 T runs a circle of 1.04397 cm in 65.594 ns; Boris's "
            "circle is 1.25 × 10⁻⁵ larger and 5.24 × 10⁻⁵ rad a turn behind, both proven.",
            cyclotron_orbit, "Proton"),
    _preset("DIPOLE_FIELD_LINES", "Lines that leave + and end on −",
            "Charges of +1 nC and −1 nC, 0.2 m apart: the field lines leave one and end on the "
            "other; the equipotentials cross them at right angles.", dipole_field_lines, "+1 nC"),
    _preset("OPPOSITE_CURVES", "Tier 10's trigger: opposite curves",
            "Two protons leave one place at ±10⁶ m/s across 1 T and curve to opposite sides, "
            "where every L = T − U(q) would bend them the same way.", opposite_curves,
            "Proton going right"),
    _preset("DRIFT_IN_CROSSED_FIELDS", "E across B: a drift blind to charge and mass",
            "An electron released from rest in 1000 V/m across 0.01 T runs cycloids 0.1137 mm "
            "high and drifts at E/B = 10⁵ m/s.", drift_in_crossed_fields, "Electron"),
    _preset("MASS_SPECTROMETER", "Neon's two isotopes, sorted by a magnet",
            "Ions of 20 u and 22 u at 10⁵ m/s across 0.1 T run half circles of 20.73 cm and "
            "22.80 cm: the radius is the mass.", mass_spectrometer, "Neon 22"),
    _preset("THOMSONS_TUBE", "Thomson's balance of E and B",
            "An electron at 10⁷ m/s between plates of 10⁴ V/m and coils of 1 mT goes straight: "
            "its speed is E/B.", thomsons_tube, "Electron"),
    _preset("MILLIKANS_DROP", "Millikan's drop held still",
            "An oil drop of 3.7699 × 10⁻¹⁵ kg carrying 3 e hangs in the Earth's pull when the "
            "plates give q E = m g; Millikan's e beside the SI's.", millikans_drop,
            "Oil drop, 3 e", evidence=millikan_evidence),
    _preset("CAVENDISHS_SHELL", "No field inside a charged shell",
            "A test charge inside a shell of +1 μC feels nothing under the inverse square: "
            "Cavendish's null test, with the bounds from 1773 to 1936.", cavendishs_shell,
            "Test charge, +1 nC", evidence=shell_evidence),
    _preset("COULOMB_EXPONENT_BENT", "A universe where the force falls as 1/r^2.02",
            "The same shell under Cavendish's bound, delta = 1/50: a field of 3.956 × 10⁻³ k Q/R² "
            "inside pushes the test charge, and Maxwell's bound excludes the universe.",
            coulomb_exponent_bent, "Test charge, +1 nC", evidence=bent_evidence),
    _preset("LIKE_CHARGES_ATTRACT", "A universe where like charges attract",
            "Two +1 μC bodies 1 m apart pull together: matter of one sign would clump, and no "
            "atom would hold its electrons apart from its nucleus.", like_charges_attract,
            "Right, +1 μC"),
    _preset("MAGNETIC_FORCE_DOES_WORK", "A magnetic force with a part along v",
            "The cyclotron's proton with 1% of its magnetic force along v speeds up every "
            "turn: energy from nothing, which the Laws table marks.", magnetic_force_does_work,
            "Proton"),
    _preset("MONOPOLE_CONE", "A universe with a magnetic pole",
            "A proton near a pole of 1000 A m runs on a cone whose apex is the pole: div B is "
            "not zero, and no vector potential exists.", monopole_cone, "Proton", "solid"),
    _preset("MAGNETIC_BOTTLE", "A magnetic bottle: one proton held, one let out",
            "Two coils 1.7154 a either side of the middle make a mirror ratio of 4: a proton at 45° "
            "turns back at z = 0.4499 m, one at 25°, inside the 30° loss cone, leaves.",
            magnetic_bottle, "Trapped, 45°", "solid"),
    _preset("OERSTEDS_NEEDLE", "Ørsted's needle under a wire",
            "A wire of 1.619 A 0.01905 m above a needle in the Earth's 17 μT turns it 45°; at "
            "twice and four times the distance 26.6° and 14.0°: tan δ follows 1/d.",
            oersteds_needle, "Needle at 3/4 inch", "solid"),
    _preset("WIRE_FIELD_FALLS_AS_ONE_OVER_R", "Biot and Savart's 1/d",
            "Seven probes from 1 cm to 0.64 m from a 200 m wire of 10 A read B d constant to "
            "2 × 10⁻⁵; a wire of 1 m departs from it as its ends come into view.",
            wire_field_falls_as_one_over_r, "Probe at 0.01 m", "solid"),
    _preset("PARALLEL_CURRENTS_ATTRACT", "Ampère: parallel currents attract",
            "A proton moving with the current of a 1000 A wire is pulled toward it by 3.20435 × "
            "10⁻¹⁹ N, one moving against it pushed away: a current is charges in motion.",
            parallel_currents_attract, "Proton along the current", "solid"),
    _preset("THIRD_LAW_FAILS", "Two moving charges and Newton's third law",
            "One charge feels a sideways magnetic force of 10⁻⁷ N and the other none: the "
            "bodies' momentum is not promised, and the Laws table marks the momentum as not promised (A11.13).",
            third_law_fails, "q1, approaching along x", "solid"),
    _preset("AURORA", "A proton in a dipole's field: gyration, bounce and drift",
            "A proton at 5 × 10⁴ m/s and 40° to the field of a dipole of 2.2 × 10⁵ A m² circles "
            "its lines, bounces in 75.66 μs, 2.7% above the guiding centre's 73.68 μs for a "
            "gyroradius 1.5% of the line's distance, and drifts east: the radiation belt.",
            aurora, "Proton", "solid"),
    _preset("MAGNETIC_FORCE_DOES_NO_WORK", "A twisted field turns a proton and keeps its speed",
            "A proton in a field of 10 mT along x and a wire's circles round z is turned every "
            "which way: its nominal speed stays 36055.5128 m/s to 10⁻¹⁴, for q v × B does no work.",
            magnetic_force_does_no_work, "Proton", "solid"),
    _preset("EARNSHAWS_SADDLE", "No stable trap of charges",
            "A probe at the centre of four fixed like charges returns when moved in their plane "
            "and leaves when moved across it: Earnshaw's saddle.", earnshaws_saddle,
            "Probe moved along z", "solid"),
]  # fmt: skip
