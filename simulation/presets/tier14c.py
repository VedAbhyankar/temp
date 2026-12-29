"""Tier 14c's presets: Stern and Gerlach's silver beam, and the Bell test of the singlet set beside
a local hidden-variable model at the standard angles, with Hensen's measured S beside them.

The beam is 4000 unpolarised atoms measured along the magnet's axis, one batch of 100 per step.
The Bell test is 4000 pairs from the singlet and 4000 from the local model, each pair at one of
the four standard settings. Each build function calls the Scene's public methods and nothing else.
"""


from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity, decimal, sqrt
from mathematics.geometry.vector import Vector3
from physics.quantum.spin.two_spin import standard_directions
from simulation.datasets import find
from simulation.presets.preset import Preset
from simulation.mixins.spin_beam import UNPOLARISED

STEP = decimal("1e-3", SECOND)  # a millisecond: one batch per step
FOREVER = Quantity(1e9, SECOND)  # past the last batch, so a run draws every atom and pair
BEAM_ATOMS = 4000
BEAM_BATCH = 100  # 40 steps
BEAM_SEED = 1922  # the year of Stern and Gerlach's experiment
PAIRS = 4000
PAIR_BATCH = 200  # 20 steps
SINGLET_SEED = 1964  # the year of Bell's inequality
LOCAL_SEED = 1969  # the year of the CHSH form
Z = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))
# The singlet's CHSH value at the standard angles, 2 sqrt 2, as Tier 0's proven range: the ideal state with ideal
# readout, a model whose error for Hensen's apparatus is not carried (docs/notes/rigor/archive/tier14c_audit.md, D12, open).
TWO_ROOT_TWO = decimal("2", DIMENSIONLESS) * sqrt(decimal("2", DIMENSIONLESS))
HENSEN = "CHSH S, electron spins 1.3 km apart (Hensen et al., 2015)"
GHZ_SEED = 1989  # the year of Greenberger, Horne, Shimony and Zeilinger's GHZ argument (to read)
GHZ_LOCAL_SEED = 1990  # the year of Mermin's sum (to read)
TRIPLES = 4000
TRIPLE_BATCH = 100  # 40 steps


def ghz_four_settings(scene):
    """Three spins in the GHZ state, each triple measured in one of the four settings, run by run."""
    scene.set_step_size(STEP)
    scene.add_ghz_triples("ghz", n_triples=TRIPLES, seed=GHZ_SEED, model="ghz", batch=TRIPLE_BATCH)
    scene.stop_at_time(decimal("0.04", SECOND))


def ghz_local_breakdown(scene):
    """Each triple carries one of the 64 local assignments: none matches all four quantum products."""
    scene.set_step_size(STEP)
    scene.add_ghz_triples("local", n_triples=TRIPLES, seed=GHZ_LOCAL_SEED, model="local", batch=TRIPLE_BATCH)
    scene.stop_at_time(decimal("0.04", SECOND))


def stern_gerlach_silver(scene):
    """A beam of unpolarised silver atoms, measured along the magnet's axis z."""
    scene.set_step_size(STEP)
    scene.add_spin_beam("silver", n_atoms=BEAM_ATOMS, seed=BEAM_SEED, state=UNPOLARISED,
                        magnet_axis=Z, batch=BEAM_BATCH)  # fmt: skip
    scene.stop_at_time(decimal("0.04", SECOND))


def bell_chsh(scene):
    """The singlet and the local model, each 4000 pairs, at the standard CHSH angles."""
    scene.set_step_size(STEP)
    a, a_prime, b, b_prime = standard_directions()
    scene.add_spin_pairs("singlet", n_pairs=PAIRS, seed=SINGLET_SEED, a=a, a_prime=a_prime,
                         b=b, b_prime=b_prime, model="singlet", batch=PAIR_BATCH)  # fmt: skip
    scene.add_spin_pairs("local", n_pairs=PAIRS, seed=LOCAL_SEED, a=a, a_prime=a_prime,
                         b=b, b_prime=b_prime, model="local", batch=PAIR_BATCH)  # fmt: skip
    scene.stop_at_time(decimal("0.02", SECOND))


def _run_pairs(scene):
    """Draw every pair of both runs that has not been drawn yet."""
    for name in ("singlet", "local"):
        system = scene.system(name)
        if system.drawn < system.n_pairs:
            system.advance_to(FOREVER)


def _bell_evidence(scene):
    """The quantum value and the local bound, each set beside Hensen's measured S (A0.40)."""
    _run_pairs(scene)
    measurement = find("BELL_TESTS")[HENSEN]
    return [
        ("Tier 14c: the ideal singlet, CHSH 2 root 2 at the standard angles (the apparatus's model error not "
         "carried, audit D12)", TWO_ROOT_TWO, measurement),  # fmt: skip
        ("Tier 14c: every local hidden-variable model, |S| at most 2, its bound set beside S",
         decimal("2", DIMENSIONLESS), measurement),
    ]


TIER14C_PRESETS = [
    Preset(
        "STERN_GERLACH_SILVER",
        "Stern and Gerlach's silver beam",
        "Unpolarised silver atoms through a magnet along z: they land in two spots.",
        stern_gerlach_silver,
        focus=None,
        view="systems",
        tier="14c",
    ),
    Preset(
        "BELL_CHSH",
        "The Bell test: the singlet against a local model",
        "4000 singlet pairs and 4000 local pairs at the standard CHSH angles, beside Hensen's S.",
        bell_chsh,
        focus=None,
        view="systems",
        tier="14c",
        evidence=_bell_evidence,
    ),
    Preset(
        "GHZ_FOUR_SETTINGS",
        "Three spins in the GHZ state, four settings run by run",
        "4000 GHZ triples, each measured in XXX, XYY, YXY or YYX: the products approach their quantum values.",
        ghz_four_settings,
        focus=None,
        view="systems",
        tier="14c",
    ),
    Preset(
        "GHZ_LOCAL_BREAKDOWN",
        "The breakdown: 64 local assignments against the four products",
        "4000 triples each carrying a local assignment of +1 and -1: none matches all four products.",
        ghz_local_breakdown,
        focus=None,
        view="systems",
        tier="14c",
    ),
]
