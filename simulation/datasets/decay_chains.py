"""The half-lives of the members of four decay chains, from NUBASE 2020's ground states (Tier 14e.2).

Each half-life is read from the saved table (simulation/datasets/files/nubase2020_nubase_4.mas20_2026-10-12.txt) through
alpha_decay.ground_states, as the printed figure in its printed unit with its printed uncertainty, converted to
seconds in code (A0.40). The chains:

- radium-226 -> radon-222 -> polonium-218 -> lead-214 (the uranium-238 series' radium branch), the radon-ingrowth chain;
- thorium-228 -> radium-224 (thorium X), Rutherford and Soddy's chain, of which the apparatus is not read;
- barium-140 -> lanthanum-140, the transient-equilibrium pair;
- uranium-238 -> thorium-234 -> uranium-234 -> thorium-230 -> radium-226, the head of the uranium series. The isomer
  protactinium-234m (1.159 minutes, NUBASE 2020's isomer row) is left out of the chain: adding it changes the quoted
  ratios by less than 10^-11 (a computed estimate, pinned by the tests).

The branches are taken as printed: each member decays to the next with the branch the table gives where it is 100 per
cent; polonium-218 is 99.98 per cent alpha and its 0.02 per cent beta branch is not in the chain (a labelled estimate,
2 x 10^-4 of its activity).
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, measured
from simulation.datasets.alpha_decay import NUBASE_2020, SECONDS, ground_states

TIME = Dimension(time=1)

# (Z, A, name, the chain the member belongs to): the members the four chains use.
MEMBERS = (
    (88, 226, "Ra-226", "radon-ingrowth"),
    (86, 222, "Rn-222", "radon-ingrowth"),
    (84, 218, "Po-218", "radon-ingrowth"),
    (82, 214, "Pb-214", "radon-ingrowth"),
    (90, 228, "Th-228", "thorium X"),
    (88, 224, "Ra-224", "thorium X"),
    (56, 140, "Ba-140", "barium-lanthanum"),
    (57, 140, "La-140", "barium-lanthanum"),
    (92, 238, "U-238", "uranium-238"),
    (90, 234, "Th-234", "uranium-238"),
    (92, 234, "U-234", "uranium-238"),
    (90, 230, "Th-230", "uranium-238"),
)


def _members():
    states = ground_states()
    out = []
    for Z, A, name, chain in MEMBERS:
        text, unit, spread, modes = states[(Z, A)]
        factor = SECONDS[unit]
        value = f"{float(text) * factor:.9e}"
        sigma = f"{float(spread) * factor:.9e}"
        note = f"NUBASE 2020 as printed: {text} {unit} +- {spread} {unit}; branches as printed: {modes}"
        row = measured(f"{name} half-life, s", value, sigma, TIME, NUBASE_2020, note=note)
        out.append((name, chain, row))
    return tuple(out)


MEMBER_ROWS = _members()

DECAY_CHAINS = Dataset(
    "DECAY_CHAINS",
    "The half-lives of the members of the radon, thorium X, barium-lanthanum and uranium-238 chains (NUBASE 2020)",
    NUBASE_2020,
    [measurement for _, _, measurement in MEMBER_ROWS],
    note="Half-lives of ground states as NUBASE 2020 prints them; the branches are as the table prints them, "
    "polonium-218's 0.02 per cent beta branch left out of the chain (a labelled estimate). Protactinium-234m, "
    "1.159 minutes, is left out of the uranium-238 chain; with it in, the quoted ratios change by less than 10^-11 "
    "(a computed estimate).",
)


def _row(name):
    for member, _, measurement in MEMBER_ROWS:
        if member == name:
            return measurement
    raise KeyError(f"no chain member {name!r}")


def half_life_s(name):
    """The printed half-life of the member `name`, seconds, as a float (A0.40)."""
    return _row(name).value.value


def half_life_sigma_s(name):
    """The printed standard uncertainty of the half-life of `name`, seconds, as a float (A0.40)."""
    return _row(name).sigma.value
