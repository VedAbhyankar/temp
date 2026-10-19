"""The classic estimate of Big Bang nucleosynthesis (Tier 18b, slice 8): the helium fraction from the freeze-out of the
neutron-to-proton ratio, its free decay, and the deuterium bottleneck, before any reaction network.

The chain, in the order the early universe runs it:

1. The expansion of the radiation era: H = sqrt(8 pi^3 g_* / 90) T^2 / M_Pl, with g_* = 10.75 (A18b.1), and t = 1/(2H).
2. The weak rate Gamma = C G_F^2 T^5 (A18b.2). The neutron-proton ratio is held by it until Gamma = H, at T_f. The
   prefactor C is taken as 1, the standard form's order of magnitude; its true value is the model error of the estimate
   (see the module's notes and the tests): C near 8.7 is needed for n/p = 1/6 at T_f.
3. At freezing n/p = exp(-Q/T_f), with Q = m_n - m_p (CODATA 2022). The free neutrons decay with tau_n = 879.4 s
   until deuterium survives, at T_D (A18b.4): the photons above its binding energy B_D fall to the baryons' number,
   e^(-x) (x^2 + 2x + 2) = 2 zeta(3) eta, with x = B_D / T_D.
4. All the neutrons that survive are bound into He-4 (A18b.5): Y_p = 2 (n/p)/(1 + n/p) at T_D.

The baryon-to-photon ratio eta = 273.9 Omega_b h^2 x 10^-10 (the PDG BBN review's conversion, read in its text). Each
number is a proven range or a labelled estimate, as the module's assumptions state.
"""

import math

from engine.tier5_gravitation.units import G

# --- sources, read where stated ---
NEUTRON_MEV = 939.56542194  # m_n c^2, CODATA 2022 (NIST, read: 939.565 421 94 (48) MeV)
PROTON_MEV = 938.27208943  # m_p c^2, CODATA 2022 (NIST, read: 938.272 089 43 (29) MeV)
DEUTERON_MEV = 1875.61294500  # m_d c^2, CODATA 2022 (NIST, read: 1875.612 945 00 (58) MeV)
NEUTRON_PROTON_MASS_DIFFERENCE_MEV = NEUTRON_MEV - PROTON_MEV  # Q = 1.29333251 MeV, uncertainty 0.56 keV (A18b.2)
DEUTERON_BINDING_MEV = PROTON_MEV + NEUTRON_MEV - DEUTERON_MEV  # B_D = 2.224566 MeV (A18b.4)
NEUTRON_LIFETIME_S = 879.4  # tau_n, PDG 2024 BBN review, section 24.3 (read in its text): 879.4 +- 0.6 s
ETA_PER_OMEGA_B_H2 = 273.9  # eta_10 = 273.9 Omega_b h^2 (PDG 2024 BBN review, read in its text) (A18b.3)
GF_PER_GEV_SQUARED = 1.1663785e-5  # the Fermi constant, PDG 2026, as Tier 17d's constants.py reads it (A18b.2)
ZETA_3 = 1.2020569031595942  # Apéry's constant; the test checks it by series to 1e-9

# --- constants that follow from exact SI values and Newton's G (as Tier 19's units read them) ---
HBAR_J_S = 1.054571817e-34  # J s, exact (SI 2019 h / 2 pi)
GEV_J = 1.602176634e-10  # J, exact (SI 2019)
HBAR_GEV_S = HBAR_J_S / GEV_J  # hbar in GeV s: 6.58212e-25
SPEED_OF_LIGHT = 299792458.0  # m/s, exact
PLANCK_MASS_GEV = math.sqrt(HBAR_J_S * SPEED_OF_LIGHT / G.value) * SPEED_OF_LIGHT**2 / GEV_J  # M_Pl c^2 in GeV, 1.22e19

G_STAR = 10.75  # g_*: photons, e+ e- and three neutrinos at the time of freeze-out (A18b.1)
EXPANSION_COEFFICIENT = math.sqrt(8.0 * math.pi**3 / 90.0)  # H = 1.66045 sqrt(g_*) T^2 / M_Pl (A18b.1)


def expansion_rate_per_s(t_mev, g_star=G_STAR):
    """H(T) in the radiation era, in s^-1, at T in MeV (A18b.1)."""
    if not t_mev > 0.0:
        raise ValueError("A18b.1: a temperature is positive")
    t_gev = 1.0e-3 * t_mev
    return EXPANSION_COEFFICIENT * math.sqrt(g_star) * t_gev**2 / PLANCK_MASS_GEV / HBAR_GEV_S


def time_s(t_mev, g_star=G_STAR):
    """The age at temperature T in the radiation era, t = 1/(2H), in seconds (A18b.1)."""
    return 1.0 / (2.0 * expansion_rate_per_s(t_mev, g_star))


def weak_rate_per_s(t_mev, prefactor=1.0):
    """Gamma = C G_F^2 T^5 in s^-1 at T in MeV (A18b.2): the standard form, C = prefactor (labelled, see the docstring)."""
    if not t_mev > 0.0 or not prefactor > 0.0:
        raise ValueError("A18b.2: a temperature and the prefactor are positive")
    t_gev = 1.0e-3 * t_mev
    return prefactor * GF_PER_GEV_SQUARED**2 * t_gev**5 / HBAR_GEV_S


def freeze_out_temperature_mev(prefactor=1.0, g_star=G_STAR):
    """T_f where Gamma = H, from T^3 = sqrt(8 pi^3 g_*/90) M_Pl^-1 / (C G_F^2) (A18b.2), in MeV."""
    if not prefactor > 0.0:
        raise ValueError("A18b.2: the prefactor is positive")
    t_gev_cubed = EXPANSION_COEFFICIENT * math.sqrt(g_star) / (prefactor * GF_PER_GEV_SQUARED**2 * PLANCK_MASS_GEV)
    return 1.0e3 * t_gev_cubed ** (1.0 / 3.0)


def neutron_proton_ratio_at_freeze_out(t_f_mev=None):
    """exp(-Q/T_f): the neutron-to-proton ratio at freeze-out (A18b.2); T_f defaults to the standard form's."""
    if t_f_mev is None:
        t_f_mev = freeze_out_temperature_mev()
    return math.exp(-NEUTRON_PROTON_MASS_DIFFERENCE_MEV / t_f_mev)


def baryon_to_photon_eta(omega_b_h2):
    """eta = 273.9 Omega_b h^2 x 10^-10, the baryon-to-photon ratio (A18b.3)."""
    if not omega_b_h2 > 0.0:
        raise ValueError("A18b.3: the baryon density is positive")
    return ETA_PER_OMEGA_B_H2 * omega_b_h2 * 1.0e-10


def deuterium_temperature_mev(eta):
    """T_D where the photons above the deuteron's binding equal the baryons (A18b.4): e^-x (x^2 + 2x + 2) = 2 zeta(3) eta,
    x = B_D / T_D, solved by bisection in x (the left side falls with x)."""
    if not 0.0 < eta < 1.0:
        raise ValueError("A18b.4: the baryon-to-photon ratio lies in (0, 1)")
    target = 2.0 * ZETA_3 * eta
    low, high = 1.0, 200.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if math.exp(-mid) * (mid * mid + 2.0 * mid + 2.0) > target:
            low = mid
        else:
            high = mid
    return DEUTERON_BINDING_MEV / (0.5 * (low + high))


def helium_mass_fraction_from_freeze_out(t_f_mev, eta, g_star=G_STAR):
    """Y_p = 2 (n/p)/(1 + n/p) at T_D, with n/p = exp(-Q/T_f) decayed by exp(-(t_D - t_f)/tau_n) (A18b.5)."""
    n_over_p_f = neutron_proton_ratio_at_freeze_out(t_f_mev)
    t_d_mev = deuterium_temperature_mev(eta)
    elapsed = time_s(t_d_mev, g_star) - time_s(t_f_mev, g_star)
    n_over_p_d = n_over_p_f * math.exp(-elapsed / NEUTRON_LIFETIME_S)
    return 2.0 * n_over_p_d / (1.0 + n_over_p_d)
