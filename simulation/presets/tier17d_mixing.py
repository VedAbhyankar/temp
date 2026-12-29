"""Tier 17d's mixing and running presets: FIRST_ROW_UNITARITY, OCTET_GMO_RESIDUAL and ALPHA_S_RUNNING (slice 21).

Calculator presets, as the other 17d presets are: each scene holds one body at rest, and stops after one second, since the
CKM sums, the octet residual and the running coupling are closed forms with no motion in them. The numbers in each explainer
are the engine's (ckm.py, octet.py, running.py), and the records they are set beside are in simulation/datasets/ckm.py and
simulation/datasets/octet.py.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.core.units_energy import JOULE
from physics.fields.standard_model import ckm, octet, running
from physics.fields.standard_model.constants import GEV
from simulation.epistemic.data import Measurement
from simulation.datasets.ckm import CKM, PDG_CKM
from simulation.datasets.octet import MEV, OCTET, PDG_BARYON
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the calculation it shows: the sandbox has something to show, and
    the closed forms do not move with it."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def first_row_at_rest(scene):
    _at_rest(scene, "CKM first row, tree level: no motion")


def octet_at_rest(scene):
    _at_rest(scene, "baryon octet, the Gell-Mann–Okubo relation: no motion")


def alpha_s_at_rest(scene):
    _at_rest(scene, "strong coupling at m_Z, run down to m_τ: no motion")


def first_row_evidence(scene):
    """Unitarity's 1 against the first row's sum, from the PDG's elements with σ propagated linearly, and against the
    PDG's own sum of the same elements (section 12.4). The model's error is zero: the tree relation is the unitarity of the three-generation matrix,
    and the sum is the data's (A17d.11)."""
    total = ckm.first_row_sum()
    sigma = ckm.first_row_sigma()
    derived = Measurement(
        "first row, |V_ud|² + |V_us|² + |V_ub|² from the elements", Quantity(total.value, DIMENSIONLESS),
        Quantity(sigma, DIMENSIONLESS), PDG_CKM,
        "derived from the three printed elements, σ propagated linearly (A17d.11)", "stated")
    return [
        ("unitarity's 1 against the first row's sum from the elements", Quantity(1.0, DIMENSIONLESS), derived),
        ("unitarity's 1 against the PDG's own first-row sum", Quantity(1.0, DIMENSIONLESS),
         CKM["first row, the PDG's sum of the elements"]),
    ]  # fmt: skip


def octet_evidence(scene):
    """The residual against its model error: the relation holds at zero, widened by the labelled second-order SU(3)
    breaking (A17d.12). The measured residual is the half-form, in MeV, with the isospin averages' σ."""
    residual = octet.gmo_residual()
    measured = Measurement(
        "GMO residual, half-form: (m_N + m_Ξ) − (3m_Λ + m_Σ)/2", residual.value * MEV, residual.sigma * MEV,
        PDG_BARYON, "from the isospin averages of the PDG 2024 masses (octet.py)", "stated")
    return [
        ("zero residual, widened by the labelled model error", Quantity(0.0, JOULE).widened_by(residual.model_error * MEV),
         measured),
    ]  # fmt: skip


def alpha_s_evidence(scene):
    """No rows: α_s(m_τ) is not measured in this preset (the PDG's τ-decay determination is to read), so a verdict would
    compare the running with nothing. The model error of the running is stated in the explainer."""
    return []


def table(scales_gev):
    """(Q, one-loop α_s, the two-loop model error) at each scale in GeV, from m_Z (A17d.13)."""
    rows = []
    for q in scales_gev:
        result = running.alpha_s(q, order=1)
        rows.append((q, result.value, result.sigma, result.two_loop, result.model_error))
    return rows


FIRST_ROW_UNITARITY = Preset(
    "FIRST_ROW_UNITARITY",
    "The CKM matrix's first row against unity",
    "The first row's sum |V_ud|² + |V_us|² + |V_ub|² from the PDG's three elements, 0.998363 with σ 0.00073, beside unity: "
    "2.2 σ short, and the PDG's own 2.3 σ from the same elements.",
    first_row_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=first_row_evidence,
)

OCTET_GMO_RESIDUAL = Preset(
    "OCTET_GMO_RESIDUAL",
    "The baryon octet's Gell-Mann–Okubo residual",
    "2(m_N + m_Ξ) = 3m_Λ + m_Σ with the PDG 2024 masses: the half-form residual is −12.90 MeV with σ 0.11 MeV, inside its "
    "labelled second-order model error of 13.7 MeV.",
    octet_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=octet_evidence,
)

ALPHA_S_RUNNING = Preset(
    "ALPHA_S_RUNNING",
    "The strong coupling run from m_Z down to m_τ",
    "α_s from α_s(m_Z) = 0.1180 ± 0.0009 down to the τ mass, one loop through the quark thresholds at c, b and t, with the "
    "two-loop term beside it: 0.2794 at one loop, 0.313 at two, at m_τ.",
    alpha_s_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=alpha_s_evidence,
)

TIER17D_MIXING_PRESETS = [FIRST_ROW_UNITARITY, OCTET_GMO_RESIDUAL, ALPHA_S_RUNNING]
