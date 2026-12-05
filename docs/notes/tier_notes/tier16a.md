# Tier 16a: relativistic waves

This is the first section of Tier 16a's notes. It covers the trigger, the Klein–Gordon equation and its leapfrog grid, and the Dirac equation with zitterbewegung. The Klein step is the second section, added with its test and its check on A16a.4.

Units in the Dirac tests are $\hbar = c = m = 1$: lengths are in $\hbar/mc$ and times in $\hbar/mc^2$. The Klein–Gordon grid keeps SI values.

## The trigger

Tier 14a's Schrödinger equation gives a free particle the energy $E = p^2/2m$ (A14a.5). At 1 MeV of kinetic energy the group velocity that this energy gives a packet is

$$
v_S = \frac{d\omega}{dk} = \frac{\hbar k}{m} = \sqrt{\frac{2E}{m}} = c\sqrt{\frac{2E}{mc^2}} = 1.978\,c,
$$

using $mc^2 = 0.511$ MeV for the electron. The bound $v < c$ (A13.4) is broken by almost a factor of two.

The relativistic momentum of 1 MeV of kinetic energy is $pc = \sqrt{E^2 + 2Emc^2} = 1.4220$ MeV. The total energy is $E + mc^2 = 1.5110$ MeV, so the packet's group velocity is

$$
v_R = \frac{c^2 p}{E + mc^2} = 0.9411\,c,
$$

below $c$. The test `tests/test_tier16a_trigger.py` holds the Schrödinger value as a strict expected failure. It passes as a failure until a relativistic dispersion replaces $E = p^2/2m$, which is this tier's work.

## The Klein–Gordon equation

Klein (1926) and Gordon (1926) took the relativistic energy relation $E^2 = p^2c^2 + m^2c^4$ and made it an equation for a wave. The operators are $E \to i\hbar\partial_t$ and $p \to -i\hbar\partial_x$, which give $E e^{i(px - Et)/\hbar} = i\hbar\partial_t e^{\dots}$ and $p e^{\dots} = -i\hbar\partial_x e^{\dots}$. Applied to a field $\psi(x, t)$, the relation becomes

$$
-\hbar^2 \partial_t^2 \psi = -\hbar^2 c^2 \partial_x^2 \psi + m^2 c^4 \psi,
$$

and dividing by $-\hbar^2 c^2$,

$$
\frac{1}{c^2}\,\partial_t^2 \psi - \partial_x^2 \psi + \left(\frac{mc}{\hbar}\right)^2 \psi = 0.
$$

The equation is second order in time, so it needs $\psi$ and $\partial_t \psi$ at the start.

A plane wave $e^{i(kx - \omega t)}$ solves it when $\omega^2 = c^2k^2 + \omega_C^2$, with the Compton frequency $\omega_C = mc^2/\hbar$. The group velocity is

$$
v_g = \frac{d\omega}{dk} = \frac{c^2 k}{\omega}.
$$

Since $\omega^2 - c^2k^2 = \omega_C^2 > 0$, the ratio $v_g/c = ck/\omega$ is below 1 for every $k$. The packet moves below $c$, which is the trigger's answer.

The equation has a density

$$
\rho = \frac{i\hbar}{2mc^2}\left(\psi^*\,\partial_t\psi - \psi\,\partial_t\psi^*\right).
$$

For $\psi = e^{-iEt/\hbar}$ it gives $\rho = (E/mc^2)\lvert\psi\rvert^2$, which is positive for $E > 0$ and negative for $E < 0$. The density is not positive for every solution, and this is the first sign that the equation describes a single particle only for one sign of the energy. The field is complex (A16a.2).

### The leapfrog scheme

With the grid spacing $dx$, the time step $dt$ and $s = c\,dt/dx$, the scheme is

$$
\psi^{n+1}[j] = 2\psi^n[j] - \psi^{n-1}[j] + dt^2\left(c^2\,\frac{\psi[j+1] - 2\psi[j] + \psi[j-1]}{dx^2} - \omega_C^2\,\psi^n[j]\right).
$$

For the plane wave $\psi^n_j = g^n e^{ikj\,dx}$, the second difference of $e^{ikx}$ is $-4\sin^2(k\,dx/2)$ times the wave itself. Put $\alpha = dt^2\bigl(4c^2\sin^2(k\,dx/2)/dx^2 + \omega_C^2\bigr)$. The step becomes

$$
g^{n+1} - (2 - \alpha)\,g^n + g^{n-1} = 0.
$$

Write $2 - \alpha = 2\cos\theta$. The roots are $e^{\pm i\theta}$ with $\theta = \omega_h\,dt$ for the grid's frequency $\omega_h$, and the condition $1 - \cos\theta = \alpha/2$ gives

$$
\sin^2(\omega_h\,dt/2) = s^2 \sin^2(k\,dx/2) + (\omega_C\,dt/2)^2.
$$

The roots lie on the unit circle when $\cos\theta$ is real, which holds when $\lvert 1 - \alpha/2\rvert \le 1$, that is, when $0 \le \alpha \le 4$. The left inequality holds for every $k$. The right one holds for every $k$ when its largest value is at most 4, and the largest value of $\sin^2$ is 1 (at $k\,dx = \pi$). The step is therefore stable exactly when

$$
s^2 + \left(\frac{\omega_C\,dt}{2}\right)^2 \le 1.
$$

This is the bound A16a.1, and `check_stability` in `physics/quantum/relativistic/klein_gordon.py` refuses a step past it on the line of its check. The bound implies $c\,dt \le dx$.

### The lattice group velocity

Differentiating the dispersion relation in $k$, the left side gives $\sin(\omega_h\,dt)\,(dt/2)\,d\omega_h/dk$ and the right side gives $s^2 \sin(k\,dx)\,(dx/2)$. Hence

$$
v_h = \frac{d\omega_h}{dk} = \frac{c^2\,(dt/dx)\,\sin(k\,dx)}{\sin(\omega_h\,dt)},
$$

which tends to $c^2k/\omega$ as $dt$ and $dx$ go to zero. For a massless field with $s < 1$, expanding the dispersion gives

$$
\omega_h = ck\left(1 - \frac{(1 - s^2)(k\,dx)^2}{24}\right),
$$

and

$$
v_h \approx c\left(1 - \frac{(1 - s^2)(k\,dx)^2}{8}\right).
$$

At $s = 1$ the massless field has no error, and the error grows as $s$ falls. The test `test_the_lattice_group_velocity_is_the_derivative_of_the_lattice_frequency` checks the closed form against a central difference. The test for the packet's measured velocity uses the leading term as its own check.

### The start of the run

The leapfrog needs $\psi$ at two times. The start is the second-order Taylor step back,

$$
\psi(-dt) = \psi - dt\,\psi_t + \frac{dt^2}{2}\,\psi_{tt}, \qquad \psi_{tt} = c^2 \nabla^2 \psi - \omega_C^2 \psi.
$$

The packet's initial rate $\psi_t$ is the carrier's rate at $\omega(k_0)$ with the envelope moved at the group velocity $c^2k_0/\omega(k_0)$. The envelope moves correctly to first order in its width, and the second-order error is labelled as an estimate, $(1/(2\sigma k_0))^2$, with no bound claimed (A16a.2).

For the 1 MeV packet, $\sigma = 3$ pm and $k_0 = 7.2 \times 10^{12}\ \mathrm{m^{-1}}$, so the estimate is $5.4 \times 10^{-4}$. The test measures the packet's group velocity from the run between steps 100 and 600 and checks it against the lattice's closed form within four times that estimate. The test passes.

## The Dirac equation in one dimension

Dirac (1928) asked for a first-order equation whose square gives $E^2 = p^2c^2 + m^2c^4$. Write

$$
E = c\,\alpha\,p + \beta\,mc^2,
$$

with operators $\alpha$ and $\beta$. Squaring gives

$$
E^2 = c^2p^2\,\alpha^2 + m^2c^4\,\beta^2 + cp\,mc^2\,(\alpha\beta + \beta\alpha).
$$

The square matches the relation when $\alpha^2 = \beta^2 = 1$ and $\alpha\beta + \beta\alpha = 0$. In one space dimension two $2 \times 2$ matrices do this: $\alpha = \sigma_x$ and $\beta = \sigma_z$. Their anticommutation is $\sigma_x\sigma_z + \sigma_z\sigma_x = 0$, and each squares to the identity.

With $p = -i\hbar\partial_x$ the equation is

$$
i\hbar\,\partial_t\psi = \left(-i\hbar c\,\sigma_x\partial_x + mc^2\sigma_z\right)\psi.
$$

The operator $H = c\sigma_x p + mc^2\sigma_z$ commutes with translations, so each wavenumber $k = p/\hbar$ gives a $2 \times 2$ matrix $H(k) = \hbar c k\,\sigma_x + mc^2\sigma_z$. Because $H(k)^2 = E^2 I$, the eigenvalues are $\pm E$, with

$$
E = \sqrt{(\hbar c k)^2 + (mc^2)^2}.
$$

The eigenvector of $+E$ is $(\hbar c k,\ E - mc^2)$, and that of $-E$ is $(\hbar c k,\ -E - mc^2)$.

The projectors onto the two branches are $P_\pm = (1 \pm H/E)/2$. They satisfy $H P_\pm = \pm E P_\pm$, and $P_+ + P_- = 1$. The positive branch carries the particle. The negative branch belongs to the same solutions, and a packet containing both branches shows the interference that gives zitterbewegung.

The Dirac equation in 1+1 dimensions is solved here on a periodic grid by its exact Fourier modes, in `physics/quantum/relativistic/dirac.py`. Each mode evolves by

$$
e^{-iH(k)t} = \cos(Et) - i\sin(Et)\,\frac{H}{E},
$$

which is exact in time. The grid error is spatial only, and A16a.3 refuses a packet whose spectrum at the Nyquist wavenumber $\pi/dx$ is above $10^{-8}$ of its peak.

## Zitterbewegung

A packet containing both branches has a position that oscillates about its mean path. Schrödinger (1930, source unverified here) named the oscillation zitterbewegung. The derivation below uses the Heisenberg equations of the operators, with $p$ conserved.

Write $H = cp\sigma_x + mc^2\sigma_z$ and $E^2 = c^2p^2 + m^2c^4$. The velocity is

$$
\dot x = \frac{i}{\hbar}[H, x] = c\,\sigma_x.
$$

The commutators with $H$ are $[H, \sigma_x] = 2i\,mc^2\sigma_y$, $[H, \sigma_y] = 2i\,(cp\sigma_z - mc^2\sigma_x)$ and $[H, \sigma_z] = -2i\,cp\,\sigma_y$. Put $Q = cp\sigma_z - mc^2\sigma_x$. Then

$$
\dot\sigma_x = -\frac{2mc^2}{\hbar}\,\sigma_y, \qquad \dot\sigma_y = -\frac{2}{\hbar}\,Q, \qquad \dot Q = \frac{2E^2}{\hbar}\,\sigma_y.
$$

Hence

$$
\ddot Q = -\Omega^2 Q, \qquad \Omega = \frac{2E}{\hbar}.
$$

Solving with the initial values $Q(0)$ and $\sigma_y(0)$, and using $Q(0)^2 = E^2$, gives

$$
Q(t) = Q(0)\cos\Omega t + E\,\sigma_y(0)\sin\Omega t.
$$

Since $\sigma_x = (cp/E^2)\,H - (mc^2/E^2)\,Q$, the velocity is

$$
\dot x = \frac{c^2 p}{E^2}\,H - \frac{mc^3}{E^2}\,Q(t).
$$

The first term is constant in time. On a positive-energy state, $H = E$, and it is the group velocity $c^2p/E$. The second term oscillates at $\Omega = 2E/\hbar$. Integrating it gives

$$
x(t) = x(0) + \frac{c^2 p}{E^2}\,Ht - \frac{\hbar mc^3}{2E^3}\left[Q(0)\sin\Omega t + E\,\sigma_y(0)\,(1 - \cos\Omega t)\right].
$$

At $p = 0$ the position oscillates at $2mc^2/\hbar$ with the amplitude $\hbar/2mc$, which is 0.5 in the tests' units. The Compton length $\hbar/mc$ sets the scale of the jitter, and the frequency is that of the energy gap between the branches, $2E$.

### The packet's numbers

Every figure of this section and of the Klein step's is computed in binary64 floats and Python's `complex` and is an estimate; no range is proven for it (`docs/notes/rigor/archive/tier16a_audit.md`, "For the gate").

The packet is a Gaussian of width $\sigma = 6$, centred at $L/2$ on a periodic grid of 192 points over $L = 96$, with spinor $(1,1)/\sqrt{2}$ and no projection. The sampling is 61 times from 0 to 30. The measured values are:

- the dominant frequency 2.00645, against 2 (a difference of 0.32%, inside the test's 1%);
- the amplitude 0.47886, against 0.5 (a difference of 4.2%).

A positive-energy packet, projected onto $P_+$ mode by mode, shows no oscillation: its second differences of $\langle x\rangle$ fall below the test's bound of $10^{-9}$. The mixed packet's second differences are above $10^{-3}$.

The frequency shift comes from the packet's momentum spread. The packet's momentum variance is $\langle p^2\rangle = 1/(4\sigma^2) = 1/144$, and the packet's energy is spread about $1 + p^2/2$, so the mean frequency is $2\langle E\rangle = 2 + \langle p^2\rangle = 2.00694$. The computed weighted mean of $2E$ is 2.00691.

The amplitude falls short of 0.5 because each momentum mode carries less than the rest-frame amplitude. Let $s = (1,1)/\sqrt{2}$ and $z_p = \langle s\vert P_+(p)\,\sigma_x\,P_-(p)\vert s\rangle$. The mode's $\sigma_x$ oscillates as $2\,\mathrm{Re}(z_p e^{2iE_p t})$, so its position amplitude is $\lvert z_p\rvert/E_p$, and at $p = 0$ this is $1/2$. For $p \ne 0$ the spinor $s$ is not an eigenvector of $H$, and $\lvert z_p\rvert/E_p$ falls below $1/2$. The weighted mean of $\lvert z_p\rvert/E_p$ over the packet is 0.4949.

The mode sum

$$
\langle x\rangle_{\mathrm{osc}}(t) = \frac{\sum_p \lvert f_p\rvert^2\,\mathrm{Re}\bigl(z_p\,e^{2iE_pt}/(iE_p)\bigr)}{\sum_p \lvert f_p\rvert^2},
$$

with $f_p$ the Fourier coefficients of the packet's envelope, reproduces the measured frequency 2.00645 and amplitude 0.47886 to the printed digits.

The frequency peak lies below the weighted mean of $2E$, since each mode's amplitude falls as $p$ grows, and the mode sum shows the same peak. That mode sum was computed in a scratch script outside the repository; its function and test are not yet in the code.

## The Klein step

For a Schrödinger equation with $E < V_0$, a step of height $V_0$ sends the wave back with $R = 1$. The transmitted wave decays as $e^{-\kappa x}$, and its probability current is zero in the steady state.

For the Dirac equation the step is $V(x) = V_0$ for $x > x_s$ and $0$ for $x < x_s$, added to $H$ as a multiple of the identity. Take an incident positive-energy wave, $E > mc^2$. On the right, the local energy is $E - V_0$. When $V_0 > E + mc^2$, the local energy is below $-mc^2$, and the transmitted wave has local momentum $-q$ with $q = \sqrt{(E - V_0)^2 - 1}$. Its group velocity $p/(E - V_0)$ is positive, so the wave moves to the right and carries current. This is Klein's result (Klein 1929).

### The matching

With $p = \sqrt{E^2 - 1}$ on the left, the spinor is continuous at $x_s$, since the equation is first order. The incident spinor is $(p, E - 1)$, the reflected one $(-p, E - 1)$ and the transmitted one $(-q, E - V_0 - 1)$. With the amplitudes $1$, $r$ and $t$, the two continuity conditions are

$$
-p\,r + q\,t = -p, \qquad (E - 1)\,r - (E - V_0 - 1)\,t = -(E - 1).
$$

Cramer's rule gives

$$
r = \frac{p(E - V_0 - 1) + q(E - 1)}{\Delta}, \qquad t = \frac{2p(E - 1)}{\Delta}, \qquad \Delta = p(E - V_0 - 1) - q(E - 1).
$$

Writing

$$
\kappa = \sqrt{\frac{(E + 1)(V_0 - E + 1)}{(E - 1)(V_0 - E - 1)}},
$$

the reflected flux share is

$$
R = r^2 = \left(\frac{1 - \kappa}{1 + \kappa}\right)^2,
$$

and the transmitted share is $T = t^2 q(1 - (E - V_0))/(p(E - 1)) = 1 - R$.

The flux balance is a check on the algebra: `test_the_transmitted_current_is_non_zero_and_the_flux_balances` tests it to rounding.

Two limits fix the shape of $R$. At the threshold $V_0 = E + 1$, $\kappa \to \infty$ and $R = 1$. For $V_0 \to \infty$, $\kappa \to \sqrt{(E + 1)/(E - 1)}$, and $R$ stays below 1:

$$
R_\infty = \left(\frac{\sqrt{E+1} - \sqrt{E-1}}{\sqrt{E+1} + \sqrt{E-1}}\right)^2.
$$

At $E = 2mc^2$ this is $R_\infty = 7 - 4\sqrt{3} = 0.072$. Above the threshold the transmitted current is never zero, which is the Klein paradox.

### The numbers

The test uses $E = 2mc^2$ and $V_0 = 6mc^2$. Then $\kappa^2 = (3\cdot5)/(1\cdot3) = 5$, and $R = (7 - 3\sqrt{5})/2 = 0.1459$, $T = 0.8541$. The step is a sharp one at a grid point, and A16a.4 refuses any step with $V_0 \le E + mc^2$ or an incident energy at or below $mc^2$.

### The time evolution

The packet is a Gaussian of width $\sigma = 3$ on the carrier $e^{i\sqrt{3}\,x}$, placed 20 units to the left of the step at $x = 48$ on a periodic grid of length 96. Each Fourier mode is projected onto $P_+$, so the packet has positive energy. The step is split from the free equation. Each step applies half the potential's phase, evolves each mode exactly with `dirac._evolve_mode`, and applies the other half of the phase. The run lasts to $t = 40$, when both halves of the packet are clear of the step, and $R$ is the share of the norm left of $x_s$.

The packet averages the formula over its energy spread. The prediction is

$$
\bar R = \frac{\sum_k w_k\,R(E_k)}{\sum_k w_k},
$$

with weights from the modes of positive momentum, and it equals 0.1474.

### The convergence study

The free step is exact in each mode, so two errors remain: the splitting of the potential from the free step, which falls with $dt$, and the grid's representation of the sharp step, which falls with $dx$. The table gives the measured $R$ at $t = 40$ for each pair, with the packet's width $\sigma = 3$, its carrier $\sqrt{3}$ and the step's height and place fixed. The step is sharp at every $dx$: $V = 0$ at the grid point $x = 48$ and $V = V_0$ at each point to its right.

| $dx$ | $dt = 0.2$ | $dt = 0.1$ | $dt = 0.05$ | $dt = 0.025$ | $\bar R - R$ ($dt = 0.025$) |
|---|---|---|---|---|---|
| 0.5 | 0.08116 | 0.08218 | 0.08245 | 0.08252 | 0.06492 |
| 0.25 | 0.12786 | 0.12806 | 0.12817 | 0.12820 | 0.01924 |
| 0.125 | 0.14290 | 0.14239 | 0.14240 | 0.14241 | 0.00503 |
| 0.0625 | 0.13917 | 0.14620 | 0.14617 | 0.14617 | 0.00127 |
| 0.03125 | 0.13866 | 0.14534 | 0.14712 | 0.14712 | 0.00032 |

The prediction is $\bar R = 0.147441$. The splitting error is of second order in $dt$: at $dx = 0.25$ it falls by 3.6 and then 3.9 as $dt$ halves from 0.1 to 0.0125, and in the $dt = 0.025$ column it is below $3 \times 10^{-6}$ in every row from $dx = 0.25$ down.

Its constant grows as $dx$ falls, since the commutator of the sharp step with the free step reaches the grid's highest wavenumbers; at $dt = 0.2$ the grids with $dx \le 0.0625$ are outside the regime. In the $dt = 0.025$ column the gap $\bar R - R$ falls by 3.37, 3.84, 3.94 and 3.97 as $dx$ halves: the grid error is of second order in $dx$, and the coarsest grid is not yet in that regime.

Richardson's rule with the order 2,

$$
R_{\mathrm{ext}} = R(dx/2) + \frac{R(dx/2) - R(dx)}{3},
$$

gives 0.14294 from $dx = 0.5$ and 0.25, 0.14715 from 0.25 and 0.125, 0.14742 from 0.125 and 0.0625, and 0.147440 from 0.0625 and 0.03125. The last differs from $\bar R$ by $1 \times 10^{-6}$. The gap closes, and its cause is the grid's sharp step alone.

A second representation of the step, with $V_0/2$ at the grid point $x = 48$, converges to the same value from above: $R = 0.19018$, 0.15777, 0.15000 and 0.14808 at $dx = 0.25$ to 0.03125, gaps falling by 4.1, 4.0 and 4.0, and the extrapolation 0.147440. The limit does not depend on how the grid samples the step.

The packet's energy spread is resolved by the study. The single-energy value is $R(2) = (7 - 3\sqrt{5})/2 = 0.145898$, and the packet's average $\bar R$ lies 0.0015 above it, since $R(E)$ falls as $E$ rises and the spread samples the curve on both sides. The extrapolation agrees with $\bar R$ to $10^{-6}$ and differs from $R(2)$ by 1500 times that.

The packet holds no negative energy at the start, since each mode is projected onto $P_+$; the negative-energy states it reaches on the right of the step are the transmitted wave itself, whose share is $T$.

The study ran a copy of `klein.scatter` written with fast transforms, outside the repository, so its table cannot be reproduced from the repository and stands as an estimate until the copy is added (open); at $dx = 0.25$ and $0.5$ it gives the module's values to the printed digits. The order 2 is observed in the table. It is not derived here, and no bound on the grid error is claimed: the grid samples a step, and the spinor's derivative jumps there, so the spectral sums converge only algebraically.

The test `test_the_extrapolated_reflection_of_a_dirac_packet_matches_the_formula` runs the module at $dx = 0.25$ and $0.125$ with $dt = 0.1$, extrapolates with the order 2 and checks the result against $\bar R$. With $dt = 0.1$ the splitting adds $1.4 \times 10^{-4}$ at $dx = 0.25$ and $2 \times 10^{-5}$ at $dx = 0.125$. The study puts the extrapolation from this pair $2.8 \times 10^{-4}$ below $\bar R$ (an estimate, the next term of the grid error), and the test allows three times that. It is marked slow: with the naive transforms the two runs take about two minutes.

## Literature

The sources below are the ones the tier cites. Each is marked with its status. Crossref records were fetched for the bibliographic details; no original page was read.

- Klein, O. (1926), "Quantentheorie und fünfdimensionale Relativitätstheorie", Zeitschrift für Physik 37, 895–906, doi:10.1007/BF01397481. Crossref confirms the title, the volume, the pages and the year. The original was not read.
- Gordon, W. (1926), "Der Comptoneffekt nach der Schrödingerschen Theorie", Zeitschrift für Physik 40, 117–133, doi:10.1007/BF01390840. Crossref confirms the record. The original was not read.
- Dirac, P. A. M. (1928), "The quantum theory of the electron", Proceedings of the Royal Society A 117, 610–624, doi:10.1098/rspa.1928.0023. Crossref confirms the record. The original was not read.
- Schrödinger, E. (1930), "Über die kräftefreie Bewegung in der relativistischen Quantenmechanik", Sitzungsberichte der Preussischen Akademie der Wissenschaften, Physikalisch-mathematische Klasse 24, 418–428. Unverified: no Crossref record was found, and the original was not read.
- Klein, O. (1929), "Die Reflexion von Elektronen an einem Potentialsprung nach der relativistischen Dynamik von Dirac", Zeitschrift für Physik 53, 157–165, doi:10.1007/BF01339716. Crossref confirms the record. It is the source of the Klein step section above.

The spec's Literature Map entry for Tier 16a was not found in the repository copy of the Tiered Build Specification, so the course, instructor and lecture references that CLAUDE.md rule 7 asks for are not yet given. The sources above follow the sprint brief.

The presets of this tier that the sections above do not link, each a world to run: [A Dirac packet trembles at two mc squared over hbar](preset:ZITTERBEWEGUNG); [Klein's step: an electron leaks through a barrier higher than its energy](preset:KLEIN_STEP_1929); [Klein's step against its height: the reflection never goes to zero](preset:KLEIN_STEP_SWEEP); [A Klein-Gordon field on a grid: the group velocity fails at k dx near 1](preset:KLEIN_GORDON_LATTICE); [A Dirac particle of the muon's mass trembles 207 times faster and 207 times less](preset:MUON_ZITTERBEWEGUNG).
