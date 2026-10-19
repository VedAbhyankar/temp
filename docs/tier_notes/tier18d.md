# Tier 18d: the linear growth of structure and the Jeans length

Slice 15 of `docs/plans/phase_a_rest.md`. Code: `engine/tier18d_growth/` (`growth.py`, `jeans.py`, `assumptions.py`);
tests: `tests/test_tier18d_growth.py`.

## Trigger

Tier 18a's H(z) is the smooth expansion and says nothing about a small overdensity. In an Einstein-de Sitter universe
(Omega_m = 1) a fractional overdensity delta grows as a, exactly; in 18a's flat LambdaCDM it grows by the rate
f = d ln D / d ln a, which is close to Omega_m(a)^0.55.

## The equation

With delta << 1, sub-horizon and Newtonian, delta'' + 2 H delta' = 4 pi G rho_m delta (Jeans 1902; Lifshitz 1946). With
d/dt = H d/dx, x = ln a, E = H/H0 and Omega_m(a) = Omega_m a^-3 / E^2:

    delta_xx + (2 + d ln E / dx) delta_x - (3/2) Omega_m(a) delta = 0,
    d ln E / dx = (1/2) (d E^2 / dx) / E^2,   E^2 = Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_Lambda.

H0 cancels. E^2 is the density sum of 18a's `densities()`, and E(z) is 18a's `hubble()` (tested). Radiation enters the
expansion only; its perturbations are not followed (A18.7).

The growing mode is delta = delta' = a_start at a_start = 1e-3, where matter dominates (a Omega_m > Omega_r is checked).
The equation is integrated with Tier 10's `rk4` (classical Runge-Kutta, order 4). The error is the step-doubling
estimate |fine - coarse| / 15, and a result above 1e-6 relative is refused (A18.10).

## Results (Planck 2018 central values, Omega_m = 0.3153, Omega_r = 9.1e-5, flat)

- D(a = 0.5) = 0.606706, integrator error 3e-13. Over Omega_m +- 3 sigma (sigma = 0.0073): [0.599805, 0.614172].
- f(a = 1) = 0.527366, integrator error 2e-13. Over the box: [0.506375, 0.547688].
- Omega_m(1)^0.55 = 0.530027. Over the box: [0.509452, 0.549969]. Residual against f: 0.002661 (0.5 %), carried as the
  approximation's model error (A18.8).
- Start sensitivity (a_start 1e-3 against 5e-4): 4.7e-9 in D(0.5), carried as a labelled estimate (A18.10).
- Check: in Einstein-de Sitter the RK4 error at 200 and 400 steps has the ratio 15.8, against 2^4 = 16.

## The Jeans length

lambda_J = c_s sqrt(pi / (G rho)) (Jeans 1902). Before recombination the baryons ride the photons,
c_s = c / sqrt(3 (1 + R)), R = 3 rho_b / (4 rho_gamma); at z = 1100, R = 0.617 and c_s = 1.36e8 m/s. After decoupling the
gas is adiabatic with T_b = T0 (1 + z)^2 / (1 + z_dec), c_s^2 = (5/3) k T_b / (mu m_p), mu(x_e) from 18c's Saha x_e
(A18.4). At z = 100: T_b = 21.5 K, mu = 1.2250, c_s = 491.6 m/s, and lambda_J = 5.1e18 m (166 pc) at the baryon density.
The continuum holds where lambda_J exceeds the particle spacing n^(-1/3) (A18.9, `check_continuum`).

## What is open

- z_dec: the decoupling redshift is the middle of 18c's tau = 1 bracket, 1291.06. That is 18c's own labelled estimate
  (A18.6), not Planck's last-scattering record. T_b scales as 1/(1 + z_dec), so the post-recombination sound speed carries
  this choice (about 9 % at z = 100 against z_dec = 1090). A model error for it is to add when the Planck z_* record is read.
- Linder (2005), PRD 72, 043529: the approximation's own stated accuracy is to read; the residual above is computed.
- Planck 2018's sigma_8 and the fsigma_8 measurements: to read (Planck 2018 VI, Table 2 for sigma_8; the redshift-survey
  fsigma_8 compilations). Nothing is recorded from them yet.
- Presets and explainers for this slice are not yet written: the engine and its checks come first.

## Literature

- Jeans, J. H. (1902), Phil. Trans. R. Soc. A 199, 1 (to read).
- Lifshitz, E. M. (1946), J. Phys. (USSR) 10, 116 (to read).
- Peebles, P. J. E. (1980), The Large-Scale Structure of the Universe (Princeton), the growth and the photon-baryon sound
  speed (to read: section numbers not yet taken).
- Linder, E. V. (2005), PRD 72, 043529, arXiv:astro-ph/0507263 (to read).
