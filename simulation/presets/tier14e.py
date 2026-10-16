"""Tier 14e's presets: two calculators, in which no body moves.

BINDING_ENERGY_CURVE sets the binding energy per nucleon of eight nuclei, from the AME 2020
atomic masses, beside the five-term formula fitted to 2484 measured nuclides. ALPHA_DECAY_GAMOW
sets fifteen even-even alpha half-lives, 24 decades, beside Gamow's one-parameter model. The
readings are the evidence rows; the explainers read their numbers from runs.
"""

import functools
from math import log, log10, sqrt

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
from engine.tier14e_nuclei.semf import A_MIN, FITTED, semf_binding_mev
from simulation.data import Measurement, measured
from simulation.datasets.alpha_decay import EMITTERS
from simulation.datasets.nuclei import (
    AME_2020,
    C12_EXCESS,
    NUCLEI,
    TRIGGER_NUCLIDES,
    ame_rows,
    mass_excess_table,
)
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


@functools.lru_cache(maxsize=None)
def formula_sigma_mev():
    """The formula's own standard uncertainty in B, MeV: the residuals' standard deviation over
    the measured AME 2020 nuclides with A >= 16, with n - 5 degrees of freedom (DATA.md, rule 3),
    and the number of those nuclides."""
    hydrogen = _pair("H-1 mass excess, keV")
    neutron = _pair("neutron mass excess, keV")
    squares = []
    for Z, N, A, _, excess, spread, measured_row in ame_rows():
        if measured_row and A >= A_MIN:  # A14e.2: the rows the formula was fitted on
            B, _ = binding_energy_mev(Z, N, (float(excess), float(spread)), hydrogen, neutron)
            squares.append((B - semf_binding_mev(Z, A)) ** 2)
    return sqrt(sum(squares) / (len(squares) - len(FITTED))), len(squares)


def binding_evidence(scene):
    """Each nucleus's B/A from the atomic masses beside the fitted formula's B/A. The formula
    is fitted for A >= 16 (A14e.2), so the light nuclei have no formula row.

    The formula carries its own standard uncertainty, the scatter of its residuals in B over the
    fitted nuclides, divided by A for B/A; it enters in quadrature with the measured sigma, the
    standard uncertainty of their difference (JCGM 100:2008, 5.1.2; A0.40). The nuclei are
    members of the fitted set, so the verdict measures how typical a nucleus is of the formula's
    scatter, and it cannot test the formula itself (DATA.md, rule 3)."""
    sigma_b, count = formula_sigma_mev()
    rows = []
    for name, (Z, A, per_nucleon, sigma) in binding_per_nucleon().items():
        if A < A_MIN:  # A14e.2: outside the fitted range, the formula is refused
            continue
        both = sqrt(sigma ** 2 + (sigma_b / A) ** 2)
        measurement = Measurement(
            f"{name} binding per nucleon, MeV",
            decimal(f"{per_nucleon:.9f}", DIMENSIONLESS),
            decimal(f"{both:.6e}", DIMENSIONLESS),
            AME_2020,
            f"from the AME 2020 mass excesses (A14e.1), sigma {sigma:.1e} MeV, in quadrature with "
            f"the formula's {sigma_b:.3f} MeV / A, its residual scatter over {count} nuclides",
        )
        prediction = decimal(f"{semf_binding_mev(Z, A) / A:.9f}", DIMENSIONLESS)
        theory = f"Semi-empirical formula, fitted: B/A, +- {sigma_b:.3f} MeV / A"
        rows.append((theory, prediction, measurement))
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


@functools.lru_cache(maxsize=None)
def gamow_sigma_decades():
    """The model's own standard uncertainty in log10 t½, decades: the residuals' standard
    deviation over the fifteen emitters with n - 1 degrees of freedom, r0 the one fitted
    parameter (DATA.md, rule 3)."""
    r0 = fitted_r0()
    residuals = [log10(half_life_model(Z, A, Q, r0)) - log10(t) for _, Z, A, Q, t, _ in gamow_rows()]
    return sqrt(sum(r * r for r in residuals) / (len(residuals) - 1))


@functools.lru_cache(maxsize=None)
def gamow_without(name):
    """(r0 in fm, scatter in decades) of the model fitted to the fourteen emitters other than `name`: the
    scatter is their residuals' standard deviation with 14 - 1 degrees of freedom. A member of the fitted set
    is judged against a fit and a scatter it took no part in, since its own residual inside the scatter
    would shrink its distance (the leave-one-out residual; audit D13)."""
    others = tuple(row for row in gamow_rows() if row[0] != name)
    r0 = fit_r0(others)
    residuals = [log10(half_life_model(Z, A, Q, r0)) - log10(t) for _, Z, A, Q, t, _ in others]
    return r0, sqrt(sum(r * r for r in residuals) / (len(residuals) - 1))


def gamow_evidence(scene):
    """Each emitter's log10 t½ from Gamow's model beside its measured log10 t½ (A14e.3).

    The comparison is in decades, where the model's error lives. The measured sigma is carried
    to the logarithm, sigma / (t ln 10), and the model's own scatter in decades enters in
    quadrature with it (JCGM 100:2008, 5.1.2; A0.40). Each emitter is judged against the model
    fitted to the other fourteen, with their scatter (`gamow_without`)."""
    rows = []
    for Z, A, name, measurement in EMITTERS:
        r0, spread = gamow_without(name)
        Q = next(row[3] for row in gamow_rows() if row[0] == name)
        t, sigma_t = measurement.value.value, measurement.sigma.value
        both = sqrt((sigma_t / (t * log(10.0))) ** 2 + spread ** 2)
        logged = Measurement(
            f"{name} log10 half-life in s",
            decimal(f"{log10(t):.9f}", DIMENSIONLESS),
            decimal(f"{both:.6e}", DIMENSIONLESS),
            measurement.source,
            f"{measurement.note}; its sigma carried to the logarithm, in quadrature with the "
            f"model's scatter of {spread:.3f} decades (the other 14 emitters, one fitted parameter)",
        )
        prediction = decimal(f"{log10(half_life_model(Z, A, Q, r0)):.9f}", DIMENSIONLESS)
        theory = f"Gamow, r0 = {r0:.4f} fm fitted without {name}, +- {spread:.3f} decades"
        rows.append((theory, prediction, logged))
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
        "Fifteen even-even emitters, from polonium-212's 0.29 μs to thorium-232's 14.0 Gy, "
        "against Gamow's model with one parameter, the well's radius, and its own scatter of "
        "0.38 decades. Fourteen agree; polonium-210, 1.2 decades slower, disagrees.",
        _calculator("Po-212", 212),
        "Po-212",
        gamow_evidence,
    ),
]
