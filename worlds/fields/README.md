# Worlds of fields

Programs written with the `density` row (specification, annex C.4). Each states a field's Lagrangian density and its
start; the solver derives the field equations and steps the discrete action. The number each run gives is a check
against a known law.

| Program | Law | Check |
|---|---|---|
| `KLEIN_GORDON_DISPERSION.scene` | Klein-Gordon density | the run's frequencies against c sqrt(k^2 + mu^2) and against the grid's relation |
| `HARMONIC_WELL_LEVELS.scene` | Schrodinger's density, V = m omega^2 x^2 / 2 | the run's levels against hbar omega (n + 1/2) |
| `RADIATING_SHEET.scene` | Maxwell's density and q v . A | the damping of the sheet against mu0 c q^2 / (4 m A) |
