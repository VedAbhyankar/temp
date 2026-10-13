# Tier 17c: the critical point of the two-dimensional Ising model, by Monte Carlo

Tier 12 sampled the Ising model on lattices of 4 and 32 sites a side, and set its averages beside the exact
results where they exist. Tier 17c asks what Monte Carlo can say where the exact results stop: the critical
temperature and the exponent of the magnetization on the square lattice, which Onsager and Yang solved in
closed form. Its code is `engine/tier17c_lattice/criticality.py`; the sampler is Tier 12's `engine/tier12_thermodynamics/ising.py`.

## The trigger

Two theories give two answers for the same model, the square lattice with nearest-neighbour coupling J and
Boltzmann weights e^(-E/kT):

| quantity | Weiss's mean field | Onsager and Yang, exact |
|---|---|---|
| kT_c/J | 2d = 4 (d = 2 neighbours per axis) | 2/ln(1 + sqrt 2) = 2.269185... |
| beta (magnetization) | 1/2 | 1/8 |
| nu (correlation length) | 1/2 | 1 |

Weiss (P. Weiss, J. Phys. Theor. Appl. 6, 661 (1907)) replaces the neighbours of a spin by their mean field,
which gives every spin the same field and a critical temperature of 2d in units of J. The mean field ignores
the fluctuations of the neighbours, and at the critical point these fluctuations reach across the whole lattice.
Onsager (L. Onsager, Phys. Rev. 65, 117 (1944)) solved the infinite lattice exactly, which gave kT_c/J
= 2/ln(1 + sqrt 2). Yang (C. N. Yang, Phys. Rev. 85, 808 (1952)) gave the spontaneous magnetization
M = (1 - sinh^-4(2J/kT))^(1/8), which vanishes as (T_c - T)^(1/8) and so fixes beta = 1/8.

The Monte Carlo test asks which of the two the lattice follows. Its answer is a number with an error bar, so
each value is read in standard deviations: agreement within 3 sigma, disagreement beyond 5 sigma (the project's
verdict scale, A0.40).

## The Metropolis algorithm and its detailed balance

A state is a configuration of spins s_i = +-1. Metropolis's chain (N. Metropolis, A. W. Rosenbluth, M. N.
Rosenbluth, A. H. Teller and E. Teller, J. Chem. Phys. 21, 1087 (1953)) proposes to flip one site and accepts the
flip with probability

    P(accept) = min(1, e^(-dE/kT)).

A flip of spin s whose four neighbours sum to S changes the energy by dE = 2 J s S. Detailed balance requires
that the stationary distribution, the Boltzmann weight pi proportional to e^(-E/kT), satisfies

    pi(s) P(s -> -s) = pi(-s) P(-s -> s),

so that P(s -> -s)/P(-s -> s) = e^(-dE/kT). The acceptance above gives this ratio exactly. For dE > 0,
P(s -> -s) = e^(-dE/kT) and P(-s -> s) = 1, whose ratio is e^(-dE/kT). For dE < 0, P(s -> -s) = 1 and
P(-s -> s) = e^(dE/kT), whose ratio is again e^(-dE/kT). Each sweep attempts as many flips as there are sites, at sites drawn at random. The
chain's stationary distribution is therefore the Boltzmann distribution, and the chain is ergodic on the lattice
for any kT. The test `test_metropolis_acceptance_obeys_detailed_balance` checks the identity on every value of
S at three temperatures to a relative 1e-12 (A17c.1).

Each sweep attempts one flip per site on average. The chain's samples are correlated: the integrated autocorrelation
time tau sets how many sweeps make one independent sample. Sokal (A. D. Sokal, Monte Carlo methods in statistical
mechanics, Cargese lectures, 1996, sec. 3) gives the window that estimates tau, and A12.62 states it in the
project's form.

## The Binder cumulant and its crossing at T_c

Let m be the magnetization per site. Binder's cumulant (K. Binder, Z. Phys. B 43, 119 (1981)) is

    U_4 = 1 - <m^4> / (3 <m^2>^2).

It is 2/3 when |m| has one fixed size, as it does deep in the ordered phase, and 0 when m is Gaussian, as it is
in the disordered phase far from T_c. Because it is a ratio, its value does not depend on the units of m. The
two values are the test `test_binder_cumulant_takes_its_two_known_values`.

Finite-size scaling gives the reason for the crossing. Near T_c the correlation length xi grows as |T - T_c|^(-nu),
and a lattice of side L cannot hold a correlation longer than L. The scaling hypothesis says that the cumulant
depends on the two lengths only through their ratio:

    U_4(T, L) = f((T - T_c) L^(1/nu)) + corrections of order L^(-omega).

At T = T_c the argument is zero for every L, so U_4 takes one value, f(0), at every size. Off T_c the argument
grows with L, so the curves for two sizes separate on either side and cross at T_c. The crossing of two sizes is
therefore a measure of T_c that needs no knowledge of nu, with corrections that fall as a power of L.

The crossing is located on a grid of temperatures. Between two grid points the difference of the two curves is
interpolated linearly to its zero. The interpolation is not exact for a curved difference, so the crossing carries
a grid bias. The code estimates that bias from the parabola through the three grid points nearest the crossing,
and adds it to the statistical error in quadrature (`crossing_bias`, A17c.1). The test
`test_the_grid_bias_of_a_crossing_is_the_parabolas_offset_from_the_linear_root` checks the estimate on a
curve whose exact root is known.

## Finite-size scaling of the magnetization

Scaling gives the magnetization per site as

    <|m|>(T, L) = L^(-beta/nu) g((T - T_c) L^(1/nu)).

At T = T_c the function g is a constant, so <|m|> falls as a power of L with exponent beta/nu. On the square lattice
beta/nu = (1/8)/1 = 1/8, against the mean field's (1/2)/(1/2) = 1. The code fits ln<|m|> against ln L by least
squares, and reports the negative of the slope as beta/nu (`exponent_estimate`). The test
`test_a_power_law_gives_back_its_exponent` checks the fit on a power law of known exponent.

The fit uses Onsager's T_c. The crossing measures T_c on its own, and the scaling reads the exponent at a known
temperature, so the two steps keep their errors apart.

## Error estimates: the jackknife over blocks

Every estimate here is a function of several means: U_4 is a function of <m^2> and <m^4>, the crossing a
function of the cumulants of two sizes, and the slope a function of the logarithms of <|m|> for three sizes.
The standard error of such a function comes from the jackknife (B. Efron, The Jackknife, the Bootstrap and Other
Resampling Plans, SIAM, 1982). The run is cut into 20 blocks; each block is left out in turn, the statistic is
recomputed from the others, and the spread of the 20 values, times 19/20, is the variance. The blocks must be
longer than the autocorrelation time for their means to be nearly independent (A12.62); the fast tests use
blocks of 1000 sweeps on the 16 lattice.

## Critical slowing down, and the remedy in Phase R

Single-spin Metropolis slows down at T_c. Near the critical point the correlation length grows, and a flip
changes the energy of a large cluster only at its edge, so the cluster's orientation relaxes by diffusion across
the lattice. The autocorrelation time scales as tau ~ L^z, with the dynamic exponent z of the sampler. For
single flips in two dimensions z is about 2.17 (M. P. Nightingale and H. W. J. Blote, Phys. Rev. Lett. 76, 4548
(1996), taken from the literature; this tier does not measure it). Between the 8 and 32 lattices the time to decorrelate
grows by (32/8)^2.17, about 21 times. The fast tests use 20000 sweeps on the 8 and 16 lattices; the slow tests
use 30000 sweeps on the 32 lattice.

Wolff's cluster update (U. Wolff, Phys. Rev. Lett. 62, 361 (1989)) flips a whole cluster of aligned spins in one
step, and its dynamic exponent is much smaller, about 0.3 in two dimensions (taken from the literature). It is the remedy for the slowing down, and Tier 12's `wolff_step`
implements it. It belongs to Phase R of the plan (`docs/plans/tier15_onward.md`): the cluster update is not used
in this tier, so that the measurements here are single flips alone, with one algorithm throughout.

## Results

Each row gives the estimate with its standard error, from the jackknife, with the grid bias added in quadrature
where the crossing is read. The prediction and the difference are in standard deviations.

| quantity | estimate | prediction | difference in sigma |
|---|---|---|---|
| kT_c/J, crossing of 8 and 16 | 2.2885 ± 0.018 | Onsager 2.269185 | 1.1 |
| kT_c/J, crossing of 8 and 16 | 2.2885 ± 0.018 | mean field 4 | about 95 |
| kT_c/J, crossing of 16 and 32 | 2.255 ± 0.087 | Onsager 2.269185 | 0.2 |
| beta/nu, sizes 8, 16, 32 | 0.1098 ± 0.0089 | Onsager and Yang 1/8 | 1.7 |
| beta/nu, sizes 8 and 16 | 0.1035 ± 0.0086 | Onsager and Yang 1/8 | 2.5 |
| beta/nu, sizes 16 and 32 | 0.116 ± 0.018 | Onsager and Yang 1/8 | 0.5 |
| beta/nu, sizes 8, 16, 32 | 0.1098 ± 0.0089 | mean field 1 | about 100 |

The grid bias of the crossing was added in quadrature. The bias is not printed on its own. The displayed errors did
not change at two figures, so the bias is at most about 0.004 for the 8 and 16 crossing and about 0.009 for the 16
and 32 crossing. The standard errors do not include the finite-size corrections of order 1/L. The crossings are from the slow grid,
and the exponents are from 100000 sweeps at Onsager's T_c. The 8 and 16 exponent lies
2.5 sigma from 1/8 and inside the 3 sigma limit, and the three-size exponent lies 1.7 sigma from it.

Each run's seed is recorded in the run's series. The fast tests use seed 1000 times the side plus the grid index
for the crossing, and 77 plus the side for the exponent. The slow tests use seed 5000 times the side plus the grid
index for the crossings, and 900 plus the side for the exponent. The table's crossings come from the slow grid,
2.20 to 2.32 in steps of 0.02.

## Assumption A17c.1

The chain is a Markov chain of Metropolis single flips on a periodic lattice, sampled after its settling sweeps,
taken as equilibrium; the Metropolis acceptance obeys detailed balance; the crossing and the exponent are read
from finite lattices, with corrections of order 1/L that the error bars do not contain; the crossing carries its
grid bias. Its code is in `engine/tier17c_lattice/criticality.py` and its checks are the tests in
`tests/test_tier17c_criticality.py`. The registry is `engine/tier17c_lattice/assumptions.py`, and the table in
`docs/ASSUMPTIONS.md` lists it.

## Literature

- L. Onsager, "Crystal statistics. I. A two-dimensional model with an order-disorder transition", Phys. Rev. 65,
  117 (1944). DOI not checked.
- C. N. Yang, "The spontaneous magnetization of a two-dimensional Ising model", Phys. Rev. 85, 808 (1952). DOI not
  checked.
- N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller, E. Teller, "Equation of state calculations by
  fast computing machines", J. Chem. Phys. 21, 1087 (1953). DOI not checked.
- K. Binder, "Finite size scaling analysis of Ising model block distribution functions", Z. Phys. B 43, 119
  (1981). DOI not checked.
- U. Wolff, "Collective Monte Carlo updating for spin systems", Phys. Rev. Lett. 62, 361 (1989). DOI not checked.
- M. P. Nightingale and H. W. J. Blote, "Dynamic critical exponent of the two-dimensional Ising model and Monte
  Carlo computation of the subdominant eigenvalue", Phys. Rev. Lett. 76, 4548 (1996). DOI not checked; the
  title and the value of z were not checked against the source here.
- B. Efron, The Jackknife, the Bootstrap and Other Resampling Plans, SIAM (1982).
- A. D. Sokal, "Monte Carlo methods in statistical mechanics: foundations and new algorithms", Cargese lectures
  (1996), sec. 3.
- P. Weiss, "L'hypothese du champ moleculaire et la propriete ferromagnetique", J. Phys. Theor. Appl. 6, 661 (1907).
  DOI not checked.
- Ising's chain and its failure to order (E. Ising, Z. Phys. 31, 253 (1925)) is in Tier 12's note.
