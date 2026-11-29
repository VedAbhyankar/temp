"""Tier 0's worlds, built at Stop 1: the historical apparatus a family lacked.

Galileo's inclined plane as the Third Day of the Two New Sciences tells it (pp. 178 to 179):
a plank of 12 cubits lifted 1 and 2 cubits, a ball timed down it and down its fractions.
Derivation and sources: docs/notes/tier_notes/tier0.md; dossier docs/lab/experiments/GALILEO_PLANE.md.
"""

from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal, sqrt
from simulation.data import Measurement, Source
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, uniform_field_model_error

CUBIT = decimal("0.5", METRE)  # chosen: the translation gives no conversion; times scale as its square root
PLANK = decimal("12", DIMENSIONLESS) * CUBIT  # "about 12 cubits long" (p. 178)
FRACTIONS = ("1/4", "1/2", "2/3", "3/4", "1")  # the parts of the channel timed (p. 179)
PULSE = decimal("1", SECOND)  # chosen: the text gives no pulse; a resting beat is about a second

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


def galileos_inclined_plane(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    pull = surface_pull("earth")  # the Earth's pull at its surface (A0.14, A0.20)
    for lift in ("1", "2"):  # "one or two cubits" above the other end (p. 178)
        slope = decimal(lift, DIMENSIONLESS) * CUBIT / PLANK  # sin(theta) = lift / length
        ball = scene.add_object(
            f"Ball, plank lifted {lift} cubit" + ("s" if lift == "2" else ""),
            x=0.0 * METRE,
            v=0.0 * METRE_PER_SECOND,
            a=pull * slope,  # the pull along the plank, a sliding ball's (rolling's 5/7 is Tier 6's)
        )
        for part in FRACTIONS:
            scene.watch_position(ball.id, _fraction(part) * PLANK)
        if lift == "1":
            whole = scene.watches()[-1]
    scene.carry_model_error(
        "the uniform field over the plank",
        uniform_field_model_error(decimal("1", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(whole)


def _plane_evidence(scene):
    """The run's t(quarter)/t(whole) and t(part)^2/t(whole)^2 beside the Third Day's claims, each
    record's sigma from the timing bound under a stated model: a timing is read to within 0.1
    pulse (a bound, no distribution), taken as uniform on that half-width, sigma_t = 0.1 pulse /
    sqrt(3) (JCGM 100:2008, 4.3.7), the pulse 1 s; the ratio's sigma by propagation. The text
    prints no reading: the claim is the law's value, so this tests the run's arithmetic against the claim and leaves the plank untested."""
    if scene.time.value == 0.0:
        scene.run()
    first = [o for o in scene.occurrences() if o.watch.object_ids[0] == scene.objects()[0].id]
    times = [o.noticed for o in first]
    whole = times[-1]
    sigma_t = decimal("0.1", DIMENSIONLESS) * PULSE / sqrt(decimal("3", DIMENSIONLESS))
    rows = []
    for part, t in zip(FRACTIONS[:-1], times[:-1]):
        share = _fraction(part)
        ratio = (t / whole) * (t / whole)
        claim = share if part != "1/4" else decimal("1", DIMENSIONLESS) / decimal("4", DIMENSIONLESS)
        spread = claim * sqrt((sigma_t / t) * (sigma_t / t) + (sigma_t / whole) * (sigma_t / whole)) * decimal("2", DIMENSIONLESS)
        rows.append(
            (f"s as t^2, the {part} of the channel: (t/T)^2", ratio,
             Measurement(f"Third Day p. 179, the {part} of the channel: spaces as the squares of the times",
                         claim, spread, THIRD_DAY,
                         "the claim, no reading printed; sigma from the 0.1-pulse bound (uniform, pulse 1 s)",
                         "uniform on 0.1 pulse, propagated"))
        )
    return rows


PRESETS = [
    Preset(
        "GALILEOS_INCLINED_PLANE",
        "Galileo's inclined plane, the Third Day",
        "A bronze ball down a plank of 12 cubits lifted 1 and then 2 cubits, timed down the quarter, "
        "half, two thirds, three quarters and the whole: the spaces go as the squares of the times, "
        "and the steeper plank takes 1/sqrt(2) of the time.",
        galileos_inclined_plane,
        focus="Ball, plank lifted 1 cubit",
        view="horizontal",
        evidence=_plane_evidence,
    ),
]
TIER0_WORLDS_PRESETS = PRESETS
