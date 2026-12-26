"""Three equal black holes at the corners of a triangle in the plane z = 0, each moving tangentially (Bowen-York),
the Hamiltonian constraint solved for the whole: a three-body problem in full general relativity, in 3D with the
z = 0 plane as the one mirror plane. Coarse: a demonstration that any number of sources goes in, not a converged run."""
import math

from simulation.numrel.spacetime import Spacetime

RUN = {"until": 20.0, "every": 1.0, "radii": [], "horizons": True,
       "slice": {"name": "alpha", "half_width": 8.0, "lo": 0.0, "hi": 1.0, "plane": "xy"}}


def build():
    st = Spacetime(h_in=0.16, r_fine=6.0, h_out=1.6, extent=40.0, planes="z")
    r, p = 4.0, 0.35
    for k in range(3):
        a = 2 * math.pi * k / 3
        st.add_black_hole(1.0, (r * math.cos(a), r * math.sin(a), 0.0),
                          momentum=(-p * math.sin(a), p * math.cos(a), 0.0))
    return st
