"""The sizes and masses a regulation basketball and tennis ball may have, and the drag of a sphere.

Allen and Allen (the BOUNCES dataset) name no mass and no size for their basketball or their
tennis ball. Air drag on a ball dropped 2.05 m depends on both: the drag force over the weight
goes as the ball's cross-section over its mass. The rules of each sport bound them, and the
largest size with the smallest mass gives the greatest drag, so those are the figures kept:

- FIBA's size 7 basketball, used in all men's competitions: a circumference of 750 to 770 mm
  and a mass of 580 to 620 g (Official Basketball Rules 2026, Equipment, Table 1);
- the International Tennis Federation's ball: a mass of 56.0 to 59.4 g in every type, and a size
  of 6.54 to 6.86 cm in types 1 and 2 and 7.00 to 7.30 cm in type 3 (Rules of Tennis, 2026,
  Appendix I). The largest, type 3's, is kept, as the paper does not say which type it used.

That the balls Allen and Allen dropped were regulation balls is an assumption of the
drag's bound; their paper says it of neither ball. In the same table a size 6 ball (730 mm,
510 g) has a cross-section over its mass 2.2 percent greater than size 7's, a size 5 ball 3.1
percent, and a lightweight size 5 ball 33 percent, which the bound does not hold. The figures are limits a rulebook sets, with no uncertainty: they
enter as statements, in the units printed, converted in code.

The sphere's drag coefficient as a function of the Reynolds number is the correlation of
F. A. Morrison (2013), a fit to the data Schlichting (1955) plots; the formula is in
`simulation.presets.evidence.sphere_drag_coefficient`, with this source. It is a smooth
sphere's: the seams and grooves of a basketball and the felt of a tennis ball are not in it,
and the data on their drag are not read (docs/project/sources/TO_READ.md).
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal
from mathematics.core.units_dynamics import KILOGRAM
from simulation.epistemic.data import Dataset, Measurement, Source, stated

FIBA_2026 = Source(
    "FIBA, Official Basketball Rules 2026: Basketball Equipment, approved by the FIBA Central "
    "Board, Berlin, 23 April 2026, valid from 1 October 2026",
    where="2.4, Table 1, 'Basketball circumference and weight tolerances': size 7, "
    "'Circumference 750 - 770 mm', 'Weight 580 - 620 g'; 2.4 also gives the bounce test, from "
    "'approximately 1,800 mm' to 'between 1,035 and 1,085 mm'",
    url="https://assets.fiba.basketball/image/upload/documents-corporate-fiba-official-rules-"
    "2026-equipment-v1-0.pdf",
)

ITF_2026 = Source(
    "International Tennis Federation, Rules of Tennis 2026, Appendix I, 'The Ball'",
    where="the table of ball types: 'MASS (WEIGHT) 56.0-59.4 grams' for types 1, 2, 3 and high "
    "altitude; 'SIZE 6.54-6.86 cm' for types 1, 2 and high altitude, '7.00-7.30 cm' for type 3",
    url="https://www.itftennis.com/media/7221/2026-rules-of-tennis-english.pdf",
)

MORRISON_2013 = Source(
    "F. A. Morrison, 'Data Correlation for Drag Coefficient for Sphere', Department of Chemical "
    "Engineering, Michigan Technological University, 10 November 2016 (the correlation of his "
    "An Introduction to Fluid Mechanics, Cambridge University Press, 2013, Figure 8.13, p. 625, "
    "fitted to the data of H. Schlichting, Boundary Layer Theory, 1955)",
    where="equation (1), the sphere's drag coefficient C_D as a function of Re; 'we do not "
    "recommend using equation 1 for Reynolds numbers larger than 10^6'",
    url="https://pages.mtu.edu/~fmorriso/DataCorrelationForSphereDrag2016.pdf",
)

MILLIMETRE = decimal("0.001", METRE)
CENTIMETRE = decimal("0.01", METRE)
GRAM = decimal("0.001", KILOGRAM)


def _figure(label, text, unit, source, note):
    """A rule's limit as printed, in its unit, as a statement in SI."""
    reading = stated(label, text, DIMENSIONLESS, source, note)
    return Measurement(label, reading.value * unit, None, source, note, "unknown")


BASKETBALL_CIRCUMFERENCE = "FIBA size 7 basketball, the greatest circumference"
BASKETBALL_MASS = "FIBA size 7 basketball, the least mass"
TENNIS_DIAMETER = "ITF tennis ball, the greatest size (type 3)"
TENNIS_MASS = "ITF tennis ball, the least mass"

BALL_LIMITS = Dataset(
    "BALL_LIMITS",
    "The largest, lightest regulation basketball and tennis ball",
    FIBA_2026,
    [
        _figure(BASKETBALL_CIRCUMFERENCE, "770", MILLIMETRE, FIBA_2026, "Printed 750 - 770 mm."),
        _figure(BASKETBALL_MASS, "580", GRAM, FIBA_2026, "Printed 580 - 620 g."),
        _figure(
            TENNIS_DIAMETER,
            "7.30",
            CENTIMETRE,
            ITF_2026,
            "Printed 7.00-7.30 cm for type 3; types 1 and 2 print 6.54-6.86 cm. The rules call "
            "it the ball's size, the diameter.",
        ),
        _figure(TENNIS_MASS, "56.0", GRAM, ITF_2026, "Printed 56.0-59.4 grams for every type."),
    ],
    note="Limits a rulebook sets, the extremes that bound a ball's drag; whether Allen and "
    "Allen's balls were regulation is an assumption of the comparison.",
)
