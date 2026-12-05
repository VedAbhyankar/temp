# Tier 18d: the linear growth of structure and the Jeans length

Slice 15 of `docs/project/plans/archive/phase_a_rest.md`. Code: `physics/cosmology/growth/` (`growth.py`, `jeans.py`,
`assumptions.py`); presets: `simulation/presets/tier18d.py` (GROWTH_BASE, JEANS_DECOUPLING) with explainers in
`simulation/presets/explainers/`; tests: `tests/test_tier18d_growth.py`, `tests/test_tier18d_presets.py`.

## Trigger

Tier 18a's H(z) is the smooth expansion and says nothing about a small overdensity. In an Einstein-de Sitter universe
(Omega_m = 1) a fractional overdensity delta grows as a, exactly. In 18a's flat LambdaCDM it grows by the rate f = d ln
D / d ln a, which is close to Omega_m(a)^0.55.

## The equation

With delta << 1, sub-horizon and Newtonian, delta'' + 2 H delta' = 4 pi G rho_m delta (Jeans 1902; Lifshitz 1946). With
d/dt = H d/dx, x = ln a, E = H/H0 and Omega_m(a) = Omega_m a^-3 / E^2:

    `delta_xx + (2 + d ln E / dx) delta_x - (3/2) Omega_m(a) delta = 0, d ln E / dx = (1/2) (d E^2 / dx) / E^2,   E^2 = Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_Lambda`

H0 cancels. E^2 is the density sum of 18a's `densities()`, and E(z) is 18a's `hubble()` (tested). Radiation enters the
expansion only. The model does not follow its perturbations (A18.7).

The growing mode is delta = delta' = a_start at a_start = 1e-3, where matter dominates (the code checks a Omega_m >
Omega_r). Tier 10's `rk4` (classical Runge-Kutta, order 4) integrates the equation. The error is the step-doubling
estimate |fine - coarse| / 15, and the code refuses a result above 1e-6 relative (A18.10).

## Growth results (Planck 2018 central values, Omega_m = 0.3153, Omega_r = 9.1e-5, flat; Omega_m +- 3 sigma, sigma = 0.0073)

- D(0.5) = 0.606706, integrator error 3e-13; range [0.599805, 0.614172]. Matter alone gives 0.5 exactly.
- D(a)/a: 1.2705 at a = 0.1, 1.2134 at a = 0.5, 1.0000 at a = 1.
- f(1) = 0.527366, integrator error 2e-13; range [0.506375, 0.547688].
- Omega_m(1)^0.55 = 0.530027; range [0.509452, 0.549969]; residual 0.002661, carried as the approximation's model error.
- f(0.5) = 0.876582, Omega_m(0.5)^0.55 = 0.876061, residual 5.2e-4.
- Start sensitivity (a_start 1e-3 against 5e-4): 4.7e-9 in D(0.5), zero at a = 1 (D has its normalisation there).
  Labelled (A18.10).
- Check: in Einstein-de Sitter the RK4 error at 200 and 400 steps has the ratio 15.8, against 2^4 = 16.

## The Jeans scales at decoupling

lambda_J = c_s sqrt(pi / (G rho)) and M_J = (pi/6) rho lambda_J^3 (Jeans 1902). The decoupling is Planck 2018's measured
z_* = 1089.92 +- 0.25 (Table 2; the record `PLANCK_Z_STAR`). The text sets Saha's tau = 1 redshift (1291) aside, since
18c shows it to break down. The engine holds z_* as `Z_STAR` and a test ties it to the record.

Before decoupling the baryons ride the photons: c_s = c / sqrt(3 (1 + R)), R = 3 rho_b / (4 rho_gamma). At z_*:
rho_b = 5.4626e-19 kg/m^3, R = 0.62, c_s = 1.3587e8 m/s, lambda_J = 3.9885e22 m [3.9464, 4.0314] e22 m (1.29 Mpc),
M_J = 1.8148e49 kg [1.7852, 1.8450] e49 kg.

After decoupling the gas is adiabatic: T_b = T0 (1 + z)^2 / (1 + z_*), c_s^2 = (5/3) k T_b / (mu m_p), with mu from
18c's Saha x_e (A18.4). At z_*: c_s = 5788.6 m/s [5784.3, 5792.8], lambda_J = 1.6992e18 m [1.6862, 1.7124] e18 m (55.1
pc), M_J = 1.4032e36 kg [1.3923, 1.4143] e36 kg (7.1e5 solar masses). The Jeans length falls by 2.35e4 at decoupling.

The ranges are the 27 corners of the 3 sigma box of z_*, Omega_b h^2 and T0. The model errors stand beside them:

- The mu from Saha's x_e at z_* (x_e = 0.0038) is 1.220760. Saha's x_e is not the gas's. 18c puts Saha's tau = 1 at
  1291, above z_*, so Saha recombines too early. Its x_e at z_* is a lower bound on the true one. The true x_e lies in
  [0.0038, 1], and mu between 0.636365 (hydrogen fully ionised) and 1.220760 (`molecular_weight_bounds`). The
  after-decoupling c_s then lies in [5788.6, 8017.4] m/s (`sound_speed_after_bounds`), and M_J, as mu^(-3/2), in [7.1e5,
  1.9e6] solar masses.

  That one-sided interval is the model error of the figures above, until someone reads the true x_e at z_*. It is wider
  than the 3 sigma box of the inputs.
- The code does not yet compute the adiabatic law's first omitted term (the residual coupling of the gas to the photons
  after decoupling).

The breakdown comparison: with Saha's tau = 1 redshift the adiabatic sound speed at z_* would be 5318.9 m/s, 8.1 %
below. That is the size of the breakdown in the sound speed. The page shows it and does not use it.

The continuum holds where lambda_J exceeds the particle spacing n^(-1/3) (A18.9, `check_continuum`). The scales are
baryons alone: dark matter's Jeans scale is not in this engine.

## The presets

[Growth of structure](preset:GROWTH_BASE) runs the two hosts of the growth case, with the system's momentum, energy and
angular momentum kept at their starts. Its growth values are the ones read above. [The Jeans scale at
decoupling](preset:JEANS_DECOUPLING) runs to t = 1.1742296e13 ± 0.002 s, the decoupling epoch the preset names. The
breakdown preset of Tier 18c stops at the same printed time. So the two runs agree on the epoch.

## What is open

- Planck 2018's sigma_8 and the fsigma_8 measurements: to read. The records take nothing from them.
- Linder (2005), PRD 72, 043529: nobody has yet read the approximation's own stated accuracy. The code computes the
  residuals above.
- The adiabatic law's omitted term after decoupling: to read (see above).
- The dark matter's Jeans scale: outside this tier.

## Literature

- Jeans, J. H. (1902), Phil. Trans. R.

  Soc. A 199, 1 (to read).
- Lifshitz, E. M. (1946), J. Phys. (USSR) 10, 116 (to read).
- Peebles, P. J. E. (1980), The Large-Scale Structure of the Universe (Princeton), the growth and the photon-baryon
  sound speed (to read: section numbers not yet taken).
- Linder, E. V. (2005), PRD 72, 043529, arXiv:astro-ph/0507263 (to read).
- Planck Collaboration (Aghanim et al.) 2020, A&A 641, A6, arXiv:1807.06209, Table 2 (z_*, Omega_m, Omega_b h^2, H_0).
