# Assumptions of Tier 14

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A14a.1 | 14a | engine | A particle is a wave function of norm one on a grid | - |
| A14a.2 | 14a | engine | The evolution is Schrödinger's, by Crank-Nicolson steps | - |
| A14a.3 | 14a | engine | The boundary is a wall: psi = 0 one spacing beyond the end points | - |
| A14a.4 | 14a | engine | hbar is the exact SI value | - |
| A14a.5 | 14a | engine | A beam has de Broglie's wavelength, h over its momentum | - |
| A14a.7 | 14a | engine | A complex quotient's divisor excludes 0 | - |
| A14a.8 | 14a | engine | A state is a vector of discs, and states of one space are added | - |
| A14a.9 | 14a | engine | An operator acts on states of its own size | - |
| A14a.10 | 14a | engine | A spectrum is taken for a Hermitian operator, by exact inertia | - |
| A14a.11 | 14a | engine | The evolution's exponent is dimensionless | - |
| A14a.12 | 14a | engine | A transform's length is a power of two | - |
| A14a.13 | 14a | engine | The Scene's wave function steps on the scene's clock, whole steps only | - |
| A14a.14 | 14a | engine | The momentum view is the grid's discrete transform, held below the Nyquist momentum | - |
| A14a.15 | 14a | engine | A named potential is sampled at the grid's points, and its edges are refused unless they are in order | - |
| A14a.16 | 14a | engine | The grid's equation is the discrete one: its dispersion, its barrier and its packet, each computed on the grid | - |
| A14a.17 | 14a | engine | A plane grid has one spacing on both axes, derived from the packet, and psi = 0 on the table's frame | - |
| A14a.18 | 14a | engine | The split Crank-Nicolson step keeps the norm to rounding and <H> within 2 % of <T> | - |
| A14a.19 | 14a | engine | The rectangular barrier's closed form is for an energy between zero and the barrier's height | - |
| A14a.20 | 14a | engine | A world's own hbar is chosen before a run | - |
| A14a.21 | 14a | engine | A program that names a share hands a packet below it to Newton by its means | - |
| A14b.1 | 14b | engine | The electron is non-relativistic | - |
| A14b.2 | 14b | engine | The proton is a point at the origin, infinitely heavy in the radial solve | - |
| A14b.3 | 14b | engine | No spin and no fine structure: the Schrodinger levels are the whole of the lines | - |
| A14b.4 | 14b | engine | The bound state is truncated at the outer boundary, whose tail is negligible | - |
| A14b.5 | 14b | engine | The radial equation for any l: Frobenius start, Numerov step, and the level by node counting | - |
| A14b.6 | 14b | engine | The dipole transitions are allowed only for Delta l = +-1 | - |
| A14b.7 | 14b | engine | The Schrodinger line's model error is the first omitted term, Dirac's alpha^2 shift, a labelled estimate | - |
| A14b.8 | 14b | engine | The spherical harmonics: Condon-Shortley phase, polar angle in [0, pi], integer |m| <= l | - |
| A14b.9 | 14b | engine | The sphere's integrals are quadratures: Gauss-Legendre in cos theta, uniform steps in phi | - |
| A14b.10 | 14b | engine | The radial grid: linear interpolation, Simpson's rule for the norm, the origin's power law | - |
| A14b.11 | 14b | engine | The orbital integrals are quadratures: the sphere's product rule, Simpson's rule on the grid, a Richardson estimate | - |
| A14b.12 | 14b | engine | H2+ by two 1s orbitals of exponent 1: the LCAO's integrals in closed form, its minimum by golden section | - |
| A14b.13 | 14b | engine | The field is uniform, static and first order in B: the orbital term is mu_B B m_l, the diamagnetic term bounded | - |
| A14b.14 | 14b | engine | The normal triplet: a transition's shift is mu_B B dm with dm = 0, +-1, and its step is the Larmor frequency | - |
| A14b.15 | 14b | engine | The dipole selection rule dm = 0, +-1 from the spherical harmonics, by an exact product rule | - |
| A14b.16 | 14b | engine | The reduced mass is the first omitted term of the normal effect: the factor 1 - m_e / m_p | - |
| A14b.17 | 14b | engine | The spin is the model error of the normal effect: g_s = 2 (1 + a_e), its anomaly stated in the weak-field limit | - |
| A14b.18 | 14b | engine | Helium's trial state is the product of two 1s orbitals of one exponent, with a point nucleus; the omitted correlation is the model error | - |
| A14b.19 | 14b | engine | The exponent and the nuclear charge are positive numbers | - |
| A14b.20 | 14b | engine | The repulsion integral's sums stand for the integral: the criterion is the step over the scale, and the Richardson estimate is the model error | - |
| A14c.1 | 14c | engine | A spin-one-half atom is a two-amplitude state, measured ideally along a unit direction | - |
| A14c.2 | 14c | engine | Detection is ideal and local: every pair is detected at both sides, and each outcome depends on its own direction and the pair's hidden vector alone | - |
| A14c.3 | 14c | engine | The draws of a run come from one recorded seed, and its counts are binomial | - |
| A14c.4 | 14c | engine | Local realism for three spins: each spin carries predetermined values of sigma_x and sigma_y, the same in every run | - |
| A14c.5 | 14c | engine | The three-spin GHZ state is exactly (|000> + |111>) / sqrt(2), its amplitudes enclosed by disc arithmetic | - |
| A14d.1 | 14d | engine | An ideal photon gas in equilibrium, with no chemical potential | - |
| A14d.2 | 14d | engine | Zero-temperature degenerate electrons; the ions supply the mass | - |
| A14d.3 | 14d | engine | A fixed number of ideal atoms: at chemical potential at or below zero the excited states hold at most zeta(3/2) per cell of lambda^3, and the rest condense | - |
| A14d.4 | 14d | engine | The trap's level sum is expanded to second order: N_ex = zeta(3) t^3 + (3/2) zeta(2) t^2, t = kT / hbar omega_bar | - |
| A14e.1 | 14e | engine | The electrons are counted in the atomic masses, and their binding is not subtracted | - |
| A14e.2 | 14e | engine | The semi-empirical formula is a fit, used for A of 16 and above | - |
| A14e.3 | 14e | engine | Alpha decay is Gamow's preformed alpha, in l = 0, outside point charges | - |
| A14e.4 | 14e | engine | A decay chain is linear, with distinct constants: each member decays only to the next | - |
| A14e.5 | 14e | engine | The Bateman sum's rounding is reported as the sum of its terms' magnitudes times the unit roundoff | - |
| A14e.6 | 14e | engine | The pp reactivity uses the linear astrophysical S-factor, below a Gamow peak of 30 keV | - |
| A14e.7 | 14e | engine | The pp chain's energy per fusion is the net energy over two fusions, less the neutrino's share | - |
| A14e.8 | 14e | engine | The luminosity constraint's pp flux range is rectangular, and it combines with a measurement in quadrature | - |
| A19.3 | 14d | engine | Hydrogen's levels are cut at n = 10 in the partition function, and the cut is refused above 2e-3 effect | - |
