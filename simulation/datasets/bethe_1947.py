"""The figures of Bethe's 1947 paper on the electromagnetic shift of the 2S level (docs/guides/data.md).

Bethe, H. A. (1947), 'The Electromagnetic Shift of Energy Levels', Phys. Rev. 72, 339 (received 27 June 1947, the
issue of 15 August 1947). Read on 2026-10-19 from the scanned PDF at https://www.physics.umd.edu/grt/taj/624c/Bethe1947.pdf:
the scanned pages carry an OCR text layer, which was read in full. The paper prints each figure with no uncertainty, so
each is `stated`: a historical statement, set beside a prediction with no verdict (A0.40). The figures are the paper's
as printed; a figure the text layer could not show with certainty is noted as such.

Lamb and Retherford's shift is the one Bethe quotes (his introduction: "about 1000 megacycles", 0.033 cm^-1). Their own
paper, Phys. Rev. 72, 241 (1947), is not read here; its DOI is the one docs/notes/tier_notes/tier16b.md checked against Crossref.
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, stated

DIMENSIONLESS = Dimension()
FREQUENCY = Dimension(time=-1)

BETHE_1947_SOURCE = Source(
    "H. A. Bethe, 'The Electromagnetic Shift of Energy Levels', Phys. Rev. 72, 339 (1947)",
    where="the paper's text, read from the scanned PDF's OCR layer on 2026-10-19: introduction (p. 339), eqs. (1) to (6), "
    "eq. (11) and eq. (12) (p. 340), the closing paragraph (p. 341)",
    url="https://www.physics.umd.edu/grt/taj/624c/Bethe1947.pdf",
)
LAMB_RETHERFORD_AS_BETHE_QUOTES = Source(
    "W. E. Lamb and R. C. Retherford, Phys. Rev. 72, 241 (1947), as quoted by Bethe (1947), introduction",
    where="the observed shift, as Bethe prints it; the paper itself is not read",
    url="https://doi.org/10.1103/PhysRev.72.241",
)


BETHE_1947 = Dataset(
    "BETHE_1947",
    "Bethe's 1947 estimate of the 2S Lamb shift and the figures his paper prints",
    BETHE_1947_SOURCE,
    [
        stated("the 2S average excitation energy <E_n - E_m>, in Ry", "17.8", DIMENSIONLESS, BETHE_1947_SOURCE,
               note="eq. (12) text: 'computed numerically and found to be 17.8 Ry'"),
        stated("the 2S logarithm ln(K / <E>), with K = m c^2", "7.63", DIMENSIONLESS, BETHE_1947_SOURCE,
               note="printed 7.63; recomputed from 17.8 Ry it is 7.65 (a 0.02 difference, see tier17b.md)"),
        stated("the prefactor of eq. (12)", "136000000", FREQUENCY, BETHE_1947_SOURCE,
               note="printed as 136 megacycles"),
        stated("the 2S shift, Bethe's eq. (12)", "1040000000", FREQUENCY, BETHE_1947_SOURCE,
               note="printed as 1040 megacycles, the 'excellent agreement' with the observed shift"),
        stated("the 2P logarithm, as printed", "0.04", DIMENSIONLESS, BETHE_1947_SOURCE,
               note="printed as about 0.04 in magnitude; its sign is not read from the text layer"),
        stated("the observed 2S-2P shift, as Bethe quotes it", "1000000000", FREQUENCY, LAMB_RETHERFORD_AS_BETHE_QUOTES,
               note="'about 1000 megacycles'; the same quantity printed as 0.033 cm^-1"),
    ],
    note="Read by tests/test_tier17b_bethe.py; the estimate is physics/fields/qed/bethe.py.",
)
