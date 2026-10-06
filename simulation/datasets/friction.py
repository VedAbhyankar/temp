"""Coefficients of friction as their sources print them, from Amontons to the speed skate.

Friction belongs to a pair of surfaces in a condition, dry or greased, at rest or sliding. No
source here prints an uncertainty, so each coefficient is a statement and decides nothing alone
in sigma (A0.40); a scene that uses one takes its value, and the Surfaces panel names its
source. Figures the register of Tier 8's plan holds as unverified (Leonardo's quarter,
Coulomb's woods after long repose, Morin's oak) stay out until traced to a page of the
printed source (DATA.md). Derivation and history: docs/tier_notes/tier8.md, "The data".
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Measurement, Source, stated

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
        _one_third(),
        stated("Mild steel on mild steel, dry, static", "0.74", DIMENSIONLESS, HANDBOOK_STEEL),
        stated("Mild steel on mild steel, dry, sliding", "0.57", DIMENSIONLESS, HANDBOOK_STEEL),
        stated("Speed skate on ice, straights", "0.0046", DIMENSIONLESS, DE_KONING_1992),
        stated("Speed skate on ice, curves", "0.0059", DIMENSIONLESS, DE_KONING_1992),
    ],
    note="No source prints an uncertainty: each comparison with one figure is undecided. "
    "Repeated measurements on one interface scatter (G. Albertini, S. Karrer, M. D. Grigoriu "
    "and D. S. Kammer, 'Stochastic properties of static friction', J. Mech. Phys. Solids "
    "(2021), arXiv 2005.06113), so a coefficient's spread belongs to the interface, and half a "
    "unit of a table's last digit would claim far too little.",
)
