# Worlds of fields

Programs written with the `density` row (specification, annex C.4) and the `equation` row (annex C.5). A density
world states a field's Lagrangian density and its start; the solver derives the field equations and steps the discrete
action. An equation world states a law with no action as its field equation; the solver discretizes it by central
differences and steps it by the method of lines. A world of a Euclidean action (annex C.6) states the
exponent of an ensemble's weight; the solver samples it by Metropolis's chain and gives each mean with its statistical
error. A `gauge` row puts a group element on each link of a periodic grid; its Euclidean rows read the
plaquette's trace. The number each run gives is a check against a known law.

| Program | Law | Check |
|---|---|---|
| `KLEIN_GORDON_DISPERSION.scene` | Klein-Gordon density | the run's frequencies against c sqrt(k^2 + mu^2) and against the grid's relation |
| `HARMONIC_WELL_LEVELS.scene` | Schrodinger's density, V = m omega^2 x^2 / 2 | the run's levels against hbar omega (n + 1/2) |
| `RADIATING_SHEET.scene` | Maxwell's density and q v . A | the damping of the sheet against mu0 c q^2 / (4 m A) |
| `ADVECTED_DYE_IN_A_PLATE.scene` | the advection-diffusion equation on a plane | the centre against the flow times t, the width against sqrt(s0^2 + 2 D t), the total kept |
| `DAMPED_STRING_TELEGRAPH.scene` | the telegraph equation, second order in time | the amplitude against the lattice's damped mode and the continuum's |
| `THERMAL_STRING_CORRELATION.scene` | a pinned string at 300 K, its energy over k T as a Euclidean action | the two-point function G(r) against the lattice's exact propagator, each within its statistical error |
| `U1_PLAQUETTE.scene` | Wilson's U(1) lattice action on a 12 x 12 torus, beta = 2 | the mean plaquette against I1(beta) / I0(beta) = 0.69777, within its statistical error |
