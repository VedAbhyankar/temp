"""The classic estimate of Big Bang nucleosynthesis (Tier 18b, slice 8): the helium fraction from the freeze-out of the
neutron-to-proton ratio, its free decay, and the deuterium bottleneck, before any reaction network.

The chain, in the order the early universe runs it:

1. The radiation era: H = sqrt(8 pi^3 g_* / 90) T^2 / M_Pl, with g_* = 10.75 (A18b.1), and t = 1/(2H).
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
3. Freeze-out where the total rate Gamma = Gamma_{n->p} (1 + e^(-Q/T)) equals H, then n/p = exp(-Q/T_f), Q = m_n - m_p
   (CODATA 2022). The free neutrons decay with tau_n = 879.4 s until deuterium survives, at T_D (A18b.4): the photons
   above its binding energy B_D fall to the baryons' number, e^(-x) (x^2 + 2x + 2) = 2 zeta(3) eta, with x = B_D / T_D.
4. All the neutrons that survive are bound into He-4 (A18b.5): Y_p = 2(n/p)/(1 + n/p) at T_D.

The baryon-to-photon ratio eta = 273.9 Omega_b h^2 x 10^-10 (A18b.3; the PDG BBN review's conversion, read in its text).
Each number is a proven range or a labelled estimate, as the module's assumptions state.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier0_kinematics_scalar.records import CODATA_2022, Source, measured
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation.units import G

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


def thermal_destruction_mev5(t_mev, q_mev=NEUTRON_PROTON_MASS_DIFFERENCE_MEV, electron_mev=ELECTRON_MEV):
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

    decay_total = _simpson(decay, m, q) if q > m else 0.0
    positron_total = _simpson(positron, m, m + TAIL_IN_T * t)
    start = max(m, q)
    neutrino_total = _simpson(neutrino, start, start + TAIL_IN_T * t)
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


def freeze_out_temperature_mev(g_a=G_A, v_ud=V_UD, g_star=G_STAR, g_f=GF_PER_GEV_SQUARED):
    """T_f where the total rate equals the expansion, Gamma = H, found by bisection in T (A18b.2), in MeV.

    The bracket [0.05, 5] MeV is checked: the ratio Gamma/H is below one at the low end and above one at the high end.
    The ratio crosses one once in the bracket (the single-crossing of A18b.6), so T_f falls as K rises."""
    def ratio(t):
        return weak_rate_per_s(t, g_a=g_a, v_ud=v_ud, g_f=g_f) / expansion_rate_per_s(t, g_star)

    low, high = 0.05, 5.0
    if not (ratio(low) < 1.0 < ratio(high)):
        raise ValueError("A18b.2: the freeze-out temperature lies outside the bracket [0.05, 5] MeV")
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
    return ETA_PER_OMEGA_B_H2 * _positive("A18b.3: the baryon density", omega_b_h2) * 1.0e-10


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


def neutron_proton_ratio_at_deuterium(t_f_mev, eta, g_star=G_STAR):
    """n/p at T_D: exp(-Q/T_f) decayed by exp(-(t_D - t_f)/tau_n) (A18b.5)."""
    n_over_p_f = neutron_proton_ratio_at_freeze_out(t_f_mev)
    t_d_mev = deuterium_temperature_mev(eta)
    elapsed = time_s(t_d_mev, g_star) - time_s(t_f_mev, g_star)
    return n_over_p_f * math.exp(-elapsed / NEUTRON_LIFETIME_S)


def helium_mass_fraction_from_freeze_out(t_f_mev, eta, g_star=G_STAR):
    """Y_p = 2 (n/p)/(1 + n/p) at T_D, with n/p = exp(-Q/T_f) decayed by exp(-(t_D - t_f)/tau_n) (A18b.5)."""
    n_over_p_d = neutron_proton_ratio_at_deuterium(t_f_mev, eta, g_star)
    return 2.0 * n_over_p_d / (1.0 + n_over_p_d)


# --- the ranges (A18b.6): the inputs' ranges carried through the chain, each output a Quantity with its width ---
MEV_J = decimal("1.602176634e-13", JOULE)  # one MeV in joules, exact (SI 2019)
ONE_SECOND = Quantity(1.0, SECOND)
# Labelled estimates of the numerical error, relative (A18b.6). The thermal integrals have a square-root end point at
# E = m_e, so Simpson's rule converges as h^(3/2): S(T_f) differs by 3.5e-6 between 2000 and 4000 panels, a Richardson
# estimate of 1.9e-6 for the 2000-panel error, and the margin is five times that. The phase-space integrand is smooth and
# its 2000-panel error is below 1e-12; the bisections converge to binary64 within 200 halvings.
THERMAL_RELATIVE = 1.0e-5
PHASE_SPACE_RELATIVE = 1.0e-9
ETA_BBN = baryon_to_photon_eta(0.02237)  # the PDG BBN review's Planck baryon density (A18b.3)


def _range(nominal, values, relative):
    """A dimensionless range from a nominal value and the two corner values of a monotone output (A18b.6).

    The corners bound the output, and the nominal value lies between them; the numerical margin is widened round them."""
    low, high = min(values), max(values)
    margin = relative * abs(nominal)
    return Quantity.from_ends(nominal, low - margin, high + margin)


def estimate_ranges(eta=ETA_BBN, g_star=G_STAR):
    """The estimate's outputs as Quantities, each with its range (A18b.6).

    Inputs: g_A, |V_ud|, G_F and alpha, each over its record's range (three standard uncertainties either side).
    The coupling K = G_F^2 V_ud^2 (1 + 3 g_A^2)/(2 pi^3) rises with each of them, and every output of the freeze-out chain
    depends on the inputs through K alone: T_f falls as K rises (the single crossing of A18b.2), n/p at freeze-out
    exp(-Q/T_f) falls with T_f, t_f rises with K, and n/p at T_D rises with T_f because
    d ln(n/p)/dT_f = Q/T_f^2 - 2 t_f/(tau_n T_f) > 0 over the bracket (checked in the tests). Hence each output is
    monotone in K, and its range is spanned by the two corners of the input box, the lowest and highest inputs.
    t_D depends on eta alone, so its range is the numerical margin. alpha enters the neutron's lifetime only, through the
    Fermi function of the phase space, which increases with alpha. Proven given the ranges, the single crossing, and the
    numerical margin, a labelled estimate of the Simpson and bisection rules' error.
    """
    nominal = {"g_a": G_A, "v_ud": V_UD, "g_f": GF_PER_GEV_SQUARED, "alpha": FINE_STRUCTURE}
    low = {"g_a": G_A_RANGE.lower, "v_ud": V_UD_RANGE.lower, "g_f": GF_RANGE.lower, "alpha": FINE_STRUCTURE_RANGE.lower}
    high = {"g_a": G_A_RANGE.upper, "v_ud": V_UD_RANGE.upper, "g_f": GF_RANGE.upper, "alpha": FINE_STRUCTURE_RANGE.upper}

    def chain(p):
        t_f = freeze_out_temperature_mev(p["g_a"], p["v_ud"], g_star, p["g_f"])
        n_f = neutron_proton_ratio_at_freeze_out(t_f)
        n_d = neutron_proton_ratio_at_deuterium(t_f, eta, g_star)
        return {"t_f": t_f, "n_f": n_f, "n_d": n_d, "y_p": 2.0 * n_d / (1.0 + n_d), "time_f": time_s(t_f, g_star)}

    def tau(p):
        return 1.0 / neutron_decay_rate_per_s(p["g_a"], p["v_ud"], p["g_f"], p["alpha"])

    c0 = chain(nominal)
    lo, hi = chain(low), chain(high)
    t_d_mev = deuterium_temperature_mev(eta)
    time_d = time_s(t_d_mev, g_star)
    tau_0, tau_lo, tau_hi = tau(nominal), tau(low), tau(high)

    def both(key):
        return [lo[key], hi[key]]

    return {
        "freeze_out_temperature": _range(c0["t_f"], both("t_f"), THERMAL_RELATIVE) * MEV_J,
        "neutron_proton_at_freeze_out": _range(c0["n_f"], both("n_f"), THERMAL_RELATIVE),
        "freeze_out_time": _range(c0["time_f"], both("time_f"), THERMAL_RELATIVE) * ONE_SECOND,
        "deuterium_temperature": _range(t_d_mev, [t_d_mev, t_d_mev], PHASE_SPACE_RELATIVE) * MEV_J,
        "deuterium_time": _range(time_d, [time_d, time_d], PHASE_SPACE_RELATIVE) * ONE_SECOND,
        "neutron_proton_at_deuterium": _range(c0["n_d"], both("n_d"), THERMAL_RELATIVE),
        "helium_mass_fraction": _range(c0["y_p"], both("y_p"), THERMAL_RELATIVE),
        "neutron_lifetime_bare": _range(tau_0, [tau_lo, tau_hi], PHASE_SPACE_RELATIVE) * ONE_SECOND,
    }
