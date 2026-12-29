"""Tier 17d's calculator presets: COUNTING_NEUTRINOS, Z_WIDTH_BUDGET and W_MASS_AT_TREE_LEVEL.

Calculator presets, as Tier 14d's are: each scene holds one body at rest, the boson the explainer describes,
and stops after one second, since the widths and the masses are closed forms with no motion in them. The
numbers in each explainer are the engine's (widths.py, wmass.py), and the records they are set beside are in
simulation/datasets/electroweak.py.
"""

import math

from mathematics.core.units_energy import JOULE
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from physics.fields.standard_model.constants import (
    ALPHA_MZ,
    ALPHA_S_Z,
    ALPHA_ZERO,
    FERMI_CONSTANT,
    GEV,
    Z_REST_ENERGY,
)
from physics.fields.standard_model.widths import (
    neutrino_lepton_ratio,
    neutrino_width,
    partial_widths,
    total_width_for_kinds,
)
from physics.fields.standard_model.wmass import loop_residual, tree_w_mass
from simulation.epistemic.data import Measurement
from simulation.datasets.electroweak import ELECTROWEAK, LEP, MEV
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)
SIN2_EFF = ELECTROWEAK["sin2 theta eff"].value.value  # 0.23153, the effective angle (A17d.1)
INVERSE_ALPHA_MZ = ELECTROWEAK["inverse alpha at m_Z"].value.value  # 127.930, PDG 2024


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the boson the explainer describes: the sandbox has
    something to show, and the widths and masses are the closed forms, which its motion does not touch."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def z_boson_at_rest(scene):
    _at_rest(scene, "Z boson at rest, 91.1876 GeV")


def w_boson_at_rest(scene):
    _at_rest(scene, "W boson at rest, tree level")


def mev(quantity):
    """An energy in MeV, as a number."""
    return (quantity / MEV).value


def gev(quantity):
    """An energy in GeV, as a number."""
    return (quantity / GEV).value


def open_widths():
    """(species, Γ_ff) for each channel open at m_Z, the top quark out, the quarks with (1 + α_s/π) (A17d.1)."""
    return partial_widths(Z_REST_ENERGY, FERMI_CONSTANT, SIN2_EFF, ALPHA_S_Z)


def width_of(name):
    for fermion, width in open_widths():
        if fermion.name == name:
            return width
    raise KeyError(f"no open channel {name!r}")


def total_width(kinds=3):
    """Γ_Z at tree level with this many light neutrino kinds (A17d.1)."""
    return total_width_for_kinds(Z_REST_ENERGY, FERMI_CONSTANT, SIN2_EFF, ALPHA_S_Z, kinds)


def one_neutrino_width():
    """Γ_νν, one kind of neutrino, at tree level (A17d.1)."""
    return neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT)


def ratio_nu(sin2=SIN2_EFF):
    """N_ν by the ratio method, R_inv over the tree Γ_νν/Γ_ℓℓ at this angle (A17d.1)."""
    return ELECTROWEAK["R_inv"].value.value / neutrino_lepton_ratio(sin2)


def ratio_method_measurement():
    """N_ν from LEP's R_inv, derived here: its σ is R_inv's over the tree ratio, and the angle's ±0.00016
    shift is added in quadrature. Derived in code from LEP's figures; LEP gives no such number."""
    ratio = neutrino_lepton_ratio(SIN2_EFF)
    value = ratio_nu()
    sigma_r = ELECTROWEAK["R_inv"].sigma.value / ratio
    sigma_angle = abs(ratio_nu(SIN2_EFF + ELECTROWEAK["sin2 theta eff"].sigma.value) - value)
    return Measurement(
        "N_nu, the ratio method",
        Quantity(value, DIMENSIONLESS),
        Quantity(math.hypot(sigma_r, sigma_angle), DIMENSIONLESS),
        LEP,
        "derived: R_inv = 5.943 ± 0.016 (eq. 7.7) over the tree ratio at sin²θ_eff = 0.23153 ± 0.00016",
        "stated",
    )


def tree_w_mass_at(inverse_alpha):
    """m_W at tree level with α = 1/inverse_alpha at m_Z (A17d.1)."""
    alpha = ALPHA_MZ * (INVERSE_ALPHA_MZ / inverse_alpha)  # the same α as ALPHA_MZ at 127.930
    return tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, alpha)


def counting_evidence(scene):
    """The tree Γ_inv carries its model error (item 72): the radiative corrections it leaves out, estimated from the
    Standard Model's Γ_inv as LEP quotes it (501.7 MeV) as |SM - tree|, as the Γ_Z row of z_width_evidence does."""
    tree = 3 * one_neutrino_width()
    correction = abs(ELECTROWEAK["SM invisible width"].value - tree)  # the tree's model error, a sourced estimate
    return [
        ("Γ_inv at three kinds, tree level, its model error the SM's correction", tree.widened_by(correction),
         ELECTROWEAK["invisible width"]),
        ("N_nu = 3, the Standard Model", Quantity(3.0, DIMENSIONLESS), ratio_method_measurement()),
        ("N_nu = 3, the Standard Model", Quantity(3.0, DIMENSIONLESS), ELECTROWEAK["N_nu"]),
    ]  # fmt: skip


def z_width_evidence(scene):
    """The tree total carries its model error (item 72): the radiative corrections it leaves out, estimated from the
    full Standard Model's Γ_Z (PDG 2026, Table 10.4) as |full - tree|. The charged lepton's tree width has no sourced
    estimate of its own correction, so it gives no row (its gap is stated in the explainer as a residual)."""
    full = ELECTROWEAK["Z total width, full SM"]
    tree = total_width(3)
    correction = abs(full.value - tree)  # the tree's model error, a sourced estimate
    return [
        ("Γ_Z, tree level, its model error the full SM's correction", tree.widened_by(correction),
         ELECTROWEAK["Z total width"]),
        ("Γ_Z, full Standard Model", Quantity(full.value.value, JOULE, radius=full.sigma.value),
         ELECTROWEAK["Z total width"]),
    ]  # fmt: skip


def w_mass_evidence(scene):
    """No rows: the tree-level m_W's model error is the loop correction Δr, and no theory value of it is recorded, so
    a verdict without it would carry no model error (item 72). The residuals are stated in the explainer."""
    return []


COUNTING_NEUTRINOS = Preset(
    "COUNTING_NEUTRINOS",
    "Counting neutrinos through the Z's width",
    "The Z at rest and its width with two, three and four light neutrino kinds, beside LEP's invisible width "
    "of 499.0 MeV and LEP's ratio method, which gives N_nu = 2.9877 with σ 0.0080 at tree level.",
    z_boson_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=counting_evidence,
)

Z_WIDTH_BUDGET = Preset(
    "Z_WIDTH_BUDGET",
    "The Z's width, channel by channel",
    "Each open channel's partial width at tree level, their sum, and the gap of 14.7 MeV to LEP's 2495.2 MeV: "
    "the radiative corrections the tree level leaves out.",
    z_boson_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=z_width_evidence,
)

W_MASS_AT_TREE_LEVEL = Preset(
    "W_MASS_AT_TREE_LEVEL",
    "The W mass at tree level",
    "The W mass from G_F, α(m_Z) and m_Z at tree level, 79.83 GeV, beside the world average 80.3625 GeV and "
    "CDF's 80.4335 GeV, with the loop correction Δr that would close the gap.",
    w_boson_at_rest,
    focus=None,
    view="systems",
    tier="17d",
    evidence=w_mass_evidence,
)

TIER17D_PRESETS = [COUNTING_NEUTRINOS, Z_WIDTH_BUDGET, W_MASS_AT_TREE_LEVEL]
