"""The Z boson's tree-level partial widths to a fermion pair, and its total width (A17d.1).

The Z couples to a fermion through g_V = T3 − 2 Q sin²θ_W and g_A = T3. Its width into a
massless pair of one species is

    Γ_ff = N_c G_F m_Z³ (g_V² + g_A²) / (6 √2 π),

so a neutrino (g_V = g_A = 1/2, N_c = 1) gives Γ_νν = G_F m_Z³ / (12 √2 π). A quark pair
takes the first-order QCD factor (1 + α_s/π). The total sums every species whose rest energy
lies below m_Z/2, so the top quark is out and each neutrino kind is counted.
"""

TIER = (17, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity, sqrt
from mathematics.core.units_energy import JOULE
from physics.fields.standard_model.fermions import FERMIONS, NEUTRINO


def couplings(fermion, sin2_w):
    """(g_V, g_A) = (T3 − 2 Q sin²θ_W, T3) of a fermion, dimensionless (A17d.1)."""
    g_v = (sin2_w * (-2.0 * fermion.charge)) + fermion.t3
    return g_v, fermion.t3


def neutrino_width(z_energy, fermi_constant):
    """Γ_νν = G_F m_Z³ / (12 √2 π), one kind of neutrino, at tree level (A17d.1)."""
    return fermi_constant * z_energy**3 / (12.0 * math.sqrt(2.0) * math.pi)


def partial_width(fermion, z_energy, fermi_constant, sin2_w, alpha_s=None):
    """Γ_ff of a species, its N_c colours counted; a quark takes (1 + α_s/π) when alpha_s is given."""
    g_v, g_a = couplings(fermion, sin2_w)
    x = (fermion.mass / z_energy) ** 2  # m² / m_Z², the final fermion's mass ratio (A17d.1)
    phase = sqrt((x * -4.0) + 1.0) * (
        ((x * 2.0) + 1.0) * (g_v * g_v) + ((x * -4.0) + 1.0) * (g_a * g_a)
    )  # the phase space and helicity factor of a massive pair (A17d.1)
    width = (
        fermion.colours
        * fermi_constant
        * z_energy**3
        * phase
        / (6.0 * math.sqrt(2.0) * math.pi)
    )
    if fermion.quark and alpha_s is not None:  # A17d.1: the QCD factor, first order in α_s
        width = width * (1.0 + alpha_s / math.pi)
    return width


def neutrino_lepton_ratio(sin2_w):
    """Γ_νν/Γ_ℓℓ at tree level, a massless charged lepton: (1/2)/(g_V² + g_A²) (A17d.1).

    The common factor G_F m_Z³/(6√2π), and with it the loops' common ρ, cancels in the ratio.
    """
    lepton = FERMIONS[0]  # the electron; its mass ratio (m_e/m_Z)² ≈ 3e-11 is left out (A17d.1)
    nu_v, nu_a = couplings(NEUTRINO, sin2_w)
    g_v, g_a = couplings(lepton, sin2_w)
    return (nu_v * nu_v + nu_a * nu_a) / ((g_v * g_v) + g_a * g_a)


def partial_widths(z_energy, fermi_constant, sin2_w, alpha_s):
    """(species, Γ_ff) for each fermion lighter than m_Z/2, the top quark left out (A17d.1)."""
    open_species = []
    for fermion in FERMIONS:
        if fermion.mass < z_energy / 2.0:  # A17d.1: the cut at m_Z/2 on the rest energy
            width = partial_width(fermion, z_energy, fermi_constant, sin2_w, alpha_s)
            open_species.append((fermion, width))
    return open_species


def total_width(z_energy, fermi_constant, sin2_w, alpha_s):
    """Γ_Z at tree level: the sum of the open partial widths, in joules (A17d.1)."""
    total = Quantity(0.0, JOULE)
    for _, width in partial_widths(z_energy, fermi_constant, sin2_w, alpha_s):
        total = total + width
    return total



def total_width_for_kinds(z_energy, fermi_constant, sin2_w, alpha_s, kinds):
    """Γ_Z at tree level with `kinds` light neutrino species (A17d.1): the charged and quark channels as in
    total_width, and the neutrinos at kinds × Γ_νν. With three kinds it is total_width. A count other than
    three is a counterfactual, set beside LEP's count."""
    if kinds < 0 or kinds != int(kinds):  # A17d.1: the count of kinds is a whole number, none negative
        raise ValueError(f"a number of neutrino kinds is a whole number, not {kinds!r} (A17d.1)")
    total = Quantity(0.0, JOULE)
    for fermion, width in partial_widths(z_energy, fermi_constant, sin2_w, alpha_s):
        if fermion.charge != 0.0:  # the neutrinos are counted by their number, below
            total = total + width
    return total + neutrino_width(z_energy, fermi_constant) * float(kinds)
