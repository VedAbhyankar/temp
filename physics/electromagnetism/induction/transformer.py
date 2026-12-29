"""The transformer: two coupled coils, the first driven at Omega, the second loaded by R_L,
in their steady state (A11.23, A11.28).

Kirchhoff round each loop, with phasors written as pairs of real numbers:

    (R1 + j Omega L1) I1 + j Omega M I2 = V1
    j Omega M I1 + (R2 + R_L + j Omega L2) I2 = 0

so |V_load / V1| = R_L Omega M / |(R2 + R_L + j Omega L2)(R1 + j Omega L1) + Omega^2 M^2|.
A coil of N turns bunched in one ring has L = N^2 L_ring and two such coils M = N1 N2 M_rings.
With k = M / sqrt(L1 L2) -> 1, no winding resistance and a load far above Omega L2's share,
the ratio tends to N2 / N1: the ideal transformer, a limit the run reaches with its gap shown.

Derivation: docs/notes/tier_notes/tier11b.md, "Machines".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import require, sqrt
from physics.electromagnetism.charge.units import HENRY, OHM
from physics.electromagnetism.induction.flux import mutual_inductance_of_rings
from physics.electromagnetism.induction.network import check_positive_definite


class Transformer:
    """Two coils of turns N1 and N2: inductances L1, L2, M; winding resistances R1, R2."""

    def __init__(self, primary, secondary, mutual, primary_resistance, secondary_resistance):
        for value in (primary, secondary, mutual):
            require(value, HENRY, "an inductance")
        check_positive_definite([[primary, mutual], [mutual, secondary]])  # A11.23
        self.primary, self.secondary, self.mutual = primary, secondary, mutual
        self.primary_resistance, self.secondary_resistance = (
            primary_resistance,
            secondary_resistance,
        )

    @classmethod
    def of_coaxial_coils(cls, ring, primary_turns, secondary_turns, separation):
        """Two coils of the same ring, N1 and N2 turns bunched, `separation` apart (A11.23)."""
        mutual = mutual_inductance_of_rings(ring.radius, ring.radius, separation)
        return cls(
            primary_turns * primary_turns * ring.inductance,
            secondary_turns * secondary_turns * ring.inductance,
            primary_turns * secondary_turns * mutual,
            primary_turns * ring.resistance,
            secondary_turns * ring.resistance,
        )

    @property
    def coupling(self):
        """k = M / sqrt(L1 L2), between 0 and 1 since the inductance matrix is positive definite."""
        return self.mutual / sqrt(self.primary * self.secondary)

    @property
    def ideal_ratio(self):
        """sqrt(L2 / L1) = N2 / N1: the ratio of a transformer with k = 1 and no losses."""
        return sqrt(self.secondary / self.primary)

    def _denominator(self, drive, load):
        """(re, im) of (R2 + R_L + j X2)(R1 + j X1) + X_M^2, X = Omega L."""
        x1, x2, xm = drive * self.primary, drive * self.secondary, drive * self.mutual
        r1, r2 = self.primary_resistance, self.secondary_resistance + load
        return r2 * r1 - x1 * x2 + xm * xm, r2 * x1 + r1 * x2

    def voltage_ratio(self, drive, load):
        """|V_load / V1| under a drive at Omega into a load R_L."""
        require(load, OHM, "a load")
        real, imaginary = self._denominator(drive, load)
        return load * drive * self.mutual / sqrt(real * real + imaginary * imaginary)

    def current_ratio(self, drive, load):
        """|I2 / I1| = Omega M / |R2 + R_L + j Omega L2|."""
        r2, x2 = self.secondary_resistance + load, drive * self.secondary
        return drive * self.mutual / sqrt(r2 * r2 + x2 * x2)

    def efficiency(self, drive, load):
        """The load's share of the power the source gives: R_L |I2|^2 over the sum of R |I|^2
        round both loops, the source's whole mean power: the coils' stored energy returns each
        cycle."""
        ratio = self.current_ratio(drive, load)
        load_power = load * ratio * ratio
        losses = self.primary_resistance + self.secondary_resistance * ratio * ratio
        return load_power / (load_power + losses)
