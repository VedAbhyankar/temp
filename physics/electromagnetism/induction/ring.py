"""A ring of wire whose current is a state: Faraday's law drives it, its resistance and its
self-inductance hold it back, and each step is exact for an EMF held through the step.

    L dI/dt + R I = EMF,   EMF = -dPhi_ext/dt

Over a step h with the EMF held at its value at the step's start, tau = L/R:

    I(t + h) = I(t) e^(-h/tau) + (EMF/R) (1 - e^(-h/tau))

The EMF's change within the step moves the current by at most max|dEMF/dt| min(h^2/(2L), h/R),
declared in the current's range. A ring with no resistance keeps its flux, L I + Phi_ext.

Derivation: docs/notes/tier_notes/tier11b.md, "A ring's current, exactly over a step".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE, SECOND, Quantity, require
from mathematics.special.angles import PI
from mathematics.core.units_energy import JOULE
from mathematics.special.elementary import exp
from physics.electromagnetism.charge.units import AMPERE, OHM, VOLT, WEBER
from physics.electromagnetism.induction.flux import self_inductance_of_ring

OHM_METRE = OHM * METRE
COPPER_RESISTIVITY = Quantity(1.0, OHM_METRE) / 58e6  # D11b.6: IACS, 1/58 Ohm mm^2/m at 20 C
VOLT_PER_SECOND = VOLT / SECOND


def faraday_emf(flux_rate, lenz_sign=1):
    """The EMF round a ring of fixed shape, -s dPhi/dt (A11.20).

    lenz_sign: s = +1 in our universe, where the EMF opposes the change (Lenz's law);
    s = -1 is a universe with Lenz's law reversed, a "what if" (A11.21)."""
    require(flux_rate, WEBER / SECOND, "a rate of change of flux")
    if lenz_sign not in (1, -1):  # A11.21: Faraday's law has one of two signs
        raise ValueError(f"Faraday's law has the sign +1 or -1, not {lenz_sign!r}")
    return -lenz_sign * flux_rate


class Ring:
    """A ring of round wire: radius a, wire radius b, resistivity rho; its current a state.

    R = rho 2 pi a / (pi b^2), L the thin-ring formula (A11.22). heat and work are the
    Joule heat made and the work the EMF has done since the ring was made (A11.27).
    lenz_sign: -1 reverses Faraday's law for the ring's own current too, a "what if" (A11.21)."""

    def __init__(self, radius, wire_radius, resistivity=COPPER_RESISTIVITY, *, surface=False,
                 lenz_sign=1, current=None):  # fmt: skip
        require(resistivity, OHM_METRE, "a resistivity")
        if lenz_sign not in (1, -1):  # A11.21
            raise ValueError(f"Faraday's law has the sign +1 or -1, not {lenz_sign!r}")
        if resistivity.lower < 0.0:  # A11.22: a resistance is never negative
            raise ValueError(f"a resistivity is at least zero, not {resistivity!r}")
        self.radius, self.wire_radius, self.lenz_sign = radius, wire_radius, lenz_sign
        self.resistance = resistivity * (2.0 * PI * radius) / (PI * wire_radius * wire_radius)
        self.inductance = self_inductance_of_ring(radius, wire_radius, surface)
        self.current = Quantity(0.0, AMPERE) if current is None else current
        self.heat = Quantity(0.0, JOULE)
        self.work = Quantity(0.0, JOULE)
        self._kept_flux = None

    @property
    def perfect(self):
        """Whether the ring has no resistance at all: a perfect ring, which keeps its flux."""
        return self.resistance.value == 0.0 and self.resistance.radius == 0.0

    @property
    def time_constant(self):
        """tau = L / R: how fast the current follows its EMF."""
        if self.perfect:  # A11.22: a perfect ring has no time constant; its flux is kept
            raise ValueError("a ring with no resistance has no time constant")
        return self.inductance / self.resistance

    def magnetic_energy(self):
        """The energy in the ring's own field, (1/2) L I^2 (A11.22)."""
        return 0.5 * self.inductance * self.current * self.current

    def step(self, h, emf, emf_rate_bound):
        """Advance the current by h under an EMF held at `emf`, its change declared (A11.24).

        emf_rate_bound: a bound on |dEMF/dt| over the step, in V/s
        Returns the new current; books the Joule heat and the EMF's work (A11.27)."""
        require(emf, VOLT, "an EMF")
        require(emf_rate_bound, VOLT_PER_SECOND, "a bound on an EMF's rate")
        if self.perfect:  # A11.22: a perfect ring's current follows from the flux it keeps
            raise ValueError("a ring with no resistance is stepped by keep_flux")
        R, L, s = self.resistance, self.inductance, self.lenz_sign
        tau = self.time_constant * float(s)  # A11.21: reversed, the current runs away
        fade = exp(-(h / tau))
        start, settled = self.current, emf / R
        gap = start - settled
        end = settled + gap * fade
        reach = h * h / (2.0 * L) * fade if s < 0 else _least(h * h / (2.0 * L), h / R)
        drift = abs(emf_rate_bound) * reach  # A11.24: the EMF's change within the step
        largest = Quantity(max(abs(start).upper, abs(settled).upper, abs(end).upper), AMPERE)
        heat = R * (settled * settled * h + 2.0 * settled * gap * tau * (1.0 - fade)
                    + gap * gap * (0.5 * tau) * (1.0 - fade * fade))  # fmt: skip
        work = emf * (settled * h + gap * tau * (1.0 - fade))
        self.heat = self.heat + heat.widened_by(R * h * drift * (2.0 * largest + drift))
        self.work = self.work + work.widened_by(
            abs(emf_rate_bound) * h * h * 0.5 * (largest + drift) + abs(emf) * h * drift
        )
        self.current = end.widened_by(drift)
        return self.current

    def keep_flux(self, external_flux):
        """A perfect ring's current from the flux it keeps: L I + Phi_ext stays as it was at the
        first call, exactly (A11.22). Returns the new current."""
        require(external_flux, WEBER, "a flux")
        if not self.perfect:  # A11.22: only a ring with no resistance keeps its flux
            raise ValueError("a ring with resistance is stepped by step")
        if self._kept_flux is None:
            self._kept_flux = self.inductance * self.current + external_flux
        self.current = (self._kept_flux - external_flux) / self.inductance
        return self.current


def _least(a, b):
    """The smaller of two quantities of one dimension, by their upper ends."""
    return a if a.upper <= b.upper else b
