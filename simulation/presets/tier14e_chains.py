"""Tier 14e.2's presets: four decay chains, each a calculator in which no body moves.

RADON_INGROWTH sets radium-226 at one atom and its daughters from zero: radon-222 grows in as radium decays, and
polonium-218 and lead-214 follow it. THORIUM_X_RECOVERY is the chain of thorium-228 and radium-224 (thorium X), the
regrowth of the separated thorium X that Rutherford and Soddy measured in 1902; its apparatus is not read, so no figure
of theirs is held. BARIUM_LANTHANUM_TRANSIENT is the pair barium-140 and lanthanum-140, in transient equilibrium: the
daughter's activity settles at 1.152 times the parent's. URANIUM_238_EARLY_CHAIN is the head of the uranium series: its
thorium-234 is in secular equilibrium with uranium-238 after some months.

The readings are computed by engine/tier14e_nuclei/chains.py from the NUBASE 2020 half-lives of
simulation/datasets/decay_chains.py. Each range is first order: the extremes over the members' half-lives moved one at
a time by their printed standard uncertainty (A14e.4 and A14e.5).
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier14e_nuclei import chains
from simulation.datasets.decay_chains import half_life_s, half_life_sigma_s
from simulation.presets.preset import Preset

ONE_SECOND = decimal("1", SECOND)
UNIFIED_MASS_KG = (
    1.66053906660e-27  # kg: the unified atomic mass unit (CODATA 2018), the calculator's body mass
)
DAY = 86400.0  # s: the day, exact (the SI day of 86 400 s)

RADON_CHAIN = ("Ra-226", "Rn-222", "Po-218", "Pb-214")
THORIUM_X_CHAIN = ("Th-228", "Ra-224")
BARIUM_CHAIN = ("Ba-140", "La-140")
URANIUM_CHAIN = ("U-238", "Th-234", "U-234", "Th-230", "Ra-226")


def _calculator(name, mass_number):
    """A plane, one second, and the nucleus `name` at rest at the origin: nothing moves."""

    def build(scene):
        scene.set_axes(2)
        scene.set_step_size(ONE_SECOND)
        origin = Vector2(decimal("0", METRE), decimal("0", METRE))
        still = Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
        scene.add_body(
            name, origin, still, mass=decimal(f"{mass_number * UNIFIED_MASS_KG:.10e}", KILOGRAM)
        )
        scene.stop_at_time(ONE_SECOND)

    return build


def half_lives(names):
    """The printed half-lives of the members named, seconds (A0.40)."""
    return [half_life_s(name) for name in names]


def lambdas(names):
    """The decay constants, 1/s, of the members named, from their NUBASE half-lives (A14e.4)."""
    return [math.log(2.0) / value for value in half_lives(names)]


def ranges(names, fn):
    """fn(lam) is a list of floats; returns [(value, low, high)] for each entry, at the printed half-lives, and the
    extremes over each member's half-life moved by plus and minus its printed sigma, one member at a time (a first
    order range: the cross terms between members are not in it, a labelled estimate)."""
    hl = half_lives(names)
    sigma = [half_life_sigma_s(name) for name in names]
    base = fn(lambdas(names))
    low, high = list(base), list(base)
    for i in range(len(names)):
        for sign in (-1.0, 1.0):
            moved = list(hl)
            moved[i] = hl[i] + sign * sigma[i]
            values = fn([math.log(2.0) / value for value in moved])
            for k, value in enumerate(values):
                low[k] = min(low[k], value)
                high[k] = max(high[k], value)
    return list(zip(base, low, high))


def radon_fractions(t_days):
    """Each radon-chain member's activity at t, over the parent's activity at t = 0, from one atom of radium-226
    (A14e.4): radon-222 reads 0.5 at its half-life, 3.8215 days."""
    lam = lambdas(RADON_CHAIN)
    return [a / lam[0] for a in chains.activities(lam, 1.0, t_days * DAY)]


def thorium_x_fraction(t_days, lam=None):
    """The activity of radium-224 over thorium-228's, at t after the separation, the parent's decay included."""
    lam = lambdas(THORIUM_X_CHAIN) if lam is None else lam
    thorium, radium = chains.activities(lam, 1.0, t_days * DAY)
    return radium / thorium


def barium_ratio(t_days, lam=None):
    """Lanthanum-140's activity over barium-140's at t, from barium-140 alone at t = 0 (A14e.4)."""
    lam = lambdas(BARIUM_CHAIN) if lam is None else lam
    barium, lanthanum = chains.activities(lam, 1.0, t_days * DAY)
    return lanthanum / barium


def transient_limit(lam):
    """The long-time limit of the activity ratio, lambda_daughter / (lambda_daughter - lambda_parent) (A14e.4)."""
    return [chains.transient_ratio(lam[0], lam[1])]


def over_parent(lam, t):
    """Each member's activity at t over the parent's activity at the same t, from the parent alone at t = 0 (A14e.4)."""
    activity = chains.activities(lam, 1.0, t)
    return [a / activity[0] for a in activity]


def uranium_fractions(t_years, lam=None):
    """Each uranium-series member's activity over uranium-238's at t, from uranium-238 alone (A14e.4)."""
    lam = lambdas(URANIUM_CHAIN) if lam is None else lam
    return over_parent(lam, t_years * 365.25 * DAY)


TIER14E_CHAIN_PRESETS = [
    Preset(
        "RADON_INGROWTH",
        "Radium's daughters: radon-222 grows in and holds radium's activity",
        "One atom of radium-226, with its daughters at zero: radon-222 has no atoms at the start, grows as radium decays, "
        "and after ten of its half-lives stands at 0.998985 of radium's activity at t = 0, nearly secular equilibrium. Polonium-218 and "
        "lead-214 follow it down the chain.",
        _calculator("Ra-226", 226),
        focus="Ra-226",
        view="plane",
        tier="14e",
    ),
    Preset(
        "THORIUM_X_RECOVERY",
        "Thorium X regrows after separation: the apparatus of 1902",
        "Thorium-228 gives radium-224 (thorium X): separated from its parent, the thorium X regrows toward the parent's "
        "equilibrium activity, 0.5008 of it in one half-life, 3.63 days. The 1902 apparatus is not read; no figure of it is held.",
        _calculator("Th-228", 228),
        focus="Th-228",
        view="plane",
        tier="14e",
    ),
    Preset(
        "BARIUM_LANTHANUM_TRANSIENT",
        "Barium-140 and lanthanum-140: transient equilibrium, 1.152 times the parent",
        "Barium-140 (12.75 days) feeds lanthanum-140 (40.3 hours). The parent lives longer, so the daughter's activity "
        "settles at lambda_La / (lambda_La - lambda_Ba) = 1.152 times the parent's, and stays there while the parent "
        "decays. Secular equilibrium, with the activities equal, does not hold.",
        _calculator("Ba-140", 140),
        focus="Ba-140",
        view="plane",
        tier="14e",
    ),
    Preset(
        "URANIUM_238_EARLY_CHAIN",
        "Uranium-238 and thorium-234: the secular equilibrium of the uranium series' head",
        "Uranium-238 (4.46 billion years) gives thorium-234 (24.1 days), which gives uranium-234 (245 thousand years), "
        "thorium-230 and radium-226. After half a year thorium-234 stands at 99.5 per cent of uranium-238's activity; "
        "uranium-234 reaches 94 per cent after a million years.",
        _calculator("U-238", 238),
        focus="U-238",
        view="plane",
        tier="14e",
    ),
]
