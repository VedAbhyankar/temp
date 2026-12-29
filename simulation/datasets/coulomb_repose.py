"""Coulomb's oak on oak, 1785: the force that starts a sled after rest, dry, along the grain.

Coulomb's printed forces are in livres (the poids de marc). A coefficient is a ratio of two
forces in the same unit, so the unit cancels: mu = F / N for each start. Each printed force
carries one livre, its last digit, so sigma(mu) = mu sqrt((1/F)^2 + (1/N)^2) in units of mu. The
three one-minute limits (0.405, 0.465, 0.451) differ by more than their sigma: the spread is
either a load effect the single-timescale law leaves out (Coulomb: the limit is
proportional to the pressure, art. 19, but large surfaces under small pressures vary,
p. 11), or an error of reading the sled that the printed figures do not
show. Derivation: docs/notes/tier_notes/tier8.md, "Coulomb's repose".
"""

import math

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

COULOMB_1785 = Source(
    "C.-A. Coulomb, 'Theorie des machines simples, en ayant egard au frottement de leurs "
    "parties, et a la roideur des cordages', Memoires de mathematique et de physique presentes "
    "a l'Academie royale des sciences 10 (1785), 161-332 (prize of 1781)",
    where="arts. 9 and 10, printed pp. 8 and 9 (archive.org scan pages 25 and 26); art. 19, "
    "printed p. 16 (scan 33); art. 43's table and art. 44, printed pp. 44 to 46 (scans 59 to "
    "61); read from the page images, with the OCR set aside",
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

# The sliding (kinetic) coefficient, oak on oak, from art. 43's table and art. 44's remarks, read
# from the page images. The table (printed p. 44, scan 59) gives pressure over friction per square
# foot: 25 livres 5,7; 188 livres 9,4; 291 livres 9,5; 825 livres 9,4 (2474 livres on 3 square
# feet, the repose sled's load); 1788 livres 9,2. Art. 44, second remark (printed p. 45, scan 60):
# from 188 to 1788 livres per square foot the friction "se trouve constamment un peu plus du
# neuvieme de la pression", and "l'on pourra prendre 9 1/2 a 1". The bounds 1/9.5 and "a little
# more than 1/9" give 0.105 to 0.114: a rectangular spread of half-width 0.006, sigma = 0.006 /
# sqrt 3. Art. 44, third remark (printed pp. 45 and 46, scans 60 and 61): the 74-livre sled slid
# at 13 livres where 1/9.5 gives about 8; Coulomb assigns the 5 livres to a cohesion or a down on
# the surfaces, independent of the pressure, 1 2/3 livres per square foot. So 13/74 is mu_k plus a
# term in the area; in his reading mu_k = 0.108 holds for all three sleds.
KINETIC_MU_K = 0.108
_KINETIC = [
    measured(
        "sliding, oak on oak, 188 to 1788 livres per square foot (art. 44, second remark)",
        f"{KINETIC_MU_K}", f"{0.006 / 3 ** 0.5:.3g}", DIMENSIONLESS, COULOMB_1785,
        note="a little more than 1/9, and 9 1/2 to 1 printed; rectangular, half-width 0.006",
    ),  # fmt: skip
    measured(
        "sliding, oak on oak, 25 livres per square foot (art. 44, third remark: 13 of 74)",
        f"{13 / 74:.6g}", f"{(13 / 74) * math.sqrt((1 / 13) ** 2 + (1 / 74) ** 2):.3g}",
        DIMENSIONLESS, COULOMB_1785,
        note="5,7 to 1 printed; Coulomb puts 5 of the 13 livres in a cohesion set by the area",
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
