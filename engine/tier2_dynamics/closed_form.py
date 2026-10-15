"""Newton's second law in closed form, for the calculator.

It holds the acceleration a net force gives a mass (A2.3) and the weight a uniform field
gives it (A2.7). Tier 1's calculator works out the motion that follows.

Derivation: docs/tier_notes/tier2.md, "a = F·(1/m), with its range".
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE_PER_SECOND_SQUARED,
    Dimension,
    DimensionError,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM, NEWTON

POSITIVE = "positive"  # our universe's masses: every one surely positive (A2.2)
SIGNS = (POSITIVE, "either")  # the rules a universe may bend A2.2 to


RESISTANCE = Dimension(mass=1, time=-1)  # kg/s: a force over a speed, Aristotle's medium
NEWTONS = Quantity(0.0, RESISTANCE)  # ours: no medium sets the speed, F = m a (A2.3)
THICKEST = 1e6  # the largest medium a universe may bend A2.3 to, kg/s


def checked_resistance(resistance):
    """The medium's resistance R: 0 kg/s in our universe, F = m a; else Aristotle's law
    v = F / R, R surely above zero and at most 10⁶ kg/s (A2.3)."""
    require(resistance, RESISTANCE, "a medium's resistance")
    if resistance.value == 0.0 and resistance.radius == 0.0:  # A2.3: ours
        return resistance
    if resistance.lower <= 0.0 or resistance.upper > THICKEST:  # A2.3: Aristotle's medium
        raise ValueError(f"a medium's resistance is surely above 0 and at most {THICKEST:g} "
                         f"kg/s, not {resistance!r} (A2.3)")  # fmt: skip
    return resistance


def aristotle_velocity(net_force, resistance):
    """The velocity a net force gives a body in Aristotle's world (A2.3 bent).

        v = F * (1/R)

    The speed follows the force at every moment: no force, no motion, and a body's mass
    enters only through its weight. Physics IV.8 and De Caelo I.6 state it as proportions
    (speed as weight over the medium's thickness); this is their modern reading."""
    checked_vector(net_force, NEWTON, "a net force")
    checked_resistance(resistance)
    if resistance.lower <= 0.0:  # A2.3: only Aristotle's medium sets a speed from a force
        raise ValueError(f"v = F / R needs a medium, R above zero, not {resistance!r} (A2.3)")
    return net_force * (1 / resistance)


def checked_signs(signs):
    """The signs a mass may take: "positive" in our universe, else "either" (A2.2)."""
    if signs not in SIGNS:  # A2.2
        raise ValueError(f"the signs a mass may take are one of {SIGNS}, not {signs!r}")
    return signs


ISOTROPIC = Quantity(0.0, Dimension())  # ours: inertia the same in every direction (A2.21)
MOST_ANISOTROPY = 1.0  # the largest share δ a universe may bend A2.21 to


def checked_anisotropy(share):
    """δ, the share by which a body's inertia along y exceeds its inertia along the other
    axes: 0 in our universe, else a plain number within -0.5 and 1 (A2.21)."""
    require(share, Dimension(), "the anisotropy of inertia")
    if share.lower <= -0.5 or share.upper > MOST_ANISOTROPY:  # A2.21: a mass tensor kept positive
        raise ValueError(f"the anisotropy δ lies above -0.5 and at most 1, not {share!r} (A2.21)")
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
    if checked_signs(signs) == POSITIVE and mass.lower <= 0.0:  # A2.2, as the universe has it
        raise ValueError(f"a mass is surely positive, not {mass!r} (A2.2)")
    if mass.lower <= 0.0 <= mass.upper:  # A2.2: 1/m exists in every universe
        raise ValueError(f"a mass is surely nonzero, of either sign, not {mass!r} (A2.2)")
    if meaning is not None and mass.lower < 0.0:  # A2.2 bent: no meaning below zero
        raise ValueError(f"{meaning}, so the negative mass {mass!r} is refused (A2.2)")
    return mass


def checked_total(total, role):
    """A sum of masses that a formula divides by, checked to be surely nonzero (A2.2).

    In our universe every mass is positive and so is every sum. Where A2.2 is bent a positive
    and a negative mass may sum to zero, and then v = p / (m1 + m2) has no value: the pair has
    momentum and no mass to carry it. `role` names the formula in the refusal.
    """
    if total.lower <= 0.0 <= total.upper:  # A2.2 bent: masses that may sum to zero
        raise ValueError(
            f"{role}: the masses sum to {total!r}, which may be zero, and nothing divides by "
            "zero (A2.2)"
        )
    return total


def checked_vector(value, dimension, role):
    """`value`, checked to be a Vector of `dimension`; `role` names it in a refusal."""
    if not isinstance(value, Vector):
        raise TypeError(f"{role} is a vector in {dimension}, not {value!r}")
    if value.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
    return value
