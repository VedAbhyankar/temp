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
is a choice made for the numerics; the action leaves it open. `gravity.py` writes it out term by term.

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
- Two equal holes from rest, 3 apart (Brill-Lindquist, total mass 1, `artifacts/films/numrel/head_on/`): they fall together,
  a common horizon appears at t of about 23, and the l = 2 wave arrives at radii 20, 30 and 40 with the same shape in
  retarded time t - R (it travels at the speed of light), peak R |psi4| = 0.021. The energy in that wave to retarded
  time 60 is 4.3e-4 of the mass at R = 40, about 3.9e-4 extrapolated in 1/R; Sperhake et al. (2011) give 5.32e-4 to 5.56e-4
  for holes starting further apart (proper separations 12 to 22), with the energy growing with the separation, so a
  closer start gives less. The ringdown is not clean at this resolution: a fit after the peak leaves 40 percent
  residual and gives angular frequency 0.29 to 0.35 against 0.3737 for the Schwarzschild l = 2 mode (Leaver 1985).
  A first run with the outer face at 50 gave 0.372, but its late signal was spoiled by reflections. A run at
  spacing 1/32 is the next check.

## The head-on merger on nested boxes

Two holes of bare mass 1/2 from rest at z = +-5 (Brill-Lindquist, total mass M = 1; coordinate separation 10, against
10.24 in the published run) on seven fixed nested boxes (`worlds/numrel/head_on_refined.py`, `refine.Hierarchy`,
axisymmetric), at four coarse spacings h0 = 2.8, 2.4, 2.0 and 1.6 (finest h0/64: 0.044 to 0.025, so m/h = 11 to
20 per hole). Read by `tools/numrel_head_on.py`; the record is in `artifacts/films/numrel/head_on_refined/`.

- A common apparent horizon forms at t of about 50; at the end of the finest run M_irr = 0.9955 (the finder's
  tolerance 1e-3 on the expansion).
- The l = 2 wave reaches r = 20, 30 and 40 with the same shape in retarded time u = t - r*. The two finer runs agree
  in phase to about 0.5 M through the burst (peak r psi4 = 0.0126 against 0.0121); the coarsest lags by about 3 M.
- Radiated energy (l = 2 and l = 4, r = 40, retarded time 20 to 85, after the spurious pulse of the conformally
  flat data, which carries about 5 percent more if counted): 4.44e-4, 4.61e-4, 5.19e-4 and 5.24e-4 of the mass from
  coarse to fine. At r = 30 and r = 40 the finest run agrees to 0.1 percent; r = 20 reads 4 percent more (its near
  zone). The two finest runs differ by 1.1 percent; the apparent order from the three finest is 12.8, far from the
  scheme's 4, so the coarser runs are outside the asymptotic range and the order is taken as 4: Richardson from the
  two finest gives E = 5.28e-4 with a correction of 4.0e-6 (0.8 percent), the run's error estimate (labelled).
  Published for the same data at d/M = 10.24: 5.32e-4, uncertain by 1 to 4 percent (Sperhake et al. 2011, table I);
  the difference is 0.7 percent, inside their uncertainty (the closer start at 10 radiates slightly less than one at 10.24).
- Ringdown at r = 40, fitted 10 to 40 M after the peak: M omega = 0.3728 and M / tau = 0.0858 on the finest run
  (residual 2.5 percent of the signal; 0.3722 and 0.0864 at h0 = 1.6, residual 2.0 percent), against 0.3737 and 0.0890 for Schwarzschild l = 2, n = 0 (Leaver 1985), with
  M_f = M - E within 0.1 percent of M: 0.2 percent in frequency, 3.6 percent in damping.
- A first box layout put the finest box's face 0.14 outside the final horizon (radius about 1.06); that run turned
  noisy at t = 100. The boxes now hold the final hole with two spacings of margin.

## A star on the evolving geometry

The TOV star of Font et al. (2002) (`physics/relativity/general/numerical/tov.py`: polytrope K = 100, Gamma = 2,
rho_c = 1.28e-3; M = 1.40016, R = 9.5856, baryon mass 1.50618; halving the radial step changes M by 1.5e-9) is put on
the grid as Valencia hydrodynamics (`hydro.c`: HLLE fluxes, MC limiter, an atmosphere of rho = 1e-10) on BSSN, in an
octant at spacing 0.5 (`worlds/numrel/tov_star.py`, 58 points an axis), and evolved to t = 800 (geometry frozen,
Cowling) and t = 700 (geometry evolved). Read by `tools/numrel_tov.py`; `artifacts/films/numrel/tov_star/`.

- The rest mass holds to 1e-7 of 1.506292 in both runs (the scheme conserves it; the baryon mass from the TOV
  integration is 1.50618).
- The truncation error of the starting data excites the radial modes. Spectral peaks of rho_c(t) (resolution 0.25 and
  0.29 kHz): Cowling 2.56, 4.21, 5.83 kHz against 2.696, 4.534, 6.346 for F, H1, H2 (Font et al. 2002, table II);
  full GR 1.42, 3.63, 5.40 kHz against 1.442, 3.955, 5.916. The frequencies are low by 1.5 to 9 percent, more for the
  higher overtones, as a coarse surface makes them (Font et al. find the same direction at their coarse grids).
- With the geometry evolved the central density drifts down by 6 percent over 700 M at spacing 0.5 (the central
  lapse from 0.6709 to 0.6838): the star slowly expands, a resolution error. At spacing 0.25 (116 points an axis,
  to t = 450) the drift over 440 M is +0.2 percent against -2.3 percent at 0.5 over the same time, and the peaks move
  toward the perturbative values: 1.47, 3.88, 5.70 kHz (resolution 0.45 kHz) against 1.442, 3.955, 5.916; the
  overtones' error falls from 8 to 9 percent to 2 to 4 percent.

## Two holes on an orbit in 3D

`worlds/numrel/orbit.py` on moving boxes (`boxes.Forest`): two holes of bare mass 1/2, 6 apart, Bowen-York momenta
0.133 tangent to the separation, the finest two levels following each hole. A box made by merging two followers
follows the union of its holes (grows, shrinks, recentres), a box never moves past its parent's evolved points, and
once the holes meet the finest followers go and the next widen around the final hole (`artifacts/films/numrel/orbit/`).

- At m/h = 16 (finest 1/32) the holes plunge and meet at t of about 49 after about half an orbit; the (2,2) wave at
  r = 12 and 16 agrees in retarded time through the merger, peak |r psi4_22| about 0.016.
- At m/h = 8 (finest 1/16) the separation fell to 5.2 and then grew to 17: the punctures are under-resolved there.
- The evolution after the merger goes to NaN at t = 94; the ringdown is not measured. One resolution: labelled
  estimates throughout.

## Point charges

A body of charge q and mass m enters through its action, S = -m int dtau + q int A_mu dx^mu, spread over a smooth
kernel of radius R (particles.c). The same kernel does two jobs: it deposits the body's current into Maxwell's
equations, and it reads the field back for the Lorentz force. The two must be the same weights. A force read at the
kernel's centre alone was the fault behind the early runs, where the pull lagged Coulomb and then turned back. An
accelerating cloud's own field at its centre is the cloud's potential there, about 1.36 times the weight the
self-energy gives, so the centre read a larger electromagnetic mass than the cloud has. With a bare mass below that
mass, the delayed self-force overshot and the motion reversed (q = 3, m = 1, R = 1: the momentum peaked at t = 2.5
and changed sign at t = 5). Gathered with the deposit's weights, the static self-field exerts no net force: the
discrete Green's function is symmetric and the difference operator antisymmetric.

Two further faults were measured and fixed:

- In an axisymmetric run the deposit sums 2 pi x delta over the half line x > 0, an odd integrand. The midpoint rule
  then has the end term h^2 g'(0)/24 = (9/24)(h/R)^2: 0.59 % too much charge at h = R/8. The deposit now divides by
  the grid's own sum of the weights.
- The static potential came from the second-order Laplacian with a 1/r fall-off at the outer face, but the evolution
  steps the fourth-order D1 D1 operator, and a neutral pair falls off as a dipole. The static solve now takes its
  outer values from the source's multipoles to the quadrupole, and four passes of defect correction bring it to rest
  under the evolution's own operator (residual 0.57 to 7.5e-5 at h = R/8).

Checks (`tools/numrel_charges.py`, `artifacts/films/numrel/charges/`), Heaviside-Lorentz units with c = 1:

- Static pull between q = +-3 clouds of R = 2, 8 apart, against Coulomb q^2 / (4 pi d^2) = 1.11906e-2. The ratios
  are 1.0197 (h = R/4), 1.0004 (R/8), 1.0020 (R/16), and 0.9976 with the outer face at 80 in place of 40. The
  spread, 0.3 %, is the estimate of the grid's error at R/8 and finer.
- The pull in time. For the first quarter unit the body follows Coulomb's impulse on its bare mass (ratio 0.995).
  Then two fields answer, each after its light-crossing time. Within 2R the cloud's own field adds the
  electromagnetic mass of a rigid charged cloud, 4U/3 = 0.433 for this kernel (Lorentz 1904), with U the cloud's
  electrostatic self-energy. After the separation d, the partner's induction field -q2 a2(t - d) / (4 pi d) adds
  Darwin's term, q^2 / (4 pi d) = 0.100 at the end. From t = 5 to 10 the run gains momentum at 0.00852, against
  0.00867 for a rigid cloud with both terms (-1.7 %; that model ramps the self-field linearly over 2R, an estimate).
  At h = R/16 the momentum at t = 10 differs from h = R/8 by 0.13 %, so the grid's share is small.
- Radiation. Two clouds q = +-1, overlapped and released 1 apart, form a dipole oscillator of period 30.3. The flux
  of E x B through spheres at r = 8, 12 and 16, summed over whole half-periods at the retarded time, carries 0.972,
  0.980 and 0.983 of Larmor's d''^2 / (6 pi). Larmor's power is computed from the bodies' own motion and multiplied
  by the clouds' form factor squared, 0.984 at omega R = 0.415. The ratio rises toward 1 with the radius, and the
  near-zone energy that a decaying oscillation does not return over the window is the estimate of the shortfall.

What a kernel of radius R means: the body is a charged cloud of that size, and its inertia includes its field's. A
point charge is the limit R -> 0 with the bare mass renormalised so that m + 4U/3 stays the measured mass. The engine
keeps R finite and states it, the classical electron's problem in the open.

## Limits

- One stretched grid and no mesh refinement: a binary's inspiral in full 3D is out of reach of a session's compute.
- The momentum constraint is solved only for fields at rest at the start (black holes may move and spin).
- Every figure above is a labelled estimate: the constraint's size, the horizon's drift and two resolutions (where
  run) give its error; none is a proven enclosure.

References: Arnowitt, Deser & Misner 1962; York 1979; Bowen & York 1980; Shibata & Nakamura 1995; Baumgarte &
Shapiro 1999; Brandt & Bruegmann 1997; Alcubierre et al. 2001 (cartoon), 2003 (gauges); Baker et al. 2006;
Campanelli et al. 2006; Gundlach 1998 (horizon flow); Christodoulou 1970; Leaver 1985; Sperhake, Cardoso, Ott,
Schnetter & Witek 2011, PRD 84 084038, arXiv:1105.5391, table I (equal-mass head-on energies: E/M = 5.32e-4,
5.39e-4 and 5.56e-4 at coordinate separations d/M = 10.24, 12.74 and 17.51, uncertain by 1 to 4 percent).
