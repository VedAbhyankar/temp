"""Tier 18c's calculator presets: recombination under Saha's equilibrium, and its breakdown against Planck's z_*.

Each world is the Hubble flow of Tier 18a, two free galaxies on one line with no force, run to the cosmic time of an
epoch: the base case to Saha's half-ionisation, the breakdown to Planck's z_*. The figures the explainers quote come from
engine/tier18c_recombination (the redshifts, with their proven ranges) and from simulation/datasets/cosmology.py (Planck's
z_*). Each build function calls the Scene's public methods and nothing else.
"""

from functools import lru_cache

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from engine.tier18c_recombination.optical_depth import cosmic_time, last_scattering_range
from engine.tier18c_recombination.recombination import half_ionised_range, redshift_half_ionised
from simulation.datasets.cosmology import PLANCK_H0, PLANCK_Z_STAR
from simulation.presets.preset import Preset

STEPS = 400  # the run is cut into 400 steps; the free flow is exact at any step size
HOSTS = (("Near host", 1.0), ("Far host", 10.0))  # Mpc: the galaxies' places at t = 0
GYR_IN_SECONDS = 3.15576e16


def _h0_si():
    return PLANCK_H0.value.value  # 1/s, Planck 2018 Table 2 (record PLANCK_H0)


def _flow(scene, stop):
    """Free galaxies on one line, each at x0 with the velocity H0 x0 (Hubble's law at t = 0), for `stop` seconds."""
    h0 = _h0_si()
    scene.set_axes(2)
    scene.set_step_size(Quantity(stop / STEPS, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(False)
    for name, x_mpc in HOSTS:
        x0 = x_mpc * MEGAPARSEC_M
        scene.add_body(
            name,
            x=Vector2(Quantity(x0, METRE), Quantity(0.0, METRE)),
            v=Vector2(Quantity(h0 * x0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
            mass=Quantity(1.0, KILOGRAM),
        )
    scene.stop_at_time(Quantity(stop, SECOND))


@lru_cache(maxsize=None)
def saha_half():
    """Saha's redshift of x_e = 1/2 at the centre of the inputs, and its proven range (A18.4, A18.5)."""
    lo, hi = redshift_half_ionised()
    range_lo, range_hi = half_ionised_range()
    return lo, Quantity(lo, DIMENSIONLESS, radius=max(range_hi - lo, lo - range_lo))


@lru_cache(maxsize=None)
def saha_tau_one():
    """Saha's redshift of tau = 1, its centre and the range over the 3 sigma box (A18.6, a labelled estimate)."""
    range_lo, range_hi, _ = last_scattering_range()
    lo, _ = _tau_centre()
    return lo, Quantity(lo, DIMENSIONLESS, radius=max(range_hi - lo, lo - range_lo))


def _tau_centre():
    from engine.tier18c_recombination.optical_depth import redshift_tau_one

    return redshift_tau_one()


def recombination_saha(scene):
    """The flow run to the cosmic time of Saha's half-ionisation, z = 1369: the universe at the base case's epoch."""
    z_half, _ = saha_half()
    _flow(scene, cosmic_time(z_half))


def recombination_breakdown(scene):
    """The flow run to the cosmic time of Planck's z_* = 1089.92: the epoch the measurement names, 119 kyr after Saha's."""
    _flow(scene, cosmic_time(PLANCK_Z_STAR.value.value))


def saha_evidence(scene):
    """Saha's half-ionisation redshift and last-scattering redshift, each with its range, beside Planck's z_* with its
    standard uncertainty (A0.40). The gap is the breakdown (A18.4): Saha's equilibrium has no Lyman-alpha term, and the
    comparison shows the model failing."""
    _, half = saha_half()
    _, tau = saha_tau_one()
    return [
        ("Tier 18c: Saha's half-ionisation, x_e = 1/2", half, PLANCK_Z_STAR),
        ("Tier 18c: Saha's last scattering, tau = 1 (labelled estimate)", tau, PLANCK_Z_STAR),
    ]


def _preset(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="plane", tier="18c", evidence=evidence)


TIER18C_PRESETS = [
    _preset(
        "RECOMBINATION_SAHA",
        "Recombination in Saha's equilibrium: half the hydrogen ionised at z = 1369",
        "Hydrogen in ionisation equilibrium at T = T0 (1 + z): the free-electron fraction falls through one half at "
        "z = 1369.06, with its range, and the run stops at that cosmic time.",
        recombination_saha,
        focus="Near host",
        evidence=None,
    ),
    _preset(
        "RECOMBINATION_BREAKDOWN",
        "The breakdown: Saha's z against Planck's z_* = 1089.92",
        "Saha's equilibrium puts half-ionisation at z = 1369, 279 above Planck's measured z_*; the run stops at Planck's "
        "epoch, and the evidence rows show the gap, which is the model's failure.",
        recombination_breakdown,
        focus="Near host",
        evidence=saha_evidence,
    ),
]
