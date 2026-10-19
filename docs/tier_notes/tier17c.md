# Tier 17c: the critical point of the two-dimensional Ising model

Onsager solved the two-dimensional Ising model exactly in 1944, and found that its spins order below $kT_c/J = 2/\ln(1 + \sqrt{2}) = 2.269185$.

Tier 12 put the model's lattices on the screen and sampled them by Metropolis's flips, with Onsager's temperature given as a value to compare with. A finite lattice has no sharp transition, only a crossover whose position depends on the size, so the critical temperature is not read off a single lattice.

Tier 17c asks the question the exact solution answers: can a Monte Carlo of finite lattices find $kT_c/J$, and how far does it come, with its own statistical error?

## A crossing that does not depend on the size

Binder's cumulant,

$$
U_4 = 1 - \frac{\langle m^4\rangle}{3\langle m^2\rangle^2},
$$

is a number per temperature for each lattice size. It is $2/3$ for a magnetization of fixed size and $0$ for a Gaussian one, and it is the same whatever the units of $m$ (K. Binder, Z. Phys. B 43, 119, 1981). The curves of $U_4$ for two sizes cross near the critical point.

The module, `engine/tier17c_lattice/criticality.py`, computes the cumulant from the means of $m^2$ and $m^4$ per site, finds the crossing of two curves on a grid by linear interpolation between the grid's neighbours, and takes its standard error by the jackknife over blocks (B. Efron, 1982; A12.62).

The exponent comes from the same runs: at a temperature, $\langle\lvert m\rvert\rangle$ falls as a power of the size, and the slope of its logarithm against the logarithm of the size is $-\beta/\nu$. At the critical point it is $1/8$ for the square lattice (Onsager and Yang, C. N. Yang, Phys. Rev. 85, 808, 1952).

## The chains

A chain is Tier 12's Metropolis sweep on Tier 12's periodic lattice (`engine/tier12_thermodynamics/ising.py`), read from a seeded stream of numbers in $[0, 1)$. Its first samples are discarded (2 000 sweeps of settling) and then 20 000 sweeps are sampled, one per sweep. Detailed balance of the acceptance is tested (A17c.1).

A chain repeats bit for bit from its seed, so its run can be stored and reused: the run cache (`simulation/run_cache.py`) keys each chain by its size, its grid of temperatures and its sample counts, and reuses it while the code and the data it reads are unchanged.

## The presets

- `ISING_CRITICAL_COUPLING_BY_MONTE_CARLO`: lattices of 8 and 16 a side, the crossing of their Binder curves over eight temperatures from 2.20 to 2.34, with its jackknife standard error, beside Onsager's exact value.
- `ISING_FINITE_SIZE_DRIFT`: lattices of 4, 8, 16 and 32 a side, the crossing of each neighbouring pair with its standard error, beside the same exact value. The drift of the crossing with the size is the finite-size effect.

The first is the result; the second is the sweep of sizes. Both build their lattices in the scene at Onsager's $t_c$, so the spins are on the screen, and both read their figures from the runs.

## What the runs give

The 8 and 16 crossing is $kT/J = 2.27287 \pm 0.01739$: Onsager's value lies 0.21 of its standard error below it, which the convention of `docs/DATA.md` (A0.40) calls agreement.

The sweep of sizes gives $2.24076 \pm 0.01439$ for 4 and 8, $2.27287 \pm 0.01739$ for 8 and 16, and $2.30065 \pm 0.01226$ for 16 and 32. The sequence does not approach the exact value monotonically in this sample, and the notes claim no direction of drift.

The standard errors are statistical. They do not contain the error of the linear interpolation between grid points 0.02 apart (the run does not bound it), nor any error from correlations between sweeps longer than a block. Those are the open items of this tier, stated in the explainers.

Weiss's mean field puts $kT_c/J$ at $2d = 4$ on the square lattice; the crossing is about a hundred standard errors below it. The mean field is not the critical point of this model.

## Literature

- Onsager, L. (1944), "Crystal statistics. I. A two-dimensional model with an order-disorder transition", Phys. Rev. 65, 117. The exact square-lattice critical temperature, $2/\ln(1 + \sqrt{2})$. Not opened for this tier; the value is checked against its closed form in the tests (`tests/test_tier17c_criticality.py`).
- Yang, C. N. (1952), "The spontaneous magnetization of a two-dimensional Ising model", Phys. Rev. 85, 808. The exact magnetization and its exponent $\beta = 1/8$. Not opened for this tier.
- Binder, K. (1981), "Finite size scaling analysis of Ising model block distribution functions" (cumulant and crossing), Z. Phys. B 43, 119. The cumulant $U_4$ and its crossing. Not opened for this tier.
- Efron, B. (1982), The Jackknife, the Bootstrap and Other Resampling Plans, SIAM. The block jackknife as the module uses it. Not opened for this tier.
- Wolff, U. (1989), "Collective Monte Carlo updating for spin systems", Phys. Rev. Lett. 62, 361: the cluster algorithm the presets' lattices use (Tier 12's `algorithm="wolff"`). Not opened for this tier.

## Limits

- The crossing is found by linear interpolation between grid points 0.02 apart; its error is not in the standard error.
- The chains are 20 000 sweeps; the correlation time at $t_c$ grows with the size, and the blocks may not absorb it at 32.
- The lattices are square and periodic; the exponent's fit uses two sizes at a time.
- Each run's figures are labelled as statistical estimates. The exact value is a closed form with a proven range.

The presets of this tier that the sections above do not link, each a world to run: [Onsager's critical coupling from Monte Carlo](preset:ISING_CRITICAL_COUPLING_BY_MONTE_CARLO); [The crossing's drift with the size](preset:ISING_FINITE_SIZE_DRIFT).
