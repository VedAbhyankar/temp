"""What a person types, as the quantities a scene takes.

A typed number is taken as the decimal it is (decimal(), the engine's T0.6),
in the SI unit of the role it is typed into: metres for a position, metres per
second for a velocity, metres per second squared for an acceleration, seconds
for a time. The same decimal typed twice is one number (T0.17). Text that is
no decimal number is refused with ValueError before anything changes.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)

UNITS = {
    "position": METRE,
    "velocity": METRE_PER_SECOND,
    "acceleration": METRE_PER_SECOND_SQUARED,
    "time": SECOND,
}
UNIT_SYMBOLS = {role: str(unit) for role, unit in UNITS.items()}


def entered(role, text):
    """The quantity typed as `text` into a field for `role`."""
    if role not in UNITS:
        raise KeyError(f"no field for {role!r}; the roles are {sorted(UNITS)}")
    return decimal(text.strip().replace("−", "-"), UNITS[role])  # a pasted minus is a minus
