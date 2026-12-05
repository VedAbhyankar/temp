# Tier 18c: recombination, in Saha's equilibrium

Slice 9 of `docs/project/plans/archive/phase_a_rest.md`. The trigger: apply Saha's equation (S), Tier 14d's law and Tier
19's use of it, to hydrogen at the photon temperature T = T0 (1 + z). Half the hydrogen is then ionised at a redshift
well above the one Planck measures. The Lyman-alpha photons re-excite the atoms. The equilibrium has no term for that.

## The model

With x_e the free-electron fraction and n_H the hydrogen nuclei density, (S) gives

    x_e^2 / (1 - x_e) = S(T) / n_H(z),   n_H(z) = X Omega_b h^2 rho_c (1 + z)^3 / m_p,

so x_e = 2 / (1 + sqrt(1 + 4 / a)) with a = S(T) / n_H. The inputs, each at its 3 sigma box (docs/guides/data.md,
A0.40):

- Omega_b h^2 = 0.0224 +- 0.0001: Planck 2018, the abstract (Aghanim et al., A&A 641, A6 (2020), arXiv:1807.06209), "a
  combined analysis". Recorded as `PLANCK_OMEGA_B_H2` in `simulation/datasets/cosmology.py`, least count 1e-4. It is the
  abstract's figure, the combined analysis rounded to its printed digit. The Table 2 column read for z_* (in the arXiv
  HTML) prints its own Omega_b h^2, which is to read there. The abstract's σ of 0.0001 is itself rounded. So the range
  over Omega_b h^2 is to that extent a labelled estimate.
- T0 = 2.72548 +- 0.00057 K: COBE FIRAS, Fixsen (2009), ApJ 707, 916 (the record `FIRAS`).
- Y_p = 0.2449 +- 0.0040: Aver, Olive and Skillman (2015), as slice 8 cites it. A labelled estimate, outside the records
  (A18.3). The model leaves out helium's own ionisation.
- rho_c = 3 H_0^2 / (8 pi G) per h^2, computed from the megaparsec of Tier 18a and G of Tier 5 (CODATA 2018).
- m_p and S(T): Tier 14d's `saha.py` (CODATA 2018; Saha 1920, Phil. Mag. 40, 472; Saha 1921, Proc. R. Soc. A 99, 135).

## The numbers

- At the central inputs, x_e = 1/2 at z = 1369.06 (the bracket's width is 2e-13). Over the 3 sigma box the range is
  z in [1367.14, 1370.96]. The range is the union of the eight corners' brackets, the corners holding the extremes
  (A18.5), checked on a 3 x 3 x 3 grid.
- x_e(1100) = 4.8e-3, x_e(1200) = 3.9e-2, x_e(1400) = 0.65.
- Planck's z_* = 1089.92 ± 0.25 (Table 2, column TT,TE,EE+lowE+lensing; read in the arXiv HTML of 1807.06209, record
  `PLANCK_Z_STAR`). Saha's 1369 lies well above it. The gap is the model's breakdown (A18.4): no uncertainty of the
  inputs closes it, since the box moves z by a few units.

## The optical depth and last scattering

tau(z) = integral of n_e sigma_T c / ((1 + z) H) dz. Here n_e = x_e n_H (Saha, A18.6). Also sigma_T = 8 pi r_e^2 / 3
from Tier 17b's `thomson_cross_section`. H(z) is that of flat LambdaCDM with radiation at Planck's central H_0 and
Omega_m (Table 2). Simpson's rule in s = ln(1 + z), 400 panels, with Richardson's error (3.4e-6 in tau at the centre).

The redshift where tau = 1 is z = 1291.06, range [1286.54, 1295.54]. The range covers the 3 sigma boxes of the three
inputs, of H_0 = 67.36 +- 0.54 and of Omega_m = 0.3153 +- 0.0073 (Table 2, the column of z_*). The range takes the last
two as independent, which widens it. tau falls as H rises. So the two corners (low H_0, low Omega_m) and (high, high)
bound it (A18.6). It is a labelled estimate of last scattering (a visibility threshold, which differs from the peak of
the visibility function).

It lies 201.1 above z_* = 1089.92 in redshift, at least 195.9 across the ranges.

That gap is the breakdown of the model (A18.4). So the text draws no verdict in standard uncertainties. Such a verdict
takes the model as free of error, and here the model itself fails.

## The presets

[Recombination in Saha's equilibrium](preset:RECOMBINATION_SAHA) (the base case: the flow of two galaxies, run to the
cosmic time of Saha's half-ionisation, 253 kyr). Also [The breakdown: Saha's z against Planck's
z_*](preset:RECOMBINATION_BREAKDOWN) (the same flow, run to Planck's z_*, 372 kyr). Its explainer sets Saha's
half-ionisation and tau = 1 beside z_*, with the gaps in redshift, 279.1 and 201.1. It gives no σ verdict, because the
gap is the model's breakdown. Both are in `simulation/presets/tier18c.py`, their explainers in
`simulation/presets/explainers/`, their code checked against the scene by tests/test_tier18c_presets.py.

Not yet: Peebles's three-level atom (the Lyman-alpha term that the breakdown lacks), the explainer's x_e curve as a
sandbox control. The book's and guide's pages for this tier.

## Assumptions

A18.3 (hydrogen the only species, X = 1 - Y_p, refused outside (0, 1]). A18.4 (ionisation equilibrium at T0(1+z), no
Lyman-alpha re-excitation; refused where a bracket has no half-ionisation). A18.5 (the corner monotonicity of the
range).
