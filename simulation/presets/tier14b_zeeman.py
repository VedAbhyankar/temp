"""Tier 14b.3's presets: the Zeeman effect of hydrogen in a uniform field, as a family. ZEEMAN_BASE_CASE sets the 2p
states' shifts at one tesla beside the bohr magneton of NIST's CODATA 2022 value; ZEEMAN_HALPHA_TRIPLET shows H-alpha's
normal triplet with the polarisation of its components; ZEEMAN_FIELD_SWEEP runs the field from 0 to 5 T and states where
the normal pattern breaks down, at 0.78371 T. Each explainer reads its numbers from zeeman.py, the calculator's run, with
the model errors carried.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier14b_atom import zeeman
from simulation.datasets.bohr_magneton import BOHR_MAGNETON_CODATA, JOULE_PER_TESLA
from simulation.presets.preset import Preset
from simulation.presets.tier14b_series import _calculator

ONE_SECOND = decimal("1", SECOND)


def base_evidence(scene):
    """The derived bohr magneton, e h / 4 pi m_e from the CODATA 2022 record, beside NIST's printed CODATA 2022 value
    (JCGM 100:2008, 5.1.2: the separation is in standard uncertainties of the measurement)."""
    measurement = list(BOHR_MAGNETON_CODATA.measurements.values())[0]
    prediction = decimal(f"{zeeman.bohr_magneton():.12e}", JOULE_PER_TESLA)
    return [("Bohr magneton from the record, e h / 4 pi m_e", prediction, measurement)]


TIER14B_ZEEMAN_PRESETS = [
    Preset(
        "ZEEMAN_BASE_CASE",
        "Zeeman base case: the 2p states at one tesla, and the bohr magneton beside NIST's",
        "Hydrogen's 2p states in a uniform field of one tesla. The first-order term splits the three m states by "
        "mu_B B m, 0.466864 cm^-1 per unit of m. The bohr magneton, derived from the CODATA 2022 record, lies 0.013 "
        "standard uncertainties from NIST's printed value.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=base_evidence,
    ),
    Preset(
        "ZEEMAN_HALPHA_TRIPLET",
        "H-alpha in one tesla: the normal triplet, its polarisations and the Larmor step",
        "The 3 - 2 line of hydrogen at one tesla. Its components lie at -k, 0 and +k, with k = 0.466864 cm^-1 = "
        "0.0201196 nm: the Delta m = 0 component is pi, the Delta m = +-1 components sigma. The step is the Larmor "
        "frequency over 2 pi, 13.996 GHz.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=None,
    ),
    Preset(
        "ZEEMAN_FIELD_SWEEP",
        "The field sweep from 0 to 5 T: the normal step linear in B, and the breakdown at 0.78371 T",
        "The triplet's step at fields from 0 to 5 T. It is linear in the field. Below 0.78371 T the weak-field limit holds "
        "and the anomaly of the spin is 0.80 of the step; above it the Paschen-Back limit holds, and the components are "
        "triplets displaced by the fine structure of their levels.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=None,
    ),
]
