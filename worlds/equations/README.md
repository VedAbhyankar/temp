# Worlds of equations over variables

Programs written with the `variable` row and the `equation` row over variables (specification, annex C.7). A
variable has no place: the atoms of a nucleus, an ionised fraction, the pressure at a radius. The solver steps the
rate equations by the Radau IIA rule, solves the algebraic equations and the least values by Newton's method, and
gives each reading with an error estimate. The number each run gives is a check against a closed form or a record.

| Program | Law | Check |
|---|---|---|
| `RADON_INGROWTH.scene` | Bateman's rate equations, NUBASE 2020 half-lives | radon's activity against Bateman's closed form, to 1e-9 |
| `SAHA_HALF_IONISED.scene` | the least free energy of electrons, protons and atoms | z of half ionisation against Saha's closed form, 1369.055 |
| `PEEBLES_RECOMBINATION.scene` | Peebles's three-level atom, the fudge factor 1.14 | x_e at Planck's z_* = 1089.92 |
| `LANE_EMDEN_N3.scene` | Lane and Emden's equation, n = 3 | xi_1 = 6.896849 and rho_c / rho_mean = 54.18; the Sun's centre against the standard solar model |
| `STAR_IN_BALANCE.scene` | hydrostatic balance in SI, the equation of state algebraic | the radius against Lane-Emden's alpha xi_1 |
