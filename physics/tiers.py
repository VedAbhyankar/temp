"""The tiers by name, in one order, 0 to 19 with the sub-tiers (docs/project/plans/architecture.md, section 4; Phase R stage 1).

A tier is named by its number, or by its number and a letter for a sub-tier: 11a, 13b. A
preset's or a lesson's tier may be written either way, 7 or "7", "11a"; tier_key reads both.
"""

TIER = (0, "")  # the ladder itself is read from Tier 0 up

TIERS = (
    ("0", "scalar kinematics"),
    ("1", "vector kinematics"),
    ("2", "Newtonian dynamics"),
    ("3", "work and energy"),
    ("4", "momentum and collisions"),
    ("5", "gravitation and integrators"),
    ("6", "rotation and rigid bodies"),
    ("7", "collisions and contacts"),
    ("8", "constraints, joints and friction"),
    ("9", "oscillation and waves"),
    ("10", "analytical mechanics"),
    ("11a", "charges and the Lorentz force"),
    ("11b", "induction"),
    ("11c", "fields that move"),
    ("11d", "optics"),
    ("12", "thermodynamics and statistical mechanics"),
    ("13a", "continuum mechanics and fluids"),
    ("13b", "special relativity"),
    ("14a", "waves of matter"),
    ("14b", "the atom"),
    ("14c", "spin and entanglement"),
    ("14d", "quantum statistics"),
    ("14e", "nuclei"),
    ("15a", "clocks in gravity"),
    ("15b", "geodesics"),
    ("15c", "light in gravity"),
    ("15d", "gravitational waves"),
    ("16a", "relativistic waves"),
    ("16b", "hydrogen's fine structure"),
    ("16c", "Thomas precession and the spin-orbit coupling"),
    ("17a", "a field on a lattice"),
    ("17b", "quantum electrodynamics as calculators"),
    ("17c", "lattice Monte Carlo"),
    ("17d", "the standard model as calculators"),
    ("18a", "cosmology"),
    ("18b", "the first minutes"),
    ("18c", "recombination"),
    ("18d", "the growth of structure"),
    ("19", "stars"),
)
NAMES = dict(TIERS)


def tier_key(tier):
    """A tier as the text that names it: 7 and "7" give "7", "11a" gives "11a"."""
    return str(tier).strip().lower()


def tier_order(tier):
    """A tier's place in the order: (11, "a") for 11a, (7, "") for 7."""
    key = tier_key(tier)
    digits = key.rstrip("abcdefghijklmnopqrstuvwxyz")
    letter = key[len(digits) :]
    if not digits.isdigit() or len(letter) > 1:
        return (10**6, key)
    return (int(digits), letter)


def tier_title(tier):
    """The title of a tier: "Tier 2, Newtonian dynamics", "Tier 11a, charges and the Lorentz
    force"."""
    key = tier_key(tier)
    return f"Tier {key}, {NAMES.get(key, 'its scenes')}"


def ordered(tiers):
    """The tiers given, each once, in the order of the tiers."""
    return sorted({tier_key(tier) for tier in tiers}, key=tier_order)


# The tier labels as one ordered tuple, by their position (the scene language compares tiers by it: 11a after 10,
# before 11b; moved here unchanged from the language branch's simulation/epistemic/tiers.py).
LABELS = (
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "11a", "11b", "11c", "11d", "12", "13a", "13b",
    "14a", "14b", "14c", "14d", "14e",
    "15a", "15b", "15c", "15d",
    "16a", "16b", "16c",
    "17a", "17b", "17c", "17d",
    "18a", "18b", "18c", "18d",
    "19",
)


def key(tier):
    """A tier as the label that names it: 7 and "7" give "7", " 11A " gives "11a"."""
    return str(tier).strip().lower()


def position(tier):
    """A tier's place in LABELS, the order it is compared by. Raises ValueError for a label not in the list."""
    label = key(tier)
    if label not in LABELS:
        raise ValueError(f"{tier!r} is not a tier label; the labels are {', '.join(LABELS)}")
    return LABELS.index(label)


def later_of(first, second):
    """The later of two tiers, by position, as the label that names it."""
    return key(first) if position(first) >= position(second) else key(second)
