"""A driving force: F_0 cos(Omega t + phi), from outside the bodies (A9.4).

It depends on time, so the system it drives keeps no energy while it acts: the drive's
work is booked as work done from outside.

Derivation: docs/notes/tier_notes/tier9.md, "Resonance".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, SECOND, require
from mathematics.special.angles import cos, reduced
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_oscillation import PER_SECOND


class DrivingForce:
    """F_0 cos(Omega t + phi): an amplitude, a vector of newtons; an angular frequency Omega
    in rad/s, at least zero; a phase phi in radians (A9.4)."""

    __slots__ = ("amplitude", "angular_frequency", "phase")

    def __init__(self, amplitude, angular_frequency, phase):
        if not isinstance(amplitude, Vector) or amplitude.dimension != NEWTON:
            raise TypeError(f"a drive's amplitude is a vector of newtons, not {amplitude!r}")
        require(angular_frequency, PER_SECOND, "an angular frequency")
        require(phase, DIMENSIONLESS, "a phase")
        if angular_frequency.lower < 0.0:  # A9.4: a frequency is at least zero
            raise ValueError(f"an angular frequency is at least zero, not {angular_frequency}")
        self.amplitude, self.angular_frequency, self.phase = amplitude, angular_frequency, phase

    def at(self, time):
        """The force at the scene's time t: F_0 cos(Omega t + phi), the angle reduced (A9.4)."""
        require(time, SECOND, "a time")
        return self.amplitude * cos(reduced(self.angular_frequency * time + self.phase))
