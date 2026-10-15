"""The model error of Galilean addition: the first omitted term of Einstein's addition of speeds (A1.13).

Two speeds along one line add, in Galilean relative motion, as u + v (A1.13). Einstein's addition is

    w = (u + v) / (1 + u v / c²) = (u + v) - (u + v) u v / c² + ...

so the Galilean sum is wrong by (u + v) u v / c² to its first order. That first omitted term is the model error of
the Galilean law, and its size is |u + v| |u| |v| / c², for a speed c passed in exact by definition (the SI record).
A speed that may reach c is refused: there the expansion breaks down, and Einstein's addition is needed (A1.13).

Derivation: docs/rigor/tier1_vectors_audit.md, the owner's note of pass 1, P6; docs/tier_notes/tier1.md, re-opening 29.
"""

from engine.tier0_kinematics_scalar.quantity import Quantity


def galilean_model_error(u, v, c):
    """The first omitted term of Einstein's addition of the speeds u and v along a line, as a size (A1.13).

        |u + v| |u| |v| / c²

    u, v: speeds (quantities of one dimension, the speed's); c: the speed of light, exact. Refused where a speed's
    range reaches c (A1.13), since the expansion in u v / c² then does not hold.
    """
    for speed, role in ((u, "u"), (v, "v")):
        if abs(speed).upper >= c.lower:  # A1.13: a speed that may reach c is outside the expansion
            raise ValueError(f"the speed {role} = {speed} may reach c = {c}: Einstein's addition is "
                             "needed, and Galilean addition's model error has no expansion (A1.13)")
    return abs(u + v) * abs(u) * abs(v) / (c * c)
