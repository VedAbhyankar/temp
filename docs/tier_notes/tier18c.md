# Tier 18c: recombination, in Saha's equilibrium

Slice 9 of `docs/plans/phase_a_rest.md`. The trigger: Saha's equation (S), Tier 14d's law and Tier 19's use of it, applied
to hydrogen at the photon temperature T = T0 (1 + z), puts half the hydrogen ionised at a redshift well above the one
Planck measures. The Lyman-alpha photons re-excite the atoms, and the equilibrium has no term for that.

## The model

With x_e the free-electron fraction and n_H the hydrogen nuclei density, (S) gives

    x_e^2 / (1 - x_e) = S(T) / n_H(z),   n_H(z) = X Omega_b h^2 rho_c (1 + z)^3 / m_p,

so x_e = 2 / (1 + sqrt(1 + 4 / a)) with a = S(T) / n_H. The inputs, each at its 3 sigma box (docs/DATA.md, A0.40):

- Omega_b h^2 = 0.0224 +- 0.0001: Planck 2018, the abstract (Aghanim et al., A&A 641, A6 (2020), arXiv:1807.06209),
  "a combined analysis". Recorded as `PLANCK_OMEGA_B_H2` in `simulation/datasets/cosmology.py`, least count 1e-4. The
  Table 2 column's 0.02237 +- 0.00015 is not used: the table could not be read from the PDF.
- T0 = 2.72548 +- 0.00057 K: COBE FIRAS, Fixsen (2009), ApJ 707, 916 (the record `FIRAS`).
- Y_p = 0.2449 +- 0.0040: Aver, Olive and Skillman (2015), as slice 8 cites it. A labelled estimate, held outside the
  records (A18.3); helium's own ionisation is left out.
- rho_c = 3 H_0^2 / (8 pi G) per h^2, computed from the megaparsec of Tier 18a and G of Tier 5 (CODATA 2018).
- m_p and S(T): Tier 14d's `saha.py` (CODATA 2018; Saha 1920, Phil. Mag. 40, 472; Saha 1921, Proc. R. Soc. A 99, 135).

## The numbers

- At the central inputs, x_e = 1/2 at z = 1369.06 (the bracket's width is 2e-13). Over the 3 sigma box the range is
  z in [1367.14, 1370.96]. The range is the union of the eight corners' brackets, the corners holding the extremes
  (A18.5), checked on a 3 x 3 x 3 grid.
- x_e(1100) = 4.8e-3, x_e(1200) = 3.9e-2, x_e(1400) = 0.65.
- Planck's z_* is near 1090 (to read: Table 2, column TT,TE,EE+lowE+lensing; not yet read, so no figure is recorded).
  Saha's 1369 lies well above it. The gap is the model's breakdown (A18.4), not a measurement: no uncertainty of the
  inputs closes it, since the box moves z by a few units.

## Not yet

- The redshift of last scattering, where the optical depth reaches 1, is the next slice's question with Peebles's
  three-level atom (Peebles 1968, ApJ 153, 1). Not computed here.
- The presets and the sandbox controls for the comparison, and the explainer, are not in this sprint.

## Assumptions

A18.3 (hydrogen the only species, X = 1 - Y_p, refused outside (0, 1]), A18.4 (ionisation equilibrium at T0(1+z), no
Lyman-alpha re-excitation; refused where a bracket has no half-ionisation), A18.5 (the corner monotonicity of the range).
