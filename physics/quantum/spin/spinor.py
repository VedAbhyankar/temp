"""A spin-one-half state: two complex amplitudes of unit norm (A14c.1).

The amplitude up is the coefficient of spin up along z, and down of spin down along z, so the
state is up |+z> + down |-z>. The probability of finding the atom in either is the squared
modulus of its amplitude; these add to one, to the rounding budget NORM_TOLERANCE.
"""

TIER = (14, "c")  # the tier that introduced this module

import math

NORM_TOLERANCE = 1e-12


class Spinor:
    """A state of one spin one-half particle, as the pair of its complex amplitudes."""

    __slots__ = ("up", "down")

    def __init__(self, up, down):
        self.up = complex(up)
        self.down = complex(down)
        norm = abs(self.up) ** 2 + abs(self.down) ** 2
        if abs(norm - 1.0) > NORM_TOLERANCE:  # A14c.1
            raise ValueError(f"a spin state has unit norm, not {norm!r} (A14c.1)")

    def amplitudes(self):
        return (self.up, self.down)

    def __repr__(self):
        return f"Spinor({self.up!r}, {self.down!r})"


def from_uniform(u, v):
    """The state whose Bloch vector is uniform on the sphere, from two draws u and v in [0, 1).

    With cos(theta) = 2u - 1 uniform on [-1, 1] (Archimedes) and phi = 2 pi v uniform on the
    circle, the state is cos(theta/2) |+z> + sin(theta/2) e^{i phi} |-z>. Its Bloch vector is
    (sin theta cos phi, sin theta sin phi, cos theta), a unit vector pointing where the draws
    say, so the ensemble of such states is an unpolarised beam.
    """
    if not (0.0 <= u < 1.0 and 0.0 <= v < 1.0):  # A14c.1
        raise ValueError(f"the draws lie in [0, 1), not {u!r} and {v!r} (A14c.1)")
    cos_theta = 2.0 * u - 1.0
    cos_half = math.sqrt((1.0 + cos_theta) / 2.0)
    sin_half = math.sqrt((1.0 - cos_theta) / 2.0)
    phi = 2.0 * math.pi * v
    return Spinor(cos_half, sin_half * complex(math.cos(phi), math.sin(phi)))
