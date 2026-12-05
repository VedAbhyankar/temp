"""The model error of Galilean addition: the first omitted term of Einstein's addition of speeds (A1.13).

Two speeds along one line add, in Galilean relative motion, as u + v (A1.13). Einstein's addition is

Derivation: docs/notes/rigor/archive/tier1_vectors_audit.md, the owner's note of pass 1, P6; docs/notes/tier_notes/tier1.md, re-opening 29.
Proof: tier1.md, "Methods and proofs", `galilean.py`, the module."""

TIER = (1, "")  # the tier that introduced this module


def galilean_model_error(u, v, c):
    """The first omitted term of Einstein's addition of the speeds u and v along a line, as a size (A1.13).

        |u + v| |u| |v| / c²

    Proof: tier1.md, "Methods and proofs", `galilean.py`, galilean_model_error."""
    for speed, role in ((u, "u"), (v, "v")):
        if abs(speed).upper >= c.lower:  # A1.13: a speed that may reach c is outside the expansion
            raise ValueError(f"the speed {role} = {speed} may reach c = {c}: Einstein's addition is "
                             "needed, and Galilean addition's model error has no expansion (A1.13)")
    return abs(u + v) * abs(u) * abs(v) / (c * c)
