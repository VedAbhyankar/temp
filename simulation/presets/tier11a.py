"""Tier 11a's presets: charges pushing and pulling by Coulomb's law, and charges turned by
magnetic fields, each stepped by Boris (A11.12), and the alternate universes beside ours.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier11a_charge.units import (
    AMPERE_METRE,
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
            "turn: energy from nothing, and the Laws table says so.", magnetic_force_does_work,
            "Proton"),
    _preset("MONOPOLE_CONE", "A universe with a magnetic pole",
            "A proton near a pole of 1000 A m runs on a cone whose apex is the pole: div B is "
            "not zero, and no vector potential exists.", monopole_cone, "Proton", "solid"),
    _preset("EARNSHAWS_SADDLE", "No stable trap of charges",
            "A probe at the centre of four fixed like charges returns when moved in their plane "
            "and leaves when moved across it: Earnshaw's saddle.", earnshaws_saddle,
            "Probe moved along z", "solid"),
]  # fmt: skip
