"""Tier 17b's presets: the electron's anomaly from the QED series beside Fan's measurement, Kusch and Foley's measurement of 1948
beside Schwinger's first term, the Klein-Nishina cross-section against its photon energy, the Thomson limit's breakdown, and
a universe with a fine-structure constant ten times larger.

All five are calculator presets, as Tiers 14a, 14b, 14d and 16a are: the scene holds one body at rest, and the numbers are the
engine's, read from the QED series (anomaly.py), the Klein-Nishina formula (klein_nishina.py) and the records of
simulation/datasets (electron_anomaly.py, kusch_foley.py) and physics/kinematics/records.py (Fan 2023).
"""

import math

from physics.kinematics import records
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from physics.fields.qed import anomaly, klein_nishina
from physics.fields.qed.constants import (
    ALPHA,
    ALPHA_UNCERTAINTY,
    ELECTRON_REST_ENERGY_MEV,
    QED_TERMS,
)
from simulation.epistemic.data import ModelError
from simulation.datasets.kusch_foley import KUSCH_FOLEY_1948, KUSCH_FOLEY_ANOMALY
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)  # a positive horizon for the lessons' previews; the numbers are the engine's
MEASURED_ANOMALY = records.G_FACTOR_ANOMALY  # Fan et al. 2023, a_e = 0.00115965218059 +- 1.3e-13 (records.py)
TEN = 10.0  # the alternate universe's fine-structure constant is ten times ours
ORDERS = (1, 2, 3)  # the series known in this tier (A17b.1): order 3 is the last with a coefficient here
PHOTON_MEV = (0.001, 0.01, 0.1, 0.5, 1.0, 10.0)  # the sweep's photon energies, MeV
BREAKDOWN_MEV = 0.5  # MeV: a photon of the electron rest energy's size, where Thomson's limit is no longer near


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))


def electron_anomaly(scene):
    _at_rest(scene, "Electron, g - 2 from the series")


def kusch_foley(scene):
    _at_rest(scene, "Electron beam, Kusch and Foley")


def klein_nishina_sweep(scene):
    _at_rest(scene, "Photon on a free electron, energy swept")


def thomson_breakdown(scene):
    _at_rest(scene, "Photon of 0.5 MeV on an electron")


def alpha_ten_times(scene):
    _at_rest(scene, "Electron in a universe with ten times alpha")


# --- the QED series for the electron's anomaly (A17b.1) -----------------------------------------------------------------

def series(alpha, order):
    """a_e to the given order in alpha/pi, from the mass-independent terms (anomaly.py)."""
    return anomaly.qed_anomaly(alpha, order)


NEXT_COEFFICIENT = {1: anomaly.COEFFICIENTS[2], 2: anomaly.COEFFICIENTS[3],
                    3: QED_TERMS["A4"].value.value}  # A_4 from the printed record (Aoyama, Kinoshita and Nio 2018)


def omitted_term(alpha, order):
    """The first omitted term of the series after `order`, in absolute value: |A_{n+1}| (alpha/pi)^(n+1)."""
    return abs(NEXT_COEFFICIENT[order]) * (alpha / math.pi) ** (order + 1)


def theory_row(order):
    """The series to `order` as a prediction with its alpha uncertainty, and its first omitted term as the model error."""
    value = series(ALPHA, order)
    uncertainty = anomaly.qed_anomaly_uncertainty(ALPHA, ALPHA_UNCERTAINTY, order)
    size = omitted_term(ALPHA, order)
    return Quantity(value, DIMENSIONLESS, radius=uncertainty), size


def anomaly_evidence(scene):
    """The series to orders 1, 2 and 3 beside Fan's measurement, each with its first omitted term (A17b.1; A0.40)."""
    rows = []
    for order in ORDERS:
        prediction, size = theory_row(order)
        model = ModelError(Quantity(size, DIMENSIONLESS), "first omitted term",
                           f"the term of order {order + 1}: |A_{order + 1}| (alpha/pi)^{order + 1} (A17b.1)")
        rows.append((f"QED series to order {order} (A17b.1)", prediction, MEASURED_ANOMALY, model))
    return rows


# --- Kusch and Foley's measurement against Schwinger's first term (1948) ------------------------------------------------

def schwinger_first_term():
    """A_1 alpha / pi = alpha / 2 pi, the first term of the series (Schwinger 1948)."""
    return series(ALPHA, 1)


def kusch_foley_evidence(scene):
    """Schwinger's first term beside Kusch and Foley's 1948 anomaly, with the first omitted term as the model error."""
    prediction = Quantity(schwinger_first_term(), DIMENSIONLESS, radius=anomaly.qed_anomaly_uncertainty(
        ALPHA, ALPHA_UNCERTAINTY, 1))  # fmt: skip
    model = ModelError(Quantity(omitted_term(ALPHA, 1), DIMENSIONLESS), "first omitted term",
                       "the term of order 2: |A_2| (alpha/pi)^2 (A17b.1)")
    return [("Schwinger's first term, alpha / 2 pi (1948)", prediction, KUSCH_FOLEY_1948[KUSCH_FOLEY_ANOMALY], model)]


# --- the Klein-Nishina cross-section (Klein and Nishina 1929) -----------------------------------------------------------

def ratio_to_thomson(photon_mev):
    """sigma_KN / sigma_T at the photon energy E, in MeV: the Klein-Nishina cross-section over Thomson's 8 pi r_e^2 / 3."""
    k = photon_mev / ELECTRON_REST_ENERGY_MEV
    return klein_nishina.klein_nishina_over_re2(k) / (8.0 * math.pi / 3.0)


def sweep_table():
    """sigma_KN / sigma_T at each photon energy of PHOTON_MEV."""
    return [(energy, ratio_to_thomson(energy)) for energy in PHOTON_MEV]


# --- the universe with ten times alpha --------------------------------------------------------------------------------

def ten_alpha():
    return TEN * ALPHA


def ten_alpha_series():
    """a_e to orders 1, 2 and 3 with alpha ten times ours: the series' terms fall by a factor of about 20 per order."""
    return [series(ten_alpha(), order) for order in ORDERS]


def _preset(key, name, description, build, evidence=None):
    return Preset(key, name, description, build, focus=None, view="systems", tier="17b", evidence=evidence)


TIER17B_PRESETS = [
    _preset("ELECTRON_ANOMALY", "The electron's g - 2: the QED series to order 3 beside Fan's 2023 measurement",
            "Schwinger's alpha/2 pi and the next two terms of the QED series, with each truncation's first omitted term as its "
            "model error: order 3 agrees with the measured anomaly 0.00115965218 to under one standard uncertainty.",
            electron_anomaly, anomaly_evidence),
    _preset("KUSCH_FOLEY_1948", "Kusch and Foley, 1948: the anomaly found by the atomic beam",
            "The first measurement of the electron's anomaly, 0.00119 +- 0.00005, beside Schwinger's first term alpha/2 pi = "
            "0.00116141: 0.6 standard uncertainties apart, with the record's convention not read.",
            kusch_foley, kusch_foley_evidence),
    _preset("KLEIN_NISHINA_SWEEP", "The Klein-Nishina cross-section against the photon's energy",
            "The cross-section of a photon on a free electron from 1 keV to 10 MeV: each step in energy falls below Thomson's "
            "value, to 8 per cent of it at 10 MeV.",
            klein_nishina_sweep),
    _preset("THOMSON_BREAKDOWN", "Thomson's cross-section breaks down by half at the electron's rest energy",
            "At a photon energy of 0.5 MeV the Klein-Nishina cross-section is 0.43 of Thomson's classical value: the "
            "low-energy limit is no longer near.",
            thomson_breakdown),
    _preset("ALPHA_TEN_TIMES", "A universe with ten times the fine-structure constant: the anomaly's series still converges",
            "With alpha ten times ours, the anomaly's terms are 0.01161, -0.00018 and 0.000015: the series still "
            "converges, to 0.01145 at order 3.",
            alpha_ten_times),
]
