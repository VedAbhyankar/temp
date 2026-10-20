"""Tier 17d.3: the CKM matrix, its unitarity as an operator identity, and the first row's sum (A17d.11).

The Cabibbo–Kobayashi–Maskawa matrix in the standard parametrisation (PDG 2024, Quark-Mixing Matrix,
eq. 12.2; Chau and Keung 1984), with angles θ12, θ23, θ13 and one phase δ, and s_ij = sin θ_ij, c_ij = cos θ_ij:

    V = [[ c12 c13,                          s12 c13,                          s13 e^(−iδ) ],
         [ −s12 c23 − c12 s23 s13 e^(iδ),    c12 c23 − s12 s23 s13 e^(iδ),     s23 c13      ],
         [  s12 s23 − c12 c23 s13 e^(iδ),   −c12 s23 − s12 c23 s13 e^(iδ),     c23 c13      ]]

Each entry is a complex disc of M2 (engine/tier14a_waves_of_matter/complex_disc.py): its centre is the binary64
value of the entry, and its radius is the rounding bound of that value. The matrix is an Operator, so V†V is the
operator product of M2 (operators.product, adjoint), and its entries are discs holding the exact V†V for every V in
the set. Unitarity is the identity V†V = 1: it holds when every diagonal disc holds 1 and every off-diagonal disc
holds 0. The radius of each disc of V†V is the proven bound on the defect.

The first row's sum |V_ud|² + |V_us|² + |V_ub|² is a number read from the PDG (values and σ below). Its deficit from
one is stated in units of its σ, the σ propagated from the elements' σ alone (their correlations are not in the
PDG's first-row table, and this is labelled).

Assumption A17d.11: the three-generation CKM matrix is unitary (tree level, no new quarks); the operator check is
on the parametrisation's own entries, and the first-row data are compared against that unitarity, which is tested here.
"""

import math

from engine.tier0_kinematics_scalar.enforcement import HELD, enforce
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier0_kinematics_scalar.records import Source
from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.operators import Operator, adjoint, product

# The binary64 rounding of one entry: a product of at most sixteen binary64 operations (γ_16 ≈ 16u, u = 2⁻⁵³)
# plus the trigonometric functions' one-ulp errors, a labelled estimate of the radius (A17d.11, A0.7).
_U = 2.0**-53
ENTRY_RADIUS = 16.0 * 2.0 * _U


PDG_CKM_SOURCE = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), Quark-Mixing (CKM) Matrix review, "
    "revised April 2024 by A. Ceccucci, Z. Ligeti and Y. Sakai",
    "eq. 12.7 |V_ud| = 0.97367 ± 0.00032 (superallowed 0⁺→0⁺); eq. 12.8 |V_us| = 0.22431 ± 0.00085; "
    "eq. 12.12 |V_ub| = (3.82 ± 0.20) × 10⁻³; first row |V_ud|² + |V_us|² + |V_ub|² = 0.9984 ± 0.0007, "
    "a 2.3 σ tension (read from the review's section 12.4)",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-ckm-matrix.pdf",
)

# (value, σ) of each printed element, read from the PDG 2024 review (PDG_CKM_SOURCE).
V_UD = (0.97367, 0.00032)
V_US = (0.22431, 0.00085)
V_UB = (3.82e-3, 0.20e-3)
# The PDG's own first-row sum of the same independently measured elements, section 12.4, printed (not computed here).
FIRST_ROW_PDG_GLOBAL = Quantity(0.9984, DIMENSIONLESS, radius=0.0007)


def _entries(s12, s23, s13, delta):
    """The nine entries of the standard parametrisation, as binary64 complex numbers (A17d.11)."""
    c12 = math.sqrt(1.0 - s12 * s12)
    c23 = math.sqrt(1.0 - s23 * s23)
    c13 = math.sqrt(1.0 - s13 * s13)
    e = complex(math.cos(delta), math.sin(delta))  # e^(iδ)
    return [
        [c12 * c13, s12 * c13, s13 / e],
        [-s12 * c23 - c12 * s23 * s13 * e, c12 * c23 - s12 * s23 * s13 * e, s23 * c13],
        [s12 * s23 - c12 * c23 * s13 * e, -c12 * s23 - s12 * c23 * s13 * e, c23 * c13],
    ]


def ckm_operator(s12, s23, s13, delta):
    """The CKM matrix of the standard parametrisation as an M2 Operator of complex discs (A17d.11).

    Each angle's sine is a number in (0, 1), a plain float; the cosines are the square roots of 1 − s². A sine
    outside [0, 1] is refused: it is no angle of a unitary matrix in this parametrisation. delta is the CP phase
    in radians."""
    for name, s in (("s12", s12), ("s23", s23), ("s13", s13)):
        enforce(
            "A17d.11",
            0.0 <= s < 1.0,
            f"A17d.11: the sine of an angle is in [0, 1), not {name} = {s!r}",
            ValueError,
            lift=HELD,
        )
    rows = []
    for row in _entries(s12, s23, s13, delta):
        rows.append([ComplexDisc(z.real, z.imag, radius=ENTRY_RADIUS) for z in row])
    return Operator(rows)


def unitarity_defect(v):
    """V†V − 1 as an M2 Operator of discs: each entry holds the exact defect for every V in the set (A17d.11)."""
    p = product(adjoint(v), v)
    rows = []
    for i in range(3):
        row = []
        for j in range(3):
            entry = p[i][j]
            row.append(ComplexDisc(entry.re - (1.0 if i == j else 0.0), entry.im, radius=entry.radius))
        rows.append(row)
    return Operator(rows)


def unitarity_bound(v):
    """The largest radius of the entries of V†V: the proven bound on |V†V − 1| (A17d.11).

    The check is the identity itself: every disc of V†V must contain 1 on the diagonal and 0 off it. Where it does
    not, the assumption is refused by name."""
    p = product(adjoint(v), v)
    worst = 0.0
    for i in range(3):
        for j in range(3):
            target = 1.0 if i == j else 0.0
            entry = p[i][j]
            miss = math.hypot(entry.re - target, entry.im)
            enforce(
                "A17d.11",
                miss <= entry.radius,
                f"A17d.11: V†V's entry ({i}, {j}) misses the identity by {miss!r}, beyond its bound {entry.radius!r}",
                ValueError,
                lift=HELD,
            )
            worst = max(worst, entry.radius)
    return worst


def first_row_sum():
    """|V_ud|² + |V_us|² + |V_ub|² from the PDG's elements, a dimensionless Quantity (A17d.11)."""
    total = 0.0
    for value, _ in (V_UD, V_US, V_UB):
        total += value * value
    return Quantity(total, DIMENSIONLESS)


def first_row_sigma():
    """The first row's σ, linear propagation of the elements' σ: Σ (2 v_i σ_i)² under the root (labelled, A17d.11)."""
    variance = 0.0
    for value, sigma in (V_UD, V_US, V_UB):
        variance += (2.0 * value * sigma) ** 2
    return math.sqrt(variance)


def first_row_deficit_in_sigma():
    """(1 − the first row's sum) in units of its σ: the number of σ by which the first row falls short of unitarity."""
    return (1.0 - first_row_sum().value) / first_row_sigma()
