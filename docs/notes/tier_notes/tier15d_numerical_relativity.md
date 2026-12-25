# Numerical relativity: the metric evolved from its sources

Tier 15b gives the masses and infers the geometry from a tree of known solutions. Here Einstein's equations are
solved as an initial-value problem: the sources and a first slice in, the spacetime out, for any number of black
holes and any field whose Lagrangian is given.

## From an action to equations a grid can step

A field theory is its Lagrangian density L (a scalar) and the action S = int L sqrt(-g) d^4x. Splitting spacetime
into slices of constant t, with lapse alpha, shift beta^i and spatial metric gamma_ij (Arnowitt, Deser and Misner
1962), gives sqrt(-g) = alpha sqrt(gamma) and the inverse metric in those symbols. The engine
(`physics/relativity/general/numerical/action.py`) then derives, by exact symbolic differentiation:

1. the momentum of each component, pi = d(alpha sqrt(gamma) L)/d(d_t f);
2. the Hamiltonian density by the Legendre transform (exact for a Lagrangian quadratic in velocities);
3. Hamilton's equations, d_t f = dH/dpi and d_t pi = -dH/df + D_k dH/d(d_k f);
4. the field's energy density, momentum density and stress, rho = dH/dalpha / sqrt(gamma),
   S_i = -dH/dbeta^i / sqrt(gamma), S^ij = -2 dH/dgamma_ij / (alpha sqrt(gamma)), the sources of gravity.

For the Klein-Gordon field the derived rho, S_i and S_ij agree with the hand-derived stress-energy tensor to the last
printed digit at a random metric (12 digits), and d_t phi = alpha Pi + beta^i d_i phi.

The same steps applied to the Einstein-Hilbert action give the ADM equations. Those are not stable when stepped
(they are only weakly hyperbolic), and the engine evolves the BSSN form instead (Shibata and Nakamura 1995;
Baumgarte and Shapiro 1999), a change of variables plus added constraints, with 1+log slicing and the Gamma-driver
shift that let black holes move across the grid as punctures (Baker et al. 2006; Campanelli et al. 2006). This step
is a choice made for the numerics, not a consequence of the action; `gravity.py` writes it out term by term.

## Starting data

The first slice must satisfy the constraints. On a conformally flat slice with K = 0 the Hamiltonian constraint is a
nonlinear Poisson equation for the conformal factor psi; black holes enter as punctures, psi = 1 + sum m/(2r) + u,
with Bowen and York's curvature for each hole's momentum and spin, and fields through their rho. The engine solves
for u by Newton's method with BiCGSTAB on the run's own grid.

Check, from first principles: for one hole of bare mass 1 with spin S = 0.5, the horizon finder measures the
horizon's area, the Christodoulou formula M^2 = M_irr^2 + S^2/(4 M_irr^2) gives 1.0844, and the conformal factor's
fall-off far away gives the ADM mass 1.0849. The two must agree up to the energy in the slice's gravitational waves,
which Bowen-York data carry a little of (positive, of order 1e-3 here).

## Runs

- One hole (Schwarzschild, M = 1): the slice settles to the steady "trumpet" of the moving-puncture gauge within
  t of about 20; the horizon on the first slice is found at isotropic radius 0.5000 with M_irr = 0.99999 (exact: 0.5
  and 1).
- A ball of massless scalar field, total mass 0.592 (from psi's fall-off), at rest: it collapses, an apparent horizon
  appears at t of about 5, and the hole settles at M_irr = 0.462: about 78 percent of the energy falls in, the rest
  leaves as an outgoing scalar wave. The horizon's mass drifts down by 0.6 percent over 20 units of time afterward,
  which the area theorem forbids: that drift is the run's truncation error at this resolution (spacing 0.04).
- One hole of mass 1/2 moving at momentum 0.1 crosses the grid with its horizon mass held to 0.5 percent (0.5025 to
  0.5052 over 0.8 of travel), the error of a spacing of 1/16.
- Two equal holes from rest, 3 apart (Brill-Lindquist, total mass 1, `films/numrel/head_on/`): they fall together,
  a common horizon appears at t of about 23, and the l = 2 wave arrives at radii 20, 30 and 40 with the same shape in
  retarded time t - R (it travels at the speed of light), peak R |psi4| = 0.021. The energy in that wave to retarded
  time 60 is 4.3e-4 of the mass at R = 40, about 3.9e-4 extrapolated in 1/R; Witek et al. (2011) give 5.3e-4 to 5.6e-4
  for holes starting further apart (proper separations 12 to 22), with the energy growing with the separation, so a
  closer start gives less. The ringdown is not clean at this resolution: a fit after the peak leaves 40 percent
  residual and gives angular frequency 0.29 to 0.35 against 0.3737 for the Schwarzschild l = 2 mode (Leaver 1985).
  A first run with the outer face at 50 gave 0.372, but its late signal was spoiled by reflections. A run at
  spacing 1/32 is the next check.

## Limits

- One stretched grid and no mesh refinement: a binary's inspiral in full 3D is out of reach of a session's compute.
- The momentum constraint is solved only for fields at rest at the start (black holes may move and spin).
- Every figure above is a labelled estimate: the constraint's size, the horizon's drift and two resolutions (where
  run) give its error; none is a proven enclosure.

References: Arnowitt, Deser & Misner 1962; York 1979; Bowen & York 1980; Shibata & Nakamura 1995; Baumgarte &
Shapiro 1999; Brandt & Bruegmann 1997; Alcubierre et al. 2001 (cartoon), 2003 (gauges); Baker et al. 2006;
Campanelli et al. 2006; Gundlach 1998 (horizon flow); Christodoulou 1970; Leaver 1985; Witek et al. 2011,
arXiv:1105.5391 (head-on energies, E/M about 5.3e-4 to 5.6e-4 for proper separations 12 to 22).
