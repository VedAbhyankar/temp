"""Bodies dropped down a shaft or a tower, deflected east: Reich at Freiberg and Hall at Harvard.

Ferdinand Reich dropped balls down a 158.5 m shaft near Freiberg in 1831 and 1832, and Edwin
Hall dropped balls 23 m at Harvard in 1902 and 1903. Neither primary text has been read: the
figures below come from secondary summaries (search results quoting two encyclopaedias and a
table in a 2017 article), which disagree with one another. Each figure is held as a statement
with no uncertainty, and the note says which summaries differ. Docs: docs/sources/TO_READ.md,
D10.24.
"""

from engine.tier0_kinematics_scalar.quantity import METRE
from simulation.data import Dataset, Source, stated

REICH_1832 = Source(
    "F. Reich, 'Fallversuche ueber die Umdrehung der Erde', Freiberg (1832), the drops in the "
    "Drei-Brueder shaft near Freiberg; NOT READ: the figures are those of secondary summaries "
    "(English and German Wikipedia articles on Reich and on the falling experiments, and a "
    "table in C. R. Physique 18, 520-525 (2017), as quoted by web search results)",
    where="depth 158.5 m and 106 drops in every summary; the mean eastward deflection is "
    "28.4 mm in one article and the 2017 table (28.4 +- 0.4 mm), 28.3 mm in another summary, "
    "27.5 mm and 27.4 mm in two more; the southward deflection 4.4 mm in one article",
    url="https://de.wikipedia.org/wiki/Fallexperimente_zum_Nachweis_der_Erdrotation",
)
HALL_1903 = Source(
    "E. H. Hall, 'Do falling bodies move south?', Physical Review 17, 179-190 (1903), Part I "
    "(historical), Part II in the October issue; 'Experiments on the deviations of falling "
    "bodies', Proc. Am. Acad. Arts Sci. 39, 339-349 (1904); NOT READ: the figures are those "
    "of secondary summaries as quoted by web search results",
    where="23 m and 948 falls (946 in the 2017 table), the mean eastward deflection 1.5 mm "
    "(1.49 +- 0.05 mm in the 2017 table) against a predicted 1.8 mm (1.78 mm in the table)",
    url="https://www.jstor.org/stable/20021898",
)

EASTWARD_FALL = Dataset(
    "EASTWARD_FALL",
    "Reich's and Hall's falls: the depths and the eastward deflections their summaries print",
    REICH_1832,
    [
        stated("Reich's shaft, depth", "158.5", METRE, REICH_1832,
               note="An input, precision as printed in every summary read."),
        stated("Reich's mean eastward deflection", "0.0284", METRE, REICH_1832,
               note="Printed as 28.4 mm (2.84 cm); other summaries print 28.3, 27.5 and 27.4 mm. "
               "The 2017 table adds +- 0.4 mm and its authors say that error is probably ten "
               "times too small, so no uncertainty is entered."),
        stated("Reich's mean southward deflection", "0.0044", METRE, REICH_1832,
               note="Printed as 0.44 cm in one article; a southward drift the theory leaves "
               "unexplained at first order."),
        stated("Hall's tower, height", "23", METRE, HALL_1903,
               note="An input, precision as printed."),
        stated("Hall's mean eastward deflection", "0.0015", METRE, HALL_1903,
               note="Printed as 1.5 mm; 1.49 +- 0.05 mm in the 2017 table, whose predicted "
               "value is 1.78 mm."),
    ],
    note="No primary text was read (D10.24); the summaries disagree by 3% on Reich's mean and "
    "the figures are statements, which every comparison leaves undecided.",
)
