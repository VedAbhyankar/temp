"""Coulomb's oak on oak, 1785: the force that starts a sled after rest, dry, along the grain.

Coulomb's printed forces are in livres (the poids de marc). A coefficient is a ratio of two
forces in the same unit, so the unit cancels: mu = F / N for each start. Each printed force
carries one livre, its last digit, so sigma(mu) = mu sqrt((1/F)^2 + (1/N)^2) in units of mu. The
three one-minute limits (0.405, 0.465, 0.451) differ by more than their sigma: the spread is
either a load effect the single-timescale law leaves out (Coulomb: the limit is
proportional to the pressure, art. 19, but large surfaces under small pressures vary,
p. 11), or an error of reading the sled that the printed figures do not
show. Derivation: docs/tier_notes/tier8.md, "Coulomb's repose".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

COULOMB_1785 = Source(
    "C.-A. Coulomb, 'Theorie des machines simples, en ayant egard au frottement de leurs "
    "parties, et a la roideur des cordages', Memoires de mathematique et de physique presentes "
    "a l'Academie royale des sciences 10 (1785), 161-332 (prize of 1781)",
    where="arts. 9 and 10, printed pp. 8 and 9 (archive.org scan pages 25 and 26); art. 19, "
    "printed p. 16 (scan 33); read from the page images, with the OCR set aside",
    url="https://archive.org/details/thoriedesmachin00coulgoog",
)


def _start(force, load):
    """mu = F / N and its sigma, each printed force one livre (its last digit), as text."""
    mu = force / load
    sigma = mu * math.sqrt((1 / force) ** 2 + (1 / load) ** 2)
    return f"{mu:.6g}", f"{sigma:.3g}"


_SIX_STARTS = (
    ("I: 30 of 74 livres, after 1 min and after 10 min", 30, 74,
     "art. 9, first experiment: the sled alone, 74 livres; the traction after the rest"),
    ("II: 406 of 874 livres, after 1 min and after 1 h", 406, 874,
     "art. 9, second experiment: read 'indistinctement', the same at both rests"),
    ("III: 586 of 2474 livres, after 1/2 s", 586, 2474,
     "art. 9, third experiment: rest printed 1/2 second"),
    ("III: 1106 of 2474 livres, after 2 s", 1106, 2474,
     "art. 9, third experiment: the friction 'augmented during two seconds'"),
    ("III: 1116 of 2474 livres, after 1 min and after 2 h", 1116, 2474,
     "art. 9, third experiment: read as the limit, the same at both rests"),
)

_MEASUREMENTS = [
    measured(label, *_start(force, load), DIMENSIONLESS, COULOMB_1785, note=note)
    for label, force, load, note in _SIX_STARTS
] + [
    measured(
        "after several minutes: ratio 2.34 printed, pressure over friction (art. 19)",
        f"{1 / 2.34:.6g}", f"{0.01 / 2.34 ** 2:.3g}", DIMENSIONLESS, COULOMB_1785,
        note="printed ratio 2,34 for oak on oak; sigma from its last digit, 0.01 of 2.34",
    ),  # fmt: skip
]

# The sliding (kinetic) coefficient, from the memoir's remarks after the table of art. 44.
# art. 45 (printed p. 45, scan 60): between 188 and 1788 livres per square foot the friction
# "se trouve constamment un peu plus du neuvieme de la pression", and "l'on pourra prendre
# 9 1/2 a 1" for the ratio. 2474 livres over 3 square feet is 825 per square foot. The printed
# bounds 1/9.5 and "a little more than 1/9" give 0.105 to 0.114: a rectangular spread of
# half-width 0.006, sigma = 0.006 / sqrt 3. art. 46 (printed p. 46, scan 61), first experiment:
# 74 livres sliding at 13 livres, 25 per square foot.
KINETIC_MU_K = 0.108
_KINETIC = [
    measured(
        "sliding, oak on oak, 188 to 1788 livres per square foot (art. 45, second remark)",
        f"{KINETIC_MU_K}", f"{0.006 / 3 ** 0.5:.3g}", DIMENSIONLESS, COULOMB_1785,
        note="a little more than 1/9, and 9 1/2 to 1 printed; rectangular, half-width 0.006",
    ),  # fmt: skip
    measured(
        "sliding, oak on oak, 25 livres per square foot (art. 46, first experiment: 13 of 74)",
        f"{13 / 74:.6g}", f"{(13 / 74) * math.sqrt((1 / 13) ** 2 + (1 / 74) ** 2):.3g}",
        DIMENSIONLESS, COULOMB_1785,
        note="the same ratio as art. 45's third remark, 5,7 to 1, at the lower pressure",
    ),  # fmt: skip
]

COULOMB_REPOSE = Dataset(
    "coulomb_repose",
    "Coulomb's oak on oak, dry: the force that starts the sled after rest, 1785",
    COULOMB_1785,
    _MEASUREMENTS + _KINETIC,
    note="Art. 10 prints the same ratios as the forces above: 2.46, 2.16 and 2.21 (the "
    "first three sleds' loads over their limits). Coulomb's own statement (art. 19): the "
    "friction grows for some seconds and reaches its limit within one or two minutes; "
    "the other woods (fir, elm, art. 14, art. 49, fir on oak) are not in this dataset.",
)
