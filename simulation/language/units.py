"""The unit table of the language (language.md, 6.1): each unit name, its dimension and its exact scale.

A scale is a power of ten or an exact product (min, h), so a literal is shifted to SI by an exact decimal
shift (A0.6: a value is held in SI). `deg` is not a scale: its angle goes through angles.degrees(), as
the engine's own angles do. The table holds only the units the six examples of sprint 1 use, and the
sprint that adds a unit adds its row here.
"""

from decimal import Decimal

from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND
from mathematics.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import AMPERE, COULOMB

NEWTON = KILOGRAM * METRE / SECOND**2

# name -> (dimension, scale to SI); the scale of "deg" is None, the angle is degrees().
UNITS = {
    "m": (METRE, Decimal(1)),
    "km": (METRE, Decimal(1000)),
    "cm": (METRE, Decimal("0.01")),
    "mm": (METRE, Decimal("0.001")),
    "s": (SECOND, Decimal(1)),
    "ms": (SECOND, Decimal("0.001")),
    "us": (SECOND, Decimal("0.000001")),
    "min": (SECOND, Decimal(60)),
    "h": (SECOND, Decimal(3600)),
    "mph": (METRE_PER_SECOND, Decimal("0.44704")),  # the mile of 1609.344 m (exact) over the hour: 3750 mph
    "kg": (KILOGRAM, Decimal(1)),
    "g": (KILOGRAM, Decimal("0.001")),
    "N": (NEWTON, Decimal(1)),
    "C": (COULOMB, Decimal(1)),
    "A": (AMPERE, Decimal(1)),
    "rad": (DIMENSIONLESS, Decimal(1)),
    "deg": (DIMENSIONLESS, None),
    "degrees": (DIMENSIONLESS, None),  # the word a person writes: 45 degrees
}


def dimension_and_scale(parts):
    """The dimension and the exact scale of a unit written as parts: (name, exponent, sign) each,
    sign -1 after a slash. Returns (Dimension, Decimal scale). A degree contributes no scale and no
    dimension here: its conversion to radians is degree_power(parts) powers of pi/180, applied by the
    compiler, so the other units of the same unit (1 deg/s, 1 deg/ms) keep their dimension and scale (V6, V7)."""
    dimension, scale = DIMENSIONLESS, Decimal(1)
    for name, exponent, sign in parts:
        unit_dimension, unit_scale = UNITS[name]
        if unit_scale is None:  # deg: a conversion, counted by degree_power
            continue
        dimension = dimension * unit_dimension**(sign * exponent)
        scale = scale * unit_scale**(sign * exponent)
    return dimension, scale


def degree_power(parts):
    """The total power of degrees in a unit: 1 for deg, 2 for deg^2, -1 for 1/deg, 0 for no degree."""
    return sum(sign * exponent for name, exponent, sign in parts if UNITS[name][1] is None)


def text_of(dimension):
    """A dimension as a unit the language reads back: "m/s^2", "N" for a newton, "1/s" for a rate, "1/m s" for
    the reciprocal of a product, or "1" when none. A rate is written "1/s", not "rad/s": the rad is the angle's,
    and a writer that names an angle writes rad itself (the rad of an angular speed is the program's to say).
    A product below the line with more than one part is written with negative powers, kg m^-1 s^-2, since a
    quotient by a product is not read as one (section 4 of language.md)."""
    if dimension == NEWTON:
        return "N"
    if dimension == COULOMB:
        return "C"
    powers = (("kg", dimension.mass), ("m", dimension.length), ("s", dimension.time), ("A", dimension.current),
              ("K", dimension.temperature))
    up = [_power(symbol, exponent) for symbol, exponent in powers if exponent > 0]
    down = [(symbol, -exponent) for symbol, exponent in powers if exponent < 0]
    if not down:
        return " ".join(up) or "1"
    if not up:
        return "1/" + " ".join(_power(symbol, exponent) for symbol, exponent in down)
    if len(down) == 1:
        return f"{' '.join(up)}/{_power(*down[0])}"
    return " ".join(up + [f"{symbol}^-{exponent}" for symbol, exponent in down])


def _power(symbol, exponent):
    return symbol if exponent == 1 else f"{symbol}^{exponent}"
