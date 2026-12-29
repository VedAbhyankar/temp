"""The fermions of the standard model, with the quantum numbers the Z couples to, at tree level.

T3 is the weak isospin, Q the charge in units of e, N_c the colours (3 for a quark, 1 otherwise).
The rest energy is the figure the cut at m_Z/2 reads, from PDG 2024's summary tables
(rpp2024-sum-leptons, rpp2024-sum-quarks): the leptons' pole masses, the light quarks at 2 GeV in
MS-bar, the c and b quarks as MS masses, the top quark as its direct measurement. A neutrino is
massless in the standard model.
"""

TIER = (17, "d")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, decimal
from mathematics.core.units_energy import JOULE
from physics.fields.standard_model.constants import GEV


class Fermion:
    """One species of fermion: its name, T3, Q, N_c, rest energy, and whether it is a quark."""

    __slots__ = ("name", "t3", "charge", "colours", "mass", "quark")

    def __init__(self, name, t3, charge, colours, mass, quark=False):
        self.name, self.colours, self.mass, self.quark = name, colours, mass, quark
        self.t3, self.charge = float(t3), float(charge)

    def __repr__(self):
        return f"Fermion({self.name!r})"


def _gev(text):
    return decimal(text, DIMENSIONLESS) * GEV


NEUTRINO_MASS = Quantity(0.0, JOULE)  # massless in the standard model

FERMIONS = (
    Fermion("electron", -0.5, -1, 1, _gev("0.00051099895")),
    Fermion("muon", -0.5, -1, 1, _gev("0.1056583755")),
    Fermion("tau", -0.5, -1, 1, _gev("1.77693")),
    Fermion("electron neutrino", 0.5, 0, 1, NEUTRINO_MASS),
    Fermion("muon neutrino", 0.5, 0, 1, NEUTRINO_MASS),
    Fermion("tau neutrino", 0.5, 0, 1, NEUTRINO_MASS),
    Fermion("up", 0.5, 2.0 / 3.0, 3, _gev("0.00216"), quark=True),
    Fermion("down", -0.5, -1.0 / 3.0, 3, _gev("0.00470"), quark=True),
    Fermion("strange", -0.5, -1.0 / 3.0, 3, _gev("0.0935"), quark=True),
    Fermion("charm", 0.5, 2.0 / 3.0, 3, _gev("1.2730"), quark=True),
    Fermion("bottom", -0.5, -1.0 / 3.0, 3, _gev("4.183"), quark=True),
    Fermion("top", 0.5, 2.0 / 3.0, 3, _gev("172.57"), quark=True),
)
NEUTRINO = FERMIONS[3]  # the electron neutrino; the three kinds share one coupling
