"""Tier 11a's historical presets: each one the apparatus and the numbers of one experiment,
traced to its printed source (simulation/datasets/charges_history.py, docs/DATA.md).

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.calculus import sqrt
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier11a_charge import closed_form
from engine.tier11a_charge.units import (
    ATOMIC_MASS_UNIT,
    COULOMB,
    COULOMB_CONSTANT,
    ELEMENTARY_CHARGE,
    TESLA,
    VOLT_PER_METRE,
)
from simulation.data import measured, scatter_estimated
from simulation.datasets import find
from simulation.presets.preset import Preset

M, MS = METRE, METRE_PER_SECOND
VISCOSITY = Dimension(mass=1, length=-1, time=-1)
DENSITY = Dimension(mass=1, length=-3)


def _flat(x, y, dimension=M):
    return Vector2(decimal(x, dimension), decimal(y, dimension))


# --- Millikan's drop No. 6 (Phys. Rev. 2, 1913, Table IV) ------------------------------------

DROP = find("MILLIKAN_DROP").measurements
DROP_RADIUS = decimal("0.000276", M) * 0.01  # printed in cm
OIL_DENSITY = decimal("0.9199", DENSITY) * 1000.0  # printed in g/cm^3
AIR_VISCOSITY = decimal("0.0001824", VISCOSITY) * 0.1  # printed in poise
SLIP = decimal("0.874", DIMENSIONLESS) * decimal("0.034", DIMENSIONLESS)  # A l / a
FALL = decimal("10.21", M) * 0.001  # the cross-hairs, printed in mm
PLATE_FIELD = decimal("5088.8", VOLT_PER_METRE) / decimal("0.016", DIMENSIONLESS)  # V / 16 mm
# The air's density at 22.82 C and 75.62 cm of mercury, by the gas law from the CRC's dry air
# at 0 C and 76 cm (dataset SOUND): rho = 1.2929 (75.62 / 76)(273.15 / 295.97)
AIR_DENSITY = (decimal("1.2929", DENSITY) * decimal("75.62", DIMENSIONLESS)
               * decimal("273.15", DIMENSIONLESS)
               / (decimal("76", DIMENSIONLESS) * decimal("295.97", DIMENSIONLESS)))  # fmt: skip
DROP_VOLUME = (4.0 / 3.0) * PI * DROP_RADIUS * DROP_RADIUS * DROP_RADIUS
DROP_MASS = OIL_DENSITY * DROP_VOLUME
GROUND_PULL = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the planet's pull at the origin
RISES = (("18", "80.708"), ("24", "22.366"), ("21", "34.748"))


def millikans_drop_falling_and_rising(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.05", SECOND))
    scene.set_planet("earth")
    scene.set_electrostatics(False)  # one drop at four moments: no copy pushes another
    scene.add_uniform_electric_field("Plates, 5088.8 V across 16 mm", Vector2(
        decimal("0", VOLT_PER_METRE), PLATE_FIELD))  # fmt: skip
    copies = [("Drop 6, field off", "0", "0")] + [
        (f"Drop 6 carrying {n} e", n, str(0.0005 * (i + 1))) for i, (n, _) in enumerate(RISES)
    ]
    for name, units, x in copies:
        drop = scene.add_body(name, _flat(x, "0"), _flat("0", "0", MS), DROP_MASS)
        scene.set_charge(drop.id, float(units) * ELEMENTARY_CHARGE)
        scene.set_force(drop.id, "The air's lift", Vector2(
            Quantity(0.0, NEWTON), AIR_DENSITY * DROP_VOLUME * GROUND_PULL))  # fmt: skip
        scene.set_stokes_drag(drop.id, DROP_RADIUS, AIR_VISCOSITY, SLIP)
        scene.watch_arrival(drop.id, (-1.0 if units == "0" else 1.0) * FALL, axis=1)
    scene.stop_at_time(decimal("85", SECOND))


def _drag_coefficient(radius):
    return 6.0 * PI * AIR_VISCOSITY * radius / (1.0 + SLIP)  # A11.88


def _time_across(units, radius):
    """The time to cross the cross-hairs at the terminal speed, F / zeta (A11.88)."""
    volume = (4.0 / 3.0) * PI * radius * radius * radius
    weight = (OIL_DENSITY - AIR_DENSITY) * volume * GROUND_PULL
    push = float(units) * ELEMENTARY_CHARGE * PLATE_FIELD - weight
    seconds = FALL * _drag_coefficient(radius) / (push if units != "0" else weight)
    return seconds / Quantity(1.0, SECOND)  # in seconds, as Table IV prints its times


def _radius_as_printed():
    """Millikan's a = 0.000276 cm, every radius its three figures allow."""
    return Quantity(2.76e-6, METRE, 0.005e-6)


def _repeated(label, texts):
    """The mean of repeated readings, sigma their standard deviation over sqrt(n) (DATA.md)."""
    values = [float(t) for t in texts]
    mean = compensated_sum(values) / len(values)
    spread = math.sqrt(compensated_sum((v - mean) ** 2 for v in values) / (len(values) - 1))
    source = DROP[f"{label}"].source if label in DROP else find("MILLIKAN_DROP").source
    return measured(f"Drop 6, mean {label}", f"{mean:.4f}", f"{spread / math.sqrt(len(values)):.4f}",
                    DIMENSIONLESS, source,
                    note=f"seconds; {len(values)} readings of Table IV; sigma from their scatter")  # fmt: skip


def millikan_drop_evidence(scene):
    from simulation.datasets.charges_history import MILLIKAN_DROP_TIMES_OF_FALL

    a = _radius_as_printed()
    rows = [("Stokes and Cunningham, Millikan's a and eta", _time_across("0", a),
             _repeated("time of fall", MILLIKAN_DROP_TIMES_OF_FALL))]  # fmt: skip
    for units, _ in RISES:
        rows.append((f"Stokes and Cunningham, {units} e", _time_across(units, a),
                     DROP[f"Drop 6, time of rise carrying {units} e"]))  # fmt: skip
    return rows


# --- Coulomb's balance, 1785 (Mémoires de l'Académie, pp. 569-577) ---------------------------

BALANCE = find("COULOMB_BALANCE").measurements
POUCE = decimal("2.7069", M) * 0.01  # Martínez (2006), printed in cm
GRAIN = decimal("0.053115", KILOGRAM) * 0.001  # Martínez (2006), printed in g
ARM = 4.0 * POUCE  # the lever of Coulomb's calibration, read as the needle's arm
FIRST_PUSH = GRAIN * GROUND_PULL / 3400.0  # 36 degrees of twist = 1/3400 grain (p. 573)
SEPARATIONS = ("36", "18", "8.5")  # degrees, the three trials
DEGREE = PI / 180.0


def _chord_and_arm(degrees):
    """The chord between the balls, 2 l sin(theta/2), and the push's arm factor cos(theta/2)."""
    half = 0.5 * float(degrees) * DEGREE
    return 2.0 * ARM * closed_form.functions.sin(half), closed_form.functions.cos(half)


def _ball_charge():
    """Each ball's charge after the touch, q, from the first trial's push across the arm:
    k q^2 cos(18 deg) / chord^2 = 1/3400 grain weight (A11.3)."""
    chord, arm_factor = _chord_and_arm("36")
    return chord * sqrt(FIRST_PUSH / (COULOMB_CONSTANT * arm_factor))


def coulombs_balance(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-6", SECOND))
    q = _ball_charge()
    for n, degrees in enumerate(SEPARATIONS):
        centre = 100.0 * n  # each trial its own balance, 100 m from the next
        fixed = scene.add_body(f"Fixed ball, trial {n + 1}",
                               _flat(str(centre), "0") + Vector2(ARM, 0.0 * ARM),
                               _flat("0", "0", MS), decimal("1e6", KILOGRAM))  # fmt: skip
        needle = scene.add_body(f"Needle's ball at {degrees}°, trial {n + 1}",
                                _flat(str(centre), "0") + _on_circle(degrees),
                                _flat("0", "0", MS), decimal("1e6", KILOGRAM))  # fmt: skip
        scene.set_charge(fixed.id, 2.0 * q)  # the pin's charge, given to the fixed ball
        scene.set_charge(needle.id, 0.0 * q)
        scene.share_charge(fixed.id, needle.id)  # A11.89: the balls touch, and take q each
    scene.stop_at_time(decimal("1e-5", SECOND))


def _on_circle(degrees):
    angle = float(degrees) * DEGREE
    return Vector2(ARM * closed_form.functions.cos(angle), ARM * closed_form.functions.sin(angle))


def balance_torsion(degrees):
    """The twist in degrees the wire must give at this separation, scaled so 36 deg reads 36:
    torsion = 36 (cos(theta/2) / sin^2(theta/2)) / (cos 18 / sin^2 18) (A11.3)."""
    chord, factor = _chord_and_arm(degrees)
    first_chord, first_factor = _chord_and_arm("36")
    return 36.0 * (factor / (chord * chord)) * (first_chord * first_chord / first_factor)


def coulomb_balance_evidence(scene):
    """The trials as printed: the scatter-estimated rows were fitted to this same law, so they
    cannot test it (DATA.md, rule 3)."""
    rows = find("INVERSE_SQUARE").measurements
    return [
        ("the inverse square through the balance", balance_torsion(t),
         rows[f"Coulomb's trial {n + 1}, torsion at {float(t):g} degrees, as printed"])
        for n, t in enumerate(SEPARATIONS)
    ]  # fmt: skip


def _preset(key, name, description, build, focus, view="plane", evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="11a",
                  evidence=evidence)  # fmt: skip


TIER11A_HISTORY_PRESETS = [
    _preset("MILLIKANS_DROP_FALLING_AND_RISING", "Millikan's drop No. 6, falling and rising",
            "Millikan's drop of 2.76 μm falls 10.21 mm in about 11.9 s against Stokes's drag "
            "with Cunningham's slip, and rises under 5088.8 V across 16 mm at the charges he "
            "counted, 18, 24 and 21 e.", millikans_drop_falling_and_rising, "Drop 6, field off",
            evidence=millikan_drop_evidence),
    _preset("COULOMBS_BALANCE", "Coulomb's balance, three trials of 1785",
            "Two pith balls 4 pouces from the wire share a pin's charge by touching; at 36°, 18° "
            "and 8½° apart they push with the twists 36°, 145.89° and 656.34° the inverse square "
            "requires, beside Coulomb's 36°, 144° and 575½°.", coulombs_balance,
            "Needle's ball at 8.5°, trial 3", evidence=coulomb_balance_evidence),
]  # fmt: skip
