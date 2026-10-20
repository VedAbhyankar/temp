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

## The gauge slice (17c.3)

Ising spins take two values on the sites. A gauge field lives on the links between sites: each link carries an angle $\theta_\mu(x)$ and the group element $U_\mu(x) = e^{i\theta_\mu(x)}$, the group being U(1). The module `engine/tier17c_lattice/u1_lattice.py` holds the links of a side $\times$ side periodic lattice as angles, and the group elements are formed from them as needed.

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

## The Higgs slice (17c.8 to 17c.12)

A unit-length complex scalar $\phi_x = e^{i\varphi_x}$ sits on each site of the torus, and the links of the gauge field are the angles of the previous section. This is the London limit: the modulus is frozen at $\rho = 1$, and the potential's minimum on the circle $|\phi| = v = 1$ lies away from zero. The module is `engine/tier17c_lattice/higgs.py`; the assumptions are A17c.8 to A17c.12; the runs are `tools/higgs_runs.py`.

### The action, derived

The Euclidean continuum action in two dimensions is

$$
S = \int d^2x \left[ \frac{1}{4e^2} F_{\mu\nu} F_{\mu\nu} + \frac{K}{2} |D_\mu \phi|^2 \right], \qquad D_\mu = \partial_\mu - i A_\mu,
$$

with $|\phi| = 1$ frozen. On the lattice, $U_\mu(x) = e^{i\theta_\mu(x)}$. For unit $\phi$, $|U\phi_{x+\mu} - \phi_x|^2 = 2 - 2\operatorname{Re}(\phi_x^* U \phi_{x+\mu})$, and $a^2|D_\mu\phi|^2$ is that difference over $a^2$, so the kinetic term is $\frac{K}{2}\sum_{x,\mu}(2 - 2\operatorname{Re}(\cdots))$. The Maxwell term gives Wilson's plaquette action: with $F_{01} = P/a^2$ for the plaquette angle $P$, the term $\frac{1}{2e^2}F_{01}^2 a^2$ per site is $\frac{1}{e^2a^2}(1 - \cos P)$. The lattice action of the module is therefore

$$
S = \beta \sum_x (1 - \cos P(x)) - \kappa \sum_{x,\mu} \cos\big(\theta_\mu(x) + \varphi_{x+\mu} - \varphi_x\big), \qquad \beta = \frac{1}{e^2 a^2}, \quad \kappa = K.
$$

The map: in two dimensions $K$ is dimensionless, so $\kappa$ does not depend on $a$, and only $\beta$ grows as $a \to 0$ (A17c.12). The Boltzmann weight is $e^{-S}$, so $\kappa > 0$ favours alignment of neighbouring scalars along a link.

### Gauge covariance

The gauge function $\alpha(x)$ acts as $\varphi_x \to \varphi_x + \alpha(x)$ and $\theta_\mu(x) \to \theta_\mu(x) + \alpha(x) - \alpha(x+\mu)$, the convention of u1_lattice. The hop's angle $\theta_\mu(x) + \varphi_{x+\mu} - \varphi_x$ is unchanged, since the $\alpha$ terms cancel, so the action is invariant in exact arithmetic. The check on an 8 by 8 configuration (seed 5) moves every link and scalar, by up to 5.8 and 5.5 rad, and the test on a 4 by 4 one holds the action to $10^{-12}$ per site. The printed change is zero to the last bit of the sum: each plaquette's cosine moves by up to $2 \times 10^{-15}$, below the spacing of the sum (about $1.4 \times 10^{-14}$ at 93.3).

### Elitzur's zero

Elitzur's theorem says that a gauge-variant local operator has zero expectation value in a lattice gauge theory: the gauge symmetry is local and cannot break. Here $\langle \operatorname{Re}\phi_x\rangle$ is gauge variant. Its exact content in the code is the orbit average: a constant gauge angle $\gamma$ leaves every link unchanged and moves every scalar, so the copies of a configuration have one action, and the average of $\cos(\varphi_x + \gamma)$ over eight equally spaced $\gamma$ is $3.4 \times 10^{-17}$ (`elitzur_orbit_mean`).

The ensemble is a second matter. The constant mode of the scalar, which is the gauge direction of a constant $\alpha$, is expected to move under single flips only slowly, as a random walk on the circle, so the chain may take a long time to sample its whole orbit. The run's option `orbit_moves` adds a random constant angle after each sweep; it is accepted with certainty, and it leaves every gauge-invariant observable unchanged. At $\kappa = 1.5$ on the 8 by 8 torus, after 1000 settling and 6000 samples:

| Chain | $\langle \operatorname{Re}\phi\rangle$ | standard error | separation from zero | $\langle \operatorname{Re}\phi^* U\phi\rangle$ |
|---|---|---|---|---|
| single flips only | $-0.0044$ | $0.0065$ | 0.7 | $0.6941 \pm 0.0017$ |
| with orbit moves | $-0.0000$ | $0.0012$ | 0.0 | $0.6920 \pm 0.0020$ |

Both chains agree with zero, and the orbit moves cut the error on the one-point function by a factor of five. The gauge-invariant link is nonzero in both, at about 0.69. Without the orbit moves the single-flip chain had 1.7 standard errors from zero on a 6 by 6 torus at a different seed, so the orbit moves are the reason the zero is shown with a small error and not a different physical statement.

The unitary gauge, $\varphi_x = 0$ everywhere, is a gauge fixing. In it $\operatorname{Re}\phi_x = 1$, and the action is the same. A value of $\operatorname{Re}\phi_x$ in that gauge is not a physical result.

### The screening length

The gauge-invariant correlator of the Wilson line $W$ along the direction 0, with the scalar at both ends, is

$$
C(r) = \Big\langle \operatorname{Re}\big(\phi_x^*\, U_0(x) \cdots U_0(x + (r-1)e_0)\, \phi_{x+re_0}\big)\Big\rangle,
$$

averaged over the sites $x$. At $\kappa = 0$ it is zero within its errors, as the trigger test requires. Where $C(r)$ is three standard errors above zero, its logarithm is fitted to a line in $r$ by weighted least squares, with weights $(C/\text{error})^{-2}$ on $\ln C$; the covariance between distances is not used, and the pure exponential form is assumed. The fit's slope gives $\xi$, the screening length in sites. The table is the 8 by 8 torus at $\beta = 1$, from the seeds fixed in `tools/higgs_runs.py`; the errors are statistical, from the autocorrelation of each series.

| $\kappa$ | $C(1)$ | $C(2)$ | $C(3)$ | $C(4)$ | $\xi$ (sites) | error | $\sqrt{\kappa/\beta}$ | passage criterion |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.0008 (0.0026) | $-0.0016$ (0.0020) | 0.0023 (0.0019) | 0.0006 (0.0017) | none: no distance above three standard errors | - | 0 | - |
| 0.25 | 0.1235 (0.0025) | 0.0179 (0.0023) | 0.0026 (0.0020) | 0.0003 (0.0019) | 0.518 | 0.035 | 0.500 | not met |
| 0.5 | 0.2538 (0.0025) | 0.0653 (0.0024) | 0.0160 (0.0022) | 0.0023 (0.0020) | 0.733 | 0.018 | 0.707 | not met |
| 1.0 | 0.5112 (0.0027) | 0.2735 (0.0037) | 0.1485 (0.0036) | 0.0799 (0.0033) | 1.612 | 0.021 | 1.000 | not met |
| 1.5 | 0.6940 (0.0018) | 0.4970 (0.0031) | 0.3586 (0.0038) | 0.2587 (0.0040) | 3.026 | 0.032 | 1.225 | not met |
| 2.0 | 0.7838 (0.0013) | 0.6269 (0.0025) | 0.5026 (0.0034) | 0.4030 (0.0040) | 4.499 | 0.046 | 1.414 | not met |
| 3.0 | 0.8606 (0.0006) | 0.7487 (0.0012) | 0.6534 (0.0017) | 0.5708 (0.0022) | 7.261 | 0.046 | 1.732 | not met |

The screening length grows with $\kappa$: from 0.52 sites at $\kappa = 0.25$ to 7.3 at $\kappa = 3$, a crossover in the hopping on this torus. At $\kappa = 0.25$ and $\kappa = 0.5$ only two distances passed the three-sigma cut, so their fits are through two points, with no residual to test the form. The slow test of the suite (8 by 8, $\kappa = 0.5$ against $\kappa = 2$) checks that the $\xi$ difference exceeds its combined error.

The tree-level line of the module's docstring, $m_\gamma a = \sqrt{\kappa/\beta}$, rises with $\kappa$, while the measured $1/\xi$ falls from 1.9 to 0.14 over the same range. The two trends are opposite. The tree-level value is a leading order at $\beta = 1$, where $e^2 = 1/\beta = 1$ is not small, and its loop corrections are the model error. The run does not resolve the disagreement, and this slice does not identify $\xi$ with a photon mass.

### The passage to zero spacing (A17c.12)

The passage $a \to 0$ at fixed physical correlation length is named with its criterion: a correlation length of at least 3 sites and a torus side of at least 4 correlation lengths. Both thresholds are choices of this slice, with no source. No coupling measured reaches the criterion on the 8 by 8 torus: the side is 8 sites, and four correlation lengths exceed 8 sites already at $\xi = 2$. The model error of the passage, the lattice artefact of order $a^2$, is not computed. No continuum value is given.

### Literature for this slice

- Wilson, K. G. (1974), "Confinement of quarks", Phys. Rev. D 10, 2445: the plaquette action. Not opened for this slice; it is cited in u1_lattice from the earlier sprint.
- Fradkin, E. and Shenker, S. H. (1979), "Phase diagrams of lattice gauge theories with Higgs fields", Phys. Rev. D 19, 3682: the phase diagram of the lattice Higgs model, which this slice's scan does not reproduce. To read (docs/sources/TO_READ.md).
- Elitzur, S. (1975), "Impossibility of spontaneously breaking local symmetries", Phys. Rev. D 12, 3978: the zero of the gauge-variant one-point function. To read (docs/sources/TO_READ.md).
- Mermin, N. D. and Wagner, H. (1966), "Absence of ferromagnetism or antiferromagnetism in one- or two-dimensional isotropic Heisenberg models", Phys. Rev. Lett. 17, 1133: no spontaneous breaking of a continuous global symmetry in two dimensions at finite temperature. Its citation is from memory; to read (docs/sources/TO_READ.md).
- Schwinger, J. (1962): the mass of the two-dimensional U(1) gauge field without matter, $e/\sqrt\pi$, is the next sprint's subject; to read.

### Limits

- Two dimensions: no spontaneous breaking of the global U(1) at finite temperature (Mermin and Wagner) and none of the local gauge symmetry (Elitzur). The run shows a crossover in $\kappa$ with a screening length on one torus. It does not show a transition, and it does not show a Higgs phase.
- Instantons: the topological charge $Q$ of u1_lattice is an integer in these samples, and the runs do not separate its sectors. The screening lengths include their contribution.
- The fit assumes a pure exponential. The fit's errors are statistical; the covariance between distances and the form's systematic error are not in them, and the 2-point fits at small $\kappa$ have none.
- The London limit only: the modulus is frozen at 1, and no radial mode is sampled.
- Finite size: the side criterion of A17c.12 (side at least 4 correlation lengths) holds on the 8 by 8 torus only for $\xi$ of 2 sites or less; the 4 by 4 and 6 by 6 runs of the tests are short.
- The Metropolis widths were set by hand (1.2 for the links, 0.9 for the scalars). The acceptances of the 8 by 8 chains, measured over 1000 sweeps (seed 8, orbit moves on): links 0.77, 0.66 and 0.56 and scalars 0.87, 0.65 and 0.51 at $\kappa$ = 0.5, 1.5 and 3.
- Reproduce the tables with `python tools/higgs_runs.py` (6000 sweeps after 1000 settling, the seeds fixed). `--quick` gives a shorter look that is not for the notes.
