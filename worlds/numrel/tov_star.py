"""A neutron star in equilibrium: the TOV star of K = 100, Gamma = 2, rho_c = 1.28e-3 (M = 1.400, R = 9.586;
Font et al. 2002), one octant (mirror planes x, y, z = 0), its fluid evolved with the geometry. `build(cowling=True)`
holds the metric at its starting slice (the Cowling approximation: the fluid moves, gravity does not answer)."""
from physics.relativity.general.numerical.tov import tov_star
from simulation.numrel.spacetime import Spacetime

STAR = tov_star(100.0, 2.0, 1.28e-3)


def build(h=0.25, cowling=False, extent=40.0, perturb=0.0):
    st = Spacetime(h_in=h, r_fine=10.0, h_out=1.0, extent=extent, planes="xyz", gravity=not cowling)

    def fluid(x, y, z):
        r = (x * x + y * y + z * z) ** 0.5
        rho, p, psi, alpha = STAR.at(r)
        return rho, 0.0, 0.0, 0.0, p

    def metric(x, y, z):
        r = (x * x + y * y + z * z) ** 0.5
        rho, p, psi, alpha = STAR.at(max(r, 1e-9))
        return psi, alpha
    st.add_fluid(fluid, gamma=2.0, rho_atm=1e-10, k_atm=100.0, metric=metric)
    return st
