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

## 17c.2: φ⁴ theory in 1+1 dimensions on the lattice

A field taking every real value has no spins to flip. The lattice action used here is
$S = \sum_x [-\kappa \sum_{\mu} \phi_x \phi_{x+\mu} + \phi_x^2 + \lambda(\phi_x^2 - 1)^2]$, with the bond counted once
(the forward neighbours, $\mu = 1, 2$), on a periodic square lattice of spacing $a = 1$. Its weight is $e^{-S}$.

### The map to the continuum Lagrangian

The standard lattice Lagrangian in $\chi$ is
$S_{\rm std} = \sum_x [\tfrac12 \sum_\mu (\chi_{x+\mu} - \chi_x)^2 + \tfrac12 m_0^2 \chi_x^2 + g\chi_x^4]$. With
$\phi = \chi/\sqrt{\kappa}$ the action above equals $S_{\rm std}$ up to the constant $\lambda V$, when
$m_0^2 = 2((1-2\lambda)/\kappa - 2)$ and $g = \lambda/\kappa^2$. The identity is checked to $10^{-10}$ in
`tests/test_tier17c_phi4.py`. The Ising limit: as $\lambda$ grows, $\phi^2$ is pinned near 1 and $K = \kappa$, so
$\kappa_c \to \tfrac12 \ln(1+\sqrt2) = 0.440687$ (Onsager, Phys. Rev. 65, 117 (1944)).

### The update

A Metropolis single-site move proposes $\phi \to \phi + \delta(2u-1)$ and keeps it with
$\min(1, e^{-\Delta S})$, the acceptance being a function of the change of the action alone (A17c.2). Its detailed
balance is checked in the tests. $\Delta S$ is read from the site's four neighbours alone, and it agrees with the
full action's difference to $10^{-12}$. The step is $\delta = 1$: the acceptance is 0.50 to 0.62 over $\kappa$ 0.62 to 0.76.

### The crossing

Binder's $U_4$ is computed from $m = \sum\phi/V$ as in 17c.1, and the crossing of two sizes is
`criticality.crossing_estimate`, with its jackknife over 20 blocks, imported unchanged. The sample is 5 000
settling sweeps and 200 000 sampled sweeps per chain, seeded by $1000L + \mathrm{round}(1000\kappa)$.

### The autocorrelation time

Sokal's automatic window with $c = 5$ gives $\tau_{\rm int}$ per chain. Near the
crossing it reaches 287 sweeps on the 16 lattice and 840 on the 32 lattice at $\kappa = 0.68$, and 1 792 at
$\kappa = 0.76$. The jackknife error is inflated by
$\sqrt{1 + 2\tau/b}$, $b$ the block length of 10 000 sweeps: a conservative factor, labelled as such in
`phi4.inflate`.

### The result

(`simulation/presets/runs/PHI4_CRITICAL_COUPLING.json`, reproduced bit for bit by
`tests/test_tier17c_phi4_runs.py`):

| pair | $\kappa_c$ | jackknife σ | σ inflated by τ |
|---|---|---|---|
| 8 and 16 | 0.6772 | 0.0026 | 0.0027 |
| 16 and 32 | 0.6850 | 0.0081 | 0.0094 |

The finite-size drift between the pairs is $+0.0078$, larger than the (8, 16) error. Taking it as the model error,
$\kappa_c = 0.685 \pm 0.009$ (statistical) $\pm 0.008$ (drift) at $\lambda = 1$. A 1/L extrapolation, exact for
Ising's $\nu = 1$ in two dimensions, gives $0.6928$ at infinite size. These are labelled estimates; the continuum value is to read.

### The continuum passage

(A17c.3). The criterion is $\xi/a \ge 10$, with $\xi = 1/\ln(C(1)/C(2))$ from the
correlator along one axis. At $\kappa_c$ the 32 lattice gives $\xi/a \approx 6.8$, so the criterion fails there. The
value 10 is reached at $\kappa = 0.6994$ on the same lattice. A finer lattice does not raise $\xi/a$ at fixed
$\kappa$: at $\kappa = 0.70$, $\xi$ is 10.6, 9.8 and 10.1 on 8, 16 and 32 sites, within their errors.

### Schaich and Loinaz (Phys. Rev. D 79, 056008 (2009), arXiv:0902.0045)

Read in its abstract: the continuum critical
coupling $\lambda_{\rm crit} = \lambda/m^2 = 10.8\,(+0.10, -0.05)$, against a previous $10.26\,(+0.08, -0.04)$, in the
paper's normalisation, with a logarithmic dependence on the lattice coupling. The map from that normalisation to this
parametrisation is to read, and the paper's lattice table is not transcribed here, so no comparison of $\kappa_c$
with their figure is made yet.

### Limits

The runs are at one $\lambda$ and one lattice spacing; the continuum passage is not reached at the
crossing; the finite-size extrapolation depends on $\nu = 1$ and on the form $1/L$; the U(1) links of 17c.3 and the
three-dimensional family are not built.
