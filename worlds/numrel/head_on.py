"""Two equal black holes released from rest on the z axis (Brill-Lindquist), total mass 1, axisymmetric. The outer
face sits at 120 so that nothing reflected from it reaches the extraction spheres before t = 100."""
from simulation.numrel.spacetime import Spacetime

RUN = {"until": 100.0, "every": 1.0, "radii": [20.0, 30.0, 40.0], "horizons": True,
       "slice": {"name": "alpha", "half_width": 4.0, "lo": 0.0, "hi": 1.0}}


def build():
    st = Spacetime(h_in=1 / 16, r_fine=4.0, h_out=0.8, extent=120.0, planes="z", axisymmetric=True)
    st.add_black_hole(0.5, (0, 0, 1.5))
    st.add_black_hole(0.5, (0, 0, -1.5))
    return st
