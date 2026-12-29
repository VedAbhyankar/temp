"""Newton's second law in closed form, for the calculator.

It holds the acceleration a net force gives a mass (A2.3) and the weight a uniform field
gives it (A2.7). Tier 1's calculator works out the motion that follows.

Derivation: docs/notes/tier_notes/tier2.md, "a = F·(1/m), with its range".
"""

TIER = (2, "")  # the tier that introduced this module

from mathematics.core.enforcement import HELD, INPUT, decide, enforce
from mathematics.core.quantity import (
    METRE_PER_SECOND_SQUARED,
    Dimension,
    DimensionError,
    Quantity,
    require,
)
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM, NEWTON

POSITIVE = "positive"  # our universe's masses: every one surely positive (A2.2)
SIGNS = (POSITIVE, "either")  # the rules a universe may bend A2.2 to


RESISTANCE = Dimension(mass=1, time=-1)  # kg/s: a force over a speed, Aristotle's medium
NEWTONS = Quantity(0.0, RESISTANCE)  # ours: no medium sets the speed, F = m a (A2.3)
THICKEST = 1e6  # the largest medium a universe may bend A2.3 to, kg/s
_THICKEST = Quantity(THICKEST, RESISTANCE)
_ZERO_KG = Quantity(0.0, KILOGRAM)


def checked_resistance(resistance):
    """The medium's resistance R: 0 kg/s in our universe, F = m a; else Aristotle's law
    v = F / R, R surely above zero and at most 10⁶ kg/s (A2.3)."""
    require(resistance, RESISTANCE, "a medium's resistance")
    if resistance.value == 0.0 and resistance.radius == 0.0:  # A2.3: ours
        return resistance
    # A2.3: Aristotle's medium. v = F / R divides by R, so R surely nonzero holds in every mode; its
    # sign and its size are the bend's chosen range, which creative mode frees (item 88 (4))
    enforce("A2.3", decide(resistance, "!=", NEWTONS),
            f"a medium's resistance is surely nonzero, not {resistance!r}", ValueError)  # fmt: skip
    enforce("A2.3", decide(resistance, ">", NEWTONS),
            f"a medium's resistance is surely above 0, not {resistance!r}", ValueError, lift=INPUT)  # fmt: skip
    enforce("A2.3", decide(resistance, "<=", _THICKEST),
            f"a medium's resistance is at most {THICKEST:g} kg/s, not {resistance!r}",
            ValueError, lift=INPUT)  # fmt: skip
    return resistance


def aristotle_velocity(net_force, resistance):
    """The velocity a net force gives a body in Aristotle's world (A2.3 bent).

        v = F * (1/R)

    The speed follows the force at every moment: no force, no motion, and a body's mass
    enters only through its weight. Physics IV.8 and De Caelo I.6 state it as proportions
    (speed as weight over the medium's thickness); this is their modern reading."""
    checked_vector(net_force, NEWTON, "a net force")
    checked_resistance(resistance)
    # A2.3: only Aristotle's medium sets a speed from a force; v = F / R has no meaning at R = 0
    enforce("A2.3", decide(resistance, "!=", NEWTONS),
            f"v = F / R needs a medium, R not zero, not {resistance!r}", ValueError)  # fmt: skip
    return net_force * (1 / resistance)


def checked_signs(signs):
    """The signs a mass may take: "positive" in our universe, else "either" (A2.2)."""
    enforce("A2.2", signs in SIGNS,  # a setting outside the list names no rule
            f"the signs a mass may take are one of {SIGNS}, not {signs!r}", ValueError)  # fmt: skip
    return signs


ISOTROPIC = Quantity(0.0, Dimension())  # ours: inertia the same in every direction (A2.21)
MOST_ANISOTROPY = 1.0  # the largest share δ a universe may bend A2.21 to


def checked_anisotropy(share):
    """δ, the share by which a body's inertia along y exceeds its inertia along the other
    axes: 0 in our universe, else a plain number within -0.5 and 1 (A2.21)."""
    require(share, Dimension(), "the anisotropy of inertia")
    # A2.21: M = m (1 + δ ŷŷ) is singular at δ = -1 (held in every mode), M⁻¹ is proven for every
    # other δ (audit section 4.1), and the range above -0.5 and at most 1 is the bend's chosen one
    enforce("A2.21", decide(share, "!=", -1.0),
            f"the anisotropy δ is not -1, where M is singular, not {share!r}", ValueError)  # fmt: skip
    enforce("A2.21", decide(share, ">", -1.0),
            f"the anisotropy δ lies above -1, not {share!r}", ValueError, lift=INPUT)  # fmt: skip
    enforce("A2.21", decide(share, ">", -0.5),
            f"the anisotropy δ lies above -0.5, not {share!r}", ValueError, lift=INPUT)  # fmt: skip
    enforce("A2.21", decide(share, "<=", MOST_ANISOTROPY),
            f"the anisotropy δ is at most 1, not {share!r}", ValueError, lift=INPUT)  # fmt: skip
    return share


def acceleration(net_force, mass, signs=POSITIVE, anisotropy=ISOTROPIC):
    """The acceleration a net force, a vector of newtons, gives a mass (A2.3).

    a = F * (1/m)

    signs: the signs a mass may take, as the universe has A2.2
    anisotropy: δ, 0 in our universe (A2.21). Bent, the mass is a tensor,
    M = m (1 + δ ŷŷ), and a = M⁻¹ F. Since ŷŷ projects onto y, M⁻¹ = (1/m)(1 − δ/(1 + δ) ŷŷ):

        a = (F_⊥ + (F_y / (1 + δ)) ŷ) * (1/m),  F_y the push's part along ŷ, F_⊥ the rest
    """
    checked_vector(net_force, NEWTON, "a net force")
    inverse = 1 / checked_mass(mass, signs)
    if anisotropy.value == 0.0 and anisotropy.radius == 0.0:  # A2.21: ours, one inertia
        return net_force * inverse
    checked_anisotropy(anisotropy)
    # A2.21: a = (1/m) (F_⊥ + (F_y / (1 + δ)) ŷ), F_⊥ = Σ_{k≠y} F_k ê_k (audit section 4.1).
    # Each of F_k, m and δ occurs once, so the range is the exact one (G1); the basis vectors
    # are built once per call.
    up = Vector(*(Quantity(float(i == 1), Dimension()) for i in range(net_force.axes)))  # ŷ
    zero = Quantity(0.0, NEWTON)
    across = Vector(*(zero if i == 1 else net_force[i] for i in range(net_force.axes)))  # F_⊥
    along = net_force[1] * (1 / (1.0 + anisotropy))  # A2.21: M⁻¹'s part along ŷ, 1/(1 + δ)
    return (across + up * along) * inverse


def weight(mass, field, signs=POSITIVE):
    """The weight a uniform field gives a mass.

        W = m g

    field: g, in m/s^2, which is N/kg
    One mass both feels the field and resists it, so W / m is g whatever the mass (A2.7).
    """
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    return field * checked_mass(mass, signs)  # A2.2, as the universe has it


def checked_mass(mass, signs, meaning=None):
    """`mass`, checked to be a surely positive number of kilograms (A2.2).

    signs: the signs a mass may take, as the universe has A2.2, stated at every call so that
    no check keeps our universe's rule where a scene bends it. "either" takes a mass surely
    nonzero, of either sign, since 1/m must exist; a range that holds zero is refused in every
    universe.
    meaning: where the formula that takes the mass has no meaning for a negative one, what it
    lacks; a negative mass is then refused with those words, in every universe.
    """
    require(mass, KILOGRAM, "a mass")
    if checked_signs(signs) == POSITIVE:  # A2.2, as the universe has it
        enforce("A2.2", decide(mass, ">", _ZERO_KG),
                f"a mass is surely positive, not {mass!r}", ValueError, lift=INPUT)  # fmt: skip
    # A2.2: 1/m exists in every universe, so a mass surely nonzero holds in every mode
    enforce("A2.2", decide(mass, "!=", _ZERO_KG),
            f"a mass is surely nonzero, of either sign, so that 1/m exists, not {mass!r}", ValueError)  # fmt: skip
    if meaning is not None:  # A2.2 bent: the formula has no meaning below zero
        enforce("A2.2", decide(mass, ">", _ZERO_KG),
                f"{meaning}, so the negative mass {mass!r} is refused", ValueError)  # fmt: skip
    return mass


def checked_total(total, role):
    """A sum of masses that a formula divides by, checked to be surely nonzero (A2.2).

    In our universe every mass is positive and so is every sum. Where A2.2 is bent a positive
    and a negative mass may sum to zero, and then v = p / (m1 + m2) has no value: the pair has
    momentum and no mass to carry it. `role` names the formula in the refusal.
    """
    # A2.2 bent: masses that sum to zero leave nothing to divide by, in every mode
    enforce("A2.2", decide(total, "!=", Quantity(0.0, total.dimension)),
            f"{role}: the masses sum to {total!r}, and nothing divides by zero", ValueError)  # fmt: skip
    return total


def checked_vector(value, dimension, role, assumption="A1.1"):
    """`value`, checked to be a Vector of `dimension`; `role` names it in a refusal.

    assumption: the id of the assumption the caller enforces (A2.4 for a force, A3.2 for a
    displacement, A4.1 for a velocity in momentum), carried by the refusal. A caller of a
    tier whose ids sprint has not run keeps A1.1, a vector being a vector."""
    enforce(assumption, isinstance(value, Vector),  # a type
            f"{role} is a vector in {dimension}, not {value!r}", TypeError)  # fmt: skip
    enforce(assumption, value.dimension == dimension,  # a dimension (A0.5)
            f"{role} must be in {dimension}, not {value.dimension}: {value}", DimensionError)  # fmt: skip
    return value
