"""Tier 18d's calculator presets: the linear growth of structure in the base case, and the Jeans scale at decoupling.

Each world is the Hubble flow of Tier 18a, two free galaxies on one line with no force (Tier 18c's flow), run to the cosmic
time of an epoch: the base case to a = 0.5 (z = 1), where D(a) and f are read, and the Jeans case to Planck's z_* = 1089.92,
where the baryons decouple. The figures the explainers quote come from physics/cosmology/growth (the growth factor and rate
with their errors, the Jeans scales with their ranges) and are checked by tests/test_tier18d_presets.py. Each build
function calls the Scene's public methods and nothing else.
"""

from physics.cosmology.recombination.optical_depth import cosmic_time
from physics.cosmology.growth.jeans import Z_STAR
from simulation.presets.preset import Preset
from simulation.presets.tier18c import _flow

A_BASE = 0.5  # the base case's epoch: the scale factor a = 1/(1 + z) at z = 1


def growth_base(scene):
    """The flow run to the cosmic time of a = 0.5 (z = 1): the universe at the growth's base epoch."""
    _flow(scene, cosmic_time(1.0 / A_BASE - 1.0))


def jeans_decoupling(scene):
    """The flow run to the cosmic time of Planck's z_* = 1089.92: the epoch the baryons decouple from the photons."""
    _flow(scene, cosmic_time(Z_STAR[0]))


def _preset(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="plane", tier="18d", evidence=evidence)


TIER18D_PRESETS = [
    _preset(
        "GROWTH_BASE",
        "Growth of structure: D(a) at a = 0.5, slower than a under Lambda",
        "An overdensity in matter grows as a in an Einstein-de Sitter universe and more slowly here: D(0.5) = 0.606706 with "
        "D(1) = 1, against 0.5 in the matter-only case, and the growth rate f = d ln D / d ln a is read beside Omega_m(a)^0.55.",
        growth_base,
        focus="Near host",
        evidence=None,
    ),
    _preset(
        "JEANS_DECOUPLING",
        "The Jeans scale at decoupling: before and after z_* = 1089.92",
        "The baryons' Jeans length falls from the photon-baryon fluid's, about 1.3 Mpc, to the adiabatic gas's, about 55 pc, "
        "as the baryons decouple at Planck's z_*; the run stops at that epoch.",
        jeans_decoupling,
        focus="Near host",
        evidence=None,
    ),
]
