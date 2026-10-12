"""What a person types, as the quantities and vectors a scene takes.

A typed number is taken as the decimal it is (decimal(), the engine's A0.10),
in the SI unit of the role it is typed into: metres for a position, metres per
second for a velocity, metres per second squared for an acceleration (and for
a field, N/kg), seconds for a time; at Tier 2, kilograms for a mass and
newtons, kg m/s^2, for a force. The same decimal typed twice is one number
(A0.20). Text that is no decimal number is refused with ValueError before
anything changes; a mass that is not surely positive is the scene's to refuse
(A2.2), as a step size is.

In a scene of two or three axes a position, a velocity, an acceleration or a
force is a vector; a time and a mass never are. It is typed component by
component (entered_vector), one component at a time with the others kept
exactly as they are (entered_component), or as a length and its direction in
degrees (entered_by_angles): one angle above the
x axis in two axes, an elevation and an azimuth in three, y up (A1.10). Angles
are converted by the engine's degrees() and turned into a vector by its
polar() and spherical(), so a vector typed by its angles is the very vector a
preset builds from the same numbers.
"""

from engine.tier11a_charge.units import (
    AMPERE,
    AMPERE_METRE_SQUARED,
    COULOMB,
    TESLA,
    VOLT_PER_METRE,
)
from engine.tier12_thermodynamics.units import KELVIN
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.angles import PI, degrees, polar, spherical
from engine.tier1_vectors.vector import Vector, Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import GM
from engine.tier6_rotation import shapes as shape_kinds
from engine.tier6_rotation.units import NEWTON_METRE, RADIAN, RADIAN_PER_SECOND
from engine.tier9_oscillation.units import DENSITY, STIFFNESS, VISCOSITY

UNITS = {
    "position": METRE,
    "velocity": METRE_PER_SECOND,
    "acceleration": METRE_PER_SECOND_SQUARED,
    "time": SECOND,
    "mass": KILOGRAM,
    "gm": GM,  # a body's G M, where its pull is what is measured (A5.43)
    "force": NEWTON,
    "angle": RADIAN,
    "spin": RADIAN_PER_SECOND,
    "torque": NEWTON_METRE,
}
UNIT_SYMBOLS = {role: str(unit) for role, unit in UNITS.items()}
VECTOR_ROLES = ("position", "velocity", "acceleration", "force")  # a time or a mass never is
AXIS_COUNTS = (2, 3)  # a flat scene's vectors, a solid one's


def _cleaned(text):
    """The text as a number is written: a pasted minus is a minus. Text that
    float() cannot read is refused here: the engine's decimal() reads "1e" as
    1 once a 1 of that unit has been made (its parser lets an empty exponent
    through, and only a number not yet made is read by float()), so without
    this a typo would be taken or refused by what was typed before."""
    cleaned = text.strip().replace("−", "-")
    float(cleaned)  # ValueError for "1e", "", "abc"; decimal() refuses the rest
    return cleaned


def entered(role, text):
    """The quantity typed as `text` into a field for `role`."""
    if role not in UNITS:
        raise KeyError(f"no field for {role!r}; the roles are {sorted(UNITS)}")
    return decimal(_cleaned(text), UNITS[role])


def temperature(text):
    """A temperature typed as `text`, in kelvins (A12.11)."""
    return decimal(_cleaned(text), KELVIN)


def stiffness(text):
    """A spring's stiffness typed as `text`, in N/m (A9.1)."""
    return decimal(_cleaned(text), STIFFNESS)


def restitution(text):
    """A coefficient of restitution typed as `text`: a plain number (A7.14)."""
    return decimal(_cleaned(text), DIMENSIONLESS)


def coefficient(text):
    """A plain number typed as `text`: a coefficient of friction (A8.3) or Baumgarte's
    fraction (A8.7)."""
    return decimal(_cleaned(text), DIMENSIONLESS)


COULOMB_OAK_TAU = 0.943  # seconds: Coulomb's oak on oak fit (A8.24; the notes, Coulomb's repose)


def coulomb_oak_rest_law(mu_k, mu_s):
    """The saturating rest law of A8.24 with Coulomb's oak time scale: mu_0 is the typed kinetic
    coefficient mu_k, mu_inf the typed static mu_s, tau 0.943 s."""
    from engine.tier8_constraints.friction import SaturatingRepose

    return SaturatingRepose(mu_k.value, mu_s.value, COULOMB_OAK_TAU)


def friction_rows():
    """The labels of the coefficients of friction the datasets print, in order (A8.16)."""
    from simulation.datasets.friction import FRICTION

    return list(FRICTION.measurements)


def friction_row(label):
    """The dataset's Measurement for `label`, so that a pair's coefficient is measured, with
    its source, and not chosen (A8.16)."""
    from simulation.datasets.friction import FRICTION

    return FRICTION[label]


def flow(text):
    """A rocket stage's mass flow typed as `text`, in kg/s (A4.15)."""
    return decimal(_cleaned(text), KILOGRAM / SECOND)


def direction(angles):
    """A direction typed as its angles in degrees, a dimensionless vector of length 1: one
    angle above the x axis in two axes, an elevation and an azimuth in three (A1.10)."""
    turns = [degrees(decimal(_cleaned(text), DIMENSIONLESS)) for text in angles]
    one = decimal("1", DIMENSIONLESS)
    if len(turns) == 1:
        return polar(one, turns[0])
    if len(turns) == 2:
        return spherical(one, *turns)
    raise ValueError(f"a direction is one angle in two axes, or two in three, not {len(turns)}")


def charge(text):
    """A charge typed as `text`, in coulombs (A11.1); "" takes a body's charge away (None)."""
    return decimal(_cleaned(text), COULOMB) if text.strip() else None


def _vector_role(role):
    if role not in VECTOR_ROLES:
        raise KeyError(f"no vector field for {role!r}; the roles are {list(VECTOR_ROLES)}")


def entered_vector(role, texts):
    """The vector typed as `texts`, one text per axis, two or three of them,
    each the decimal written, in the SI unit of `role`."""
    _vector_role(role)
    texts = list(texts)
    if len(texts) not in AXIS_COUNTS:
        raise ValueError(f"a vector is typed as two or three components, not {len(texts)}")
    return Vector(*(entered(role, text) for text in texts))


def entered_component(role, vector, axis, text):
    """`vector` with its component on `axis` typed as `text`, in the SI unit of
    `role`; every other component is kept exactly as it was, range and all."""
    _vector_role(role)
    if not isinstance(vector, Vector):
        raise TypeError(f"a component is typed into a vector, and {vector!r} is none")
    if not isinstance(axis, int) or not 0 <= axis < vector.axes:
        raise ValueError(f"a vector of {vector.axes} axes has no axis {axis!r}")
    # Exception: the axis is named by index, and no Vector operation replaces one component.
    components = list(vector.components)
    components[axis] = entered(role, text)
    return Vector(*components)  # a component of another unit is refused here (A1.4)


def entered_by_angles(role, length, angles):
    """The vector typed as its length, in the SI unit of `role`, and its
    direction, in degrees: one angle, above the x axis toward y, gives a
    vector of two axes (polar); two angles, the elevation above the level and
    the azimuth turned from the x axis toward the z axis, give a vector of
    three (spherical), y up (A1.10). A length surely below zero is refused: a
    direction is turned by its angles."""
    _vector_role(role)
    size = entered(role, length)
    if size.upper < 0.0:
        raise ValueError(f"a length is never negative, not {size}: turn the angle instead")
    turns = [degrees(decimal(_cleaned(text), DIMENSIONLESS)) for text in angles]
    if len(turns) == 1:
        return polar(size, turns[0])
    if len(turns) == 2:
        return spherical(size, *turns)
    raise ValueError(
        f"a direction is one angle in two axes, or an elevation and an azimuth in three, "
        f"not {len(turns)} angles"
    )


def shape(kind, size, height=None):
    """A rigid body's shape (Tier 6) from its kind and its sizes, lengths already
    entered: a "disc" of radius `size`, a "box" `size` by `height`, a "rod" (a box
    of no height) or a "dumbbell" of length `size`."""
    if kind == "disc":
        return shape_kinds.Disc(size)
    if kind == "box":
        return shape_kinds.Box(size, height)
    if kind == "rod":
        return shape_kinds.Box(size, 0.0 * METRE)
    if kind == "dumbbell":
        return shape_kinds.Dumbbell(size)
    raise ValueError(f"a shape is a disc, a box, a rod or a dumbbell, not {kind!r}")


# What each kind of source takes, typed as numbers in a row, for a scene of 2 and of 3 axes:
SOURCE_ARGUMENTS = {
    "point charge": ("x y q", "x y z q"),
    "shell": ("x y radius q", "x y z radius q"),
    "uniform E": ("Ex Ey", "Ex Ey Ez"),
    "uniform B": ("Bz", "Bx By Bz"),
    "wire": (None, "x1 y1 z1 x2 y2 z2 I radius"),
    "loop": ("x y radius I", "x y z radius I ax ay az"),
    "magnet": ("x y mz", "x y z mx my mz"),
}  # A11.15: SI units throughout, a charge in C, a current in A, a moment in A m^2


def source_arguments(kind, axes):
    """The numbers a source of this kind takes in a scene of `axes` axes, named in a row; None
    where the scene cannot hold one (a wire across a flat scene, A11.7)."""
    if kind not in SOURCE_ARGUMENTS:
        raise KeyError(f"no source {kind!r}; the kinds are {sorted(SOURCE_ARGUMENTS)}")
    if axes == 4:  # A11.15: the field tables are of a plane and of space; none of four axes
        return None
    return SOURCE_ARGUMENTS[kind][axes - 2]


def _vector(texts, unit):
    parts = [decimal(t, unit) for t in texts]
    return Vector2(*parts) if len(parts) == 2 else Vector3(*parts)


def add_source(scene, kind, name, text):
    """A source of E or B typed as `text`, numbers in a row (source_arguments), added by the
    scene's own call (A11.15): the very scene a preset builds from the same numbers. A wrong
    count, or text that is no number, is refused with ValueError before anything changes."""
    arguments = source_arguments(kind, scene.axes)
    if arguments is None:
        raise ValueError(f"a {kind} needs a scene of three axes: its field leaves a plane (A11.7)")
    texts = [_cleaned(t) for t in text.split()]
    wanted = len(arguments.split())
    if len(texts) != wanted:
        raise ValueError(f"a {kind} takes {wanted} numbers, {arguments}; {len(texts)} were typed")
    axes = scene.axes
    name = name.strip() or f"{kind} {len(scene.sources()) + 1}"
    if kind == "point charge":
        return scene.add_point_charge(
            name, _vector(texts[:axes], METRE), decimal(texts[axes], COULOMB)
        )
    if kind == "shell":
        return scene.add_shell(
            name, _vector(texts[:axes], METRE), decimal(texts[axes], METRE),
            decimal(texts[axes + 1], COULOMB),
        )  # fmt: skip
    if kind == "uniform E":
        return scene.add_uniform_electric_field(name, _vector(texts, VOLT_PER_METRE))
    if kind == "uniform B":
        field = decimal(texts[0], TESLA) if axes == 2 else _vector(texts, TESLA)
        return scene.add_uniform_magnetic_field(name, field)
    if kind == "wire":
        return scene.add_wire(
            name, _vector(texts[:3], METRE), _vector(texts[3:6], METRE),
            decimal(texts[6], AMPERE), decimal(texts[7], METRE),
        )  # fmt: skip
    if kind == "loop":
        axis = _vector(texts[axes + 2 :], METRE) if axes == 3 else None
        return scene.add_loop(
            name, _vector(texts[:axes], METRE), decimal(texts[axes], METRE),
            decimal(texts[axes + 1], AMPERE), axis,
        )  # fmt: skip
    moment = (
        decimal(texts[2], AMPERE_METRE_SQUARED)
        if axes == 2
        else _vector(texts[3:], AMPERE_METRE_SQUARED)
    )
    return scene.add_magnet(name, _vector(texts[:axes], METRE), moment)


AIR_VISCOSITY_TEXT = "0.0000182"  # Pa s, air near 20 C (A9.27); it sets Re alone and leaves the force as it is


def set_sphere_air_drag(scene, object_id, drag_coefficient, density, diameter):
    """A9.27: a sphere's air drag typed in the sandbox: C_d, the air's density in kg/m^3 and
    the diameter d in m, A = pi d^2 / 4 and L = d; C_d None takes the drag away. The
    viscosity, which sets the Reynolds number alone, is the body's own where it has one,
    else air's near 20 C."""
    if drag_coefficient is None:
        scene.set_air_drag(object_id, None)
        return
    held = scene.air_drags().get(object_id)
    viscosity = held.viscosity if held is not None else decimal(AIR_VISCOSITY_TEXT, VISCOSITY)
    d = decimal(_cleaned(diameter), METRE)
    scene.set_air_drag(object_id, decimal(_cleaned(drag_coefficient), DIMENSIONLESS),
                       PI * d * d * 0.25, d, decimal(_cleaned(density), DENSITY), viscosity)  # fmt: skip
