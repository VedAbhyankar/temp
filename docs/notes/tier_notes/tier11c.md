# Tier 11c: fields that move

## When does the far sheet feel it?

A flat sheet of current, 1 A along y for each metre of its width, starts at $t = 0$. A second sheet stands
1 m away. Every force the engine has computed so far acts at once. Newton's pull from where the Sun is now (A5.1),
Coulomb's push from where a charge is now.

Asked when the far sheet first feels the switch, such an engine answers
"at the first step". Light needs $1 m / c = 3.33564$ ns to cross the metre. This tier makes the engine give light's
answer.

## A speed from the bench

In 1856 Wilhelm Weber and Rudolf Kohlrausch discharged a Leyden jar through a galvanometer. They compared the charge
measured by its push (the electrostatic unit) with the charge measured by its current's magnetic push (the
electrodynamic unit). The ratio of the two units is a speed. They found 310 740 km/s (D11b.5, D11c.4). In 1865 James
Clerk Maxwell set that number beside the speeds of light measured by Fizeau and Foucault . He wrote that they agree so
exactly that light must be an electromagnetic disturbance (D11c.5).

| Measurement | Figure | Uncertainty stated | Maxwell's prediction | Verdict, from the run |
|---|---|---|---|---|
| Rømer, 1676 (D11c.1) | $22 \min$ across the Earth's orbit | none | 2 au / $c = 998.01 s = 16.634 \min$ | undecided (+32%) |
| Fizeau, as Maxwell quoted it (D11c.5) | 314 858 km/s | none | 299 792.458 km/s | undecided (+5.0%) |
| Weber and Kohlrausch, 1856 (D11c.4) | 310 740 km/s, a ratio of units | none | 299 792.458 km/s | undecided (+3.65%) |
| Foucault, 1862 (D11c.3) | 298 million m/s, "la vitesse absolue de la lumière dans l'espace" (*C. R.* 55, p. 501) | corrections "ne devront pas s'élever au delà de 500 000 mètres", a maximum, $\sigma = 500 000/\sqrt{3} = 288.7$ km/s | 299 792.458 km/s | disagrees: $6.21\sigma$ |
| Foucault, 1862, repeated (*C. R.* 55, p. 796) | 298 000 km/s "dans l'espace" | none | 299 792.458 km/s | undecided (−0.60%) |
| The speed received before Foucault (*C. R.* 55, p. 502) | 308 million m/s | none | 299 792.458 km/s | undecided (+2.74%) |
| Evenson et al., 1972 (D11c.7) | $299 792 456.2 \pm 1.1$ m/s | one standard deviation | 299 792 458 m/s | agrees: $1.64\sigma$ |

The verdicts are the evidence rows of [the sheets' preset](preset:SHEETS_IN_ONE_DIMENSION), read from
`simulation/datasets/light_speed.py` with the scene's c (`tests/test_tier11c_data.py`). The rows with no stated
uncertainty carry no verdict (`docs/guides/data.md`). The sources print none, and their separate readings, from which
one could estimate a scatter, remain to read (`docs/project/sources/TO_READ.md`). Fizeau's own figure, read from his
note, is 70948 leagues of 25 to the degree a second, a league the note does not define. It stays unconverted beside his
apparatus (`LIGHT_SPEED_APPARATUS`, no evidence). His speed enters the table in Maxwell's conversion alone.

Foucault's figure was first entered from summaries as "298 000 km/s in air, accurate to about 500 km/s" and set beside c
/ n. His pages say otherwise: the turning mirror measures "la vitesse absolue de la lumière dans l'espace" (p. 501), and
the figure is "la vitesse de la lumière dans l'espace" (p. 796), so it meets c itself. His 500 000 m/s bounds the
corrections the figure may undergo, a maximum, $\sigma = a/\sqrt{3}$. Read as one standard deviation instead it would
stand $3.6\sigma$ off, in tension. Either way his figure lies low by 1792 km/s, more than he allowed.

Since 1983 the metre is defined so that c is exactly 299 792 458 m/s, and Evenson's measurement, the last before the
definition, is the reason for the number. Slow light to 10 m/s and every row that can disagree does.

## The current that charge conservation demands

Ampère's law, $\mathrm{curl} B = \mu_0 J$, cannot be the whole law. The divergence of a curl is zero. So it demands
$\mathrm{div} J = 0$ everywhere and always: charge could never pile up anywhere, and a capacitor could never charge.
Charge conservation says

$$
\partial\rho/\partial t + \mathrm{div} J = 0,
$$

and Gauss's law says $\rho = \epsilon_0 \mathrm{div}$ E. Together


$$
\mathrm{div} (J + \epsilon_0 \partial E/\partial t) = \mathrm{div} J + \partial\rho/\partial t = 0,
$$


so $J + \epsilon_0 \partial E/\partial t$ is the combination whose divergence is always zero, and


$$
\mathrm{curl} B = \mu_0 J + \mu_0 \epsilon_0 \partial E/\partial t
$$


is the one form of Ampère's law consistent with both (A11.33). Between a capacitor's plates no charge flows. The term
$\epsilon_0 \partial E/\partial t$, Maxwell's displacement current, carries the circuit's current across the gap. The
loop integral of B round the wire gives one answer whichever surface it bounds.

### What breaks without it

Ampère's law alone fixes B by the currents at each instant: an equation with no time in
it. A changing E then makes no B, and no wave can form. The scene's `set_displacement_current(False)` makes this
world: the grids stop, and the only field left is the instantaneous one (A11.51).

## Two curls that make a wave

In empty space Faraday's law reads

$$
\mathrm{curl} E = -\partial B/\partial t,
$$

and Ampère–Maxwell's reads

$$
\mathrm{curl} B = \mu_0 \epsilon_0 \partial E/\partial t.
$$

Take the curl of the first, use $\mathrm{curl} \mathrm{curl} E = \mathrm{grad} \mathrm{div} E - \nabla^2E$ with
$\mathrm{div} E = 0$, and put in the second:


$$
\partial^2E/\partial t^2 = (1 / \mu_0 \epsilon_0) \nabla^2E.
$$


A wave, at the speed $1/\sqrt{\mu_0 ε_0}$. With $\mu_0 = 1.25663706127(20) \times 10^{-6}$ N/A² (CODATA 2022) and
$\epsilon_0 = 1/(\mu_0 c^2)$ the speed is c exactly, as the SI now defines $\epsilon_0$ through it. In 1865 a bench gave
both constants. Their speed came out within 4% of light's.

### The Yee grid

Kane Yee (1966) placed E on the edges of each cell and B on its faces, B half a step apart from E in
time (A11.35). On a line, $E_y$ sits on the nodes and $B_z$ half-way between them. Each step is two half-steps. With the
Courant number

$$
S = c \mathrm{dt} / \mathrm{ds}:
$$


$$
cB \leftarrow cB - S \operatorname{curl} E \qquad \text{(Faraday)}
$$

$$
E \leftarrow E + S \operatorname{curl}(cB) - (\mathrm{d}t/\epsilon_0) J \qquad \text{(Ampère–Maxwell)}
$$


the curl taken across one cell. Holding c B in place of B gives both fields the same unit, volts per metre. The grid
holds a line, a plane or space with the same class. The stencil is the same curl on each. The number of axes is a
choice, as a Vector's is. On a plane the grid holds one polarization: E in the plane with B across it, or E across it
with B in it (A11.42).

In lesson mode the user presses one half-step at a time ([Paint B, watch E](preset:PAINT_B_WATCH_E)). A bump of c B, 1
V/m at its centre and 3 cm wide, goes onto a plane of 1 cm cells. Faraday's half-step changes nothing: E is zero, and so
is its curl. Ampère–Maxwell's half-step makes a ring of E round the bump, $E_y = 0.0987749$ V/m three cells from the
centre, where c B falls fastest. The next Faraday half-step lowers c B at the centre from 0.972604 to 0.921465 V/m and
raises it outside. Run, and the rings spread at c.

### Gauss's law is kept by the grid's geometry

On the staggered grid each face's c B enters the divergence of E at a node twice, with opposite signs. So the discrete
divergence of the discrete curl is zero term by term. A field painted as a curl, and stepped by curls, keeps div E at
zero to rounding. $2.2 \times 10^{-16}$ V/m inside the plane after 59 steps of the lesson's scene. A bump of E along the
grid's own axes would hold a divergence, a charge no one placed. The scene refuses to paint one (A11.50).

## The sheet, exactly

For a sheet of surface current K(t) Maxwell's equations give, on either side,


$$
E_y = -K(t - |x|/c) / (2 \epsilon_0 c), c B_z = \mp E_y,
$$


the sheet's own current, delayed by the light's travel (Feynman, *Lectures* Vol. II, §18-4). At $K = 1$ A/m this is
$-\mu_0 c K / 2 = -188.365$ V/m. On a line at $S = 1$ the grid's scheme is the discrete d'Alembert solution: every wave
moves exactly one cell a step. Each node holds the formula's value to rounding (A11.37).

The two nodes beside it share the sheet equally. A sheet on a node puts its whole kick into one of the
grid's two interleaved lattices. The field alternates node by node about the formula's value.

In the preset ([A sheet's field reaches 1 m away at 3.33564 ns](preset:SHEETS_IN_ONE_DIMENSION)) the line has 1024 cells
of 1/128 m. So that 1 m is 128 cells and 128 steps of $\mathrm{dt} = 26.0597$ ps make 1 m / c exactly. At 3.3 ns, 126
steps, the far sheet reads zero. At 3.4 ns, 130 steps, it reads −188.365 V/m, $\pm 1.4$ × $10^{-7}$ V/m: the nearer of
its two nodes, 127.5 cells from the sheet, turned on at step 128, at 3.33564 ns. The test
`test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it` checks every node of the line against the
formula.

## The grid's honest limits

### Stability

A plane wave $e^{(i(k\cdot x - \omega t))}$ on the grid obeys


$$
\sin(\omega \mathrm{dt} / 2) = S \sigma, \sigma^2 = \Sigma_i \sin^2(k_i \mathrm{ds} / 2),
$$


the scheme's exact relation, wave by wave (Taflove and Hagness, ch. 4). For every k to give a real $\omega, S \sigma$
must stay at most 1, and $\sigma^2$ reaches d on the d-axis grid's shortest diagonal wave: $S \le 1/\sqrt{d}$ (A11.36).
The scene judges the condition on the exact value of the float S, in integers, and refuses a step past it. The float
$S = n/m$ satisfies it when $n^2 d \le m^2$, a comparison of whole numbers with no rounding in it. So the engine accepts
every float at or below the limit: 0.7071067811865475 on a plane. In space, 0.5773502691896257, where the float nearest
$1/\sqrt{3}$ lies above the limit, and the engine refuses it.

The engine accepts a Courant number worked out as a range. Here c dt / ds comes from measured values, and the engine
accepts it when its whole range lies at or below the limit. The engine refuses a range that reaches across the limit,
since the true S may be past it.

[The Yee grid and its step](../../lab/guide/tier11c_yee_grid.html), a guide page, derives this relation and works the
scheme in code. In [a pulse crosses the grid at c](preset:PULSE_CROSSES_THE_GRID) a pulse of E released on a ring of 200
cells splits into two halves of 0.5 V/m . They pass a probe 0.5 m away at 1.66782 ns and 1.5 m round at 5.00346 ns,
light's times. The grid's dispersion at $S = 0.5$ makes the second peak 27.4 ps late, at about 0.9945 c, and 1.4% low
(estimates from the probe's readings).

### Dispersion, exactly

The relation gives the grid's phase speed for each wave, and `dispersion.phase_error`
computes it as a proven range:

| Cells a wavelength | S | Along an axis | Along a diagonal |
|---|---|---|---|
| 10 | 0.5 | −1.241% | −0.415% |
| 20 | 0.5 | −0.309% | −0.103% |
| 40 | 0.5 | −0.077% | −0.026% |
| 20 | $1/\sqrt{2}$ | −0.207% | exact |
| any | 1, on a line | exact | |

### What can be proven

For a Gaussian pulse released from rest on a periodic grid, each of its waves reads $\cos(\omega n \mathrm{dt})$ of its
first value at step n. Nature's reads $\cos(c|k| n \mathrm{dt})$. The field's error at every node is then at most

    Σⱼ cⱼ min(2, n dt (c|kⱼ| − ωⱼ)) + 2 Σ (the waves beyond the grid's band) + (the pulse's images),

with $c_j$ the pulse's wave sizes, known in closed form, and $c|k| - \omega$ bounded above through
$\asin(x) \ge x + x^3/6$ (`dispersion.pulse_error_bound`). On a line of 200 cells, a pulse 4 cells wide after 150 steps
at $S = 0.5$ has its largest error 0.0258 against a proven bound of 0.0587. On a plane of $32 \times 32$ cells the bound
holds the same way (A11.38). The pulse must start from rest.

The grid's B lives half a step before $E$. `start_at_rest`
sets it to S/2 times the curl of $E$. Each wave is then symmetric about $t = 0$.

### What cannot be proven, practically

A source switched on, a conducting wall, an absorbing layer or matter couple the waves at every boundary, and no
mode-by-mode bound survives. There the truncation is an estimate by refinement. A run at half the cell and half the step
at the same S, the gap times 4/3 (Richardson's rule for a second-order scheme). A third run at a quarter to check that
the observed order is near 2. A sheet's Gaussian pulse read 0.5 m away shows the order 2.24 from runs of 40, 80 and 160
cells a metre (A11.38).

### Rounding

The grid holds floats. Each half-step's rounding is at most $\gamma_7$ (1 + 4S) times the largest value it reads, per
value. The scheme then carries each error without growth beyond a fixed factor. The discrete energy
$W = \frac{1}{2} (|E^n|^2 + c B^{n-}\frac{1}{2} \cdot c B^{n+}\frac{1}{2})$ stays exact in vacuum and between walls,
and lies within $(1 \mp S\sqrt{d})$ times the plain energy. So an error's size grows at most by
$\kappa = \sqrt{(1 + S\sqrt{d})/(1 - S√d)}$ over any number of steps, and by $1 + 2S\sqrt{d}$ across a lone half-step.
Multiplying inside the root by $1 + S\sqrt{d}$ gives

$$
\kappa = (1 + S\sqrt{d})/\sqrt{1 - S^2d},
$$

and $1 - S^2d = (m^2 - n^2 d)/m^2$ is a ratio of whole numbers, exact in sign: the engine bounds $\kappa$ from it. Near
the limit $\kappa$ is large: at $S = 0.5$ on a plane it is 2.41, and at 0.7071067811865475 it is $1.5 \times 10^8$. So a
step one float under the limit carries a rounding bound sixty million times wider than one at $S = 0.5$. A grid's
reading shows $\kappa$ beside its radius (`rounding_growth`). So a run near the limit shows how wide its range has
become.

On a line at $S = 1$, where W no longer bounds every wave, the count of the d'Alembert solution takes over. A unit error
spreads to values no larger than itself. A value gathers the errors of at most 2(2m + 3) places after m steps. One
radius, summed over every half-step, holds every value (A11.39). $\mu_0$'s three standard uncertainties scale every
field a source makes. A field made by sources alone carries them as a share of its value (A11.33).

## A flash in Flatland

A plane's grid holds fields that are the same all along the third axis. Its flash is a flash along a whole line. The
wave equation's answer to it in two dimensions is proportional to $H(t - r/c)/\sqrt{t^2 - r^2/c^2}$: it switches on when
the front arrives and fades without ever ending. In three dimensions a flash leaves nothing behind its front: Huygens's
principle holds in odd numbers of axes ([A flash in Flatland leaves a wake](preset:FLASH_IN_FLATLAND)). At 0.2 m from
the flash the front passes at 0.667 ns. At 1.18 ns the field reads −0.00574503 V/m, a wake that falls slowly.

## The field is the source's past

If the field's news travels at c, the field here and now depends on the source where it was when the news left. At the
retarded time $t_r$, the root of


$$
g(t_r) = c (t - t_r) - |x - r(t_r)| = 0.
$$


For a source slower than light the root is unique: g falls strictly, its slope −c plus at most |v| < c. The engine
brackets the root by bisection and proves the bracket's two signs with ranges (A11.43). There Liénard (1898) and
Wiechert (1900) give the field:


$$
E = k q [ (n - \beta)(1 - \beta^2)/(\kappa^3 R^2) + n \times ((n - \beta) \times \dot{\beta})/(\kappa^3 R c) ], B = n \times E / c,
$$


with n the unit vector from the retarded place, R the distance,

$$
\beta = v/c, \dot{\beta} = a/c
$$

and $\kappa = 1 - n\cdot\beta$. The first term
falls as 1/R², Coulomb's field squashed by the motion. The second falls as 1/R and is proportional to the
acceleration: radiation.

The charge is a point, so its field has no value where $R = 0$. The first term grows as 1/R² without bound as the
reading nears the charge. $R = c$ (t − $t_r$) vanishes exactly when the reading is at the charge's place at t. So the
engine checks that place first and refuses a reading there, or one whose range of R² reaches zero, citing A11.43. 

Two charges at one place, 1 nC and 2 nC, give elsewhere the field of one 3 nC charge, each term of the sum defined. The
push between them is undefined: each sits where the other's field has no value. Two charges whose paths cross at the
origin at $t = 0$, one at 0.6 c along x and one at 0.8 c along y. The engine refuses their forces at $t = 0$ and reads
them a nanosecond later, 0.30 m apart.

A charge at rest at the origin that starts moving at $t = 0$ sets a test charge 1 m away nothing new to feel until
1 m / c. The test `test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it` finds the field at 1 ns,
3.3 ns and only before 3.33564 ns equal. Within its ranges, it equals the field of the charge still at rest. Half a
nanosecond later the kink has arrived. The instantaneous field, Coulomb's from the charge's present place, has moved
from the first step.

### Where a moving charge's field points

For a charge in uniform motion the retarded field, written from the
charge's present place, is Heaviside's (1888):


$$
E = k q (1 - \beta^2) R_p / (R_p^3 (1 - \beta^2 \sin^2 \psi)^{(3/2)}),
$$


$R_p$ from the present place and $\psi$ its angle to the velocity. It points away from where the charge is now, though
it left the charge earlier: the retardation and the velocity's terms cancel the aberration exactly. At 0.9 c the field
at the side is $\gamma = 2.294$ times Coulomb's, and along the line $1 - \beta^2 = 0.19$ times it.

## Radiation

The 1/R term carries energy away for good. The flux $E^2/(\mu_0 c)$ through a sphere of area $4\pi R^2$ is the same at
every R. Summed over directions it is Larmor's power (1897),

$$
P = q^2 a^2/(6\pi \epsilon_0 c^3).
$$

For a dipole $p_0 \cos \omega t$,


$$
\langle P\rangle = p_0^2 \omega^4/(12\pi \epsilon_0 c^3), \langle S\rangle = \mu_0 p_0^2 \omega^4 \sin^2 \theta/(32 \pi^2 c R^2),
$$


strongest across the dipole and zero along it. A dipole of 1 nC m at 100 MHz radiates 17.329 W. Broadside at 10 m its
flux is 20.685 mW/m². Two driven charges $\pm0.1 \mu C$ swinging $\pm5$ mm at 100 MHz make that dipole. The Poynting
flux of their Liénard–Wiechert fields, averaged over 16 moments of a period at 10 m, agrees with 20.685 mW/m² within 2%.
The $\omega^4$ is why the sky is blue: air's molecules, driven by sunlight, radiate $(700/450)^4 = 5.855$ times more at
450 nm than at 700 nm. In [a dipole radiates at 100 MHz](preset:DIPOLE_RADIATES) the push on a 1 nC watcher at 10 m
broadside has amplitude 3.9431 nN, 0.12% below the far zone's 3.948 nN. The near field's share at
$\omega R / c = 20.96$, 3.9434 nN by the full dipole field.

On a plane the antenna is a line of current. Its wave falls as $1/\sqrt{r}$
([A line antenna radiates at 100 MHz](preset:RADIO_ANTENNA_RADIATES)). For 1 A at 100 MHz the field 2 m away is
$\mu_0 \omega I/4$ times the Hankel function's size at $k r = 4.1917$, 76.67 V/m. The grid's run reads an amplitude of
78.81 V/m over its last period, 2.8% high, an estimate's gap. Its parts, also estimates: on a grid of $260 \times 260$
cells, whose edge sends nothing back to the probe by 40 ns. The same period reads 81.76 V/m, the wave 40 ns after an
abrupt switch-on not yet steady. The absorbing edge 1.5 m beyond the probe, which returns 0.76% of a pulse of the wave's
width (an estimate on a plane), lowers it by 2.95 V/m. A layer twice as deep reads 78.34 V/m. With the electric loss
alone the edge returned 32.71% and the probe read 73.2 V/m, 4.5% low.

Between conducting walls the same waves stand still. In
[a cavity's standing wave at 2.447 GHz](preset:CAVITY_STANDING_WAVE) a sheet driven at the resonance of a 245 mm line
makes four hot spots of E 61.25 mm apart. They alternate in sign, with zero at the cold spots between and c B largest
there, and $c = 2 \times 0.06125 m \times 2.447285$ GHz.

### Radiation reaction is left out, with its size

An accelerated charge radiates energy its own field should take from it. The engine does not take it (A11.46). The share
lost per radian of a motion at angular frequency $\omega$ is $\tau_0 \omega$,
$\tau_0 = q^2/(6\pi \epsilon_0 m c^3) = 6.2664 \times 10^{-24}$ s for an electron.

## The third law between moving charges

Two charges of $1 \mu C$, driven at 0.5 c at right angles: $q_2$ at the origin moving along y, $q_1$ at (−1 m, 0) moving
along x, toward $q_2$. Their exact fields give the forces on them:

| | On $q_1$ | On $q_2$ |
|---|---|---|
| Electric | $\gamma F_0 = 10.3779$ mN along −x | $(1 - \beta^2) F_0 = 6.7407$ mN along +x |
| Magnetic | $\beta^2 \gamma F_0 = 2.5945$ mN along −y | none: $q_1$'s B is zero on its own line of motion |

The sum, (−3.6373, −2.5945) mN, is surely not zero: the third law in its strong form fails. The drivers hold the
velocities, so the charges' momentum is fixed. The forces' sum flows out of the field, whose momentum
$\epsilon_0 \int E \times B$ dV changes at +(3.6373, 2.5945) mN, and the total stays constant.

The engine works the integral over all space (`field_momentum.interaction_momentum_rate`). The product $E_1 \times B_2$
is singular as 1/r² at both charges. So a partition of unity, $w_1 = r_2^2/(r_1^2 + r_2^2)$ and $w_2 = 1 - w_1$, gives
each charge the part of space near it. About each, the engine takes the integral in spherical coordinates with the pole
toward the other charge. There r² cancels the singularity.

The kink at the other charge falls on the pole and on the
edge of a radial panel. Also $r = d s/(1 - s)$ maps all of space onto s in [0, 1], where a product falling as 1/r⁴ stays
bounded. Both fields move rigidly, so the cross term depends on the separation alone and its rate is a centred
difference in time. The nodes ride with the charges.

Gauss and Legendre's rule with 16 radial nodes a panel and 24 by 24 on the sphere gives (3.63729, 2.59450) mN. The
coarser 12, 16, 16 differs by 0.0001 mN, which is the error estimated by refinement (A11.38's way). With 24, 32, 32 the
rate moves by about 0.00002 mN. The account in the preset
[THIRD_LAW_FAILS_AND_THE_FIELD_PAYS](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS) holds when the field's rate and the
forces' sum cancel within three times the estimate (A11.45). At 1 ns, the charges closer, the sum is (−4.10402,
−4.17158) mN and the field's rate (4.10404, 4.17160) mN.

The drivers supply the sum from outside (A11.53). In the instantaneous formulation the two pushes are Coulomb's from
each present place, equal and opposite. There is no field momentum to pay: the strong third law is the instantaneous
model's. Its failure is the price of a field that travels. A proven enclosure of the integral, boxes with ranges over
all space, stays an estimate: its cost was the plan's third risk.

## Energy in empty space, kept on the grid

Poynting's theorem follows from the two curl laws: E · (Ampère–Maxwell) − B · (Faraday)/μ₀, with
$\mathrm{div}(E \times B)$ = $B \cdot \mathrm{curl} E - E \cdot \mathrm{curl}$ B, gives

$$
\partial u/\partial t + \mathrm{div} S = -J \cdot E,  u = (\epsilon_0/2)(E^2 + c^2 B^2),  S = E \times B/\mu_0,
$$

and the same steps with the force density $\rho E + J \times B$ give the field's momentum density
$g = \epsilon_0 E \times B = S/c^2$ (Jackson, §6.7). On the Yee grid the theorem holds exactly, for the staggered energy
$W = |E^n|^2$ + cB^$(n-\frac{1}{2})$ · cB^$(n+\frac{1}{2})$. Write the Ampère–Maxwell half-step as $E' = E + S C$ cB −
k, with $k = (\mathrm{dt}/\epsilon_0) J$ the current's kick, and Faraday's as cB'' = cB − S $C^T E'$. The two discrete
curls are each other's transposes on a periodic grid and between walls, so

  $W' - W = (E' - E) \cdot (E' + E)$ + cB · (cB'' − cB⁻) = (S C cB − k) $\cdot (E' + E$) − S cB

$$
\cdot C^T(E' + E) = -k \cdot (E' + E),
$$

the discrete dU/$\mathrm{dt} = -\int J \cdot E$ dV with

$$
U = (\epsilon_0/2) \mathrm{ds}^d W.
$$

The grid holds floats, so `EnergyAccount` keeps the sum with a proven tolerance from the grid's rounding radius r
(A11.39). W's error is at most $r(2\lVert E\rVert + r)$ plus the product of r and the c B terms' norms. The work's at
most $2 r \Sigma\lVert k\rVert$, each with its own rounding. An absorbing edge drinks energy and counts what it drank,
the energy radiated out of the region. 

So the account closes there too (A11.44; "The layer's reflection, measured"). In
[RADIO_ANTENNA_RADIATES](preset:RADIO_ANTENNA_RADIATES) at 40 ns the driver has given $4.57644 \mu J$ for each metre of
the wire, the plane holds $1.73320 \mu J/m$ and the edge has drunk $2.84324 \mu J/m$. The remainder is
$5 \times 10^{-21}$ J/m, within $3.2 \times 10^{-11}$ J/m. A current left out of the account, or a law switched off,
shows at once: the first breaks it, the second withdraws the claim.

## The layer's reflection, measured

An absorbing edge stands in for space that goes on. A wave that reaches it should leave, and whatever it sends back is
an error of the model. So the engine measures and declares the layer's reflection (A11.41).

### Why a lossy edge reflects

A medium with an electric conductivity $\sigma_e$ and a magnetic conductivity $\sigma_m$ has, for a wave
$e^{(i\omega t)}$, the constants $\epsilon_0 (1 + \sigma_e/(i\omega\epsilon_0))$ and
$\mu_0 (1 + \sigma_m/(i\omega\mu_0))$, and the impedance

$$
\eta = \sqrt{\mu_0 (1 + σ_m/(iωμ_0)) / (ε_0 (1 + σ_e/(iωε_0)))}.
$$

With $\sigma_m/\mu_0 = \sigma_e/\epsilon_0$ the two brackets are equal and $\eta = \eta_0 = \sqrt{\mu_0/ε_0}$ at every
frequency. A wave arriving square on meets no change of impedance and does not reflect, and inside it decays as
$e^{(-\sigma_e x/(\epsilon_0 c))}$ (J.-P. Berenger, *J. Comput. Phys.* 114, 185 (1994); Taflove and Hagness, ch. 7).
With $\sigma_m = 0$, the layer Tier 11c first built, $\eta$ falls toward zero as $\omega$ falls, since
$\sigma_e/(\omega\epsilon_0)$ grows. The slow part of a wave meets a short circuit and comes back whole, with its sign
turned.

A Gaussian pulse has a slow part (the integral of its E is not zero). So the electric loss alone returned a third of it.

### On the grid

The damping $\alpha$ = loss (depth/layer)³ enters each half-step in its trapezoidal form,
$(F' - F) + \alpha (F' + F) = \Delta F, \Delta F$ the curl's addition. So
$F' = ((1 - \alpha)/(1 + \alpha)) F + \Delta F/(1 + \alpha)$. Here $\alpha$ is $\sigma \mathrm{dt}/(2\epsilon_0)$ on E
and $\sigma_m \mathrm{dt}/(2\mu_0)$ on $c B$. The matched layer gives c B the same profile, and the engine reads it at c
B's own places (`YeeGrid._absorbing_layer`, `matched=True`, the default).

### The energy still only falls

Write u for E, v for c B, Faraday's half-step as $v' = v - S C u$ and Ampère–Maxwell's as $u' = u + S C^T v$. The losses
$\alpha$ on u and $\beta$ on v. Take the E equation $(u' - u) + \alpha(u' + u) = S C^T v$ against u′ + u. The next B
equation $(v'' - v) + \beta(v'' + v) = -S C u'$ against v″ + v:

  |u′|²

$$
- |u|^2 + (u' + u)\cdot\alpha(u' + u) = S v\cdot C(u' + u),
$$

|v″|²

$$
- |v|^2 + (v'' + v)\cdot\beta(v'' + v) = -S (v'' + v)\cdot C u'.
$$

Their sum is $S (v\cdot C u - v''\cdot C u')$ less the two loss terms. So

$$
H = |u|^2 + |v|^2 + S v\cdot C u,
$$

read at the pair (Eⁿ, $c B^{(n+\frac{1}{2})}$), falls by $(u' + u)\cdot\alpha(u' + u) + (v'' + v)\cdot\beta(v'' + v)$
each step, whatever $\alpha \ge 0$ and $\beta \ge 0$ are. Without loss, with $v = v_{-} - S C u$, H is the staggered
energy $W = |E^n|^2 + c B^{(n-\frac{1}{2})}\cdot c B^{(n+\frac{1}{2})}$ of the sections above. H lies within
$(1 \mp S\sqrt{d})$ of the plain energy, as W does, so the rounding's carrying factor $\kappa$ of A11.39 holds in the
matched layer.

### The account closes on both sides

The layer counts what it takes, $\alpha$ (F′ + F)² at each of its places and half-steps (`yee.Absorbed`). Poynting's
account then reads W − $W_0$ + work + drunk = 0 in exact arithmetic. The floats hold it within a bound from the rounding
radius r: each F′ + F is within 2r + u|F′ + F| of its exact value. So the count is within
$4r \Sigma \alpha|F' + F| + 8r^2 \Sigma \alpha$ plus its own rounding (A11.44). Before, the account held in a layer
whenever its remainder lay below the bound. It was a one-sided test that the drink, inferred from the remainder, always
passed.

### The measurement

`layer_reflection.measure_reflection` releases a Gaussian pulse from rest at the middle of a test grid whose axes all
end in the layer. The same pulse on a reference grid with vacuum in place of the layer and conducting walls M cells
beyond it. Both grids step the same equations at the same places. So their difference is the field the layer adds, zero
in the interior until something has come back. A value reaches at most one cell further along each axis a whole step.

The walls lie far enough out, 2 (layer + M) cells beyond the painted pulse and back, that they reach no interior place
within the run. The engine reads the energy flowing back through the interior's faces. Write the interior's share of H
for the difference field. The two half-step equations hold at each interior place, which is free of loss. The terms of
interior places cancel in pairs, leaving

  $\Delta H$_interior = $S \Sigma C$_ji v″_j (u′_i + u″_i) (+1 where $E_i$ is inside, −1 where c $B_j$ is),

summed over the pairs the curl joins across a face. The reading sums each face's inflow over the steps where it flows
in, over the pulse's energy at the start. On a line the interior is 4 layer + 16 width cells wide, so nothing that has
come back can cross it and leave before the run ends. The reading is the whole return. On a plane a face may see
returned energy enter and leave in one step and counts the net.

The reading is an estimate, and the interior's width shows its spread. Each value of the difference is within the two
grids' rounding radii, carried through every product to a range on the share. The face sum matches the interior's change
of H step by step to $7 \times 10^{-17}$ of the pulse's energy.

| Layer (12 cells, loss 0.5, $S = 0.5$) | Pulse | Electric loss alone | Matched |
|---|---|---|---|
| a line | 4 cells | 35.32% | $2.213 \times 10^{-10}$ |
| a line | 7.952 cells | 56.08% | $2.48 \times 10^{-10}$ |
| a plane, E across | 3 cells | 6.70% | 0.3385% (0.30% to 0.34% as the interior grows from 24 to 72 cells) |
| a plane, E in it | 3 cells | 1.265% | 0.0518% |
| a plane, E across | 8 cells | 32.90% | 0.7640% |
| a plane, E across | 7.952 cells, the antenna's | 32.71% | 0.7599% |

The ranges from rounding are $10^{-8}$ of the share or narrower. The rows on a plane are estimates: the method counts a
face's net inflow. The 3-cell row moves by a tenth as the interior grows. On a plane the matched layer still reflects a
little: its loss is the same along every axis. So a wave entering at an angle refracts at its face.

Only Berenger's split fields, or the stretched coordinates of the convolutional layer (J. A. Roden and S. D. Gedney,
*Microw.

Opt. Technol. Lett.* 27, 334 (2000)), remove that. For neither is a discrete energy known to fall step by step, which
the rounding's proof needs. The matched layer meets the target of 1% for every preset's pulse, on a plane an estimate.

A reading above 1% fails (`readings.layer_reflection`, `run_preset.py --layer`).

The book's `inte.layer_return` read the same quantity for the electric loss alone. At steps 550 to 750 its layers hold
under $3 \times 10^{-5}$ of the energy at the start. So the interior's share, 35.20% by the plain sum of squares, is the
reflection. By the energy the scheme keeps it is 35.32%, the measurement's figure.

## Every force, looked back on

Every interaction before this tier acts at once. Each is the limit of a deeper law whose influence travels. Each stays
in the engine as that limit, its error set by one ratio. The time a signal takes to cross the scene over the time in
which the sources change.

### Contact, at the speed of sound

Tier 7's impulse moves every point of a rigid body at once. A real body carries the push as a compression wave, and Tier
9's chain of masses and springs is the engine's model of it. Pushed at one end with a velocity jump $\Delta v$, the far
end waits L/$c_s$ for the news. So the two models' places differ by at most $\Delta v L/c_s$.

For Tier 9's chain, 5 m
long at $c_s = 5$ m/s, given 0.1 m/s, that is 0.1 m. For a 25 mm steel ball given 1 m/s, with $c_s$ about 5900 m/s
(D11c.10, unverified in a primary table), it is $4.24 \mu m$. Tier 9's readings already give each body with a material
its crossing time and this band (A7.21).

### The electromagnetic force, by retarded fields

For a charge in uniform motion Heaviside's field lies between $1 - \beta^2$ and $\gamma$ times Coulomb's. So Coulomb's
field from the present place errs by at most $\beta^2/(1 - \beta^2)$ of itself. A third at 0.5 c, a hundredth at 0.1 c
(A11.48). With acceleration the error grows past any such bound beyond about $\lambda/2\pi$, where radiation rules.

### Gravity, at the speed of light

Laplace (1805) asked what a pull of finite speed $c_g$ would do to an orbit (D11c.8). A pull toward the source's
retarded place pulls each star of a binary toward where the other was, a little behind it in their turning. The pull
gains a part along the motion. The orbit spreads by about $4\pi v/c_g$ of its size each turn, for two equal masses each
moving at v.

The spread, derived. Take masses $m_1$ and $m_2, M = m_1 + m_2$, on a circle of separation r with relative speed V. Then
$V^2 = G M/r$. Let the pull travel at $c_g$ in the frame of their centre of mass, where they move at $m_2V/M$ and
$m_1V/M$. While the news crosses r, in r/$c_g$, $m_2$ moves on by $m_1V r/(M c_g)$ across the line. So the pull on
$m_1$, of size $F = G m_1m_2/r^2$, turns by $m_1V/(M c_g)$ and gains a part F $m_1V/(M c_g)$ along $m_1$'s motion.

Its power on $m_1$ is that part times $m_1$'s speed $m_2V/M$. The power on $m_2$ is the same. So the orbit's energy
$E = -G m_1m_2/(2r)$ grows at dE/$\mathrm{dt} = 2$ F $m_1m_2V^2/(M^2 c_g)$. With dE/$\mathrm{dt} = (G m_1m_2/(2r^2))$
dr/dt this is dr/$\mathrm{dt} = 4$ $m_1m_2V^2/(M^2 c_g)$, and over one period $2\pi r/V$ the separation grows by

$$
\Delta r/r = 8\pi m_1m_2 V/(M^2 c_g),
$$

first order in V/$c_g$, an estimate. For equal masses, each at $v = V/2$, it is $4\pi v/c_g$, 12.6% at $c_g = 100$ v,
which the run below confirms. For a light body round a heavy one it is 2 $m_1/M$ of $4\pi V/c_g$. The heavy one barely
moves: $6 \times 10^{-6}$ of it for the Earth and the Sun. `readings.propagation` prints this estimate for any two
gravitating bodies.

Laplace's own model was another. He took gravitation to be the impulse of a fluid streaming toward the attracting body
at $c_g$. Seen from a body moving through it at v, the stream aberrates, as starlight does. Its impulse gains a part
against the motion, of size F v/$c_g$. The same balance for a light body gives dr/$\mathrm{dt} = -2v^2/c_g$, a shrinking
by $4\pi v/c_g$ a turn. It is the same size as the retarded pull's and the opposite sign.

On the Moon it would show as a secular equation. Laplace found (*Traité de mécanique céleste* IV, Livre X, no. 22,
pp. 325-326). It would make up the Moon's whole observed secular equation at $c_g$ of about $7 \times 10^6$ c. So
that $c_g$ is at least that. Since he had traced that equation almost wholly to the change in the Earth's eccentricity,
he wrote that $c_g$ is at least $10^8$ c. That geometers may take it to be infinite.

Two equal masses on a circular orbit, pulled at $c_g = 100$ v, a what if (`propagation.delayed_binary`, A11.51):

| Pull | Separation after one orbit, from 1 | With half the step |
|---|---|---|
| Newton's, toward the present place | 1.000000000000 | 1.000000000000 |
| toward the retarded place | 1.130198 | 1.130197 |
| toward the retarded place carried on by the retarded velocity | 1.0000169 | 1.0000168 |

The retarded pull spreads the binary by 13.0% in one orbit, the first order's 12.6% compounding as the orbit widens. The
pull carried forward by the source's velocity, the analog of Heaviside's field, keeps the orbit circular to first order.
Its drift of $1.7 \times 10^{-5}$ is of second order in v/$c_g$.

Nature's orbits are stable over billions of years. The
arrival of GW170817's gravitational waves $1.74 \pm 0.05$ s before its gamma rays. After $1.3 \times 10^8$ years of
travel, the arrival puts the speed of gravity within a few parts in $10^{15}$ of c (D11c.9). General relativity, out of
the engine's scope, carries the cancellation one order further. Tier 5's instantaneous pull is its first approximation,
its error of relative size (v/c)², $9.87 \times 10^{-9}$ for the Earth's orbit, an estimate.

### The table in every scene

`readings.propagation(scene)` puts the look-back beside every scene (A11.52). For each interaction computed at once,
gravitation between bodies (A5.1) and Coulomb's push between charged bodies (A11.8). It reads the crossing ratio
$X = (\ell/c)/T$. Here $\ell$ is the bodies' largest separation and T the least $|r_{ij}|/|v_i − v_j|$ over their pairs,
the time in which the configuration changes. For one pair X is v_rel/c.

A planet held still and a uniform field change
nothing, and read zero. Past the scene's model tolerance, $10^{-3}$ unless the scene sets another, the engine flags the
row with its assumption. Beside each, its own measure: for charges the proven bound $\beta^2/(1 - \beta^2)$ on Coulomb's
field (A11.48). For gravitation, the post-Newtonian sizes (v/c)² and G M/(r c²), labelled estimates. The Earth and Sun
of [BINARY_STARS](preset:BINARY_STARS) read

$$
X = 1.41 \times 10^{-4}, (v/c)^2 = 4.94 \times 10^{-9}
$$

and

$$
G M/(r c^2) = 1.97 \times 10^{-8};
$$

two charges 1 m apart, one moving at 0.1 c, read $X = 0.1$, and the engine flags them. Coulomb's instantaneous push is
outside its domain there, and the retarded formulation holds them.

### The look-back, run

Three presets run the three limits beside the models that act at once.
[A push down a long rod takes time](preset:PUSH_A_LONG_ROD) strikes a chain of fifty masses. The chain is 5 m long at
$c_s = 5$ m/s beside a rigid rod of equal mass. `readings.propagation` reads the chain's crossing ratio and its bound
$\Delta v L/c_s$ on the far ends. It flags the rigid rod's assumption A7.21 (the notes above use $a \Delta v$ of 0.1 m/s
for their 0.1 m.

The preset's centre of mass moves at 0.001 m/s, so its bound is 0.001 m, the same ratio).
[Gravitation as news at light's speed](preset:GRAVITY_AT_LIGHT_SPEED) reads the binary's crossing ratio, the retarded
pull'$s 4\pi v/c$. It sets Newton's pull, a pull to the retarded place and general relativity's waves beside Laplace's
bound of $7 \times 10^6$ c. His *Traité* gives it, and GW170817's paper gives its limit
(`simulation/datasets/gravity_speed.py`).

The retarded pull meets Laplace's bound by analogy, his model being the fluid's.
[The far charge hears late](preset:RETARDED_NEWS) reads the electromagnetic force between driven charges in the retarded
formulation. Nothing before $1 m/c = 3.33564$ ns, then the pulse of the start's acceleration.

The sandbox draws the
grid's fields as E and c B layers, a colour map and arrows on the plane. In the Fields page and the Show menu's
"Fields". As [PAINT_B_WATCH_E](preset:PAINT_B_WATCH_E) plays. The share of the field held as E and as B trades as the
rings spread.

## Without Maxwell's current

The displacement current is the term that makes influence travel. A scene may remove it:
`scene.bend("A11.33", "no displacement current")` (A0.43). Ampère's law then fixes B by the currents at each instant,
only the instantaneous formulation holds. The engine refuses a retarded or grid field with the bend named. In
[WITHOUT_DISPLACEMENT_CURRENT](preset:WITHOUT_DISPLACEMENT_CURRENT) a charge 1 m from a watcher starts to move at
$t = 0$, speeding up to 0.1 c within 1 ns.

At 1 ns the watcher feels a push of −134.675 pN along y, 2.33564 ns before light could have told it. In our universe its
push has no y part until the news arrives at 3.33564 ns. At 3.4 ns it is −3.05632 nN, the start's radiation arriving
ahead of the near field's slow change. The bend can also switch Faraday's law off, or both laws. Each withdraws the
energy law, since Poynting's theorem needs both curls.

## What light at 10 m/s would do

([What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE).) Keep $\mu_0$ as measured and make
$\epsilon_0 = 1/(\mu_0 c^2)$ with $c = 10$ m/s. A sheet switched on at $t = 0$ reaches a charge 5 m away at 0.5 s. Its
field there is $-\mu_0 c K/2$ = $-6.2832 \times 10^{-6}$ V/m for 1 A/m: the run reads $-6.22774 \times 10^{-6}$ V/m at 1
s, settling behind a front smeared by $S = 0.5$. In our universe a metre takes light 3.3 ns, far below any time a hand
measures. That is why Coulomb's and Ampère's laws passed for instantaneous for a century.

## Reference

### Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A11.33 | Maxwell's equations with the displacement current; a current's kick $(\mathrm{dt}/\epsilon_0) J, \mu_0$ measured; bendable (A0.43) | `YeeGrid.half_step`, `current_kicks`, `FieldSpace.set_laws` |
| A11.34 | Electromagnetic influence travels at c; A5.1 is gravitation's alone | `retarded._g`, `YeeGrid.__init__` |
| A11.35 | E and B on staggered places and times, stepped by alternating half-steps | `YeeGrid.half_step` |
| A11.36 | The Courant condition $S \le 1/\sqrt{d}$, judged exactly | `YeeGrid.__init__` |
| A11.37 | A line at $S = 1$ is exact on its nodes | `GridRounding.radius` |
| A11.38 | What the dispersion relation proves; refinement elsewhere | `dispersion`, `refinement` |
| A11.39 | The grid's rounding, bounded through its energy | `GridRounding` |
| A11.41 | Boundaries: periodic, conducting or absorbing, the layer matched and its reflection measured | `YeeGrid.live`, `_absorbing_layer`, `layer_reflection.within_target` |
| A11.42 | A flat grid holds one polarization | `YeeGrid.__init__` |
| A11.43 | The retarded time, unique below c, bracketed and proven; a point charge's field undefined at its own place | `retarded.retarded_time`, `retarded._apart` |
| A11.44 | The field's energy and momentum; Poynting's theorem kept on the grid within a proven bound | `field_momentum.EnergyAccount` |
| A11.45 | Momentum promised counting the field's: its rate pays the forces' sum | `FieldSpace.momentum_account` |
| A11.46 | No radiation reaction; its share $\tau_0 \omega$ shown | `radiation.radiation_reaction_fraction` |
| A11.48 | The instantaneous field as a limit | `retarded.coulomb_field` |
| A11.49 to A11.51 | The scene's formulation, painting that keeps Gauss's law, the what ifs flagged | `simulation/fields_that_move.py` |
| A11.52 | Every interaction acting at once declares its crossing ratio | `simulation.propagation` |
| A11.53 | A driven charge's driver is outside, its push booked | `FieldSpace.forces` |

A11.40 and A11.47 (current deposited to keep Gauss's law, and free charges on the grid) belong to the work still open.

### Left out, and departures from the plan

- One `YeeGrid` class for one, two and three axes, where the plan named `YeeLine` and `YeePlane`. The stencil is the
  same curl on each, and two classes would repeat it.
- The trigger poses itself in this tier's words, written while Tiers 11a and 11b were not yet on main. Tier 11b's ring,
  on main since, does not yet switch to the grid.
- The absorbing layer matches electric and magnetic loss alike, where the plan named the convolutional layer. That layer
  reflects less at an angle. But the engine knows no discrete energy of it that falls step by step. The rounding's proof
  rests on that fall. Its reflection, 0.76% for the antenna's wave, comes from a pulse, on a plane an estimate. In space
  it comes from a plane, an estimate again.
- The field momentum's integral comes from refinement where the plan asked for an enclosure with ranges. The
  look-back's presets (Laplace's three binaries, a push down a rod). Hertz's standing waves, Rømer's Io and Fizeau's
  wheel as presets, free charges on the grid. The sandbox's field layers are the next commits.
- The engine keeps the momentum account for charges in uniform motion: an accelerated charge's field does not move
  rigidly. Its radiation carries momentum away, a flux through a far sphere that remains to count.

### Re-openings

Tier 11c is closed. This note logs each change made to it since.

1. Foucault's speed in space, and the speeds apart from the apparatus (2026-10-07, for Tier 11d's data). `LIGHT_SPEED`
   now holds the speeds read from Fizeau's and Foucault's pages in place of the summaries' figures, and speeds alone.
   The apparatus is `LIGHT_SPEED_APPARATUS`. Foucault 1862 is a speed in space and meets c (6.21σ, was $6.04\sigma$
   against c / n). The sheets' preset lost its c / n branch, which no row used. Made in the merge of main into the Tier
   11d data branch (cc9a9d1), where the two datasets met.

2. The largest float under the Courant limit (2026-10-07). `YeeGrid((10, 10), 0.01, 0.7071067811865475)` stopped with a
   math domain error. The check of A11.36 accepted the float, which lies below $1/\sqrt{2}$ by the exact comparison
   $n^2 d \le m^2$. `GridRounding` then formed $1 - S\sqrt{d}$ in floats from $S\sqrt{d}$ rounded up,
   1.0000000000000002, and took the root of a negative number. $\kappa$ is now $(1 + S\sqrt{d})/\sqrt{1 - S^2d}$. Its
   divisor comes from the exact gap (m² − $n^2 d$)/m² (`grid_rounding.courant_bounds`), positive for every float below
   the limit.

   The check itself moved to `yee.checked_courant`, which also takes S as a range. The engine accepts a range
   wholly at or below the limit. It refuses one wholly above it or straddling it, with the reason (A11.36, A11.39).
   `yee.courant_limit(d)` returned $1/\sqrt{d}$ rounded to nearest, and in space that float, 0.5773502691896258, lies
   above $1/\sqrt{3}$ and the grid refused it. It now returns the largest float the check accepts, judged the same exact
   way: 1.0, 0.7071067811865475 and 0.5773502691896257. $\kappa$ is bounded upward through both of its roundings.

   A grid's reading shows it (`rounding_growth`).
3. Two charges at one place (2026-10-07). Two driven charges at one place stopped the force reading with an
   IndeterminateError from inside the square root. $R^2 = 0$, or a range of R² reaching below zero, met `calculus.sqrt`.
   A point charge's field has no value at its own place. So the engine now refuses the reading there by
   `retarded._apart` with a `SourcePlaceError` citing A11.43.

   The engine checks it first at the charge's present place.
   There $R = c$ (t − $t_r$) vanishes, and the engine checks again on the retarded R². `heaviside_field` and so
   `coulomb_field` refuse the same way. `FieldSpace.field_at` names the charge, and `FieldSpace.forces` names both: the
   push between two charges at one place is undefined. Away from them the readings superpose as before, the field of
   their sum.
4. The absorbing layer, matched and measured (2026-10-07). A11.41 said the engine measures and declares the layer's
   reflection, and no code did. The book's `inte.layer_return` found a third of a short pulse's energy coming back. The
   layer was a graded electric loss alone, whose impedance falls to a short circuit for a wave's slow part.

   Now c B
   takes the same graded loss, matched (`YeeGrid(matched=True)`, `grading`). `layer_reflection.measure_reflection`
   measures what returns. On a line 35.32% before and $2.213 \times 10^{-10}$ after, on a plane for the antenna's wave
   32.71% before and 0.7599% after, estimates. The energy H falls with both losses, so A11.39's proof stands.

   Poynting's account counts the layer's drink and closes on both sides. Before, it held on one side only, and
   `run_preset.py` prints its verdict from that comparison. The Scene's `add_field_grid` takes `loss` and
   `matched_layer`; `readings.layer_reflection` reads each layer and shows one above 1% failing. The antenna's explainer
   is re-read: 78.81 V/m at 2 m, 2.8% high, and $4.57644 \mu J/m$ given. A grid of $260 \times 260$ cells with no return
   by 40 ns reads 81.76 V/m. So the layer's return lowers the reading by 2.95 V/m (review, 2026-10-07).

5. $\asin$ stops at $\pi/2$ and names A11.38 in its refusal (2026-10-13, rigour sweep S3).
   `dispersion.asin(Quantity(1.0 - 2**-53))` never returned: the engine raised its upper end until $\sin$(high) ≥
   x.upper was proven. Past $\pi/2$ the sine falls, so the proof never came. On [0, $\pi/2$] the sine rises.

   So $\sin$(low) ≤ x.lower proves low $\le \asin$(x.lower) and $\sin$(high) ≥ x.upper proves high $\ge \asin$(x.upper).
   A high past $\pi/2$ is an upper bound of $\asin$ on [0, 1] already. Each end now moves by 4, 16, 64, ... units in the
   last place. The upper end stops at $(\pi/2)$.upper from `mathematics.angles.PI`, the lower at 0.

   The engine sets an end not proven in 30 moves there. Each loop ends within 30 moves (near 1 the moves reach $\pi/2$
   sooner, $4^{30}$ ulp$(1) = 2^8$). The range holds $\asin(x)$ for every x in [0, 1). The refusal of x outside [0, 1)
   names A11.38 on its line (`dispersion.asin`).

### The triggers to leave

- To 11d. A plane wave at normal incidence on glass of refractive index 1.5 should reflect $(n - 1)^2/(n + 1)^2 = 4$%
  of its energy. The grid holds vacuum alone: it has no permittivity to set.
- To 13b. A plane wave $E_y = E_0 f(x - \mathrm{ct})$, carried to a frame moving at v along x by Galileo's rules. It
  satisfies Faraday's law and fails Ampère–Maxwell's by
  $(c^2 - (c - v)^2) \partial B'/\partial x', 0.75 c^2 \partial B'/\partial x'$ at $v = c/2$.

### Concept to code

| Concept | Code |
|---|---|
| The Yee grid, its half-steps, sources, walls | `physics/electromagnetism/fields_that_move/yee.py` |
| The rounding radius | `physics/electromagnetism/fields_that_move/grid_rounding.py` |
| Exact dispersion and the pulse's proven bound | `physics/electromagnetism/fields_that_move/dispersion.py` |
| Refinement | `physics/electromagnetism/fields_that_move/refinement.py` |
| Retarded time, Liénard–Wiechert, Heaviside | `physics/electromagnetism/fields_that_move/retarded.py` |
| Larmor, the dipole, radiation reaction | `physics/electromagnetism/fields_that_move/radiation.py` |
| Crossing ratios, the rigid push's bound, Laplace's delayed pull | `physics/electromagnetism/fields_that_move/propagation.py` |
| Maxwell under Galileo | `physics/electromagnetism/fields_that_move/galilean.py` |
| The layer's reflection, measured | `physics/electromagnetism/fields_that_move/layer_reflection.py` |
| The scene's grids, sources, probes, what ifs | `simulation/fields_that_move.py` |

### Literature

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 18, the displacement current; Lecture 22, Maxwell's equations; Lecture 28,
  the Poynting vector.
- MIT 8.03 Fall 2004 (W. Lewin): Lecture 13, electromagnetic waves; Lecture 14, accelerated charges, the Poynting
  vector, Rayleigh scattering.
- R. P. Feynman, *The Feynman Lectures on Physics*, Vol. II, ch. 18 (§18-4, a travelling field), 21, 26 and 27.
- J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 6, 9 and 14.
- A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), ch. 2 to 4 and 7; K.

  S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966).
- J. C. Maxwell, *Phil. Trans. R.

  Soc.* 155, 459 (1865); O. Heaviside, *Phil. Mag.* 27, 324 (1889); J. Larmor, *Phil. Mag.* 44, 503 (1897); A.

  Liénard (1898); E. Wiechert (1900).
- The register of data, D11c.1 to D11c.12, with what the check verified: `docs/project/plans/archive/tier11c.md`.
