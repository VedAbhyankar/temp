"""The tiers by name, in order: the order is simulation/epistemic/tiers.py's (LABELS), and each label is given its name here.

A tier is named by its number, or by its number and a letter for a sub-tier: 11a, 13b. A
preset's or a lesson's tier may be written either way, 7 or "7", "11a"; tier_key reads both.
"""

from simulation.epistemic import tiers as ladder
from simulation.epistemic.tiers import LABELS

# The names of the tiers: presentation only; the order and the labels are simulation's.
NAMES = {
    "0": "scalar kinematics",
    "1": "vector kinematics",
    "2": "Newtonian dynamics",
    "3": "work and energy",
    "4": "momentum and collisions",
    "5": "gravitation and integrators",
    "6": "rotation and rigid bodies",
    "7": "collisions and contacts",
    "8": "constraints, joints and friction",
    "9": "oscillation and waves",
    "10": "analytical mechanics",
    "11a": "charges and the Lorentz force",
    "11b": "induction",
    "11c": "fields that move",
    "11d": "optics",
    "12": "thermodynamics and statistical mechanics",
    "13a": "continuum mechanics and fluids",
    "13b": "special relativity",
    "14a": "waves of matter",
    "14b": "the atom",
    "14c": "spin and entanglement",
    "14d": "quantum statistics",
    "14e": "nuclei",
    "15a": "clocks in gravity",
    "15b": "geodesics",
    "15c": "light in gravity",
    "15d": "gravitational waves",
    "16a": "relativistic waves",
    "16b": "hydrogen's fine structure",
    "16c": "Thomas precession and the spin-orbit coupling",
    "17a": "a field on a lattice",
    "17b": "quantum electrodynamics as calculators",
    "17c": "lattice Monte Carlo",
    "17d": "the standard model as calculators",
    "18a": "cosmology",
    "18b": "the first minutes",
    "18c": "recombination",
    "18d": "the growth of structure",
    "19": "stars",
}
TIERS = tuple((label, NAMES[label]) for label in LABELS)


def tier_key(tier):
    """A tier as the text that names it: 7 and "7" give "7", "11a" gives "11a" (simulation/epistemic/tiers.py's key)."""
    return ladder.key(tier)


def tier_order(tier):
    """A tier's place in the order, simulation/epistemic/tiers.py's position; a label off the ladder sorts after it, by its text."""
    label = tier_key(tier)
    return (ladder.position(label), "") if label in LABELS else (len(LABELS), label)


def tier_title(tier):
    """The title of a tier: "Tier 2, Newtonian dynamics", "Tier 11a, charges and the Lorentz
    force"."""
    key = tier_key(tier)
    return f"Tier {key}, {NAMES.get(key, 'its scenes')}"


def ordered(tiers):
    """The tiers given, each once, in the order of the tiers."""
    return sorted({tier_key(tier) for tier in tiers}, key=tier_order)
