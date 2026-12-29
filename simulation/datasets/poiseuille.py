"""Hagen (1839) and Poiseuille (1846): the flow of water through fine tubes, its rate against the pressure and the
radius. Tier 13a.3 sets the channel's steady profile beside this law.

No figure of either source is in this record. On 2026-10-19 the sources were searched and the two primary texts
were requested: Hagen's paper in Poggendorff's Annalen (Wikisource, a 404) and Sutera and Skalak's review (JSTOR, an
error page). Neither table was read, so no measured flow rate, pressure or radius is held, and no figure is estimated.
The gap is in docs/project/sources/TO_READ.md, to be read from the printed page; the citations below are the bibliographic
forms as they are cited in the secondary literature, and their page numbers are to be checked against the originals.
"""

from simulation.epistemic.data import Dataset, Source

HAGEN_1839 = Source(
    "G. H. L. Hagen, Über die Bewegung des Wassers in engen cylindrischen Röhren, Poggendorffs Annalen der Physik "
    "und Chemie 46, 423-442 (1839)",
    where="the tables of experiments on water in brass tubes (NOT READ: the page was requested on 2026-10-19 and "
    "returned a 404 from Wikisource)",
    url="https://en.wikisource.org/wiki/Poggendorff%27s_Annalen_der_Physik_und_Chemie/Band_46/Heft_4",
)

POISEUILLE_1846 = Source(
    "J. L. M. Poiseuille, Recherches expérimentales sur le mouvement des liquides dans les tubes de très-petits "
    "diamètres, Mémoires présentés par divers savants à l'Académie des sciences 9, 433-543 (1846)",
    where="the tables of flow against pressure and radius (NOT READ; no primary text reached on 2026-10-19)",
    url="",
)

SUTERA_SKALAK_1993 = Source(
    "S. P. Sutera and R. Skalak, The history of Poiseuille's law, Annual Review of Fluid Mechanics 25, 1-20 (1993), "
    "doi:10.1146/annurev.fl.25.010193.000245",
    where="the secondary history of both experiments (the citation confirmed by search; the text not reached)",
    url="https://doi.org/10.1146/annurev.fl.25.010193.000245",
)

POISEUILLE_HAGEN = Dataset(
    "POISEUILLE_HAGEN",
    "Hagen (1839) and Poiseuille (1846): the flow of water through fine tubes, its rate against pressure and radius",
    HAGEN_1839,
    [],
    note="No figure held. The tables of both primary sources were not read on 2026-10-19 (docs/project/sources/TO_READ.md). "
    "The pipe law Q = pi a^4 dp / (8 mu L) is the closed form both experiments are read against; it is a model, and its "
    "comparison with the tables is undecided until they are read. The channel's law, Q = G H^3 / (12 nu) per unit depth, is the "
    "two-dimensional analogue and is not one of these tables. Sutera and Skalak (1993) is the secondary history, "
    "held as a citation only, with no figure.",
)
