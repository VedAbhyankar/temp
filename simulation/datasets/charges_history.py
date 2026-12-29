"""The first measurements of charges, as printed: Geiger and Marsden's Table II of 1913 and
Millikan's drop No. 6 of 1913 (docs/guides/data.md).

Geiger and Marsden print their counts without an uncertainty. Each is held as a statement, and
the ratio N sin^4(phi/2) is computed in code from the count and the printed 1/sin^4(phi/2).
Millikan's drop is held as his Table IV prints it, each figure a plain number in the unit
its note names (seconds, cm, poise, mm), converted in the preset's code; the four constants he bounds (the viscosity
of air, the plates' distance, the voltmeter, the cross-hairs) carry his stated maxima, read as
rectangular distributions (A0.40).
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured, stated

GEIGER_MARSDEN_1913 = Source(
    "H. Geiger and E. Marsden, 'The laws of deflexion of alpha particles through large angles', "
    "Philosophical Magazine (6) 25, 604-623 (1913)",
    where="p. 610, Table II, 'Variation of scattering with angle (collected results)': columns "
    "I to VI, silver and gold, two series; p. 609 the foils, 0.45 and 0.3 cm of air in the first "
    "series, 0.45 and 0.1 cm in the second; p. 622 the Ra C alpha particle's speed, "
    "2.06 x 10^9 cm/s. Read from the transcription at chemteam.info (2026-10-07), the page "
    "numbers as it prints them; the scan is unread (docs/project/sources/TO_READ.md)",
    url="https://www.chemteam.info/Chem-History/GeigerMarsden-1913/GeigerMarsden-1913.html",
)
MILLIKAN_1913 = Source(
    "R. A. Millikan, 'On the elementary electrical charge and the Avogadro constant', Physical "
    "Review (2) 2, 109-143 (1913)",
    where="p. 124, Table IV, drop No. 6: the times of fall and rise, the charges, the plates, "
    "volts, temperature, pressure, oil density, air viscosity, radius, l/a, the speed of fall "
    "and e1; p. 114, Table I, the viscosity of air at 23 C, 'less than 1 part in 1,000'; p. 139, "
    "A = .874; p. 140, the four maxima of 0.1 per cent. Read from the OCR of the Internet "
    "Archive scan sim_physical-review_1913-08_2_2 (2026-10-08), each figure checked against "
    "the sense of its row",
    url="https://archive.org/details/sim_physical-review_1913-08_2_2",
)

GOLD_ANGLES = ("150", "135", "120", "105", "75", "60", "45", "37.5", "30", "22.5", "15")
GOLD_COUNTS = ("33.1", "43.0", "51.9", "69.5", "211", "477", "1435", "3300", "7800", "27300",
               "132000")  # fmt: skip
GOLD_RATIOS = ("28.8", "31.2", "29.0", "27.5", "29.1", "29.8", "30.8", "35.3", "35.0", "39.6",
               "38.4")  # fmt: skip
SILVER_COUNTS = ("22.2", "27.4", "33.0", "47.3", "136", "320", "989", "1760", "5260", "20300",
                 "105400")  # fmt: skip
INVERSE_SIN4 = ("1.15", "1.38", "1.79", "2.53", "7.25", "16.0", "46.6", "93.7", "223", "690",
                "3445")  # fmt: skip
# The second series, at the smaller angles, a narrower beam (Table II, lower half)
GOLD_SMALL_ANGLES = ("30", "22.5", "15", "10", "7.5", "5")
GOLD_SMALL_COUNTS = ("3.1", "8.4", "48.2", "200", "607", "3320")

GEIGER_MARSDEN = Dataset(
    "GEIGER_MARSDEN",
    "Geiger and Marsden's alpha particles scattered by gold and silver, counted by angle",
    GEIGER_MARSDEN_1913,
    [
        *(stated(f"Gold, scintillations at {a} degrees", n, DIMENSIONLESS, GEIGER_MARSDEN_1913,
                 note="first series, corrected counts, as printed")
          for a, n in zip(GOLD_ANGLES, GOLD_COUNTS)),
        *(stated(f"Gold, N sin^4(phi/2) at {a} degrees", r, DIMENSIONLESS, GEIGER_MARSDEN_1913,
                 note="column VI, as printed")
          for a, r in zip(GOLD_ANGLES, GOLD_RATIOS)),
        *(stated(f"Silver, scintillations at {a} degrees", n, DIMENSIONLESS,
                 GEIGER_MARSDEN_1913, note="first series, corrected counts, as printed")
          for a, n in zip(GOLD_ANGLES, SILVER_COUNTS)),
        *(stated(f"Gold, second series, scintillations at {a} degrees", n, DIMENSIONLESS,
                 GEIGER_MARSDEN_1913, note="second series, as printed")
          for a, n in zip(GOLD_SMALL_ANGLES, GOLD_SMALL_COUNTS)),
        stated("Ra C alpha particle's speed", "2.06e9", DIMENSIONLESS,
               GEIGER_MARSDEN_1913, note="cm/s, p. 622"),
    ],  # fmt: skip
    note="No uncertainty is printed. The paper calls the deviations of N sin^4(phi/2) from a "
    "constant 'somewhat systematic, the ratio increasing with decreasing angle' (p. 610).",
)

# Table IV column 1, the eighteen times of fall the OCR reads whole; the row beside "Means"
# (11.880) is left out, since the OCR does not show whether it is a reading
MILLIKAN_DROP_TIMES_OF_FALL = ("11.848", "11.890", "11.904", "11.906", "11.838", "11.816",
                               "11.904", "11.882", "11.870", "11.952", "11.860", "11.846",
                               "11.910", "11.918", "11.870", "11.888", "11.894", "11.878")  # fmt: skip
# (time of rise in seconds, units of charge n), Table IV columns 4 and 9, rows read whole
MILLIKAN_DROP_RISES = (("80.708", 18), ("22.366", 24), ("34.748", 21), ("140.565", 17))

MILLIKAN_DROP = Dataset(
    "MILLIKAN_DROP",
    "Millikan's drop No. 6: its fall and rise times as its charge changed, and his constants",
    MILLIKAN_1913,
    [
        *(stated(f"Drop 6, time of fall {n + 1}", t, DIMENSIONLESS, MILLIKAN_1913,
                 note="seconds, Table IV column 1") for n, t in
          enumerate(MILLIKAN_DROP_TIMES_OF_FALL)),
        *(stated(f"Drop 6, time of rise carrying {n} e", t, DIMENSIONLESS, MILLIKAN_1913,
                 note="seconds, Hipp chronoscope, Table IV column 4") for t, n in
          MILLIKAN_DROP_RISES),
        stated("Drop 6, speed of fall", "0.08584", DIMENSIONLESS, MILLIKAN_1913,
               note="cm/s, below Table IV"),
        stated("Drop 6, radius", "0.000276", DIMENSIONLESS, MILLIKAN_1913, note="cm"),
        stated("Drop 6, l/a", "0.034", DIMENSIONLESS, MILLIKAN_1913),
        stated("Drop 6, oil density", "0.9199", DIMENSIONLESS, MILLIKAN_1913,
               note="g/cm^3"),
        stated("Drop 6, temperature", "22.82", DIMENSIONLESS, MILLIKAN_1913, note="degrees C"),
        stated("Drop 6, pressure", "75.62", DIMENSIONLESS, MILLIKAN_1913, note="cm of mercury"),
        stated("Drop 6, initial volts", "5088.8", DIMENSIONLESS, MILLIKAN_1913),
        stated("Drop 6, e1", "4.991e-10", DIMENSIONLESS, MILLIKAN_1913,
               note="esu, before the correction to Stokes's law"),
        measured("Viscosity of air at 23 C", "0.0001824", "0.0000001824",
                 DIMENSIONLESS, MILLIKAN_1913, kind="maximum",
                 note="poise; 'less than 1 part in 1,000', p. 114"),
        measured("Distance between the plates", "16.00", "0.01", DIMENSIONLESS,
                 MILLIKAN_1913, kind="maximum", note="mm, p. 140"),
        measured("Distance of fall between the cross-hairs", "10.21", "0.01021",
                 DIMENSIONLESS, MILLIKAN_1913, kind="maximum",
                 note="mm, Table IV; 'one part in a thousand', p. 140"),
        stated("Cunningham's constant A", "0.874", DIMENSIONLESS, MILLIKAN_1913,
               note="p. 139, from the slope b = .0006254"),
    ],  # fmt: skip
    note="Millikan combines four maxima of 0.1 per cent in quadrature into his +- .009 x 10^-10 "
    "esu, 2 parts in 1000 (p. 140), and calls it an estimated limit of uncertainty (p. 143). "
    "ELECTRON reads the printed .009 as a maximum under A0.40, sigma = .009/sqrt(3) = 0.0052 x "
    "10^-10 esu; the four maxima unrounded give 0.0055.",
)

COULOMB_1785 = Source(
    "C.-A. Coulomb, 'Premier mémoire sur l'électricité et le magnétisme', Mémoires de "
    "l'Académie Royale des Sciences, année 1785 (Paris, 1788), pp. 569-577",
    where="p. 573: 360 degrees of twist at a lever of 4 pouces takes 1/340 grain; pp. 573-574: "
    "'36d = 1/3400 de grain'; p. 575: the balls closed by one degree in three minutes at 30 "
    "degrees under 50 of twist, the three trials taking two minutes. Read from the scan "
    "(Internet Archive histoiredelacad85hist), as docs/book/dossiers/17.md records",
    url="https://archive.org/details/histoiredelacad85hist/page/n766/mode/1up",
)
MARTINEZ_2006 = Source(
    "A. A. Martínez, 'Replication of Coulomb's torsion balance experiment', Archive for "
    "History of Exact Sciences 60, 517-563 (2006)",
    where="p. 535, the Paris grain, 0.053115 g; p. 519, n. 8, the pouce, 2.7069 cm; as "
    "docs/book/dossiers/17.md records",
    url="https://doi.org/10.1007/s00407-006-0113-9",
)

COULOMB_BALANCE = Dataset(
    "COULOMB_BALANCE",
    "Coulomb's balance: the force a degree of twist measures, and the units he gave it in",
    COULOMB_1785,
    [
        stated("Lever of the calibration", "4", DIMENSIONLESS, COULOMB_1785, note="pouces"),
        stated("Force for 36 degrees of twist at the lever", "0.000294117647", DIMENSIONLESS,
               COULOMB_1785, note="grain weight: 1/3400, printed as a fraction; 0.000294117647 "
               "is 1/3400 to twelve figures"),
        stated("The Paris grain", "0.053115", DIMENSIONLESS, MARTINEZ_2006, note="grams"),
        stated("The pouce", "2.7069", DIMENSIONLESS, MARTINEZ_2006, note="centimetres"),
        stated("Time the three trials took", "2", DIMENSIONLESS, COULOMB_1785, note="minutes"),
    ],  # fmt: skip
    note="The lever of the calibration is read as the needle's arm to the ball's centre; the "
    "memoir states the force at that lever, and the book's chapter 17 reads it so.",
)
