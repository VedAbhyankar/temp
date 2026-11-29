"""Tier 14b.3: hydrogen's levels in a uniform magnetic field, the normal Zeeman effect of H-alpha, and its model error.

Derivation (A14b.13). An electron of charge q = -e in a vector potential A has the Hamiltonian (p - qA)^2 / 2 m_e =
(p + eA)^2 / 2 m_e (SI): the minimal coupling p -> p + eA. For a uniform field B along z take A = (1/2) B x r, which
has div A = 0. Then p.A + A.p = 2 A.p, and A.p = (1/2) B.(r x p) = B L_z / 2, so

    H = p^2 / 2 m_e + V(r) + (e B / 2 m_e) L_z + e^2 B^2 (x^2 + y^2) / (8 m_e).

The first-order term is mu_B B L_z / hbar, with mu_B = e hbar / (2 m_e). Its eigenvalue on |n, l, m> is mu_B B m: the
orbital moment mu = -(e / 2 m_e) L (g_L = 1) gives -mu.B = +mu_B B m. This is the normal effect. The second-order
(diamagnetic) term, against the first for an |m| = 1 state, is (B / B_0) <x^2 + y^2> / (4 a0^2), with the atomic unit
of field B_0 = hbar / (e a0^2). This ratio is carried as the model error of the first-order term (diamagnetic_ratio),
and the field is refused where it reaches DIAMAGNETIC_LIMIT = 1, where the expansion in B breaks down (A14b.13).

The transition. A photon from (n_u, l_u, m_u) to (n_l, l_l, m_l) carries the difference of the two shifts,
mu_B B (m_u - m_l) = mu_B B dm. The angular part of the dipole matrix element, with the components r_q of the
position vector in the spherical basis (q = 0 along z, q = +-1 as -(x +- iy)/sqrt 2), vanishes unless dm = q (Wigner and
Eckart), and the l rule of 14b.2 holds: the product rule of angular.py evaluates each element exactly for l <= 3, so
the selection dm in {0, +-1} is a computed fact (A14b.15). The three components of H-alpha lie at -k, 0 and +k, with

    k = mu_B B / (h c)    (wavenumber),     omega_L = e B / (2 m_e) = mu_B B / hbar    (Larmor, rad/s),

so the step of the triplet in frequency is omega_L / 2 pi (A14b.14).

What the normal effect leaves out (its model error, each named):

- The reduced mass (A14b.16). The nucleus moves too. With the electron at r_e and the proton at r_p = -(m_e / m_p) r_e
  about the centre of mass, the two orbital moments add to -(e / 2)(1 - (m_e / m_p)^2) r_e x v_e, and the total angular
  momentum is L = m_e (1 + m_e / m_p) r_e x v_e, so the atom's orbital moment is -(e / 2 m_e)(1 - m_e / m_p) L: g_L =
  1 - m_e / m_p, and the normal shift is mu_B (1 - m_e / m_p) B m. The proton's current runs with the electron's (its
  charge and its velocity both have the opposite sign), but its moment is smaller by (m_e / m_p)^2 while the angular
  momentum it carries is larger in proportion to m_e / m_p. The factor 1 - m_e / m_p, about 0.999455, is the first
  omitted term; reduced_mass_shift_cm gives its size at a given field.
- The spin (A14b.17). The electron's spin moment has g_s = 2 (1 + a_e), not g_L = 1. The anomalous part of a level's
  shift is (g_J - 1) m_J mu_B B, and the full pattern of the spin-orbit-coupled levels needs the fine-structure
  coupling of Tier 16c. In the weak-field (Lande) limit the anomaly is computed here, by anomalous_weak_field_size_cm.
  At one tesla the triplet step (0.467 cm^-1) exceeds the 2P fine interval (0.3659 cm^-1, balmer.py), so the weak-field
  limit is outside its own range there: the anomaly is stated as a size, and its pattern is left to Tier 16c.
- The nuclear spin and the proton's magnetic moment, which are absent from the Schrodinger levels of Tier 14b.

Constants are read from the project's CODATA 2022 record (physics/kinematics/records.py): e, h and c are
exact (SI 2019), m_e and m_p are measured, and a_e is Fan, Myers, Sukra and Gabrielse (2023). The bohr magneton is
derived, mu_B = e h / (4 pi m_e), with its uncertainty from m_e alone. The derivation is in docs/notes/tier_notes/tier14b.md,
"The Zeeman effect".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from physics.kinematics.records import CODATA_2022, CODATA_2022_DEFINED, G_FACTOR_ANOMALY
from physics.quantum.atom import series
from physics.quantum.atom.angular import harmonic_value, sphere_quadrature

ELEMENTARY_CHARGE = CODATA_2022_DEFINED["elementary charge"].value  # C, exact (SI 2019)
PLANCK = CODATA_2022_DEFINED["Planck constant"].value  # J s, exact (SI 2019)
SPEED_OF_LIGHT = CODATA_2022_DEFINED["speed of light"].value  # m/s, exact (SI 2019)
HBAR = PLANCK / (2.0 * math.pi)  # J s
ELECTRON_MASS = CODATA_2022["electron mass"].value.value  # kg, CODATA 2022
ELECTRON_MASS_SIGMA = CODATA_2022["electron mass"].sigma.value  # kg, its standard uncertainty
PROTON_MASS = CODATA_2022["proton mass"].value.value  # kg, CODATA 2022
MAGNETIC_CONSTANT = CODATA_2022["magnetic constant"].value.value  # N/A^2, CODATA 2022
ANOMALY = G_FACTOR_ANOMALY.value.value  # a_e, Fan et al. 2023 (records.py)

# mu_B = e hbar / 2 m_e (A14b.13): a derived figure, with the uncertainty of m_e alone (e and h are exact).
BOHR_MAGNETON = ELEMENTARY_CHARGE * PLANCK / (4.0 * math.pi * ELECTRON_MASS)  # J/T
BOHR_MAGNETON_SIGMA = BOHR_MAGNETON * ELECTRON_MASS_SIGMA / ELECTRON_MASS  # J/T

# a0 = 4 pi eps0 hbar^2 / (m_e e^2) with eps0 = 1 / (mu0 c^2), and B_0 = hbar / (e a0^2) (A14b.13).
BOHR_RADIUS = 4.0 * math.pi * HBAR * HBAR / (MAGNETIC_CONSTANT * SPEED_OF_LIGHT**2 * ELECTRON_MASS * ELEMENTARY_CHARGE**2)
ATOMIC_FIELD = HBAR / (ELEMENTARY_CHARGE * BOHR_RADIUS * BOHR_RADIUS)  # T

# The diamagnetic term's ratio to the normal shift of an |m| = 1 state is the first-order term's model error; the expansion
# in B breaks down where the second-order term reaches the first, ratio 1 (A14b.13, docs/guides/data.md "A model's own error").
DIAMAGNETIC_LIMIT = 1.0

# The dipole's product rule: exact to binary64 rounding, a few 1e-16; the nonzero elements are of order 0.1, so a
# tolerance of 1e-12 separates the two (A14b.15).
DIPOLE_TOLERANCE = 1e-12
DIPOLE_THETA_POINTS = 4  # Gauss-Legendre points in cos theta: exact to degree 7, the integrand's is at most 5 (A14b.15)
DIPOLE_PHI_POINTS = 8  # steps in phi: exact for trigonometric degree below 8 (A14b.15)

# The H-alpha components of Tier 14b.2's dataset, the seven with Delta l = +-1 (the 2S-3S line is M1, forbidden by
# A14b.6). Each is (name, (l, j) of the lower level, (l, j) of the upper level), with j as an exact fraction.
H_ALPHA_COMPONENTS = (
    ("2P1/2 - 3D3/2", (1, 0.5), (2, 1.5)),
    ("2S1/2 - 3P3/2", (0, 0.5), (1, 1.5)),
    ("2P1/2 - 3S1/2", (1, 0.5), (0, 0.5)),
    ("2S1/2 - 3P1/2", (0, 0.5), (1, 0.5)),
    ("2P3/2 - 3D5/2", (1, 1.5), (2, 2.5)),
    ("2P3/2 - 3D3/2", (1, 1.5), (2, 1.5)),
    ("2P3/2 - 3S1/2", (1, 1.5), (0, 0.5)),
)


def _check_field(B):
    """Refuses a field that is not a finite number of tesla, or whose diamagnetic term passes its bound (A14b.13)."""
    if isinstance(B, bool) or not isinstance(B, (int, float)) or not math.isfinite(B):
        raise ValueError(f"a magnetic field is a finite number of tesla, not {B!r} (A14b.13)")
    ratio = diamagnetic_ratio(B)
    if ratio > DIAMAGNETIC_LIMIT:
        raise ValueError(
            f"at {B} T the diamagnetic term is {ratio:.3g} of the normal shift, above {DIAMAGNETIC_LIMIT}: "
            "the first-order term does not hold (A14b.13)"
        )


def bohr_magneton():
    """mu_B in J/T, from the CODATA 2022 record: e h / (4 pi m_e) (A14b.13)."""
    return BOHR_MAGNETON


def bohr_magneton_sigma():
    """The standard uncertainty of mu_B, J/T: the relative uncertainty of m_e, the only measured input (A14b.13)."""
    return BOHR_MAGNETON_SIGMA


def mean_square_radius(n, l):
    """<r^2> of hydrogen's level (n, l) in bohr^2: (n^2 / 2) (5 n^2 + 1 - 3 l (l + 1)) (A14b.13).

    The closed form is checked against the radial solve's grid in tests/test_tier14b_zeeman.py.
    """
    return 0.5 * n * n * (5.0 * n * n + 1.0 - 3.0 * l * (l + 1))


def _largest_radius_of_an_m_state():
    """The largest <r^2> of a state with m != 0 among the levels n <= 3: the 3p state, 180 bohr^2 (A14b.13)."""
    return max(mean_square_radius(n, l) for n in (2, 3) for l in range(1, n))


def diamagnetic_ratio(B):
    """The diamagnetic shift over the normal shift of an |m| = 1 state, at most (B / B_0) <r^2> / 4 (A14b.13).

    The bound uses <r^2> for <x^2 + y^2>, which is never smaller, so the ratio stated is an upper bound.
    """
    return abs(B) / ATOMIC_FIELD * _largest_radius_of_an_m_state() / 4.0


def orbital_shift(m_l, B):
    """The normal Zeeman energy of a level with orbital m_l, in joules: mu_B B m_l (A14b.13, A14b.14).

    The infinite nuclear mass and g_L = 1 are the stated assumptions; their first omitted term is reduced_mass_shift_cm.
    """
    _check_field(B)
    return BOHR_MAGNETON * B * m_l


def larmor_angular_frequency(B):
    """omega_L = e B / (2 m_e), rad/s (A14b.14)."""
    _check_field(B)
    return ELEMENTARY_CHARGE * B / (2.0 * ELECTRON_MASS)


def triplet_wavenumber_shift(B):
    """k = mu_B B / (h c), m^-1: the displacement of each H-alpha component from the line's centre (A14b.14)."""
    _check_field(B)
    return BOHR_MAGNETON * B / (PLANCK * SPEED_OF_LIGHT)


def normal_triplet(B):
    """The normal triplet of H-alpha as {dm: wavenumber shift, m^-1} for dm = -1, 0, +1 (A14b.14)."""
    k = triplet_wavenumber_shift(B)
    return {-1: -k, 0: 0.0, 1: k}


def h_alpha_shift_nm(B):
    """The triplet's displacement of the Schrodinger H-alpha centre in vacuum wavelength, nm: lambda^2 k (A14b.14).

    The centre is series.schrodinger_wavelength_vacuum_nm(3, 2); the displacement is linear in k to the order of
    the expansion of 1 / lambda in lambda (its second order is k^2 lambda^3, far below the measured interval).
    """
    lam = series.schrodinger_wavelength_vacuum_nm(3, 2) * 1e-9  # m
    return lam * lam * triplet_wavenumber_shift(B) * 1e9


def reduced_mass_factor():
    """1 - m_e / m_p: the factor g_L by which the nucleus's motion reduces the normal shift (A14b.16)."""
    return 1.0 - ELECTRON_MASS / PROTON_MASS


def reduced_mass_shift_cm(B):
    """The first omitted term of the normal shift, cm^-1: k (m_e / m_p) at field B (A14b.16)."""
    return triplet_wavenumber_shift(B) * 0.01 * ELECTRON_MASS / PROTON_MASS  # m^-1 to cm^-1: a factor 0.01


def spin_g_factor():
    """g_s = 2 (1 + a_e), from the record's anomaly (A14b.17)."""
    return 2.0 * (1.0 + ANOMALY)


def lande_g(l, j, g_s=None):
    """The Lande factor of a level with orbital l and total j, with g_L = 1, S = 1/2 and g_S = g_s (A14b.17):

        g_J = [ g_L (J(J+1) - S(S+1) + L(L+1)) + g_S (J(J+1) + S(S+1) - L(L+1)) ] / (2 J(J+1)).

    J, S and L are integers or half-integers, exact in binary64, so the rational parts are exact; g_s is the float.
    """
    if g_s is None:
        g_s = spin_g_factor()
    spin = 0.5
    jj = j * (j + 1.0)
    ss = spin * (spin + 1.0)
    ll = float(l * (l + 1))
    orbital_part = jj - ss + ll
    spin_part = jj + ss - ll
    return (orbital_part + g_s * spin_part) / (2.0 * jj)


def _projections(j):
    """The m_j values -j .. j of a total j: floats exact for the half-integers used here."""
    return [-j + k for k in range(int(round(2.0 * j)) + 1)]


def anomalous_by_component(g_s=None):
    """For each H-alpha component, the largest anomalous shift in mu_B B units, weak-field limit (A14b.17).

    A sublevel pair (m_l, m_u) with |m_u - m_l| <= 1 has the photon shift (g_u m_u - g_l m_l) mu_B B; the normal
    triplet gives (m_u - m_l) mu_B B. Their difference is a = (g_u - 1) m_u - (g_l - 1) m_l, the anomaly. Returns
    a list of (name, largest |a|). The weak-field Lande limit is the first term of the expansion in B, valid where
    mu_B B is below the fine interval; at one tesla it is not (see the module's note).
    """
    rows = []
    for name, (l_lower, j_lower), (l_upper, j_upper) in H_ALPHA_COMPONENTS:
        g_lower = lande_g(l_lower, j_lower, g_s)
        g_upper = lande_g(l_upper, j_upper, g_s)
        largest = 0.0
        for m_lower in _projections(j_lower):
            for m_upper in _projections(j_upper):
                if abs(m_upper - m_lower) <= 1:
                    a = (g_upper - 1.0) * float(m_upper) - (g_lower - 1.0) * float(m_lower)
                    largest = max(largest, abs(a))
        rows.append((name, largest))
    return rows


def anomalous_weak_field_size_cm(B, g_s=None):
    """The largest anomalous shift of any H-alpha component, cm^-1, in the weak-field limit at field B (A14b.17)."""
    largest = max(size for _, size in anomalous_by_component(g_s))
    return largest * triplet_wavenumber_shift(B) * 0.01  # m^-1 to cm^-1: a factor 0.01


def _component(q, theta, phi):
    """The spherical component r_q of the position's unit vector at (theta, phi) (A14b.15)."""
    if q == 0:
        return complex(math.cos(theta), 0.0)
    sin_theta = math.sin(theta)
    if q == 1:
        return -sin_theta * complex(math.cos(phi), math.sin(phi)) / math.sqrt(2.0)
    if q == -1:
        return sin_theta * complex(math.cos(phi), -math.sin(phi)) / math.sqrt(2.0)
    raise ValueError(f"a spherical component has q = -1, 0 or 1, not {q!r} (A14b.15)")


def _quadrature_table(lmax):
    """The product rule's points and the harmonics at them, each (l, m) with l <= lmax, computed once."""
    points = sphere_quadrature(DIPOLE_THETA_POINTS, DIPOLE_PHI_POINTS)
    table = {}
    for l in range(lmax + 1):
        for m in range(-l, l + 1):
            table[(l, m)] = [harmonic_value(l, m, theta, phi) for theta, phi, _ in points]
    return points, table


def _element(points, table, upper, lower, q):
    """The angular dipole element of the product rule, from the table of harmonics (A14b.15)."""
    total = 0j
    for index, (theta, phi, weight) in enumerate(points):
        y_upper = table[upper][index].conjugate()
        total += weight * y_upper * _component(q, theta, phi) * table[lower][index]
    return total


def dipole_element(l_u, m_u, l_l, m_l, q):
    """The angular part of <l_u m_u| r_q |l_l m_l>: the integral of conj(Y_upper) r_q Y_lower over the sphere (A14b.15)."""
    points, table = _quadrature_table(max(l_u, l_l))
    return _element(points, table, (l_u, m_u), (l_l, m_l), q)


def dipole_pairs(n_upper, n_lower):
    """The pairs ((l_u, m_u), (l_l, m_l)) of the shells n_upper and n_lower with a nonzero angular dipole element for
    some q (A14b.15). The radial factor is not included: the rule is the angular one, as in 14b.2."""
    points, table = _quadrature_table(max(n_upper, n_lower) - 1)
    pairs = set()
    for l_u in range(n_upper):
        for m_u in range(-l_u, l_u + 1):
            for l_l in range(n_lower):
                for m_l in range(-l_l, l_l + 1):
                    for q in (-1, 0, 1):
                        if abs(_element(points, table, (l_u, m_u), (l_l, m_l), q)) > DIPOLE_TOLERANCE:
                            pairs.add(((l_u, m_u), (l_l, m_l)))
    return pairs


# The 2P fine interval of the ASD, cm^-1 (balmer.py, read 2026-10-12): the scale at which the field's shift equals the
# fine structure of the n = 2 levels.
FINE_INTERVAL_2P_CM = 0.3658881


def breakdown_field():
    """The field, in tesla, at which the triplet step equals the 2P fine interval: below it the weak-field (Lande) limit
    holds, above it the Paschen-Back limit (A14b.17). The step is linear in B, so the field is the interval over the
    step per tesla."""
    return FINE_INTERVAL_2P_CM / (triplet_wavenumber_shift(1.0) * 0.01)


def sweep_row(B):
    """The normal triplet at field B: the step in cm^-1 and nm, its ratio to the 2P fine interval, the reduced-mass term
    in cm^-1, the weak-field anomaly of the largest component in cm^-1, and whether that anomaly is inside its range."""
    step_cm = triplet_wavenumber_shift(B) * 0.01
    return {
        "B": B,
        "step_cm": step_cm,
        "step_nm": h_alpha_shift_nm(B),
        "ratio": step_cm / FINE_INTERVAL_2P_CM,
        "reduced_cm": reduced_mass_shift_cm(B),
        "anomaly_cm": anomalous_weak_field_size_cm(B),
        "weak_valid": B <= breakdown_field(),
    }


def polarisation_fractions(l_upper, l_lower):
    """The angular strength of each q = -1, 0, +1 of the sub-line (l_upper, l_lower), as fractions of its total (A14b.15).
    The radial factor is common to a sub-line and cancels in the fractions."""
    strengths = {-1: 0.0, 0: 0.0, 1: 0.0}
    for m_upper in range(-l_upper, l_upper + 1):
        for m_lower in range(-l_lower, l_lower + 1):
            q = m_upper - m_lower
            if q in strengths:
                strengths[q] += abs(dipole_element(l_upper, m_upper, l_lower, m_lower, q)) ** 2
    total = sum(strengths.values())
    return {q: value / total for q, value in strengths.items()}
