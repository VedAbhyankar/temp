"""Coefficients of friction as their sources print them, from Amontons to the speed skate.

Friction belongs to a pair of surfaces in a condition, dry or greased, at rest or sliding. The
handbook, Amontons, Leonardo and the skate print no uncertainty, so each of those coefficients is
a statement and decides nothing alone in sigma (A0.40); Pitenis, Dowson and Sawyer's rebuilt
Leonardo apparatus prints a standard deviation for each, and decides. A scene that uses one
takes its value, and the Surfaces panel names its source. Figures the register of Tier 8's plan holds as unverified (Leonardo's quarter,
Coulomb's woods after long repose, Morin's oak) stay out until traced to a page of the
printed source (DATA.md). Derivation and history: docs/notes/tier_notes/tier8.md, "The data".
"""

from mathematics.core.quantity import DIMENSIONLESS, decimal
from simulation.epistemic.data import Dataset, Measurement, Source, measured, stated

AMONTONS_1699 = Source(
    "G. Amontons, 'De la resistance causee dans les machines', read to the Academie Royale "
    "des Sciences in December 1699; printed in Histoire de l'Academie Royale des Sciences, "
    "annee 1699, avec les Memoires (Paris, 1702); read through I. M. Hutchings, 'A note on "
    "Guillaume Amontons and the laws of friction', Proc. IMechE Part J: J. Engineering "
    "Tribology (2021)",
    where="the memoir's statement that friction is about one third of the load, the same "
    "for iron, copper, lead and wood, each greased, and independent of the area of contact",
    url="https://doi.org/10.1177/13506501211039385",
)

HANDBOOK_STEEL = Source(
    "R. L. Weber, K. V. Manning and M. W. White, College Physics, 4th ed. "
    "(McGraw-Hill), table of coefficients of friction, as compiled in G. Elert (ed.), The Physics "
    "Factbook, 'Coefficients of Friction for Steel'",
    where="mild steel on mild steel, dry: static 0.74, sliding 0.57",
)

DE_KONING_1992 = Source(
    "J. J. de Koning, G. de Groot and G. J. van Ingen Schenau, 'Ice friction during speed "
    "skating', Journal of Biomechanics 25(6), 565-571 (1992)",
    where="abstract: the mean coefficient measured with instrumented skates, 0.0046 on the "
    "straights and 0.0059 in the curves",
)

HUTCHINGS_2016 = Source(
    "I. M. Hutchings, 'Leonardo da Vinci's studies of friction', Wear 360-361, 51-66 (2016); "
    "author's manuscript of 04/05/2016, CC-BY-NC-ND",
    where="section 4 (p. 8 of the manuscript): Forster II 124v, c. 1497, a block marked '4' "
    "dragged by a string marked '1', 'for every sliding weight the quarter part of its gravity "
    "is that which gives effort to its movement'; at least 16 statements or uses of one quarter "
    "between 1500 and 1515 (footnote 7); section 6 (pp. 23-24): the coefficients of wood from "
    "later sources",
    url="https://www.ifm.eng.cam.ac.uk/uploads/Hutchings_Leonardo_Friction_2016_v2.pdf",
)

PITENIS_2014 = Source(
    "A. A. Pitenis, D. Dowson and W. G. Sawyer, 'Leonardo da Vinci's friction experiments: an "
    "old story acknowledged and repeated', Tribology Letters 56(3), 509-515 (2014); accepted "
    "manuscript, White Rose eprint 112962",
    where="section 3, Results: each figure the mean of the last ten breakloose readings, the "
    "+- their standard deviation (Figs. 2 to 4); 3.3, Load: the slope of hanging mass over "
    "block mass with the load doubled. A wooden block on a curly maple table, pulled by a "
    "rope over a pulley to a hanger, ebony masses added until it slipped",
    url="https://doi.org/10.1007/s11249-014-0428-7",
)

PITENIS_ROWS = (  # the last two: slopes of hanging mass over block mass, kind of +- not printed
    ("Padauk on maple, sanded and cleaned, flat (about 420 cm2)", "0.72", "0.04"),
    ("Padauk on maple, sanded and cleaned, on end (about 150 cm2)", "0.68", "0.04"),
    ("Padauk on maple, clean, as machined", "0.43", "0.03"),
    ("Padauk on maple, sanded, olive sawdust between", "0.35", "0.03"),
    ("Bubinga on maple, rough and sullied by hand, on end", "0.25", "0.03"),
    ("Bubinga on maple, rough and sullied, flat, slope with the load doubled", "0.28", "0.01"),
    ("Bubinga on maple, rough and sullied, on end, slope with the load doubled", "0.26", "0.01"),
)


def _pitenis_rows():
    """Pitenis, Dowson and Sawyer's static coefficients on Leonardo's apparatus rebuilt. The
    first five +- are the standard deviation of the last ten readings, the spread of one
    breakloose reading about the mean; the mean's own standard error is smaller by sqrt 10. A
    coefficient belongs to an interface whose single readings scatter, so the spread is the
    sigma kept. The last two are slopes through zero of hanging mass over block mass (Fig. 4b),
    their +- printed without its kind, taken here as a standard uncertainty."""
    notes = ["sigma: the standard deviation of ten readings, as printed"] * 5 + [
        "sigma: the slope's +- as printed, its kind not stated, taken as standard"
    ] * 2
    return [
        measured(label, value, spread, DIMENSIONLESS, PITENIS_2014, note=note)
        for (label, value, spread), note in zip(PITENIS_ROWS, notes)
    ]


SATHRE_GORMAN = Source(
    "R. Sathre and T. Gorman, maple wood bearings on steel shafts, as cited by Hutchings (2016), "
    "section 6, p. 23, his reference [58] (the paper itself not read)",
    where="static friction close to 0.4 dry; with pork tallow between 0.18 and 0.24",
)


def _one_quarter():
    """Leonardo's quarter, as a statement: the figure '1' by the string of a block marked '4'."""
    return Measurement(
        "Leonardo c. 1497-1515, sliding friction over weight",
        decimal("1", DIMENSIONLESS) / decimal("4", DIMENSIONLESS),
        None,
        HUTCHINGS_2016,
        "Written in words and as the numbers 4 and 1 of Forster II 124v; no material, "
        "condition or uncertainty given; read through Hutchings's translation, the codices "
        "themselves not read.",
        "unknown",
    )


def _one_third():
    """Amontons's 'about one third', as a statement: the fraction he gives, in words."""
    third = decimal("1", DIMENSIONLESS) / decimal("3", DIMENSIONLESS)
    return Measurement(
        "Amontons 1699, greased metals and wood, friction over load",
        third,
        None,
        AMONTONS_1699,
        "Printed in words, 'about one third'; greased surfaces.",
        "unknown",
    )


FRICTION = Dataset(
    "FRICTION",
    "Coefficients of friction, from Amontons to the speed skate",
    AMONTONS_1699,
    [
        _one_quarter(),
        _one_third(),
        stated("Mild steel on mild steel, dry, static", "0.74", DIMENSIONLESS, HANDBOOK_STEEL),
        stated("Mild steel on mild steel, dry, sliding", "0.57", DIMENSIONLESS, HANDBOOK_STEEL),
        stated("Speed skate on ice, straights", "0.0046", DIMENSIONLESS, DE_KONING_1992),
        stated("Speed skate on ice, curves", "0.0059", DIMENSIONLESS, DE_KONING_1992),
        *_pitenis_rows(),
        measured(
            "Maple on steel, greased with pork tallow, static",
            "0.21",
            "0.03",
            DIMENSIONLESS,
            SATHRE_GORMAN,
            kind="maximum",
            note="The printed span 0.18 to 0.24 read as a bound a = 0.03 about its middle, "
            "sigma = 0.017 (DATA.md, maximum).",
        ),
    ],
    note="Only Pitenis and others' rows carry a sigma; a comparison with any other is undecided. "
    "Repeated measurements on one interface scatter (G. Albertini, S. Karrer, M. D. Grigoriu "
    "and D. S. Kammer, 'Stochastic properties of static friction', J. Mech. Phys. Solids "
    "(2021), arXiv 2005.06113), so a coefficient's spread belongs to the interface, and half a "
    "unit of a table's last digit would claim far too little.",
)
