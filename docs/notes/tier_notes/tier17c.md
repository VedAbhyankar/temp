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

The module, `physics/fields/monte_carlo/criticality.py`, computes the cumulant from the means of $m^2$ and $m^4$ per site, finds the crossing of two curves on a grid by linear interpolation between the grid's neighbours, and takes its standard error by the jackknife over blocks (B. Efron, 1982; A12.62).

The exponent comes from the same runs: at a temperature, $\langle\lvert m\rvert\rangle$ falls as a power of the size, and the slope of its logarithm against the logarithm of the size is $-\beta/\nu$. At the critical point it is $1/8$ for the square lattice (Onsager and Yang, C. N. Yang, Phys. Rev. 85, 808, 1952).

## The chains

A chain is Tier 12's Metropolis sweep on Tier 12's periodic lattice (`physics/thermodynamics/ising.py`), read from a seeded stream of numbers in $[0, 1)$. Its first samples are discarded (2 000 sweeps of settling) and then 20 000 sweeps are sampled, one per sweep. Detailed balance of the acceptance is tested (A17c.1).

A chain repeats bit for bit from its seed, so its run can be stored and reused: the run cache (`simulation/run_cache.py`) keys each chain by its size, its grid of temperatures and its sample counts, and reuses it while the code and the data it reads are unchanged.

## The presets

- `ISING_CRITICAL_COUPLING_BY_MONTE_CARLO`: lattices of 8 and 16 a side, the crossing of their Binder curves over eight temperatures from 2.20 to 2.34, with its jackknife standard error, beside Onsager's exact value.
- `ISING_FINITE_SIZE_DRIFT`: lattices of 4, 8, 16 and 32 a side, the crossing of each neighbouring pair with its standard error, beside the same exact value. The drift of the crossing with the size is the finite-size effect.

The first is the result; the second is the sweep of sizes. Both build their lattices in the scene at Onsager's $t_c$, so the spins are on the screen, and both read their figures from the runs.

## What the runs give

The 8 and 16 crossing is $kT/J = 2.27287 \pm 0.01739$: Onsager's value lies 0.21 of its standard error below it, which the convention of `docs/guides/data.md` (A0.40) calls agreement.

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

## The gauge slice (17c.3)

Ising spins take two values on the sites. A gauge field lives on the links between sites: each link carries an angle $\theta_\mu(x)$ and the group element $U_\mu(x) = e^{i\theta_\mu(x)}$, the group being U(1). The module `physics/fields/lattice/u1_lattice.py` holds the links of a side $\times$ side periodic lattice as angles, and the group elements are formed from them as needed.

The plaquette at $x$ is the loop around one square, $U_P(x) = U_0(x)\,U_1(x+e_0)\,U_0(x+e_1)^*\,U_1(x)^*$, with angle

$$
P(x) = \theta_0(x) + \theta_1(x+e_0) - \theta_0(x+e_1) - \theta_1(x),
$$

and $\operatorname{Re} U_P = \cos P$. Wilson's action is $S = \beta \sum_x (1 - \operatorname{Re} U_P(x))$ (K. G. Wilson, Phys. Rev. D 10, 2445, 1974; not opened for this slice).

## Gauge invariance

A gauge transformation with a function $\alpha$ on the sites, $\theta_\mu(x) \to \theta_\mu(x) + \alpha(x) - \alpha(x+e_\mu)$, is $U_\mu(x) \to e^{i\alpha(x)} U_\mu(x) e^{-i\alpha(x+e_\mu)}$. In the plaquette the four $\alpha$ terms cancel in pairs, since $x + e_0 + e_1$ is reached both ways round the square, so $P(x)$ and $S$ are unchanged. In binary64 they change by rounding only; the tests hold the action and the plaquettes to $10^{-12}$ and $10^{-13}$.

## The mean plaquette in two dimensions, derived

The plaquette angles of a torus satisfy one identity: summed over the sites they telescope to zero, $\sum_x P(x) = 0$ exactly. In a gauge with a maximal tree of links (any $\alpha$ can set $\theta$ to zero on a tree), the $V = \text{side}^2$ plaquettes are free except for that identity, and the two holonomies round the torus integrate to a constant. So the plaquettes decouple, the weight factorises over them, and

$$
Z_V = (2\pi)^{V-1} \sum_{n \in \mathbb{Z}} I_n(\beta)^V,
$$

since $\frac{1}{2\pi}\int e^{\beta\cos t} e^{int}\,dt = I_n(\beta)$: the delta of the identity is $\frac{1}{2\pi}\sum_n e^{in\sum_x P(x)}$, and each plaquette carries the same winding $n$. Because $\cos t\, e^{\beta\cos t} = \partial_\beta e^{\beta\cos t}$ and $\partial_\beta I_n = \tfrac12(I_{n-1} + I_{n+1})$,

$$
\langle \operatorname{Re} U_P \rangle_V = \frac{\sum_n I_n^{V-1}\,\tfrac12(I_{n-1} + I_{n+1})}{\sum_n I_n^{V}}.
$$

The $n = 0$ terms give $I_0^{V-1} I_1$ over $I_0^V$, and the $n = \pm 1$ terms are smaller by a factor of order $(I_1/I_0)^{V-1}$, so $\langle \operatorname{Re} U_P\rangle_V \to I_1(\beta)/I_0(\beta)$. That limit is the infinite lattice's value. The difference $\langle \operatorname{Re} U_P\rangle_V - I_1/I_0$ is the model error of the infinite-volume value on a torus of $V$ sites. It is not taken from a source: it is computed from the exact form, with the tails bounded. The orders beyond $N$ are bounded by $I_n \le (\beta/2)^{n} e^{\beta^2/4}/n!$, and $\sum_{n \in \mathbb{Z}} I_n = e^\beta$ (the generating function $e^{(\beta/2)(t+1/t)} = \sum_n I_n t^n$ at $t = 1$), so each tail is at most $B^{V-1} e^\beta$ with $B$ that bound at $|n| = N+1$. Both are in the code as ranges.

The Bessel functions are the power series of `bessel.py`, cut where the next term is below $2^{-60}$ of the sum, the tail at most that last term. They agree with a 60-digit decimal summation of the same series in the tests.

## The runs

Metropolis sweeps on the links: each link proposed at $\theta + d$, $d$ uniform in $[-\varepsilon, \varepsilon]$, accepted with $\min(1, e^{-\Delta S})$. The chains start hot (uniform angles), settle for 2 000 sweeps and sample 20 000 (8 by 8) or 6 000 (4 by 4 in the tests). The topological charge $Q = \frac{1}{2\pi}\sum_x \operatorname{Arg} U_P(x)$ is read as an integer, to $10^{-9}$, at every sample.

The 8 by 8 torus, 20 000 samples after settling, against $I_1/I_0$ and the exact finite-volume form $\langle\operatorname{Re} U_P\rangle_V$, the separation in standard errors (A0.40):

| $\beta$ | Monte Carlo | standard error | $I_1/I_0$ | separation from $I_1/I_0$ | $\langle\cdot\rangle_V - I_1/I_0$ (model error) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.444011 | 0.000955 | 0.4463899659 | 2.49 | 0 (equal to the last printed digit) |
| 2 | 0.697737 | 0.000799 | 0.6977746580 | 0.05 | +4.7 × 10^-11 |
| 4 | 0.863818 | 0.000459 | 0.8635226110 | 0.64 | +7.4 × 10^-6 |

The $\beta = 1$ point was repeated with seeds 2 and 3 at 60 000 samples: $0.446217 \pm 0.000561$ (0.31 standard errors from $I_1/I_0$) and $0.446511 \pm 0.000559$ (0.22). The three runs combined, each weighted by its inverse variance, give $0.446019 \pm 0.000366$, 1.01 standard errors below $I_1/I_0$: they agree. Among themselves the three scatter with $\chi^2 = 5.32$ on 2 degrees of freedom, whose probability of being reached or passed is $e^{-5.32/2} = 0.070$: seed 1's 2.49 is a fluctuation of that run.

On the 4 by 4 torus, where the finite-volume correction is visible:

| $\beta$ | Monte Carlo | standard error | separation from $I_1/I_0$ | separation from $\langle\cdot\rangle_V$ | model error $\langle\cdot\rangle_V - I_1/I_0$ |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.451020 | 0.001959 | 2.36 | 2.36 | +3.9 × 10^-6 |
| 2 | 0.697650 | 0.001822 | 0.07 | 0.88 | +1.48 × 10^-3 |
| 4 | 0.872531 | 0.000802 | 11.24 | 2.29 | +7.18 × 10^-3 |

At $\beta = 4$ the finite 4 by 4 torus lies 11 standard errors from the infinite value and 2.3 from its own exact form: the model error is the difference, and the exact form takes it into account. At $\beta = 4$ the model error on 8 by 8 is $7\times10^{-6}$, or 0.016 standard errors.

The topological charge is an integer at every sample. It is not zero at most samples at these couplings: nonzero for 76% of the 8 by 8 samples at $\beta = 1$, 64% at $\beta = 2$ and 37% at $\beta = 4$. Its distribution is not used as a result here.

## Literature for this slice

- Wilson, K. G. (1974), "Confinement of quarks", Phys. Rev. D 10, 2445. The plaquette and the action $\beta\sum(1 - \operatorname{Re} U_P)$. Not opened for this slice.
- Metropolis, N., Rosenbluth, A. W., Rosenbluth, M. N., Teller, A. H., Teller, E. (1953), "Equation of state calculations by fast computing machines", J. Chem. Phys. 21, 1087. The acceptance $\min(1, e^{-\Delta S})$. Not opened for this slice.
- Abramowitz, M. and Stegun, I. A. (eds.), Handbook of Mathematical Functions, section 9.6: the power series of $I_n$, its integral, and the generating function. Not opened for this slice; the series is checked against a 60-digit summation.
- Schwinger, J. (1962), "Gauge invariance and vacuum polarization", Phys. Rev. 128, 2425. The Schwinger model's mass gap $e/\sqrt\pi$ is the next sprint of this slice (it needs fermions). To read.
- The large-beta expansion of $I_1/I_0$ (Hankel's asymptotic series of $I_\nu$, section 9.7 of the same handbook). The first term $1 - 1/(2\beta)$ is checked numerically in the tests. To read.

## Limits

- The finite-volume form is derived here; no source is cited for it. Its check is the chains on 4 by 4 and 8 by 8, which agree with it to 2.4 standard errors or less at each coupling tested.
- The continuum passage $a \to 0$ is named as A17c.5: its criterion is the large-beta expansion, its model error the omitted $O(1/\beta^2)$ term. The passage itself is not computed in this slice.
- The Schwinger model, its mass gap and fermions are the next sprint (slice 20's second half). Not built here.
- The standard errors are statistical, from the integrated autocorrelation time of 20 000 sweeps. The Metropolis step width $\varepsilon$ was set per coupling; the acceptances were 0.71 to 0.78.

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

([the critical-coupling world](preset:PHI4_CRITICAL_COUPLING) shows the saved run `simulation/presets/runs/PHI4_CRITICAL_COUPLING.json`, reproduced bit for bit by
`tests/test_tier17c_phi4_runs.py`):

| pair | $\kappa_c$ | jackknife σ | σ inflated by τ |
|---|---|---|---|
| 8 and 16 | 0.6772 | 0.0026 | 0.0027 |
| 16 and 32 | 0.6850 | 0.0081 | 0.0094 |

The finite-size drift between the pairs is $+0.0078$, larger than the (8, 16) error. Taking it as the model error,
$\kappa_c = 0.685 \pm 0.009$ (statistical) $\pm 0.008$ (drift) at $\lambda = 1$. A 1/L extrapolation, exact for
Ising's $\nu = 1$ in two dimensions, gives $0.6928$ at infinite size. These are labelled estimates; the continuum value is to read.

### The second-moment correlation length

The run is [PHI4_CORRELATION_LENGTH](preset:PHI4_CORRELATION_LENGTH).
(A17c.6 and A17c.7 for the estimator and the criterion). On the torus of side $L$, $V = L^2$, with
$\chi = V\langle m^2\rangle$ and $F = \langle |\tilde\phi(p)|^2\rangle/V$ at $p = 2\pi/L$ along each axis,
averaged over the two axes, the lattice propagator's form $Z/(\mu^2 + \sum_\mu 4\sin^2(p_\mu/2))$ gives
$\xi_2 = \sqrt{\chi/F - 1}\,/\,(2\sin(\pi/L))$. The estimator replaces the earlier $1/\ln(C(1)/C(2))$, which
took in the disconnected part $\langle m^2\rangle$ of the correlator at separations 1 and 2 and read about 27 on 8 sites near the ordered phase.

The action is even in $\phi$, so on a finite torus $\langle\phi\rangle = 0$ exactly, the connected correlator is the
full one, and $\tilde G(0) = V\langle m^2\rangle$. The sample mean of $m$ is not subtracted. Its ensemble value is zero,
and its sample value measures how long the chain stays in one vacuum: $|\langle m\rangle|$ is 0.74 to 0.88 on the
32-site chains at $\kappa$ 0.70 to 0.76. With it subtracted, those readings fell to about 1, a figure of the chain and
not of the field. $m^2$ and $F$ are even in $\phi$, so their means need no passage between the vacua.

The Gaussian model ($\lambda = 0$) fixes the estimator: $\xi_2 = \sqrt{\kappa/(2-4\kappa)}$ on every torus, and its
exponential decay length is $1/\operatorname{arccosh}((1-\kappa)/\kappa)$, which $\xi_2$ approaches as $\kappa \to 1/2$
(0.98 at $\kappa = 0.45$; 0.84 at $\kappa = 0.2$, the dispersion's model error). At $\kappa = 0.2$ on 8 sites, twenty
chains of 30 000 sweeps (seeds 1 to 20, 2 000 settling) give a mean of $0.4074$ with a standard error of the mean of
$0.013$, against the exact $0.4082$; their spread, $0.059$, matches the mean jackknife error of one chain, $0.062$. One
chain of 200 000 sweeps (seed 7) gives $0.453 \pm 0.019$, 2.4 standard errors high, and on 16 sites
$0.30 \pm 0.11$.

### The continuum passage

(A17c.7). The continuum limit is taken as $\kappa \to \kappa_c$, where $\xi_2/a$ grows without bound. The
criterion $\xi_2/a \ge 10$ holds the O(a²) error below 1 per cent, and it is read where $\xi_2 < L/4$. On
the disordered side the readings agree across sizes: $\xi_2 = 4.18 \pm 0.13$ on 16 sites and $4.17 \pm 0.23$ on 32 at
$\kappa = 0.62$. Toward the crossing the box takes over. At $\kappa = 0.68$, $\xi_2/L$ is $0.862 \pm 0.019$ on 8 sites,
$0.862 \pm 0.036$ on 16 and $0.811 \pm 0.061$ on 32: equal within their errors, as a finite-size scaling variable is at
the critical point. At $\kappa = 0.66$ the 16-site ratio is above the 32-site one (0.552 against 0.340), and at 0.70 it
is below (1.325 against 2.311), so the $\xi_2/L$ crossing of 16 and 32 lies between 0.68 and 0.70, consistent with
Binder's $\kappa_c(16, 32) = 0.6850 \pm 0.0094$. Every reading from $\kappa = 0.66$ up lies above $L/4$, so no point of
the grid meets the criterion as a continuum reading. A shortfall of $\xi_2/a$ at a finite side is not a failure of
the passage: reaching 10 below $L/4$ needs $L \ge 40$ at this coupling. In the ordered phase $\xi_2$ grows faster
than $L$ (49 on 16 sites and 155 on 32 at $\kappa = 0.74$), the zero mode's $\chi$ and no correlation length. The 32-site
chain at $\kappa = 0.76$ has $\tau = 1\,792$ sweeps, and its blocks disagree ($88 \pm 101$); it is not read.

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

## The Higgs slice (17c.8 to 17c.12)

A unit-length complex scalar $\phi_x = e^{i\varphi_x}$ sits on each site of the torus, and the links of the gauge field are the angles of the previous section. This is the London limit: the modulus is frozen at $\rho = 1$, and the potential's minimum on the circle $|\phi| = v = 1$ lies away from zero. The module is `physics/fields/lattice/higgs.py`; the assumptions are A17c.8 to A17c.12; the saved runs are `tools/higgs_runs.py`, read by the presets [HIGGS_LINE_AT_BETA_ZERO](preset:HIGGS_LINE_AT_BETA_ZERO), [HIGGS_KAPPA_SWEEP](preset:HIGGS_KAPPA_SWEEP) and [HIGGS_ELITZUR_ZERO](preset:HIGGS_ELITZUR_ZERO).

### The action, derived

The Euclidean continuum action in two dimensions is

$$
S = \int d^2x \left[ \frac{1}{4e^2} F_{\mu\nu} F_{\mu\nu} + \frac{K}{2} |D_\mu \phi|^2 \right], \qquad D_\mu = \partial_\mu - i A_\mu,
$$

with $|\phi| = 1$ frozen. On the lattice, $U_\mu(x) = e^{i\theta_\mu(x)}$. For unit $\phi$, $|U\phi_{x+\mu} - \phi_x|^2 = 2 - 2\operatorname{Re}(\phi_x^* U \phi_{x+\mu})$, so the kinetic term is $\frac{K}{2}\sum_{x,\mu}(2 - 2\operatorname{Re}(\cdots))$. The Maxwell term gives Wilson's plaquette action: with $F_{01} = P/a^2$ for the plaquette angle $P$, the term $\frac{1}{2e^2}F_{01}^2 a^2$ per site is $\frac{1}{e^2a^2}(1 - \cos P)$. The lattice action is

$$
S = \beta \sum_x (1 - \cos P(x)) - \kappa \sum_{x,\mu} \cos\big(\theta_\mu(x) + \varphi_{x+\mu} - \varphi_x\big), \qquad \beta = \frac{1}{e^2 a^2}, \quad \kappa = K.
$$

In two dimensions $K$ is dimensionless, so $\kappa$ does not depend on $a$, and only $\beta$ grows as $a \to 0$. The Boltzmann weight is $e^{-S}$, so $\kappa > 0$ favours alignment of neighbouring scalars along a link. The tree-level photon mass, from the same Lagrangian at $v = 1$, is $m_\gamma^2 = e^2 K$, so $m_\gamma a = \sqrt{\kappa/\beta}$: a leading order, whose loop corrections are its model error and are not computed here.

### Gauge covariance

The gauge function $\alpha(x)$ acts as $\varphi_x \to \varphi_x + \alpha(x)$ and $\theta_\mu(x) \to \theta_\mu(x) + \alpha(x) - \alpha(x+\mu)$, the convention of u1_lattice. The hop's angle is unchanged, since the $\alpha$ terms cancel, so the action is invariant in exact arithmetic. The check on an 8 by 8 configuration (seed 5) moves every link and scalar, by up to 5.8 and 5.5 rad, and the printed change of the action is zero to the last bit of the sum: each plaquette's cosine moves by up to $2 \times 10^{-15}$, below the spacing of the sum. The tests hold the action to $10^{-12}$ per site on 4 by 4 and 5 by 5 configurations.

### Elitzur's zero

Elitzur's theorem says that a gauge-variant local operator has zero expectation value in a lattice gauge theory (Elitzur 1975, to read). The one-point function $\langle\operatorname{Re}\phi_x\rangle$ is gauge variant. The orbit average in the code, $\frac{1}{n}\sum_k \cos(\varphi + 2\pi k/n)$ over the copies of a configuration shifted by a constant gauge angle, is zero by the identity $\sum_k \cos(\varphi + 2\pi k/n) = 0$ for $n \geq 2$. It is zero by construction and tests no ensemble; the code reads $3 \times 10^{-17}$ for eight copies.

The ensemble is tested by the single-flip chain alone. At $\kappa = 1.5$ on the 8 by 8 torus, 6000 sweeps after 1000 settling, with the seed fixed in the record:

| Chain | $\langle\operatorname{Re}\phi\rangle$ | standard error | $\langle\operatorname{Re}\phi^* U\phi\rangle$ |
|---|---|---|---|
| single flips only (the ensemble's test) | $-0.0008$ | $0.0092$ | $0.6941 \pm 0.0016$ |
| orbit moves (zero by construction) | $+0.0008$ | $0.0012$ | $0.6971 \pm 0.0016$ |

The single-flip chain agrees with zero within its error. A separate single-flip run on a 4 by 4 torus at $\kappa = 1.5$ gave $-0.0044 \pm 0.0065$. The orbit-move row is a gauge transformation applied after every sweep, so its zero is not a result. The gauge-invariant hop, about 0.69, differs between the chains by 0.0030, 1.3 combined standard errors.

The unitary gauge, $\varphi_x = 0$ everywhere, is a gauge fixing. In it $\operatorname{Re}\phi_x = 1$, and the action is the same; a gauge-variant value in that gauge is not a physical result.

### The open Wilson line: a closed form at beta = 0

The correlator of the open Wilson line with the scalar at its ends,

$$
C(r) = \Big\langle \operatorname{Re}\big(\phi_x^*\, U_0(x) \cdots U_0(x + (r-1)e_0)\, \phi_{x+re_0}\big)\Big\rangle,
$$

averaged over the sites $x$, is a rate of the line's own link angles. It carries no photon. At $\beta = 0$ the links are independent, each with the weight $e^{\kappa\cos(\theta + \delta)}$; integrating an angle gives $(I_1(\kappa)/I_0(\kappa))\,e^{-i\delta}$, and the phases telescope along the line. So

$$
C(r) = \left(\frac{I_1(\kappa)}{I_0(\kappa)}\right)^r \quad \text{exactly, at every volume.}
$$

The record's chains on the 8 by 8 torus, 6000 sweeps, against this closed form (chain, then closed form):

| $\kappa$ | $r = 1$ | $r = 2$ | $r = 3$ | $r = 4$ | largest separation |
|---|---|---|---|---|---|
| 0.5 | 0.2393 (0.0022) vs 0.2425 | 0.0570 (0.0021) vs 0.0588 | 0.0115 (0.0019) vs 0.0143 | 0.0013 (0.0018) vs 0.0035 | 1.5 |
| 1.0 | 0.4469 (0.0022) vs 0.4464 | 0.2006 (0.0027) vs 0.1993 | 0.0913 (0.0025) vs 0.0890 | 0.0416 (0.0023) vs 0.0397 | 1.0 |
| 2.0 | 0.6997 (0.0015) vs 0.6978 | 0.4891 (0.0024) vs 0.4869 | 0.3427 (0.0031) vs 0.3397 | 0.2399 (0.0034) vs 0.2371 | 1.3 |

The separation is in standard errors from the closed form, and every entry is within 1.5 of it.

### The decay length of the line, and the plaquette channel

The kappa sweep at $\beta = 1$ on the 8 by 8 torus (orbit moves on: the observables are gauge invariant), with the fit of $\ln C(r)$ against $r$ over the distances where $C$ is three standard errors above zero:

| $\kappa$ | line decay length (sites) | error | tree level $\sqrt{\kappa/\beta}$ |
|---|---|---|---|
| 0.25 | 0.498 | 0.035 | 0.500 |
| 0.5 | 0.796 | 0.019 | 0.707 |
| 1.0 | 1.588 | 0.022 | 1.000 |
| 1.5 | 2.981 | 0.033 | 1.225 |
| 2.0 | 4.556 | 0.041 | 1.414 |
| 3.0 | 7.204 | 0.049 | 1.732 |

The line's decay length grows with $\kappa$, while the tree-level length $1/(m_\gamma a) = \sqrt{\beta/\kappa}$ falls: the two trends are opposite, and the tree level is a different quantity from the line's. The fits assume the pure exponential, and their errors do not include the covariance between distances.

The connected correlators of the plaquette $\cos P(x)$ and of the hop, at distances 1 to 4, are flat. Their values lie between $-0.008$ and $+0.003$, the scale of $1/V$. Each sample's mean is subtracted before averaging, so the sum of a connected correlator over every displacement on the torus is zero exactly, and every distance carries an offset of order $-\operatorname{var}/V$ (the variance of $\cos P$ over $V - 1 = 63$; without the scalar at $\beta = 1$ the variance is $(1 + I_2(1)/I_0(1))/2 - (I_1(1)/I_0(1))^2 = 0.354$, so the offset is $-0.0056$). The plaquette $\cos P$ is even under charge conjugation ($\theta \to -\theta$, $\varphi \to -\varphi$, so $P \to -P$), while the photon's field strength, $\sin P$ at leading order, is odd: this channel is not the photon's, and a photon correlator would use $\sin P$ or the plaquette angle summed over a time slice. The record's plaquette cosh fit (A17c.11) is refused at $\kappa \geq 1$, since its minimum lies at the edge of the mass grid. At $\kappa = 0.5$ it returns $0.31 \pm 0.08$, a rate read from values that do not decay in the data. No photon mass and no plaquette-channel rate is claimed. The 8 by 8 torus does not resolve a decay of the plaquette channel at $\beta = 1$.

### The passage to zero spacing (A17c.12)

The passage $a \to 0$ at fixed physical length is named, and its criterion is written as two labelled choices: a correlation length of at least 3 sites, and a torus side of at least 4 correlation lengths. They are not derived. Their orders are the ones they are read against: the lattice artefact $(a/\xi)^2 = 0.11$ at $\xi = 3$ sites, and the torus's leading finite-size term $e^{-L/\xi} = e^{-4} = 0.018$ at $L = 4\xi$. The criterion applies only to the photon's length, and no run here gives one, so no continuum value is given, and the passage is open.

### The saved record

`tools/higgs_runs.py` writes `simulation/presets/runs/HIGGS_LINE_AND_PLAQUETTE.json` with the SHA-256 of the code it depends on (higgs.py, u1_lattice.py, bessel.py, montecarlo.py and the tool itself). The record's code hash is `f69d6cb13ab3df66084750663d9521188cb97141a1e3330ab1e5409adc7bd51d`. A slow test (`tests/test_tier17c_higgs_runs.py`) reruns the record's check chain, a 4 by 4 torus at $\beta = 1$ and $\kappa = 1$, bit for bit, and fails if the hash no longer matches. `python tools/higgs_runs.py --analyse` prints the tables from the record, and a full run takes about ten minutes.

### Literature for this slice

- Wilson, K. G. (1974), "Confinement of quarks", Phys. Rev. D 10, 2445: the plaquette action. Not opened for this slice; it is cited in u1_lattice from the earlier sprint.
- Elitzur, S. (1975), "Impossibility of spontaneously breaking local symmetries", Phys. Rev. D 12, 3978: the zero of the gauge-variant one-point function. To read (docs/project/sources/TO_READ.md).
- Fradkin, E. and Shenker, S. H. (1979), Phys. Rev. D 19, 3682: the phase diagram of the lattice Higgs model, which this slice does not reproduce. To read (docs/project/sources/TO_READ.md).
- Schwinger, J. (1962), Phys. Rev. 128, 2425: the two-dimensional gauge field's mass $e/\sqrt\pi$, the next sprint's subject. To read.

### Limits

- The London limit only: the modulus is frozen at 1, and no radial mode is sampled.
- Two dimensions, one torus: the 8 by 8 torus is the only size of the sweep, and the side criterion of A17c.12 holds on it only for correlation lengths of 2 sites or less, below the 3 sites of the other, so the two cannot hold together on a side under 12. No continuum or thermodynamic limit is run.
- The line's decay length is a rate of the line and no photon's length; the tree-level mass is a leading order whose model error is not computed.
- The plaquette channel's connected correlators are at the $1/V$ offset at every $\kappa$ measured, so no plaquette-channel mass is resolved.
- The instantons, the integer topological charge of u1_lattice, are present in the samples and are not separated.
- The XY limit ($\beta \to \infty$) is not run.
- The Metropolis widths were set by hand (1.2 for the links, 0.9 for the scalars). The acceptances of the 8 by 8 chains, over 1000 sweeps at seed 8 with orbit moves on, were links 0.77, 0.66 and 0.56 and scalars 0.87, 0.65 and 0.51 at $\kappa = 0.5$, 1.5 and 3.
