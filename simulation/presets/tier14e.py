"""Tier 14e's presets: two calculators, in which no body moves.

BINDING_ENERGY_CURVE sets the binding energy per nucleon of eight nuclei, from the AME 2020
atomic masses, beside the five-term formula fitted to 2484 measured nuclides. ALPHA_DECAY_GAMOW
sets fifteen even-even alpha half-lives, 24 decades, beside Gamow's one-parameter model. The
readings are the evidence rows; the explainers read their numbers from runs.
"""

import functools

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier14e_nuclei.alpha import fit_r0, half_life_model, q_value_mev
from engine.tier14e_nuclei.binding import binding_energy_mev
from engine.tier14e_nuclei.semf import A_MIN, semf_binding_mev
from simulation.data import measured
from simulation.datasets.alpha_decay import EMITTERS
from simulation.datasets.nuclei import AME_2020, C12_EXCESS, NUCLEI, TRIGGER_NUCLIDES, mass_excess_table
from simulation.presets.preset import Preset

ONE_SECOND = decimal("1", SECOND)


UNIFIED_MASS_KG = 1.66053906660e-27  # the unified mass unit, kg (CODATA 2018)


def _calculator(name, mass_number):
    """A build function: a plane of two axes, one step of a second, and the nucleus `name` at
    rest at the origin with its mass, mass_number u, for one second. Nothing moves; the body
    stands for the nucleus the readings are about."""

    def build(scene):
        scene.set_axes(2)
        scene.set_step_size(ONE_SECOND)
        origin = Vector2(decimal("0", METRE), decimal("0", METRE))
        still = Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
        mass = decimal(f"{mass_number * UNIFIED_MASS_KG:.10e}", KILOGRAM)
        scene.add_body(name, origin, still, mass=mass)
        scene.stop_at_time(ONE_SECOND)

    return build


def _pair(label):
    measurement = NUCLEI[label]
    return measurement.value.value, measurement.sigma.value


@functools.lru_cache(maxsize=None)
def binding_per_nucleon():
    """{name: (Z, A, B/A in MeV, its standard uncertainty in MeV)} for the trigger's eight nuclei."""
    hydrogen = _pair("H-1 mass excess, keV")
    neutron = _pair("neutron mass excess, keV")
    found = {}
    for Z, A, name in TRIGGER_NUCLIDES:
        excess = (C12_EXCESS.value, 0.0) if name == "C-12" else _pair(f"{name} mass excess, keV")
        B, sigma = binding_energy_mev(Z, A - Z, excess, hydrogen, neutron)
        found[name] = (Z, A, B / A, sigma / A)
    return found


def binding_evidence(scene):
    """Each nucleus's B/A from the atomic masses beside the fitted formula's B/A. The formula
    is fitted for A >= 16 (A14e.2), so the light nuclei have no formula row."""
    rows = []
    for name, (Z, A, per_nucleon, sigma) in binding_per_nucleon().items():
        if A < A_MIN:  # A14e.2: outside the fitted range, the formula is refused
            continue
        measurement = measured(f"{name} binding per nucleon, MeV", f"{per_nucleon:.9f}",
                               f"{sigma:.3e}", DIMENSIONLESS, AME_2020,
                               note="from the AME 2020 mass excesses, A14e.1")
        prediction = decimal(f"{semf_binding_mev(Z, A) / A:.9f}", DIMENSIONLESS)
        rows.append(("Semi-empirical formula, fitted: B/A", prediction, measurement))
    return rows


@functools.lru_cache(maxsize=None)
def gamow_rows():
    """(name, Z, A, Q in MeV, measured half-life in s, its sigma in s) for each emitter."""
    masses = mass_excess_table()
    helium = masses[(2, 4)][0]
    rows = []
    for Z, A, name, measurement in EMITTERS:
        Q = q_value_mev(masses[(Z, A)][0], masses[(Z - 2, A - 4)][0], helium)
        rows.append((name, Z, A, Q, measurement.value.value, measurement.sigma.value))
    return tuple(rows)


@functools.lru_cache(maxsize=None)
def fitted_r0():
    """The one parameter of Gamow's model, in fm, fitted to the emitters' half-lives."""
    return fit_r0(gamow_rows())


def gamow_evidence(scene):
    """Each emitter's half-life from Gamow's model beside its measured half-life (A14e.3)."""
    rows = []
    r0 = fitted_r0()
    for Z, A, name, measurement in EMITTERS:
        Q = next(row[3] for row in gamow_rows() if row[0] == name)
        prediction = decimal(f"{half_life_model(Z, A, Q, r0):.9e}", SECOND)
        rows.append((f"Gamow, one parameter r0 = {r0:.4f} fm", prediction, measurement))
    return rows


def _preset(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="plane", tier="14e",
                  evidence=evidence)  # fmt: skip


TIER14E_PRESETS = [
    _preset(
        "BINDING_ENERGY_CURVE",
        "The binding energy per nucleon: the AME 2020 curve beside the fitted formula",
        "The binding per nucleon of eight nuclei, from their atomic masses: 8.79 MeV for iron "
        "and nickel, 1.1 for deuterium. The five-term formula, fitted to 2484 measured nuclides "
        "with A of 16 and up, beside the five heavy ones; its peak is at A = 58.",
        _calculator("Ni-62", 62),
        "Ni-62",
        binding_evidence,
    ),
    _preset(
        "ALPHA_DECAY_GAMOW",
        "Alpha decay by tunnelling: 24 decades of half-life",
        "Fifteen even-even emitters, from polonium-212's 0.29 μs to uranium-238's 4.5 Gy, "
        "against Gamow's model with one parameter, the well's radius. Within a decade for all "
        "but polonium-210, which the model misses by 1.2 decades.",
        _calculator("Po-212", 212),
        "Po-212",
        gamow_evidence,
    ),
]
