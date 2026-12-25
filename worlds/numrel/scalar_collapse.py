"""A ball of massless scalar field, momentarily at rest, collapsing under its own gravity to a black hole."""
import math

from physics.relativity.general.numerical.theories import scalar_field
from simulation.numrel.spacetime import Spacetime

RUN = {"until": 30.0, "every": 0.5, "radii": [], "horizons": True,
       "slice": {"name": "phi", "half_width": 4.0, "lo": -0.15, "hi": 0.15, "signed": True}}


def build():
    st = Spacetime(h_in=0.04, r_fine=3.0, h_out=0.4, extent=30.0, planes="z", axisymmetric=True)
    st.add_field(scalar_field(), {"phi": lambda x, y, z: 0.4 * math.exp(-(x * x + y * y + z * z))})
    return st
