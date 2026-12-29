"""Tier 0's worlds, built at Stop 1: the historical apparatus a family lacked.

Galileo's inclined plane (the Third Day, pp. 178 to 179) and folio 107v's eight distances, built from its program,
worlds/tier0/GALILEOS_INCLINED_PLANE.scene (language_spec.md 11.4), under the two
models of the folio's errors that can test the law of squares. Sources and derivation: docs/notes/tier_notes/
tier0.md, "Methods and proofs", `tier0_worlds.py`; dossier docs/lab/experiments/GALILEO_PLANE.md.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    between,
    decimal,
    sqrt,
)
from simulation.epistemic.data import Measurement, Source
from simulation.datasets.galileo import DISTANCES_107V, FOLIO_107V, PUNTO, PUNTO_166R
from simulation.presets.programs import from_programs

# The cubit of the translation is the Florentine braccio (Galileo wrote braccia): 0.5836 m, the braccio
# fiorentino of the Tuscan tables of 1877 (the braccio a panno; 0.583626 m on geometriapratica.it, read
# as a search summary, the pages not opened), and 17/18 of it, 0.5512 m, the braccio da terra (Vergara
# Caffarelli 2005, p. 7, read in the dossier: 550.63 mm). Which of the two Galileo meant is not stated:
# the cubit is the range between them, a labelled range. Times scale as its square root; every ratio
# of times is independent of it.
CUBIT = between(decimal("0.5506", METRE), decimal("0.5836", METRE))
PLANK = decimal("12", DIMENSIONLESS) * CUBIT  # "about 12 cubits long" (p. 178)
FRACTIONS = ("1/4", "1/2", "2/3", "3/4", "1")  # the parts of the channel timed (p. 179)
# Drake's reconstruction of folio 107v's plane (Drake 1990, p. 10): over 2100 punti long, tilted 60
# punti. The punto: 0.94 mm (Drake 1990, from the compass) to 29/30 mm (Drake 1975, from folio 166r),
# both Drake's; Vergara Caffarelli's 2.29 mm is a rival not taken, and no figure below depends on it
# but the plank's seconds.
PLANE_LENGTH, PLANE_LIFT = decimal("2100", DIMENSIONLESS), decimal("60", DIMENSIONLESS)
PUNTO_RANGE = between(PUNTO, PUNTO_166R)
FIRST_READ = (
    "33"  # Drake's reading of the first distance; the electronic edition reads 32
)
RULE = 60  # the ruler of 60 punti (Drake 1990, p. 10)

THIRD_DAY = Source(
    "G. Galileo, Dialogues Concerning Two New Sciences, trans. H. Crew and A. de Salvio "
    "(New York: Macmillan, 1914), the Third Day, 'Naturally Accelerated Motion'",
    where="pp. 178 to 179: the channel, the bronze ball, the water clock; 'the time required to "
    "traverse the quarter was precisely one half of that required for the whole'; two timings "
    "never differ 'by more than one-tenth of a pulse-beat'",
    url="https://archive.org/details/dialoguesconcern010660mbp",
)


def _fraction(text):
    top, bottom = text.split("/") if "/" in text else (text, "1")
    return decimal(top, DIMENSIONLESS) / decimal(bottom, DIMENSIONLESS)


FOLIO_PLANE = "Ball, folio 107v's plane (60 in 2100 punti)"


def folio_readings(first=FIRST_READ):
    """The eight distances of folio 107v in punti, the first read as `first` (33 Drake, 32 the edition)."""
    return [float(first)] + [float(d) for d in DISTANCES_107V[1:]]


def model_sigmas(model, first=FIRST_READ):
    """The standard uncertainty of each distance in punti under a model of the folio's errors
    (Chapter 2, section 2.9): 'least count': each of the m placements of the 60-punti rule errs
    evenly within half a punto, independently, sigma = sqrt(m / 12), m one more than the whole
    sixties in d; 'beat': that, and each mark's moment in error evenly over a tenth of the folio's
    unit (taken as one pulse-beat), carried to distance by the speed 2 k n, k = d_8 / 64."""
    values = folio_readings(first)
    count = [sqrt(Quantity(float(int(d // RULE) + 1)) / 12) for d in values]
    if model == "least count":
        return count
    k = Quantity(values[7]) / 64  # a power of two: exact
    timing = decimal("0.1", DIMENSIONLESS) / sqrt(
        Quantity(12.0)
    )  # "never exceeded one-tenth of a pulse-beat" (p. 179)
    return [sqrt((2 * k * n * timing) ** 2 + c * c) for n, c in zip(range(1, 9), count)]


def folio_fit(model, power=2, first=FIRST_READ):
    """The scale c of d = c n^power by weighted least squares under a model's sigmas:
    c = sum(d n^p / s^2) / sum(n^2p / s^2), what completing the square in sum((d - c n^p) / s)^2 gives."""
    values, sigmas = folio_readings(first), model_sigmas(model, first)
    weights = [1 / s**2 for s in sigmas]
    top = sum(w * d * n**power for w, d, n in zip(weights, values, range(1, 9)))
    return top / sum(w * n ** (2 * power) for w, n in zip(weights, range(1, 9)))


def _implied_unit(scene, model="least count"):
    """The time unit the run's plane needs for the folio's scale: u = sqrt(2 k punto / a), in seconds,
    the punto Drake's range, a the run's acceleration of the folio's ball."""
    body = next(o for o in scene.objects() if o.name == FOLIO_PLANE)
    scale = folio_fit(model)
    return sqrt(decimal("2", DIMENSIONLESS) * scale * PUNTO_RANGE / body.phases[0].a)  # the plane's own pull: the ball's present a is 0 once it has stopped at the foot


def _plane_evidence(scene):
    """The folio 107v rows beside the run's plane: d = k n^2 against the rival c n under each model of the
    folio's errors, and the unit the plane implies beside Drake's beat (undecided). Proof: tier0.md,
    "Methods and proofs", `tier0_worlds.py`, _plane_evidence.
    """
    if scene.time.value == 0.0:
        scene.run()
    rows = []
    for model, label in (("least count", "least count"), ("beat", "a tenth of a beat")):
        k, c = folio_fit(model), folio_fit(model, 1)
        sigmas = model_sigmas(model)
        for n, d, s in zip(range(1, 9), folio_readings(), sigmas):
            record = Measurement(
                f"Folio 107v, distance in time {n}, punti ({label})", decimal(repr(d), DIMENSIONLESS),
                s, FOLIO_107V,
                "Drake reads the first as 33; the electronic edition 32 (Chapter 2, section 2.9)",
                f"model of the errors: {label}",
            )  # fmt: skip
            rows.append(
                (
                    f"constant acceleration, d = k n^2, {label}, n = {n}",
                    k * n * n,
                    record,
                )
            )
            if model == "beat":
                rows.append(
                    (
                        f"the rival, uniform speed d = c n, {label}, n = {n}",
                        c * n,
                        record,
                    )
                )
    drake = Measurement(
        "Drake's beat, 0.55 s", decimal("0.55", SECOND), None,
        Source("S. Drake, Galileo: Pioneer Scientist (Toronto, 1990), chap. 1, p. 10", where="beats of 0.55 second each"),
        "printed without an uncertainty", "stated",
    )  # fmt: skip
    rows.append(
        (
            "the unit the sliding plane implies for the folio's scale, s",
            _implied_unit(scene),
            drake,
        )
    )
    return rows


TIER0_WORLDS_PRESETS = from_programs(0, ("GALILEOS_INCLINED_PLANE",))
