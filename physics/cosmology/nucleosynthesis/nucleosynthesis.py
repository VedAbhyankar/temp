"""The classic estimate of Big Bang nucleosynthesis (Tier 18b, slice 8): the helium fraction from the freeze-out of the
neutron-to-proton ratio, its free decay, and the deuterium bottleneck, before any reaction network.

The chain, in the order the early universe runs it:

1. The radiation era through the e+ e- annihilation: H = sqrt(8 pi^3 g_rho(T) / 90) T^2 / M_Pl, with g_rho(T) from the
   pairs' Fermi-Dirac integrals and T_nu a constant, and the age by the conservation of the photons' and pairs' entropy
   (A18b.1); g_rho runs from 10.75 to 3.363.
2. The weak rate, from Fermi's theory (A18b.2). The neutron decay n -> p e- nu-bar has, with the V-A matrix element and
   the axial coupling g_A (the nucleon's current with its g_A), a differential rate

       dGamma = K E_e p_e (Q - E_e)^2 F(E_e) dE_e,   K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3),

   with the Fermi function F(E) = x / (1 - e^-x), x = 2 pi alpha E / p (the daughter's charge attracts the electron),
   E the electron's total energy, p its momentum, and Q = m_n - m_p. The neutron's lifetime is
   1/tau_n = K m_e^5 f / hbar with f = int_1^{W_0} w sqrt(w^2 - 1)(W_0 - w)^2 F(w) dw, W_0 = Q/m_e; the Fermi function
   gives f = 1.6887, the standard value (checked in the tests). The same coupling K multiplies the thermal integrals of
   the four processes at T: n + nu_e -> p + e-, n + e+ -> p + nu-bar and the decay n -> p e- nu-bar, with the
   electron's energy E (total), its momentum p = sqrt(E^2 - m_e^2), the Fermi-Dirac factors of the bath (zero chemical
   potentials), and the neutrino's energy from energy conservation:

       J_decay  = int_m^Q E p (Q - E)^2 (1 - f_e(E)) (1 - f_nu(Q - E)) dE,
       J_ecap   = int_m^inf E p (E + Q)^2 f_e(E) (1 - f_nu(E + Q)) dE,
       J_nucap  = int_max(m,Q)^inf E p (E - Q)^2 (1 - f_e(E)) f_nu(E - Q) dE,

   with f_e and f_nu the Fermi-Dirac factors at T, and m = m_e. The reverse processes follow by detailed balance:
   Gamma_{p->n} = e^(-Q/T) Gamma_{n->p}. In the massless limit (m -> 0 at T >> m_e), each capture integral is
   int x^4 f (1 - f) dx = 7 pi^4 / 30, so one channel gives K T^5 (7 pi^4/30) = (7 pi / 60)(1 + 3 g_A^2) G_F^2 V_ud^2 T^5,
   the form the brief names, and the four processes give four times that. At freeze-out the electron mass is not
   negligible (m_e / T is about 0.7), so the integrals keep it: the massless value is the tests' limit only.
   Model errors, labelled and not computed here: the radiative corrections of the neutron decay (about +3.9 per cent, to
   read), the nucleon recoil and the weak magnetism, and the thermal Coulomb corrections.
3. The sudden estimate: freeze-out where the total rate Gamma = Gamma_{n->p} (1 + e^(-Q/T)) equals H, then n/p = exp(-Q/T_f), Q = m_n - m_p
   (CODATA 2022). The free neutrons decay with tau_n = 879.4 s until deuterium survives, at T_D (A18b.4): the photons
   above its binding energy B_D fall to the baryons' number, e^(-x) (x^2 + 2x + 2) = 2 zeta(3) eta, with x = B_D / T_D.
4. All the neutrons that survive are bound into He-4 (A18b.5): Y_p = 2(n/p)/(1 + n/p) at T_D.
5. The rate equation for X_n (A18b.7), from equilibrium at 3 MeV to T_D, which drops the sudden step of 3.

The baryon-to-photon ratio eta = 273.9 Omega_b h^2 x 10^-10 (A18b.3; the PDG BBN review's conversion, read in its text).
Each number is a proven range or a labelled estimate, as the module's assumptions state.
"""

TIER = (18, "b")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from physics.kinematics.records import CODATA_2022, Source, measured
from mathematics.core.units_energy import JOULE
from physics.gravitation.units import G

# --- sources, read where stated ---
NEUTRON_MEV = 939.56542194  # m_n c^2, CODATA 2022 (NIST, read: 939.565 421 94 (48) MeV)
PROTON_MEV = 938.27208943  # m_p c^2, CODATA 2022 (NIST, read: 938.272 089 43 (29) MeV)
DEUTERON_MEV = 1875.61294500  # m_d c^2, CODATA 2022 (NIST, read: 1875.612 945 00 (58) MeV)
ELECTRON_MEV = 0.51099895069  # m_e c^2, CODATA 2022 (NIST, read: 0.510 998 950 69 (16) MeV)
# alpha, read from Tier 0's CODATA 2022 record (7.2973525643(11) x 10^-3); its range is FINE_STRUCTURE_RANGE (A18b.6)
FINE_STRUCTURE = CODATA_2022["fine-structure constant"].value.value
FINE_STRUCTURE_RANGE = CODATA_2022["fine-structure constant"].range
NEUTRON_PROTON_MASS_DIFFERENCE_MEV = NEUTRON_MEV - PROTON_MEV  # Q = 1.29333251 MeV (A18b.2)
DEUTERON_BINDING_MEV = PROTON_MEV + NEUTRON_MEV - DEUTERON_MEV  # B_D = 2.224566 MeV (A18b.4)
NEUTRON_LIFETIME_S = 879.4  # tau_n, PDG 2024 BBN review, section 24.3 (read in its text): 879.4 +- 0.6 s
NEUTRON_LIFETIME_SIGMA_S = 0.6
ETA_PER_OMEGA_B_H2 = 273.9  # eta_10 = 273.9 Omega_b h^2 (PDG 2024 BBN review, read in its text) (A18b.3)
GF_PER_GEV_SQUARED = 1.1663785e-5  # the Fermi constant, PDG 2026, as Tier 17d's constants.py reads it (A18b.2)
GF_SIGMA_PER_GEV_SQUARED = 6e-12  # its standard uncertainty, the 6 in the last digit: 1.1663785(6) x 10^-5 GeV^-2
G_A = 1.2755  # the axial coupling, post-2002 average (Czarnecki et al. 2018, arXiv:1802.01804, abstract read)
G_A_SIGMA = 0.0011
V_UD = 0.97367  # |V_ud|, superallowed average (PDG 2024 CKM review, eq. 12.7, read): 0.97367 +- 0.00032
V_UD_SIGMA = 0.00032
# The inputs as records (A18b.6): each a number in the module's GeV units, its range three standard uncertainties either side.
GF_RECORD = measured(
    "Fermi constant G_F (GeV^-2)", str(GF_PER_GEV_SQUARED), str(GF_SIGMA_PER_GEV_SQUARED), DIMENSIONLESS,
    Source("Particle Data Group, Review of Particle Physics, 2026, Electroweak model, eq. (10.24)", "1.1663785(6) x 10^-5"),
)
GF_RANGE = GF_RECORD.range
G_A_RANGE = measured(
    "axial coupling g_A", str(G_A), str(G_A_SIGMA), DIMENSIONLESS,
    Source("Czarnecki, Marciano and Sirlin 2018, arXiv:1802.01804", "abstract: g_A = 1.2755 +- 0.0011"),
).range
V_UD_RANGE = measured(
    "|V_ud|", str(V_UD), str(V_UD_SIGMA), DIMENSIONLESS,
    Source("PDG 2024, CKM quark-mixing matrix review, eq. 12.7", "superallowed average: 0.97367 +- 0.00032"),
).range
ZETA_3 = 1.2020569031595942  # Apéry's constant; the test checks it by series to 1e-9

# --- constants that follow from exact SI values and Newton's G (as Tier 19's units read them) ---
HBAR_J_S = 1.054571817e-34  # J s, exact (SI 2019 h / 2 pi)
GEV_J = 1.602176634e-10  # J, exact (SI 2019)
MEV_PER_GEV = 1.0e3
HBAR_GEV_S = HBAR_J_S / GEV_J  # hbar in GeV s: 6.58212e-25
SPEED_OF_LIGHT = 299792458.0  # m/s, exact
PLANCK_MASS_GEV = math.sqrt(HBAR_J_S * SPEED_OF_LIGHT / G.value) * SPEED_OF_LIGHT**2 / GEV_J  # M_Pl c^2 in GeV, 1.22e19

G_STAR = 10.75  # g_*: photons, e+ e- and three neutrinos at the time of freeze-out (A18b.1)
EXPANSION_COEFFICIENT = math.sqrt(8.0 * math.pi**3 / 90.0)  # H = 1.66045 sqrt(g_*) T^2 / M_Pl (A18b.1)

SIMPSON_PANELS = 2000  # the integrals' panels (even); each integrand is smooth on its range
TAIL_IN_T = 60.0  # the thermal integrals run to 60 T above their start (the Fermi factors are e^-60 there)


def _positive(name, value):
    if not value > 0.0:
        raise ValueError(f"{name} is positive, not {value}")
    return value


def _simpson(function, low, high, panels=SIMPSON_PANELS):
    """Simpson's rule on [low, high] with an even number of panels (the error falls as the fourth power of the step)."""
    if high <= low:
        return 0.0
    step = (high - low) / panels
    total = function(low) + function(high)
    for i in range(1, panels):
        total += (4.0 if i % 2 else 2.0) * function(low + i * step)
    return total * step / 3.0


def _fermi_dirac(x):
    """1/(e^x + 1) for x >= 0, the bath's factor at x = E/T (A18b.2); it is evaluated without overflow."""
    if x > 700.0:
        return 0.0
    return 1.0 / (math.exp(x) + 1.0)


def _fermi_function(energy_over_mass, momentum_over_mass, alpha=FINE_STRUCTURE):
    """The Fermi function F = x/(1 - e^-x), x = 2 pi alpha E / p, for an electron beside the daughter's unit charge."""
    x = 2.0 * math.pi * alpha * energy_over_mass / momentum_over_mass
    return x / (1.0 - math.exp(-x))


def coupling_gev_minus_four(g_a=G_A, v_ud=V_UD, g_f=GF_PER_GEV_SQUARED):
    """K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3), in GeV^-4: the decay's coupling (A18b.2)."""
    return g_f**2 * v_ud**2 * (1.0 + 3.0 * g_a**2) / (2.0 * math.pi**3)


def neutron_phase_space_factor(q_total_mev=NEUTRON_PROTON_MASS_DIFFERENCE_MEV, electron_mev=ELECTRON_MEV, coulomb=True,
                               alpha=FINE_STRUCTURE):
    """f = int_1^{W_0} w sqrt(w^2 - 1)(W_0 - w)^2 F(w) dw, with W_0 = Q/m_e (A18b.2): the neutron's phase space.

    The substitution w = 1 + s^2 removes the square-root end point. With coulomb=False, F = 1 (the bare phase space).
    alpha is the fine-structure constant of the Fermi function (A18b.6: its range is FINE_STRUCTURE_RANGE)."""
    w0 = _positive("A18b.2: Q", q_total_mev) / _positive("A18b.2: m_e", electron_mev)

    def integrand(s):
        if s == 0.0:  # the integrand carries the factor 2 s, which vanishes here while the Fermi function diverges
            return 0.0
        w = 1.0 + s * s
        p = s * math.sqrt(w + 1.0)  # sqrt(w^2 - 1)
        fermi = _fermi_function(w, p, alpha) if coulomb else 1.0
        return w * p * (w0 - w) ** 2 * fermi * 2.0 * s

    return _simpson(integrand, 0.0, math.sqrt(w0 - 1.0))


def neutron_decay_rate_per_s(g_a=G_A, v_ud=V_UD, g_f=GF_PER_GEV_SQUARED, alpha=FINE_STRUCTURE):
    """1/tau_n = K m_e^5 f / hbar, in s^-1: the neutron's decay rate from the same matrix element (A18b.2)."""
    m_e_gev = 1.0e-3 * ELECTRON_MEV
    return coupling_gev_minus_four(g_a, v_ud, g_f) * m_e_gev**5 * neutron_phase_space_factor(alpha=alpha) / HBAR_GEV_S


def thermal_destruction_mev5(t_mev, q_mev=NEUTRON_PROTON_MASS_DIFFERENCE_MEV, electron_mev=ELECTRON_MEV,
                             panels=SIMPSON_PANELS):
    """J_decay + J_ecap + J_nucap (A18b.2), in MeV^5 at temperature T in MeV: the thermal integrals of the module's
    docstring, with the electron's energy E, its momentum p, and the bath's Fermi-Dirac factors at T."""
    t = _positive("A18b.2: a temperature", t_mev)
    m = _positive("A18b.2: m_e", electron_mev)
    q = q_mev

    def momentum(e):
        return math.sqrt(max(e * e - m * m, 0.0))

    def decay(e):
        return e * momentum(e) * (q - e) ** 2 * (1.0 - _fermi_dirac(e / t)) * (1.0 - _fermi_dirac((q - e) / t))

    def positron(e):
        return e * momentum(e) * (e + q) ** 2 * _fermi_dirac(e / t) * (1.0 - _fermi_dirac((e + q) / t))

    def neutrino(e):
        return e * momentum(e) * (e - q) ** 2 * (1.0 - _fermi_dirac(e / t)) * _fermi_dirac((e - q) / t)

    decay_total = _simpson(decay, m, q, panels) if q > m else 0.0
    positron_total = _simpson(positron, m, m + TAIL_IN_T * t, panels)
    start = max(m, q)
    neutrino_total = _simpson(neutrino, start, start + TAIL_IN_T * t, panels)
    return decay_total + positron_total + neutrino_total


def expansion_rate_per_s(t_mev, g_star=G_STAR):
    """H(T) in the radiation era, in s^-1, at T in MeV (A18b.1)."""
    t_gev = 1.0e-3 * _positive("A18b.1: a temperature", t_mev)
    return EXPANSION_COEFFICIENT * math.sqrt(g_star) * t_gev**2 / PLANCK_MASS_GEV / HBAR_GEV_S


def time_s(t_mev, g_star=G_STAR):
    """The age at temperature T in the radiation era, t = 1/(2H), in seconds (A18b.1)."""
    return 1.0 / (2.0 * expansion_rate_per_s(t_mev, g_star))


def weak_rate_per_s(t_mev, q_mev=NEUTRON_PROTON_MASS_DIFFERENCE_MEV, electron_mev=ELECTRON_MEV, g_a=G_A, v_ud=V_UD,
                    g_f=GF_PER_GEV_SQUARED):
    """Gamma = K S_E (1 + e^(-Q/T)) / hbar, in s^-1, with S_E = thermal_destruction_mev5 in GeV^5 (A18b.2): the total
    n <-> p rate, with the reverse processes by detailed balance."""
    s_gev5 = thermal_destruction_mev5(t_mev, q_mev, electron_mev) * (1.0e-3) ** 5
    gamma_forward = coupling_gev_minus_four(g_a, v_ud, g_f) * s_gev5
    return gamma_forward * (1.0 + math.exp(-q_mev / t_mev)) / HBAR_GEV_S


FREEZE_OUT_BRACKET_MEV = (0.1, 5.0)  # A18b.2: Gamma/H crosses one once here

# --- the e+ e- annihilation and the age (A18b.1) ---
# The photons and the pairs share the temperature T; the neutrinos decouple before the pairs annihilate (instantaneous
# decoupling, A18b.1), so T_nu a is constant while the pairs' entropy goes to the photons alone.
PAIR_PANELS = 400  # Simpson's panels of the pair integrals in q = p/T on [0, PAIR_Q_MAX]; the integrands are smooth
PAIR_Q_MAX = 60.0  # the Fermi factor is below e^-60 beyond
AGE_START_MEV = 10.0  # the age integral starts here, with t(T0) = 1/(2 H(T0)) = 0.0074 s
AGE_PANELS = 400  # Simpson's panels of the age integral in ln T
ENTROPY_DEGREES_HOT = 11.0 / 2.0  # photons 2 and pairs (7/8) 4: the entropy degrees of freedom before the annihilation
NEUTRINO_ENERGY_DEGREES = 7.0 / 8.0 * 6.0  # three species of neutrino and antineutrino, one helicity each


def pair_moments(t_mev, electron_mev=ELECTRON_MEV):
    """(rho_e / T^4, s_e / T^3, (d s_e / dT) / T^2) of the electrons and positrons (g = 4, zero chemical potential) at T
    (A18b.1). With q = p/T and e = sqrt(x^2 + q^2), x = m_e/T: rho_e = (2/pi^2) T^4 int q^2 e f dq, P_e = (2/(3 pi^2)) T^4
    int q^4/e f dq, s_e = (rho_e + P_e)/T, and d s_e/dT = (d rho_e/dT)/T = (2/pi^2) T^2 int q^2 e^2 f (1 - f) dq."""
    x = _positive("A18b.1: m_e", electron_mev) / _positive("A18b.1: a temperature", t_mev)

    def energy(q):
        e = math.sqrt(x * x + q * q)
        return q * q * e * _fermi_dirac(e)

    def pressure(q):
        e = math.sqrt(x * x + q * q)
        return q**4 / e * _fermi_dirac(e)

    def heat(q):
        e = math.sqrt(x * x + q * q)
        f = _fermi_dirac(e)
        return q * q * e * e * f * (1.0 - f)

    c = 2.0 / math.pi**2
    rho = c * _simpson(energy, 0.0, PAIR_Q_MAX, PAIR_PANELS)
    p = c / 3.0 * _simpson(pressure, 0.0, PAIR_Q_MAX, PAIR_PANELS)
    return rho, rho + p, c * _simpson(heat, 0.0, PAIR_Q_MAX, PAIR_PANELS)


def entropy_degrees(t_mev):
    """g_s of the photons and the pairs, 2 + (45/(2 pi^2)) s_e/T^3: 11/2 before the annihilation, 2 after (A18b.1)."""
    return 2.0 + 45.0 / (2.0 * math.pi**2) * pair_moments(t_mev)[1]


def entropy_slope(t_mev):
    """d ln g_s / d ln T = (45/(2 pi^2 g_s)) ((d s_e/dT)/T^2 - 3 s_e/T^3), zero in both limits (A18b.1)."""
    _, sigma, sigma_prime = pair_moments(t_mev)
    g_s = 2.0 + 45.0 / (2.0 * math.pi**2) * sigma
    return 45.0 / (2.0 * math.pi**2 * g_s) * (sigma_prime - 3.0 * sigma)


def neutrino_temperature_ratio(t_mev):
    """T_nu / T = (g_s(T) / (11/2))^(1/3): 1 before the annihilation, (4/11)^(1/3) after (A18b.1)."""
    return (entropy_degrees(t_mev) / ENTROPY_DEGREES_HOT) ** (1.0 / 3.0)


def energy_degrees(t_mev):
    """g_rho = rho / ((pi^2/30) T^4) = 2 + (30/pi^2) rho_e/T^4 + (7/8) 6 (T_nu/T)^4: 10.75 before the annihilation,
    3.363 after (A18b.1)."""
    rho_e, sigma, _ = pair_moments(t_mev)
    ratio = ((2.0 + 45.0 / (2.0 * math.pi**2) * sigma) / ENTROPY_DEGREES_HOT) ** (1.0 / 3.0)
    return 2.0 + 30.0 / math.pi**2 * rho_e + NEUTRINO_ENERGY_DEGREES * ratio**4


def hubble_through_annihilation(t_mev):
    """H(T) in s^-1 with g_rho(T) through the annihilation (A18b.1): the radiation era's form with g_* = g_rho(T)."""
    return expansion_rate_per_s(t_mev, energy_degrees(t_mev))


def _age_integrand(u):
    """dt/d(-ln T) = (1/H)(1 + (1/3) d ln g_s/d ln T), at u = ln T (A18b.1): from d ln a = -d ln T - (1/3) d ln g_s."""
    t = math.exp(u)
    return (1.0 + entropy_slope(t) / 3.0) / hubble_through_annihilation(t)


def age_s(t_mev, panels=AGE_PANELS):
    """The age at temperature T, in s, through the annihilation (A18b.1): t(T0) + int_{ln T}^{ln T0} (1/H)(1 + (1/3)
    d ln g_s/d ln T) d ln T, from T0 = 10 MeV with t(T0) = 1/(2 H(T0))."""
    t = _positive("A18b.1: a temperature", t_mev)
    if not t <= AGE_START_MEV:
        raise ValueError(f"A18b.1: the age is taken at or below {AGE_START_MEV} MeV; {t} MeV lies above")
    start = 1.0 / (2.0 * hubble_through_annihilation(AGE_START_MEV))
    return start + _simpson(_age_integrand, math.log(t), math.log(AGE_START_MEV), panels)


def freeze_out_temperature_mev(g_a=G_A, v_ud=V_UD, g_f=GF_PER_GEV_SQUARED):
    """T_f where the total rate equals the expansion, Gamma = H(T) through the annihilation, by bisection in T (A18b.2).

    The bracket [0.1, 5] MeV is checked: the ratio Gamma/H is below one at the low end and above one at the high end.
    The ratio crosses one once in the bracket (the single crossing of A18b.6), so T_f falls as K rises. Below about
    0.06 MeV the free decay alone, 1/913 s, overtakes H again as the expansion slows; that second crossing is the decay's,
    and the bracket leaves it out."""
    def ratio(t):
        return weak_rate_per_s(t, g_a=g_a, v_ud=v_ud, g_f=g_f) / hubble_through_annihilation(t)

    low, high = FREEZE_OUT_BRACKET_MEV
    if not (ratio(low) < 1.0 < ratio(high)):
        raise ValueError(f"A18b.2: the freeze-out temperature lies outside the bracket {FREEZE_OUT_BRACKET_MEV} MeV")
    for _ in range(100):
        mid = 0.5 * (low + high)
        if ratio(mid) < 1.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def neutron_proton_ratio_at_freeze_out(t_f_mev=None):
    """exp(-Q/T_f): the neutron-to-proton ratio at freeze-out (A18b.2); T_f defaults to the derived freeze-out."""
    if t_f_mev is None:
        t_f_mev = freeze_out_temperature_mev()
    return math.exp(-NEUTRON_PROTON_MASS_DIFFERENCE_MEV / t_f_mev)


def baryon_to_photon_eta(omega_b_h2):
    """eta = 273.9 Omega_b h^2 x 10^-10, the baryon-to-photon ratio (A18b.3)."""
    if not omega_b_h2 > 0.0:  # A18b.3: a baryon density above zero
        raise ValueError(f"A18b.3: the baryon density is above zero, not {omega_b_h2}")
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


def neutron_proton_ratio_at_deuterium(t_f_mev, eta):
    """n/p at T_D in the sudden estimate: exp(-Q/T_f) decayed by exp(-(t_D - t_f)/tau_n), the ages through the
    annihilation (A18b.1, A18b.5); it rises with T_f over the bracket, the monotonicity A18b.6 uses."""
    n_over_p_f = neutron_proton_ratio_at_freeze_out(t_f_mev)
    elapsed = age_s(deuterium_temperature_mev(eta)) - age_s(t_f_mev)
    return n_over_p_f * math.exp(-elapsed / NEUTRON_LIFETIME_S)


def helium_mass_fraction_from_freeze_out(t_f_mev, eta):
    """Y_p = 2 (n/p)/(1 + n/p) at T_D in the sudden estimate (A18b.5)."""
    n_over_p_d = neutron_proton_ratio_at_deuterium(t_f_mev, eta)
    return 2.0 * n_over_p_d / (1.0 + n_over_p_d)


# --- the rate equation (A18b.7): the neutron fraction followed through the freeze-out, without a sudden step ---
RATE_START_MEV = 3.0  # X_n starts at its equilibrium value 1/(1 + e^(Q/T)) here, where Gamma/H is near 90
RATE_STEPS = 300  # RK4 steps in ln T from RATE_START_MEV to T_D
RATE_PANELS = 400  # Simpson's panels of the thermal integrals inside the rate equation
RATE_START_EQUILIBRIUM = 30.0  # A18b.7: Gamma/H at the start, above which X_n sits on its equilibrium value (lag ~ H/Gamma)


def neutron_fraction_history(eta, g_a=G_A, v_ud=V_UD, g_f=GF_PER_GEV_SQUARED, steps=RATE_STEPS, panels=RATE_PANELS,
                             t_mark_mev=None):
    """X_n = n/(n + p) from RATE_START_MEV to T_D by RK4 in u = ln T (A18b.7), returning (X_n at t_mark_mev or None,
    X_n at T_D).

    dX_n/dt = -lambda_np X_n + lambda_pn (1 - X_n), with lambda_np = K S(T)/hbar (the two captures and the decay, with the
    bath's Pauli factors, A18b.2) and lambda_pn = e^(-Q/T) lambda_np (detailed balance), and dt/du = -(1/H)(1 + (1/3)
    d ln g_s/d ln T) through the annihilation (A18b.1). The equation is linear in X_n, dX/du = A(u) X + B(u), so A and B
    are taken once at each step's ends and midpoint. t_mark_mev, when given, lies in the range and is read by linear
    interpolation between the steps that hold it."""
    t_d = deuterium_temperature_mev(eta)
    if not t_d < RATE_START_MEV:  # A18b.7: the bottleneck lies below the start of the rate equation
        raise ValueError(f"A18b.7: T_D = {t_d} MeV lies below the rate equation's start, {RATE_START_MEV} MeV")
    k = coupling_gev_minus_four(g_a, v_ud, g_f)
    q = NEUTRON_PROTON_MASS_DIFFERENCE_MEV

    def coefficients(u):
        t = math.exp(u)
        lam = k * thermal_destruction_mev5(t, panels=panels) * 1.0e-15 / HBAR_GEV_S  # lambda_np in s^-1
        back = math.exp(-q / t) * lam
        dt_du = -(1.0 + entropy_slope(t) / 3.0) / hubble_through_annihilation(t)
        return dt_du * -(lam + back), dt_du * back

    lam0 = k * thermal_destruction_mev5(RATE_START_MEV, panels=panels) * 1.0e-15 / HBAR_GEV_S
    start_ratio = lam0 * (1.0 + math.exp(-q / RATE_START_MEV)) / hubble_through_annihilation(RATE_START_MEV)
    if not start_ratio > RATE_START_EQUILIBRIUM:  # A18b.7: the neutrons start in equilibrium, Gamma/H large
        raise ValueError(f"A18b.7: Gamma/H = {start_ratio:.3g} at {RATE_START_MEV} MeV; the start is not in equilibrium")
    u0, u1 = math.log(RATE_START_MEV), math.log(t_d)
    h = (u1 - u0) / steps
    x = 1.0 / (1.0 + math.exp(q / RATE_START_MEV))
    a0, b0 = coefficients(u0)
    marked = None
    for i in range(steps):
        u = u0 + i * h
        am, bm = coefficients(u + 0.5 * h)
        a1, b1 = coefficients(u + h)
        k1 = a0 * x + b0
        k2 = am * (x + 0.5 * h * k1) + bm
        k3 = am * (x + 0.5 * h * k2) + bm
        k4 = a1 * (x + h * k3) + b1
        x_next = x + h * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        if t_mark_mev is not None and math.exp(u + h) <= t_mark_mev < math.exp(u):
            w = (math.log(t_mark_mev) - u) / h
            marked = (1.0 - w) * x + w * x_next
        x, a0, b0 = x_next, a1, b1
    return marked, x


# --- the ranges (A18b.6): the inputs' ranges carried through the chain, each output a Quantity with its width ---
MEV_J = decimal("1.602176634e-13", JOULE)  # one MeV in joules, exact (SI 2019)
ONE_SECOND = Quantity(1.0, SECOND)
# Labelled estimates of the numerical error, relative (A18b.6). The thermal integrals have a square-root end point at
# E = m_e, so Simpson's rule converges as h^(3/2): S(T_f) differs by 3.5e-6 between 2000 and 4000 panels, a Richardson
# estimate of 1.9e-6 for the 2000-panel error, and the margin is five times that. The phase-space integrand is smooth and
# its 2000-panel error is below 1e-12; the bisections converge to binary64 within 200 halvings.
THERMAL_RELATIVE = 1.0e-5
PHASE_SPACE_RELATIVE = 1.0e-9
# The age: the pair integrals leave about 1.5e-6 relative (tested in the massless limit), and doubling the age's panels
# changes it by under 1e-8. The rate equation: doubling its thermal panels changes X_n(T_D) by 6.9e-5 relative, doubling
# its steps by under 1e-9. Each margin is several times the change (tested).
AGE_RELATIVE = 1.0e-5
RATE_RELATIVE = 4.0e-4
OMEGA_B_H2 = 0.02237  # the PDG BBN review's Planck baryon density (A18b.3)
OMEGA_B_H2_SIGMA = 0.00015
ETA_BBN = baryon_to_photon_eta(OMEGA_B_H2)
ETA_RANGE = (baryon_to_photon_eta(OMEGA_B_H2 - 3.0 * OMEGA_B_H2_SIGMA),
             baryon_to_photon_eta(OMEGA_B_H2 + 3.0 * OMEGA_B_H2_SIGMA))


def _range(nominal, values, relative):
    """A dimensionless range from a nominal value and the two corner values of a monotone output (A18b.6).

    The corners bound the output, and the nominal value lies between them; the numerical margin is widened round them."""
    low, high = min(values), max(values)
    if not low - relative * abs(nominal) <= nominal <= high + relative * abs(nominal):  # A18b.6: the monotone corners
        raise ValueError(f"A18b.6: the nominal {nominal} lies outside its corners [{low}, {high}]; the chain is not monotone")
    margin = relative * abs(nominal)
    return Quantity.from_ends(nominal, low - margin, high + margin)


_RANGES = {}  # estimate_ranges() computed once: each call runs the chain at three corners


def estimate_ranges():
    """The outputs as Quantities, each with its range (A18b.6), the sudden estimate's and the rate equation's.

    Inputs: g_A, |V_ud|, G_F and alpha over their records' ranges (three standard uncertainties either side), and eta
    over the range of the Planck baryon density. K = G_F^2 V_ud^2 (1 + 3 g_A^2)/(2 pi^3) rises with each of the first three,
    and every weak output depends on them through K alone: T_f falls as K rises (the single crossing of A18b.2), so
    exp(-Q/T_f) falls, and the neutrons stay in equilibrium longer, so X_n falls (tested along K). eta enters through
    T_D only: a larger eta raises T_D, so t_D is earlier and fewer neutrons decay. So each output is spanned by two corners:
    (K low, eta high) and (K high, eta low). alpha enters the neutron's lifetime only, through the Fermi function.
    Proven given the ranges, the monotonicity, and the numerical margins, labelled estimates of the rules' errors."""
    if _RANGES:
        return dict(_RANGES)
    nominal = {"g_a": G_A, "v_ud": V_UD, "g_f": GF_PER_GEV_SQUARED, "alpha": FINE_STRUCTURE}
    low = {"g_a": G_A_RANGE.lower, "v_ud": V_UD_RANGE.lower, "g_f": GF_RANGE.lower, "alpha": FINE_STRUCTURE_RANGE.lower}
    high = {"g_a": G_A_RANGE.upper, "v_ud": V_UD_RANGE.upper, "g_f": GF_RANGE.upper, "alpha": FINE_STRUCTURE_RANGE.upper}

    def chain(p, eta):
        t_f = freeze_out_temperature_mev(p["g_a"], p["v_ud"], p["g_f"])
        n_f = neutron_proton_ratio_at_freeze_out(t_f)
        n_d = neutron_proton_ratio_at_deuterium(t_f, eta)
        x_f, x_d = neutron_fraction_history(eta, p["g_a"], p["v_ud"], p["g_f"], t_mark_mev=t_f)
        return {"t_f": t_f, "n_f": n_f, "n_d": n_d, "y_p": 2.0 * n_d / (1.0 + n_d), "time_f": age_s(t_f),
                "x_f": x_f, "x_d": x_d, "y_rate": 2.0 * x_d}

    def tau(p):
        return 1.0 / neutron_decay_rate_per_s(p["g_a"], p["v_ud"], p["g_f"], p["alpha"])

    c0 = chain(nominal, ETA_BBN)
    lo, hi = chain(low, ETA_RANGE[1]), chain(high, ETA_RANGE[0])
    t_d = [deuterium_temperature_mev(e) for e in (ETA_BBN,) + ETA_RANGE]
    time_d = [age_s(t) for t in t_d]
    tau_0, tau_lo, tau_hi = tau(nominal), tau(low), tau(high)

    def both(key):
        return [lo[key], hi[key]]

    _RANGES.update({
        "freeze_out_temperature": _range(c0["t_f"], both("t_f"), THERMAL_RELATIVE) * MEV_J,
        "neutron_proton_at_freeze_out": _range(c0["n_f"], both("n_f"), THERMAL_RELATIVE),
        "freeze_out_time": _range(c0["time_f"], both("time_f"), THERMAL_RELATIVE + AGE_RELATIVE) * ONE_SECOND,
        "deuterium_temperature": _range(t_d[0], t_d[1:], PHASE_SPACE_RELATIVE) * MEV_J,
        "deuterium_time": _range(time_d[0], time_d[1:], AGE_RELATIVE) * ONE_SECOND,
        "neutron_proton_at_deuterium": _range(c0["n_d"], both("n_d"), THERMAL_RELATIVE + AGE_RELATIVE),
        "helium_mass_fraction": _range(c0["y_p"], both("y_p"), THERMAL_RELATIVE + AGE_RELATIVE),
        "rate_neutron_fraction_at_freeze_out": _range(c0["x_f"], both("x_f"), RATE_RELATIVE),
        "rate_neutron_fraction_at_deuterium": _range(c0["x_d"], both("x_d"), RATE_RELATIVE),
        "rate_helium_mass_fraction": _range(c0["y_rate"], both("y_rate"), RATE_RELATIVE),
        "neutron_lifetime_bare": _range(tau_0, [tau_lo, tau_hi], PHASE_SPACE_RELATIVE) * ONE_SECOND,
    })
    return dict(_RANGES)
