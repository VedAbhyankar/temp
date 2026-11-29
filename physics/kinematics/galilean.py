"""The model error of Galilean addition: the first omitted term of Einstein's addition of speeds (A1.13).

Two speeds along one line add, in Galilean relative motion, as u + v (A1.13). Einstein's addition is

    w = (u + v) / (1 + u v / c²) = (u + v) - (u + v) u v / c² + ...

so the Galilean sum is wrong by (u + v) u v / c² to its first order. That first omitted term is the model error of
the Galilean law, and its size is |u + v| |u| |v| / c², for a speed c passed in exact by definition (the SI record).
A speed that may reach c is refused: there the expansion breaks down, and Einstein's addition is needed (A1.13).

The same size bounds the first omitted term for velocities at any angle. For a frame moving at the velocity u and a
body moving at v in it, Einstein's addition is w = (u + v_par + v_perp / γ_u) / (1 + u·v / c²), with v_par and v_perp
the parts of v along u and across it. With 1/γ_u = 1 − |u|²/(2c²) + ... and 1/(1 + x) = 1 − x + ...,

    w = (u + v) − [(u·v)(u + v) + ½ |u|² v_perp] / c² + O(c⁻⁴).

Write a = |u|, b = |v|, θ the angle between them, and take the axes along u and across it: u + v = (a + b cos θ,
b sin θ), v_perp = (0, b sin θ), u·v = a b cos θ. The bracket is a b T with T = (cos θ (a + b cos θ),
sin θ (b cos θ + a/2)), and

    |u + v|² − |T|² = sin²θ (¾ a² + a b cos θ + b²) ≥ sin²θ ((b − a/2)² + a²/2) ≥ 0.

So |first omitted term| = a b |T| / c² ≤ |u + v| |u| |v| / c², with equality for collinear velocities: the size
returned is the model error at every angle, and exact on a line.

Derivation: docs/notes/rigor/tier1_vectors_audit.md, the owner's note of pass 1, P6; docs/notes/tier_notes/tier1.md, re-opening 29.
"""

TIER = (1, "")  # the tier that introduced this module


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
