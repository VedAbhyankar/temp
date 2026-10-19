"""Three spin one-half particles in the GHZ state, and Mermin's contradiction with local realism (slice 12,
14c.2; A14c.4, A14c.5).

The state of three spins is a complex vector of eight discs, in the basis |abc> ordered by 4a + 2b + c, and
the operators are M2's Operators (operators.py) built by tensor products of the Pauli matrices X and Y. Every
expectation value is a complex disc from the disc arithmetic (complex_disc.py), so the value it holds is a
proven range.

The GHZ state is (|000> + |111>) / sqrt(2). Its amplitude 1/sqrt(2) is a disc: the square root of the
Quantity range of 1/2 (sqrt in Tier 0 rounds outward, A0.8), with the radius of that range.

Mermin's argument (N. D. Mermin, Am. J. Phys. 58, 731, 1990): a local assignment gives each spin
predetermined values x_j and y_j in {+1, -1} for sigma_x and sigma_y (A14c.4). The four products are then
  XXX = x1 x2 x3,  XYY = x1 y2 y3,  YXY = y1 x2 y3,  YYX = y1 y2 x3,
and multiplying the last three gives
  XYY * YXY * YYX = (x1 y2 y3)(y1 x2 y3)(y1 y2 x3) = x1 x2 x3 * y1^2 y2^2 y3^2 = x1 x2 x3 = XXX,
because each y_j appears twice and y_j^2 = 1. Quantum mechanics gives XXX = +1 and XYY = YXY = YYX = -1,
whose product is -1, not +1. So no local assignment fits the four values in one run of each setting.
local_assignments_fitting enumerates the 2^6 = 64 assignments and returns the ones that fit: none.

Mermin's sum M = XXX - XYY - YXY - YYX has quantum expectation 1 + 3 = 4 (its range is read from the disc
arithmetic), and its local bound is 2: for the local values, a - b - c - d with b c d = a, the four terms are
each +1 or -1, so their sum is even, and 4 would need a = 1 with b = c = d = -1, whose product -1 is not a = 1.
The sum therefore lies in {-4, -2, 0, 2}, and local_mermin_bound enumerates the 64 assignments to attain 2.

Derivation: docs/tier_notes/tier14c.md, "Three spins and the GHZ state".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, sqrt
from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc, multiply
from engine.tier14a_waves_of_matter.complex_vector import ComplexVector, add_vectors, inner, scale_vector
from engine.tier14a_waves_of_matter.operators import (
    Operator,
    expectation,
    subtract_operators,
    tensor,
)

PAULI_X = Operator([[0, 1], [1, 0]])
PAULI_Y = Operator([[0, -1j], [1j, 0]])
_PAULI = {"X": PAULI_X, "Y": PAULI_Y}
SPIN_VALUES = (1, -1)
SETTINGS = ("XXX", "XYY", "YXY", "YYX")  # the four products, in the order the runs draw them
QUANTUM_VALUES = {"XXX": 1, "XYY": -1, "YXY": -1, "YYX": -1}  # the signs the disc ranges hold (A14c.5)


def _real_range(value):
    """The range [lower, upper] of the real part of a disc, with Quantity's outward rounding (A0.8)."""
    span = Quantity(value.re, DIMENSIONLESS, value.radius)
    return span.lower, span.upper


def _encloses(value, target):
    """Whether the real part's range holds the number target (a disc with an imaginary part is read as its real part)."""
    lower, upper = _real_range(value)
    return lower <= target <= upper


def quantum_sign(value):
    """The sign +1 or -1 that the disc's range holds, and no other (A14c.5).

    Proof: a range of width below 2 holds at most one of +1 and -1, so one sign is the only candidate; the
    range is refused if it holds neither, or if it holds both (the width is then at least 2)."""
    held = [sign for sign in SPIN_VALUES if _encloses(value, sign)]
    if len(held) != 1 or value.radius >= 1.0:  # A14c.5
        raise ArithmeticError(f"the range of {value!r} holds no single sign (A14c.5)")
    return held[0]


def ket(bit):
    """The spin state |0> (bit 0, spin up) or |1> (bit 1, spin down) as a vector of two exact discs."""
    if bit not in (0, 1):
        raise ValueError(f"a spin state is |0> or |1>, not {bit!r}")
    return ComplexVector([ComplexDisc(1.0 if bit == 0 else 0.0), ComplexDisc(1.0 if bit == 1 else 0.0)])


def product_state(*spins):
    """The tensor product of spin states, component ((a, b), c) the product of the components (the
    Kronecker order of M2's tensor, index i times the length of the next factor plus k)."""
    state = spins[0]
    for spin in spins[1:]:
        state = ComplexVector(multiply(a, b) for a in state for b in spin)
    return state


def _amplitude():
    """1/sqrt(2) as a disc: the centre and radius of the Quantity square root of 1/2 (A0.8)."""
    root = sqrt(Quantity(0.5, DIMENSIONLESS))
    return ComplexDisc(root.value, 0.0, root.radius)


def ghz_state():
    """(|000> + |111>) / sqrt(2) for three spins, with its unit norm checked by the disc arithmetic (A14c.5).

    Proof: the components are the discs of 1/sqrt(2) at indices 0 and 7 and exact zeros elsewhere; the norm
    inner(psi, psi) holds sum |psi_j|^2 = 1 for the exact amplitude, and the check refuses a state whose norm
    range misses 1."""
    up = product_state(ket(0), ket(0), ket(0))
    down = product_state(ket(1), ket(1), ket(1))
    state = scale_vector(_amplitude(), add_vectors(up, down))
    norm = inner(state, state, 1.0)
    if not _encloses(norm, 1.0):  # A14c.5
        raise ArithmeticError(f"the GHZ state's norm range {norm!r} misses 1 (A14c.5)")
    return state


def spin_operator(name):
    """The tensor product of the Paulis named by the letters of name, e.g. 'XYY' (M2's tensor).

    Proof: tensor is entrywise (operators.py), so the three-fold product is the Kronecker product of the matrices."""
    if len(name) != 3 or any(letter not in _PAULI for letter in name):
        raise ValueError(f"a three-spin product is three letters from X and Y, not {name!r}")
    return tensor(tensor(_PAULI[name[0]], _PAULI[name[1]]), _PAULI[name[2]])


def expectation_of(name, state):
    """<state| spin_operator(name) |state> as a complex disc: a proven range of the product's value."""
    return expectation(state, spin_operator(name))


def assignments():
    """The 2^6 assignments of +1 and -1 to the six local values, as pairs (x, y) of three each (A14c.4).

    Bit k of the index sets the k-th value: 0 gives +1 and 1 gives -1. Plain integer arithmetic, so no iterator
    package is needed."""
    for code in range(64):
        bits = tuple(SPIN_VALUES[(code >> k) & 1] for k in range(6))
        yield bits[:3], bits[3:]


def local_values(x, y):
    """The four products for a local assignment: x_j and y_j in {+1, -1} for sigma_x and sigma_y on spin j (A14c.4).

    Each product is the product of the predetermined values, the spins being independent in a local model."""
    for value in (*x, *y):
        if value not in SPIN_VALUES:  # A14c.4
            raise ValueError(f"a local value is +1 or -1, not {value!r} (A14c.4)")
    x1, x2, x3 = x
    y1, y2, y3 = y
    return {
        "XXX": x1 * x2 * x3,
        "XYY": x1 * y2 * y3,
        "YXY": y1 * x2 * y3,
        "YYX": y1 * y2 * x3,
    }


def local_assignments_fitting(targets):
    """The local assignments (x, y) whose products equal the targets, a dict from product names to +1 or -1.

    Enumerates all 2^6 assignments of the six values; by the identity in the docstring of this module, the
    quantum targets XXX = +1 with XYY = YXY = YYX = -1 are fitted by none."""
    fitting = []
    for x, y in assignments():
        values = local_values(x, y)  # A14c.4: the products of the local values
        if all(values[name] == sign for name, sign in targets.items()):
            fitting.append((x, y))
    return fitting


def mermin_operator():
    """M = XXX - XYY - YXY - YYX as an Operator (M2's subtraction)."""
    xxx = spin_operator("XXX")
    minus = subtract_operators(xxx, spin_operator("XYY"))
    minus = subtract_operators(minus, spin_operator("YXY"))
    return subtract_operators(minus, spin_operator("YYX"))


def mermin_expectation(state):
    """<M> for the state, as a complex disc: 4 for the GHZ state (its range holds 4)."""
    return expectation(state, mermin_operator())


def local_mermin_bound():
    """The largest value of the local Mermin sum over the 2^6 local assignments: 2 (see the module docstring).

    The sum of four +1 and -1 terms is even, and 4 is excluded by the product identity, so the bound is 2."""
    best = None
    for x, y in assignments():
        values = local_values(x, y)
        total = values["XXX"] - values["XYY"] - values["YXY"] - values["YYX"]
        best = total if best is None else max(best, total)
    return best


def match_count(x, y):
    """How many of the four quantum products the local assignment (x, y) matches (A14c.4)."""
    values = local_values(x, y)
    return sum(1 for name in SETTINGS if values[name] == QUANTUM_VALUES[name])


def local_tally():
    """How many of the 64 assignments match 0, 1, 2, 3 and 4 of the four quantum products (A14c.4)."""
    tally = {matched: 0 for matched in range(5)}
    for x, y in assignments():
        tally[match_count(x, y)] += 1
    return tally


def triple_probabilities(setting):
    """The Born probabilities of the eight outcomes (s1, s2, s3) when spin j is measured along the Pauli
    letter of setting j (X or Y), for the GHZ state.

    The eigenvector of X or Y with outcome s is (1, s)/sqrt(2) or (1, i s)/sqrt(2) in the z basis, so the amplitude
    of the outcome is <e|GHZ> = (conj(u_0 v_0 w_0) + conj(u_1 v_1 w_1)) / sqrt(2), and its probability the squared
    modulus. The eight probabilities sum to one (the amplitudes are orthonormal in each setting)."""
    if len(setting) != 3 or any(letter not in ("X", "Y") for letter in setting):
        raise ValueError(f"a three-spin setting is three letters from X and Y, not {setting!r}")
    probabilities = {}
    for outcome in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1),
                    (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1)):  # fmt: skip
        amplitude = 0j
        for branch in (0, 1):
            term = 1 + 0j
            for letter, sign in zip(setting, outcome):
                component = 1.0 if branch == 0 else (sign if letter == "X" else 1j * sign)
                term *= component / math.sqrt(2.0)
            amplitude += term.conjugate()
        amplitude *= 1.0 / math.sqrt(2.0)
        probabilities[outcome] = abs(amplitude) ** 2
    return probabilities


def measure_triple(setting, uniform):
    """One triple measured in setting, the outcomes drawn by the Born rule from one draw in [0, 1) (A14c.5).

    The outcomes are taken in the order of triple_probabilities, each with its probability, scaled by the sum of the
    computed probabilities so that a draw never falls past the last cell (as in two_spin.measure_pair)."""
    if not 0.0 <= uniform < 1.0:  # A14c.5
        raise ValueError(f"a draw lies in [0, 1), not {uniform!r} (A14c.5)")
    probabilities = triple_probabilities(setting)
    total = sum(probabilities.values())
    target = uniform * total
    cumulative, last_possible = 0.0, None
    for outcome, probability in probabilities.items():
        cumulative += probability
        if probability > 0.0:
            last_possible = outcome
            if target < cumulative:
                return outcome
    return last_possible

