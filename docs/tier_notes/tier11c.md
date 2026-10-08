# Tier 11c: fields that move

## When does the far sheet feel it?

A flat sheet of current, 1 A along y for each metre of its width, is switched on at t = 0. A second sheet stands
1 m away. Every force the engine has computed so far acts at once: Newton's pull from where the Sun is now (A5.1),
Coulomb's push from where a charge is now. Asked when the far sheet first feels the switch, such an engine answers
"at the first step". Light needs 1 m / c = 3.33564 ns to cross the metre. This tier makes the engine give light's
answer.

## A speed from the bench

In 1856 Wilhelm Weber and Rudolf Kohlrausch discharged a Leyden jar through a galvanometer and compared the charge
measured by its push (the electrostatic unit) with the charge measured by its current's magnetic push (the
electrodynamic unit). The ratio of the two units is a speed. They found 310 740 km/s (D11b.5, D11c.4). In 1865 James
Clerk Maxwell set that number beside the speeds of light measured by Fizeau and Foucault and wrote that they agree so
exactly that light must be an electromagnetic disturbance (D11c.5).

| Measurement | Figure | Uncertainty stated | Maxwell's prediction | Verdict, from the run |
|---|---|---|---|---|
| Rømer, 1676 (D11c.1) | 22 min across the Earth's orbit | none | 2 au / c = 998.01 s = 16.634 min | undecided (+32%) |
| Fizeau, as Maxwell quoted it (D11c.5) | 314 858 km/s | none | 299 792.458 km/s | undecided (+5.0%) |
| Weber and Kohlrausch, 1856 (D11c.4) | 310 740 km/s, a ratio of units | none | 299 792.458 km/s | undecided (+3.65%) |
| Foucault, 1862 (D11c.3) | 298 million m/s, "la vitesse absolue de la lumière dans l'espace" (*C. R.* 55, p. 501) | corrections "ne devront pas s'élever au delà de 500 000 mètres", a maximum, σ = 500 000/√3 = 288.7 km/s | 299 792.458 km/s | disagrees: 6.21σ |
| Foucault, 1862, repeated (*C. R.* 55, p. 796) | 298 000 km/s "dans l'espace" | none | 299 792.458 km/s | undecided (−0.60%) |
| The speed received before Foucault (*C. R.* 55, p. 502) | 308 million m/s | none | 299 792.458 km/s | undecided (+2.74%) |
| Evenson et al., 1972 (D11c.7) | 299 792 456.2 ± 1.1 m/s | one standard deviation | 299 792 458 m/s | agrees: 1.64σ |

The verdicts are the evidence rows of [the sheets' preset](preset:SHEETS_IN_ONE_DIMENSION), read from
`simulation/datasets/light_speed.py` with the scene's c (`tests/test_tier11c_data.py`). The rows with no stated
uncertainty carry no verdict (`docs/DATA.md`): the sources print none, and their separate readings, from which a
scatter could be estimated, are still to be read (`docs/sources/TO_READ.md`). Fizeau's own figure, read from his note, is 70948 leagues of 25 to
the degree a second, a league the note does not define: it stays unconverted beside his apparatus
(`LIGHT_SPEED_APPARATUS`, no evidence), and his speed enters the table in Maxwell's conversion alone.

Foucault's figure was first entered from summaries as "298 000 km/s in air, accurate to about 500 km/s" and set
beside c / n. His pages say otherwise: the turning mirror measures "la vitesse absolue de la lumière dans l'espace"
(p. 501), and the figure is "la vitesse de la lumière dans l'espace" (p. 796), so it meets c itself. His 500 000 m/s
bounds the corrections the figure may undergo, a maximum, σ = a/√3; read as one standard deviation instead it would
stand 3.6σ off, in tension. Either way his figure lies low by 1792 km/s, more than he allowed. Since 1983 the metre is defined so that c is exactly 299 792 458 m/s, and Evenson's measurement, the
last before the definition, is the reason for the number. Slow light to 10 m/s and every row that can disagree does.

## The current that charge conservation demands

Ampère's law, curl B = μ₀ J, cannot be the whole law. The divergence of a curl is zero, so it demands div J = 0
everywhere and always: charge could never pile up anywhere, and a capacitor could never charge. Charge conservation
says ∂ρ/∂t + div J = 0, and Gauss's law says ρ = ε₀ div E. Together

    div (J + ε₀ ∂E/∂t) = div J + ∂ρ/∂t = 0,

so J + ε₀ ∂E/∂t is the combination whose divergence is always zero, and

    curl B = μ₀ J + μ₀ ε₀ ∂E/∂t

is the one form of Ampère's law consistent with both (A11.33). Between a capacitor's plates no charge flows, and the
term ε₀ ∂E/∂t, Maxwell's displacement current, carries the circuit's current across the gap: the loop integral of B
round the wire gives one answer whichever surface it bounds.

**What breaks without it.** Ampère's law alone fixes B by the currents at each instant: an equation with no time in
it. A changing E then makes no B, and no wave can form. The scene's `set_displacement_current(False)` makes this
world: the grids stop, and the only field left is the instantaneous one (A11.51).

## Two curls that make a wave

In empty space Faraday's law reads curl E = −∂B/∂t, and Ampère–Maxwell's reads curl B = μ₀ ε₀ ∂E/∂t. Take the curl of
the first, use curl curl E = grad div E − ∇²E with div E = 0, and put in the second:

    ∂²E/∂t² = (1 / μ₀ ε₀) ∇²E.

A wave, at the speed 1/√(μ₀ ε₀). With μ₀ = 1.25663706212(19) × 10⁻⁶ N/A² (CODATA 2018) and ε₀ = 1/(μ₀ c²) the speed is
c exactly, as the SI now defines ε₀ through it; in 1865 both constants were measured on a bench, and their speed came
out within 4% of light's.

**The Yee grid.** Kane Yee (1966) placed E on the edges of each cell and B on its faces, B half a step apart from E in
time (A11.35). On a line, E_y sits on the nodes and B_z half-way between them. Each step is two half-steps. With the
Courant number S = c dt / ds:

    c B  ←  c B − S curl E        (Faraday)
    E    ←  E + S curl (c B) − (dt / ε₀) J        (Ampère–Maxwell)

the curl taken across one cell. Holding c B in place of B gives both fields the same unit, volts per metre. The grid
holds a line, a plane or space with the same class: the stencil is the same curl on each, and the number of axes is
a choice, as a Vector's is. On a plane the grid holds one polarization: E in the plane with B across it, or E across
it with B in it (A11.42).

In lesson mode one half-step is pressed at a time ([Paint B, watch E](preset:PAINT_B_WATCH_E)). A bump of c B, 1 V/m
at its centre and 3 cm wide, is painted on a plane of 1 cm cells. Faraday's half-step changes nothing: E is zero, and
so is its curl. Ampère–Maxwell's half-step makes a ring of E round the bump, E_y = 0.0987749 V/m three cells from the
centre, where c B falls fastest. The next Faraday half-step lowers c B at the centre from 0.972604 to 0.921465 V/m
and raises it outside. Run, and the rings spread at c.

**Gauss's law is kept by the grid's geometry.** On the staggered grid each face's c B enters the divergence of E at a
node twice, with opposite signs, so the discrete divergence of the discrete curl is zero term by term. A field painted
as a curl, and stepped by curls, keeps div E at zero to rounding: 2.2 × 10⁻¹⁶ V/m inside the plane after 59 steps of
the lesson's scene. A bump of E along the grid's own axes would hold a divergence, a charge no one placed, and the
scene refuses to paint one (A11.50).

## The sheet, exactly

For a sheet of surface current K(t) Maxwell's equations give, on either side,

    E_y = −K(t − |x|/c) / (2 ε₀ c),    c B_z = ∓E_y,

the sheet's own current, delayed by the light's travel (Feynman, *Lectures* Vol. II, §18-4). At K = 1 A/m this is
−μ₀ c K / 2 = −188.365 V/m. On a line at S = 1 the grid's scheme is the discrete d'Alembert solution: every wave moves
exactly one cell a step, and each node holds the formula's value to rounding (A11.37). The sheet must be shared
equally by the two nodes beside it; a sheet on a node puts its whole kick into one of the grid's two interleaved
lattices, and the field alternates node by node about the formula's value.

In the preset ([A sheet's field reaches 1 m away at 3.33564 ns](preset:SHEETS_IN_ONE_DIMENSION)) the line has 1024 cells of 1/128 m, so that 1 m is 128 cells and 128 steps of dt = 26.0597 ps make
1 m / c exactly. At 3.3 ns, 126 steps, the far sheet reads zero. At 3.4 ns, 130 steps, it reads −188.365 V/m, ± 1.4 ×
10⁻⁷ V/m: the nearer of its two nodes, 127.5 cells from the sheet, turned on at step 128, at 3.33564 ns. The test
`test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it` checks every node of the line against the
formula.

## The grid's honest limits

**Stability.** A plane wave e^(i(k·x − ωt)) on the grid obeys

    sin(ω dt / 2) = S σ,    σ² = Σᵢ sin²(kᵢ ds / 2),

the scheme's exact relation, wave by wave (Taflove and Hagness, ch. 4). For every k to give a real ω, S σ must stay
at most 1, and σ² reaches d on the d-axis grid's shortest diagonal wave: S ≤ 1/√d (A11.36). The scene judges the
condition on the exact value of the float S, in integers, and refuses a step past it. The float S = n/m satisfies it
when n² d ≤ m², a comparison of whole numbers with no rounding in it, so every float at or below the limit is
accepted: 0.7071067811865475 on a plane, and 0.5773502691896257 in space, where the float nearest 1/√3 lies above the
limit and is refused. A Courant number worked out as a range, c dt / ds from measured values, is accepted when its
whole range lies at or below the limit; a range that reaches across the limit is refused, since the true S may be
past it.

[The Yee grid and its step](../guide/tier11c_yee_grid.html), a guide page, derives this relation and works the scheme in code. In [a pulse crosses the grid at c](preset:PULSE_CROSSES_THE_GRID) a pulse of E released on a ring of 200 cells splits into two halves of 0.5 V/m that pass a probe 0.5 m away at 1.66782 ns and 1.5 m round at 5.00346 ns, light's times; the grid's dispersion at S = 0.5 makes the second peak 27.4 ps late, at about 0.9945 c, and 1.4% low (estimates from the probe's readings).

**Dispersion, exactly.** The relation gives the grid's phase speed for each wave, and `dispersion.phase_error`
computes it as a proven range:

| Cells a wavelength | S | Along an axis | Along a diagonal |
|---|---|---|---|
| 10 | 0.5 | −1.241% | −0.415% |
| 20 | 0.5 | −0.309% | −0.103% |
| 40 | 0.5 | −0.077% | −0.026% |
| 20 | 1/√2 | −0.207% | exact |
| any | 1, on a line | exact | |

**What can be proven.** For a Gaussian pulse released from rest on a periodic grid, each of its waves reads
cos(ω n dt) of its first value at step n, where nature's reads cos(c|k| n dt). The field's error at every node is
then at most

    Σⱼ cⱼ min(2, n dt (c|kⱼ| − ωⱼ)) + 2 Σ (the waves beyond the grid's band) + (the pulse's images),

with cⱼ the pulse's wave sizes, known in closed form, and c|k| − ω bounded above through asin(x) ≥ x + x³/6
(`dispersion.pulse_error_bound`). On a line of 200 cells, a pulse 4 cells wide after 150 steps at S = 0.5 has its
largest error 0.0258 against a proven bound of 0.0587; on a plane of 32 × 32 cells the bound holds the same way
(A11.38). The pulse must start from rest: the grid's B lives half a step before E, and `start_at_rest` sets it to
S/2 times the curl of E, so that each wave is symmetric about t = 0.

**What cannot be proven, practically.** A source switched on, a conducting wall, an absorbing layer or matter couple
the waves at every boundary, and no mode-by-mode bound survives. There the truncation is an estimate by refinement:
a run at half the cell and half the step at the same S, the gap times 4/3 (Richardson's rule for a second-order
scheme), and a third run at a quarter to check that the observed order is near 2. A sheet's Gaussian pulse read 0.5 m
away shows the order 2.24 from runs of 40, 80 and 160 cells a metre (A11.38).

**Rounding.** The grid holds floats. Each half-step's rounding is at most γ₇ (1 + 4S) times the largest value it
reads, per value. The scheme then carries each error without growth beyond a fixed factor: the discrete energy
W = ½ (|Eⁿ|² + c Bⁿ⁻½ · c Bⁿ⁺½) is kept exactly in vacuum and between walls, and lies within (1 ∓ S√d) times the
plain energy, so an error's size grows at most by κ = √((1 + S√d)/(1 − S√d)) over any number of steps, and by
1 + 2S√d across a lone half-step. Multiplying inside the root by 1 + S√d gives κ = (1 + S√d)/√(1 − S²d), and
1 − S²d = (m² − n² d)/m² is a ratio of whole numbers, exact in sign: the engine bounds κ from it. Near the limit κ is
large: at S = 0.5 on a plane it is 2.41, and at 0.7071067811865475 it is 1.5 × 10⁸, so a step one float under the
limit carries a rounding bound sixty million times wider than one at S = 0.5; a grid's reading shows κ beside its
radius (`rounding_growth`), so a run near the limit shows how wide its range has become. On a line at S = 1, where
W no longer bounds every wave, the count of the d'Alembert solution takes over: a unit error spreads to values no
larger than itself, and a value gathers the errors of at most
2(2m + 3) places after m steps. One radius, summed over every half-step, holds every value (A11.39). μ₀'s three
standard uncertainties scale every field a source makes; a field made by sources alone carries them as a share of its
value (A11.33).

## A flash in Flatland

A plane's grid holds fields that are the same all along the third axis. Its flash is a flash along a whole line, and
the wave equation's answer to it in two dimensions is proportional to H(t − r/c)/√(t² − r²/c²): it switches on when
the front arrives and fades without ever ending. In three dimensions a flash leaves nothing behind its front:
Huygens's principle holds in odd numbers of axes ([A flash in Flatland leaves a wake](preset:FLASH_IN_FLATLAND)).
At 0.2 m from the flash the front passes at 0.667 ns; at 1.18 ns the field reads −0.00574503 V/m, a wake that falls
slowly.

## The field is the source's past

If the field's news travels at c, the field here and now depends on the source where it was when the news left: at
the retarded time t_r, the root of

    g(t_r) = c (t − t_r) − |x − r(t_r)| = 0.

For a source slower than light the root is unique: g falls strictly, its slope −c plus at most |v| < c. The engine
brackets the root by bisection and proves the bracket's two signs with ranges (A11.43). There Liénard (1898) and
Wiechert (1900) give the field:

    E = k q [ (n − β)(1 − β²)/(κ³ R²) + n × ((n − β) × β̇)/(κ³ R c) ],    B = n × E / c,

with n the unit vector from the retarded place, R the distance, β = v/c, β̇ = a/c and κ = 1 − n·β. The first term
falls as 1/R², Coulomb's field squashed by the motion. The second falls as 1/R and is proportional to the
acceleration: radiation.

The charge is a point, so its field has no value where R = 0: the first term grows as 1/R² without bound as the
reading nears the charge. R = c (t − t_r) vanishes exactly when the reading is at the charge's place at t, so the
engine checks that place first and refuses a reading there, or one whose range of R² reaches zero, citing A11.43.
Two charges at one place, 1 nC and 2 nC, give elsewhere the field of one 3 nC charge, each term of the sum defined.
The push between them is undefined: each sits where the other's field has no value. Two charges whose paths cross at
the origin at t = 0, one at 0.6 c along x and one at 0.8 c along y, have their forces refused at t = 0 and read a
nanosecond later, 0.30 m apart.

A charge at rest at the origin that starts moving at t = 0 sets a test charge 1 m away nothing new to feel until
1 m / c: the test `test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it` finds the field at 1 ns,
3.3 ns and just before 3.33564 ns equal, within its ranges, to the field of the charge still at rest. Half a
nanosecond later the kink has arrived. The instantaneous field, Coulomb's from the charge's present place, has moved
from the first step.

**Where a moving charge's field points.** For a charge in uniform motion the retarded field, written from the
charge's present place, is Heaviside's (1888):

    E = k q (1 − β²) R_p / (R_p³ (1 − β² sin² ψ)^(3/2)),

R_p from the present place and ψ its angle to the velocity. It points away from where the charge is now, though it
left the charge earlier: the retardation and the velocity's terms cancel the aberration exactly. At 0.9 c the field
at the side is γ = 2.294 times Coulomb's, and along the line 1 − β² = 0.19 times it.

## Radiation

The 1/R term carries energy away for good: the flux E²/(μ₀ c) through a sphere of area 4π R² is the same at every R.
Summed over directions it is Larmor's power (1897), P = q² a²/(6π ε₀ c³). For a dipole p₀ cos ωt,

    ⟨P⟩ = p₀² ω⁴/(12π ε₀ c³),    ⟨S⟩ = μ₀ p₀² ω⁴ sin² θ/(32 π² c R²),

strongest across the dipole and zero along it. A dipole of 1 nC m at 100 MHz radiates 17.329 W; broadside at 10 m its
flux is 20.685 mW/m². Two driven charges ±0.1 μC swinging ±5 mm at 100 MHz make that dipole, and the Poynting flux of
their Liénard–Wiechert fields, averaged over 16 moments of a period at 10 m, agrees with 20.685 mW/m² within 2%. The
ω⁴ is why the sky is blue: air's molecules, driven by sunlight, radiate (700/450)⁴ = 5.855 times more at 450 nm than
at 700 nm. In [a dipole radiates at 100 MHz](preset:DIPOLE_RADIATES) the push on a 1 nC watcher at 10 m broadside has amplitude 3.9431 nN, 0.12% below the far zone's 3.948 nN: the near field's share at ωR / c = 20.96, 3.9434 nN by the full dipole field.

On a plane the antenna is a line of current, and its wave falls as 1/√r ([A line antenna radiates at 100 MHz](preset:RADIO_ANTENNA_RADIATES)).
For 1 A at 100 MHz the field 2 m away is μ₀ ω I/4 times the Hankel function's size at k r = 4.1917, 76.67 V/m; the
grid's run reads an amplitude of 78.81 V/m over its last period, 2.8% high, an estimate's gap. Its parts, also
estimates: on a grid of 260 × 260 cells, whose edge sends nothing back to the probe by 40 ns, the same period reads
81.76 V/m, the wave 40 ns after an abrupt switch-on not yet steady; the absorbing edge 1.5 m beyond the probe, which
returns 0.76% of a pulse of the wave's width (an estimate on a plane), lowers it by 2.95 V/m, and a layer twice as
deep reads 78.34 V/m. With the electric loss alone the edge returned 32.71% and the probe read 73.2 V/m, 4.5% low.

Between conducting walls the same waves stand still. In [a cavity's standing wave at 2.447 GHz](preset:CAVITY_STANDING_WAVE) a sheet driven at the resonance of a 245 mm line makes four hot spots of E 61.25 mm apart, alternating in sign, with zero at the cold spots between and c B largest there, and c = 2 × 0.06125 m × 2.447285 GHz.

**Radiation reaction is left out, with its size.** An accelerated charge radiates energy its own field should take
from it. The engine does not take it (A11.46). The share lost per radian of a motion at angular frequency ω is τ₀ ω,
τ₀ = q²/(6π ε₀ m c³) = 6.2664 × 10⁻²⁴ s for an electron.

## The third law between moving charges

Two charges of 1 μC, driven at 0.5 c at right angles: q₂ at the origin moving along y, q₁ at (−1 m, 0) moving along x,
toward q₂. Their exact fields give the forces on them:

| | On q₁ | On q₂ |
|---|---|---|
| Electric | γ F₀ = 10.3779 mN along −x | (1 − β²) F₀ = 6.7407 mN along +x |
| Magnetic | β² γ F₀ = 2.5945 mN along −y | none: q₁'s B is zero on its own line of motion |

The sum, (−3.6373, −2.5945) mN, is surely not zero: the third law in its strong form fails. The drivers hold the
velocities, so the charges' momentum is fixed; the forces' sum flows out of the field, whose momentum ε₀ ∫ E × B dV
changes at +(3.6373, 2.5945) mN, and the total is kept.

The integral is worked over all space (`field_momentum.interaction_momentum_rate`). The product E₁ × B₂ is singular
as 1/r² at both charges, so a partition of unity, w₁ = r₂²/(r₁² + r₂²) and w₂ = 1 − w₁, gives each charge the part of
space near it, and about each the integral is taken in spherical coordinates with the pole toward the other charge.
There r² cancels the singularity, the kink at the other charge falls on the pole and on the edge of a radial panel,
and r = d s/(1 − s) maps all of space onto s in [0, 1], where a product falling as 1/r⁴ stays bounded. Both fields
move rigidly, so the cross term depends on the separation alone and its rate is a centred difference in time, the
nodes riding with the charges. Gauss and Legendre's rule with 16 radial nodes a panel and 24 by 24 on the sphere
gives (3.63729, 2.59450) mN; the coarser 12, 16, 16 differs by 0.0001 mN, which is the error estimated by refinement
(A11.38's way). With 24, 32, 32 the rate moves by about 0.00002 mN. The account in the preset
[THIRD_LAW_FAILS_AND_THE_FIELD_PAYS](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS) holds when the field's rate and the
forces' sum cancel within three times the estimate (A11.45); at 1 ns, the charges closer, the sum is (−4.10402,
−4.17158) mN and the field's rate (4.10404, 4.17160) mN. The drivers supply the sum from outside (A11.53). In the
instantaneous formulation the two pushes are Coulomb's from each present place, equal and opposite, and there is no
field momentum to pay: the strong third law is the instantaneous model's, and its failure is the price of a field
that travels. Which of these numbers are proven, and which estimated, is the next section's subject.

## The momentum enclosure

The reading carries two rates for the field's momentum, and they have different standing.

The first is proven. Take the force density on charges and currents, ρ E + J × B, and replace ρ and J by Maxwell's
equations: ρ = ε₀ div E and J = curl B/μ₀ − ε₀ ∂E/∂t. With Faraday's law and div B = 0 the result is

  ρ E + J × B = div T − ε₀ ∂(E × B)/∂t,

T being Maxwell's stress, T_ij = ε₀ (E_i E_j − δ_ij E²/2) + (B_i B_j − δ_ij B²/2)/μ₀ (Jackson, §6.7). Integrate over
a ball of radius R holding both charges. For two point charges in uniform motion the fields are Heaviside's, which
satisfy Maxwell's equations exactly; each charge's own field acts on nothing in this model (A11.46), so only the
cross terms count, and they give

  d/dt P_field(R) = ∮ T_cross · n dA − (F₁ + F₂).

Both fields fall as 1/r² in every direction, so the cross stress falls as 1/R⁴ and its flux through the sphere, at
most 4π R² times it, as 1/R². The cross term of the momentum density falls as 1/r⁴ too, so the momentum outside R is
at most of order 1/R and the whole-space integral converges. Near each charge the cross term grows only as 1/r²,
integrable in three dimensions. As R grows the flux vanishes, and

  d/dt P_field = −(F₁ + F₂)

exactly. The forces come from the retarded field with proven ranges (A11.43), so `field_rate_proven`, minus their
sum, is a proven range for the field's rate. With the drivers' share booked (A11.53), matter's momentum plus the
field's is conserved within the forces' range: at t = 0 the forces' sum is (−3.63727, −2.59448) mN with ranges of
at most 8 × 10⁻⁹ mN, and the field's rate lies in its negative.

The second rate is the quadrature's, `field_rate`. It computes ε₀ ∫ (E₁ × B₂ + E₂ × B₁) dV directly, without the
theorem, and is the independent check that the theorem's bookkeeping is the field's real momentum. Its error is
estimated by refinement and labelled so (`estimated` in the reading). A proof of its range is out of reach here,
for a reason that can be counted. The rate is a centred difference over ±h, with h the time in which each charge
moves a ten-thousandth of their distance, 6.67 × 10⁻¹³ s at c/2. The interaction momentum is 1.70 × 10⁻¹¹ N s, and
over 2h it changes by 5.9 × 10⁻¹⁵ N s, 3.5 parts in 10⁴ of itself. To prove the rate to its estimated 2 parts in
10⁵, each of the two integrals must be enclosed to about 8 parts in 10⁹. The integrand is singular at both
charges. Gauss and Legendre's error bound needs the integrand's size on an ellipse in the complex plane about each
interval (Trefethen, *Approximation Theory and Approximation Practice*, Theorem 19.3), and the complex continuation
of Heaviside's field has its own singularities near each charge, which no code in the engine bounds. Enclosing the
integral instead in boxes with ranges, the error of each box shrinks with its width; to 8 parts in 10⁹ with
first-order ranges takes of the order of (10⁸)³ = 10²⁴ boxes, beyond any run. Differentiating under the integral to
avoid the difference trades it for a gradient of a 1/r² field, a 1/r³ singularity whose integral converges only by
cancellation over angles, which an enclosure by boxes cannot see.

The grid does not rescue it either. The Yee grid keeps a discrete energy exactly, because its two curls are each
other's transposes (the section on energy below). Momentum's conservation comes from a different symmetry,
translation, by Noether's theorem, and the grid is symmetric only under shifts by whole cells: a charge on the grid
feels its own field (A11.47's self-force, measured and not bounded), so the sum of ε₀ E × B over the cells changes at
minus the forces' sum only up to that self-force. On the two-axis grid, moreover, the point charges are lines across
the plane (A11.42), whose fields fall as 1/r: the cross term falls as 1/r², and its integral over the plane, ∫ 2π r
dr/r², grows as the logarithm of the region's size, so two line charges have no finite interaction momentum per
metre to enclose.

So the proven statement is the theorem's, and the quadrature stays an estimate, its three-times-estimate agreement
with the theorem's range read in each run as `holds`: at t = 0 the quadrature's (3.63729, 2.59450) mN against the
proven (3.63727, 2.59448) mN, a gap of 2 × 10⁻⁵ mN, within three times its 10⁻⁴ mN estimate.

## Energy in empty space, kept on the grid

Poynting's theorem follows from the two curl laws: E · (Ampère–Maxwell) − B · (Faraday)/μ₀, with div(E × B) =
B · curl E − E · curl B, gives

  ∂u/∂t + div S = −J · E,  u = (ε₀/2)(E² + c² B²),  S = E × B/μ₀,

and the same steps with the force density ρ E + J × B give the field's momentum density g = ε₀ E × B = S/c² (Jackson,
§6.7). On the Yee grid the theorem holds exactly, for the staggered energy W = |Eⁿ|² + cB^(n−½) · cB^(n+½). Write the
Ampère–Maxwell half-step as E' = E + S C cB − k, with k = (dt/ε₀) J the current's kick, and Faraday's as cB'' = cB −
S Cᵀ E'. The two discrete curls are each other's transposes on a periodic grid and between walls, so

  W' − W = (E' − E) · (E' + E) + cB · (cB'' − cB⁻) = (S C cB − k) · (E' + E) − S cB · Cᵀ(E' + E) = −k · (E' + E),

the discrete dU/dt = −∫ J · E dV with U = (ε₀/2) ds^d W. The grid holds floats, so `EnergyAccount` keeps the sum with
a proven tolerance from the grid's rounding radius r (A11.39): W's error is at most r(2‖E‖ + r) plus the product of
r and the c B terms' norms, the work's at most 2 r Σ‖k‖, each with its own rounding. An absorbing edge drinks
energy and counts what it drank, the energy radiated out of the region, so the account closes there too (A11.44;
"The layer's reflection, measured"). In [RADIO_ANTENNA_RADIATES](preset:RADIO_ANTENNA_RADIATES) at 40 ns the driver
has given 4.57644 μJ for each metre of the wire, the plane holds 1.73320 μJ/m and the edge has drunk 2.84324 μJ/m; the
remainder is 5 × 10⁻²¹ J/m, within 3.2 × 10⁻¹¹ J/m. A current left out of the account, or a law switched off, shows at once: the first breaks it, the second
withdraws the claim.

## The layer's reflection, measured

An absorbing edge stands in for space that goes on. A wave that reaches it should leave, and whatever it sends back is
an error of the model, so the layer's reflection is measured and declared (A11.41).

**Why a lossy edge reflects.** A medium with an electric conductivity σ_e and a magnetic conductivity σ_m has, for a
wave e^(iωt), the constants ε₀ (1 + σ_e/(iωε₀)) and μ₀ (1 + σ_m/(iωμ₀)), and the impedance

  η = √(μ₀ (1 + σ_m/(iωμ₀)) / (ε₀ (1 + σ_e/(iωε₀)))).

With σ_m/μ₀ = σ_e/ε₀ the two brackets are equal and η = η₀ = √(μ₀/ε₀) at every frequency: a wave arriving square on
meets no change of impedance and does not reflect, and inside it decays as e^(−σ_e x/(ε₀ c)) (J.-P. Berenger, *J.
Comput. Phys.* 114, 185 (1994); Taflove and Hagness, ch. 7). With σ_m = 0, the layer Tier 11c first built, η falls
toward zero as ω falls, since σ_e/(ωε₀) grows: the slow part of a wave meets a short circuit and comes back whole,
with its sign turned. A Gaussian pulse has a slow part (the integral of its E is not zero), so the electric loss alone
returned a third of it.

**On the grid.** The damping α = loss (depth/layer)³ enters each half-step in its trapezoidal form,
(F′ − F) + α (F′ + F) = ΔF, ΔF the curl's addition, so F′ = ((1 − α)/(1 + α)) F + ΔF/(1 + α); α is σ dt/(2ε₀) on E
and σ_m dt/(2μ₀) on c B. The matched layer gives c B the same profile, read at c B's own places
(`YeeGrid._absorbing_layer`, `matched=True`, the default).

**The energy still only falls.** Write u for E, v for c B, Faraday's half-step as v′ = v − S C u and Ampère–Maxwell's
as u′ = u + S Cᵀ v, with the losses α on u and β on v. Take the E equation (u′ − u) + α(u′ + u) = S Cᵀ v against
u′ + u, and the next B equation (v″ − v) + β(v″ + v) = −S C u′ against v″ + v:

  |u′|² − |u|² + (u′ + u)·α(u′ + u) = S v·C(u′ + u),
  |v″|² − |v|² + (v″ + v)·β(v″ + v) = −S (v″ + v)·C u′.

Their sum is S (v·C u − v″·C u′) less the two loss terms. So H = |u|² + |v|² + S v·C u, read at the pair (Eⁿ,
c B^(n+½)), falls by (u′ + u)·α(u′ + u) + (v″ + v)·β(v″ + v) each step, whatever α ≥ 0 and β ≥ 0 are. Without loss,
with v = v₋ − S C u, H is the staggered energy W = |Eⁿ|² + c B^(n−½)·c B^(n+½) of the sections above. H lies within
(1 ∓ S√d) of the plain energy, as W does, so the rounding's carrying factor κ of A11.39 holds in the matched layer.

**The account closes on both sides.** The layer counts what it takes, α (F′ + F)² at each of its places and
half-steps (`yee.Absorbed`). Poynting's account then reads W − W₀ + work + drunk = 0 in exact arithmetic, and the floats
hold it within a bound from the rounding radius r: each F′ + F is within 2r + u|F′ + F| of its exact value, so the
count is within 4r Σ α|F′ + F| + 8r² Σ α plus its own rounding (A11.44). Before, the account held in a layer whenever
its remainder lay below the bound, a one-sided test that the drink, inferred from the remainder, always passed.

**The measurement.** `layer_reflection.measure_reflection` releases a Gaussian pulse from rest at the middle of a test
grid whose axes all end in the layer, and the same pulse on a reference grid with vacuum in place of the layer and
conducting walls M cells beyond it. Both grids step the same equations at the same places, so their difference is the
field the layer adds, zero in the interior until something has come back. A value reaches at most one cell further
along each axis a whole step, and the walls lie far enough out, 2 (layer + M) cells beyond the painted pulse and back,
that they reach no interior place within the run. The energy flowing back is read through the interior's faces. Write
the interior's share of H for the difference field; the two half-step equations hold at each interior place, which is
free of loss, and the terms of interior places cancel in pairs, leaving

  ΔH_interior = S Σ C_ji v″_j (u′_i + u″_i) (+1 where E_i is inside, −1 where c B_j is),

summed over the pairs the curl joins across a face. The reading sums each face's inflow over the steps where it flows
in, over the pulse's energy at the start. On a line the interior is 4 layer + 16 width cells wide, so nothing that has
come back can cross it and leave before the run ends, and the reading is the whole return. On a plane a face may see
returned energy enter and leave in one step and counts the net; the reading is an estimate, and the interior's width
shows its spread. Each value of the difference is within the two grids' rounding radii, carried through every product
to a range on the share. The face sum matches the interior's change of H step by step to 7 × 10⁻¹⁷ of the pulse's
energy.

| Layer (12 cells, loss 0.5, S = 0.5) | Pulse | Electric loss alone | Matched |
|---|---|---|---|
| a line | 4 cells | 35.32% | 2.213 × 10⁻¹⁰ |
| a line | 7.952 cells | 56.08% | 2.48 × 10⁻¹⁰ |
| a plane, E across | 3 cells | 6.70% | 0.3385% (0.30% to 0.34% as the interior grows from 24 to 72 cells) |
| a plane, E in it | 3 cells | 1.265% | 0.0518% |
| a plane, E across | 8 cells | 32.90% | 0.7640% |
| a plane, E across | 7.952 cells, the antenna's | 32.71% | 0.7599% |

The ranges from rounding are 10⁻⁸ of the share or narrower. The rows on a plane are estimates: the method counts a
face's net inflow, and the 3-cell row moves by a tenth as the interior grows. On a plane the matched layer still reflects a little: its
loss is the same along every axis, so a wave entering at an angle refracts at its face, and only Berenger's split
fields, or the stretched coordinates of the convolutional layer (J. A. Roden and S. D. Gedney, *Microw. Opt. Technol.
Lett.* 27, 334 (2000)), remove that. For neither is a discrete energy known to fall step by step, which the rounding's
proof needs, and the matched layer meets the target of 1% for every preset's pulse, on a plane an estimate; a reading above 1% is shown failing
(`readings.layer_reflection`, `run_preset.py --layer`).

The book's `inte.layer_return` read the same quantity for the electric loss alone: at steps 550 to 750 its layers hold
under 3 × 10⁻⁵ of the energy at the start, so the interior's share, 35.20% by the plain sum of squares, is the
reflection; by the energy the scheme keeps it is 35.32%, the measurement's figure.

## A closed box

Poynting's account on its own holds the field to the work its currents take, and a current given in advance takes
what it is given. To test that energy is kept between matter and field, each must be computed apart: the matter's
from its own velocity, the field's from E and B, with nothing inferred from the other. A closed box does it.

A sheet of charge carriers, charge q and mass μ per square metre, sits on one node of a line's grid between two
perfectly conducting walls (on a plane's grid, a line of carriers across the plane). The carriers move along their
own sheet, so their charge stays where it is and Gauss's law is kept, and a neutral lattice at rest holds the
opposite charge. Their current kicks E by k = (dt/ε₀) J, and the field at the node pushes them: μ dv/dt = q E. The
field there is the sheet's own as well as the walls' echoes. A sheet's own field is finite, (η₀ σ/2) v at the sheet,
and it is the sheet's radiation reaction, which a point charge's infinite self-field forces A11.46 to leave out.

Newton's law and Ampère–Maxwell's half-step are solved together at the step's midpoint:

  v^(n+1) = v^n + (q dt/μ)(Eⁿ + E^(n+1))/2,  E^(n+1) = E* − b v̄,  v̄ = (vⁿ + v^(n+1))/2,

with E* the field after the curl's share and b = q dt/(ε₀ dsᵈ). The two equations are linear in v̄, so v̄ = (vⁿ +
a(Eⁿ + E*)/2)/(1 + a b/2) with a = q dt/(2μ). Then the carriers' energy changes by μ(v^(n+1) − vⁿ) v̄ = q dt v̄ Ē,
Ē the mean of Eⁿ and E^(n+1) at the node, and the grid's staggered energy by −(ε₀/2) dsᵈ k (Eⁿ + E^(n+1)) = −q dt v̄
Ē. The sum is kept exactly in exact arithmetic. This is the energy-conserving push of Markidis and Lapenta (*J.
Comput. Phys.* 230, 7037, 2011). The explicit push, which takes the kick from vⁿ and moves v by E^(n+1), keeps no such
sum.

The velocity is held as an exact fraction, and each step rounds twice: the kick to a float, by η, and the grid's
subtraction E* − k, by ρ, each at most half an ulp of its result. Then v̄ − vⁿ − a Ē = η(1/b + a/2) − a ρ/2, and the
carriers' energy change departs from the field's loss by 2μ v̄ times that, bounded from the floats' sizes before the
step's outcome is known. With the grid's own proven rounding bound (A11.39, A11.44) it gives the sum's proven
range. `cavity.ChargedSheetInCavity` keeps the box; its reading gives each energy now and at the start, the sum's
change and its bound.

Two hundred trillion electrons per square metre, 2 × 10¹⁴ m⁻² with e exact and m_e = 9.1093837015(28) × 10⁻³¹ kg
(CODATA 2018), start at 10⁶ m/s between walls 0.297 m apart, on a grid of 38 cells of 2⁻⁷ m at S = 1/2. Their
radiation reaction alone would slow them by a factor e in 2μ/(η₀ q²) = 0.94 ns, near light's 0.99 ns across the box,
so the wave they send reaches the walls and returns while they still move. In 1200 steps, 15.6 ns, they give up to
84% of their 9.11 × 10⁻⁵ J/m² to the field and take it back. The sum changes by −7.6 × 10⁻¹⁹ J/m², within its proven
bound of 8.8 × 10⁻¹³ J/m², all but 1.8 × 10⁻¹⁷ of it the grid's rounding. The explicit push moves the sum by 7.3 ×
10⁻⁷ J/m² in 300 steps, seven powers of ten past its bound: the check sees a coupling that does not keep energy.
The carriers obey Newton's law, so their energy is μ v²/2; at 10⁶ m/s the relativistic (γ − 1) μ c² differs from it
by 3β²/4, 8 × 10⁻⁶ of itself. The field's energy in joules carries ε₀'s measured share as its range; the sum is the
model's, with ε₀ at its midpoint in the field and in the push alike.

## Every force, looked back on

Every interaction before this tier acts at once. Each is the limit of a deeper law whose influence travels, and each
stays in the engine as that limit, its error set by one ratio: the time a signal takes to cross the scene over the
time in which the sources change.

**Contact, at the speed of sound.** Tier 7's impulse moves every point of a rigid body at once. A real body carries
the push as a compression wave, and Tier 9's chain of masses and springs is the engine's model of it: pushed at one
end with a velocity jump Δv, the far end waits L/c_s for the news, so the two models' places differ by at most
Δv L/c_s. For Tier 9's chain, 5 m long at c_s = 5 m/s, given 0.1 m/s, that is 0.1 m; for a 25 mm steel ball given
1 m/s, with c_s about 5900 m/s (D11c.10, unverified in a primary table), it is 4.24 μm. Tier 9's readings already
give each body with a material its crossing time and this band (A7.21).

**The electromagnetic force, by retarded fields.** For a charge in uniform motion Heaviside's field lies between
1 − β² and γ times Coulomb's, so Coulomb's field from the present place errs by at most β²/(1 − β²) of itself: a third
at 0.5 c, a hundredth at 0.1 c (A11.48). With acceleration the error grows past any such bound beyond about λ/2π,
where radiation rules.

**Gravity, at the speed of light.** Laplace (1805) asked what a pull of finite speed c_g would do to an orbit
(D11c.8). A pull toward the source's retarded place pulls each star of a binary toward where the other was, a little
behind it in their turning: the pull gains a part along the motion, and the orbit spreads by about 4π v/c_g of its
size each turn, for two equal masses each moving at v.

The spread, derived. Take masses m₁ and m₂, M = m₁ + m₂, on a circle of separation r with relative speed V, so that
V² = G M/r, and let the pull travel at c_g in the frame of their centre of mass, where they move at m₂V/M and m₁V/M.
While the news crosses r, in r/c_g, m₂ moves on by m₁V r/(M c_g) across the line, so the pull on m₁, of size
F = G m₁m₂/r², turns by m₁V/(M c_g) and gains a part F m₁V/(M c_g) along m₁'s motion. Its power on m₁ is that part
times m₁'s speed m₂V/M, and the power on m₂ is the same, so the orbit's energy E = −G m₁m₂/(2r) grows at
dE/dt = 2 F m₁m₂V²/(M² c_g). With dE/dt = (G m₁m₂/(2r²)) dr/dt this is dr/dt = 4 m₁m₂V²/(M² c_g), and over one
period 2π r/V the separation grows by

  Δr/r = 8π m₁m₂ V/(M² c_g),

first order in V/c_g, an estimate. For equal masses, each at v = V/2, it is 4π v/c_g, 12.6% at c_g = 100 v, which the
run below confirms. For a light body round a heavy one it is 2 m₁/M of 4π V/c_g, since the heavy one barely moves:
6 × 10⁻⁶ of it for the Earth and the Sun. `readings.propagation` prints this estimate for any two gravitating bodies.

Laplace's own model was another. He took gravitation to be the impulse of a fluid streaming toward the attracting
body at c_g; seen from a body moving through it at v, the stream is aberrated, as starlight is, and its impulse gains
a part against the motion, of size F v/c_g. The same balance for a light body gives dr/dt = −2v²/c_g, a shrinking by
4π v/c_g a turn: the same size as the retarded pull's and the opposite sign. On the Moon it would show as a secular
equation, and Laplace found (*Traité de mécanique céleste* IV, Livre X, no. 22, pp. 325-326) that it would make up
the Moon's whole observed secular equation at c_g of about 7 × 10⁶ c, so that c_g is at least that; since he had
traced that equation almost wholly to the change in the Earth's eccentricity, he wrote that c_g is at least 10⁸ c,
and that geometers may take it to be infinite.

Two equal masses on a circular orbit, pulled at c_g = 100 v, a what if (`propagation.delayed_binary`, A11.51):

| Pull | Separation after one orbit, from 1 | With half the step |
|---|---|---|
| Newton's, toward the present place | 1.000000000000 | 1.000000000000 |
| toward the retarded place | 1.130198 | 1.130197 |
| toward the retarded place carried on by the retarded velocity | 1.0000169 | 1.0000168 |

The retarded pull spreads the binary by 13.0% in one orbit, the first order's 12.6% compounding as the orbit
widens. The pull carried forward by the source's velocity, the analog of Heaviside's field, keeps the orbit circular
to first and to second order; its drift is of third order in v/c_g. Put the source at angle 0 on its circle of
radius R, turning at ω, and let the pull have left it a time τ ago, when it stood at angle −φ, φ = ω τ. Its place
then, carried on by its velocity then for τ, is R (cos φ + φ sin φ, φ cos φ − sin φ), and its place now is (R, 0).
The difference has a part R (cos φ + φ sin φ − 1) = R φ²/2 + … along the radius, which points along the line
between the two masses and does no work on the orbit, and a part R (φ cos φ − sin φ) = −R φ³/3 + … across it: the
carried-forward place lags the true one by R φ³/3. The retarded pull's lag is R φ, and the spread it makes, 4π
v/c_g an orbit, grows with the lag, so the carried-forward drift is 4π (v/c_g) (φ²/3) an orbit. For two equal
masses one apart, R = 1/2, ω = 2v and τ = 1/c_g to leading order, so φ = 2v/c_g and the drift is

  Δr/r = (16π/3)(v/c_g)³,

an estimate from the leading terms, 1.676 × 10⁻⁵ at c_g = 100 v. The runs agree. At 4000 and 8000 steps an orbit
the drift is 1.3342 and 1.3335 × 10⁻⁴ at c_g = 50 v, 1.6784 and 1.6745 × 10⁻⁵ at 100 v, and 2.1192 and 2.1002 ×
10⁻⁶ at 200 v: halving the step moves it by at most 0.9%, and each doubling of c_g divides it by 7.96 and 7.97, the 8 of a
third order. Times (c_g/v)³ the finer runs give 16.67, 16.75 and 16.80, beside 16π/3 = 16.76. Nature's orbits are stable over billions of
years, and the arrival of GW170817's gravitational waves 1.74 ± 0.05 s before its gamma rays, after 1.3 × 10⁸ years
of travel, puts the speed of gravity within a few parts in 10¹⁵ of c (D11c.9). General relativity, out of the
engine's scope, carries the cancellation one order further; Tier 5's instantaneous pull is its first approximation,
its error of relative size (v/c)², 9.87 × 10⁻⁹ for the Earth's orbit, an estimate.

### The table in every scene

`readings.propagation(scene)` puts the look-back beside every scene (A11.52). For each interaction computed at once,
gravitation between bodies (A5.1) and Coulomb's push between charged bodies (A11.8), it reads the crossing ratio
X = (ℓ/c)/T: ℓ the bodies' largest separation and T the least |rᵢⱼ|/|vᵢ − vⱼ| over their pairs, the time in which the
configuration changes. For one pair X is v_rel/c. A planet held still and a uniform field change nothing, and read
zero. Past the scene's model tolerance, 10⁻³ unless the scene sets another, the row is flagged with its assumption.
Beside each, its own measure: for charges the proven bound β²/(1 − β²) on Coulomb's field (A11.48), for gravitation
the post-Newtonian sizes (v/c)² and G M/(r c²), labelled estimates. The two suns of
[BINARY_STARS](preset:BINARY_STARS), each of 1.989 × 10³⁰ kg, 1 AU apart and each moving at 21 064 m/s, read X =
1.41 × 10⁻⁴, their relative speed over c; (v/c)² = 4.94 × 10⁻⁹, each sun's speed; and G M/(r c²) = 1.97 × 10⁻⁸, M
the two suns' mass together; two
charges 1 m apart, one moving at 0.1 c, read X = 0.1 and are flagged: Coulomb's instantaneous push is outside its
domain there, and the retarded formulation holds them.

### The look-back, run

Three presets run the three limits beside the models that act at once. [A push down a long rod takes
time](preset:PUSH_A_LONG_ROD) strikes a chain of fifty masses over 5 m at c_s = 5 m/s beside a rigid rod of the same
mass; `readings.propagation` reads the chain's crossing ratio and its bound Δv L/c_s on the far ends, and flags the
rigid rod's assumption A7.21 (the notes above use a Δv of 0.1 m/s for their 0.1 m; the preset's centre of mass moves at
0.001 m/s, so its bound is 0.001 m, the same ratio). [Gravitation as news at light's speed](preset:GRAVITY_AT_LIGHT_SPEED)
reads the binary's crossing ratio, the retarded pull's 4π v/c, and sets Newton's pull, a pull to the retarded place
and general relativity's waves beside Laplace's bound of 7 × 10⁶ c, read in his *Traité*, and GW170817's limit,
read in its paper (`simulation/datasets/gravity_speed.py`); the retarded pull meets Laplace's bound by analogy, his
model being the fluid's. [The far charge hears
late](preset:RETARDED_NEWS) reads the electromagnetic force between driven charges in the retarded formulation: nothing
before 1 m/c = 3.33564 ns, then the pulse of the start's acceleration. The grid's fields are drawn in the sandbox as
E and c B layers, a colour map and arrows on the plane (the Fields page and the Show menu's "Fields"), as
[PAINT_B_WATCH_E](preset:PAINT_B_WATCH_E) plays: the share of the field held as E and as B trades as the rings spread.

## Without Maxwell's current

The displacement current is the term that makes influence travel, and a scene may remove it: `scene.bend("A11.33",
"no displacement current")` (A0.43). Ampère's law then fixes B by the currents at each instant, only the instantaneous
formulation holds, and a retarded or grid field is refused with the bend named. In
[WITHOUT_DISPLACEMENT_CURRENT](preset:WITHOUT_DISPLACEMENT_CURRENT) a charge 1 m from a watcher starts to move at
t = 0, speeding up to 0.1 c within 1 ns. At 1 ns the watcher is pushed −134.675 pN along y, 2.33564 ns before light
could have told it; in our universe its push has no y part until the news arrives at 3.33564 ns, and at 3.4 ns it is
−3.05632 nN, the start's radiation arriving ahead of the near field's slow change. The bend can also switch Faraday's
law off, or both laws; each withdraws the energy law, since Poynting's theorem needs both curls.

## What light at 10 m/s would do

([What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE).) Keep μ₀ as measured and make ε₀ = 1/(μ₀ c²) with
c = 10 m/s. A sheet switched on at t = 0 reaches a charge 5 m away at 0.5 s, and its field there is −μ₀ c K/2 =
−6.2832 × 10⁻⁶ V/m for 1 A/m: the run reads −6.22774 × 10⁻⁶ V/m at 1 s, settling behind a front smeared by S = 0.5.
In our universe a metre takes light 3.3 ns, far below any time a hand measures; that is why Coulomb's and Ampère's
laws passed for instantaneous for a century.

## Reference

### Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A11.33 | Maxwell's equations with the displacement current; a current's kick (dt/ε₀) J, μ₀ measured; bendable (A0.43) | `YeeGrid.half_step`, `current_kicks`, `FieldSpace.set_laws` |
| A11.34 | Electromagnetic influence travels at c; A5.1 is gravitation's alone | `retarded._g`, `YeeGrid.__init__` |
| A11.35 | E and B on staggered places and times, stepped by alternating half-steps | `YeeGrid.half_step` |
| A11.36 | The Courant condition S ≤ 1/√d, judged exactly | `YeeGrid.__init__` |
| A11.37 | A line at S = 1 is exact on its nodes | `GridRounding.radius` |
| A11.38 | What the dispersion relation proves; refinement elsewhere | `dispersion`, `refinement` |
| A11.39 | The grid's rounding, bounded through its energy | `GridRounding` |
| A11.41 | Boundaries: periodic, conducting or absorbing, the layer matched and its reflection measured | `YeeGrid.live`, `_absorbing_layer`, `layer_reflection.within_target` |
| A11.42 | A flat grid holds one polarization | `YeeGrid.__init__` |
| A11.43 | The retarded time, unique below c, bracketed and proven; a point charge's field undefined at its own place | `retarded.retarded_time`, `retarded._apart` |
| A11.44 | The field's energy and momentum; Poynting's theorem kept on the grid within a proven bound | `field_momentum.EnergyAccount` |
| A11.45 | Momentum promised counting the field's: its rate pays the forces' sum | `FieldSpace.momentum_account` |
| A11.46 | No radiation reaction; its share τ₀ ω shown | `radiation.radiation_reaction_fraction` |
| A11.48 | The instantaneous field as a limit | `retarded.coulomb_field` |
| A11.49 to A11.51 | The scene's formulation, painting that keeps Gauss's law, the what ifs flagged | `simulation/fields_that_move.py` |
| A11.52 | Every interaction acting at once declares its crossing ratio | `simulation.propagation` |
| A11.53 | A driven charge's driver is outside, its push booked | `FieldSpace.forces` |

A11.40 and A11.47 (current deposited to keep Gauss's law, and free charges on the grid) belong to the work still open.

### Left out, and departures from the plan

- One `YeeGrid` class for one, two and three axes, where the plan named `YeeLine` and `YeePlane`: the stencil is the
  same curl on each, and two classes would repeat it.
- The trigger is posed in this tier's words, written while Tiers 11a and 11b were not yet on main; 11b's ring, on main since, is not yet switched to the grid.
- The absorbing layer is matched, electric and magnetic loss alike, where the plan named the convolutional layer:
  that layer reflects less at an angle, but no discrete energy of it is known to fall step by step, and the rounding's
  proof rests on that fall. Its reflection, 0.76% for the antenna's wave, is measured with a pulse, on a plane an estimate; in space it is
  measured on a plane, an estimate again.
- The field momentum's integral is estimated by refinement where the plan asked for an enclosure with ranges, for
  the reasons counted in "The momentum enclosure"; the field's rate is proven by the momentum theorem instead; the
  look-back's presets (Laplace's three binaries, a push down a rod), Hertz's standing waves, Rømer's Io and Fizeau's
  wheel as presets, free charges on the grid, and the sandbox's field layers are the next commits.
- The momentum account is kept for charges in uniform motion: an accelerated charge's field does not move rigidly,
  and its radiation carries momentum away, a flux through a far sphere still to be counted.

### Re-openings this tier made

Each is its own commit, and each is logged in the notes of the tier it re-opens.

- Tier 3, A3.5: the energy account includes the field's and what it radiated, checked in a closed box where each share
  is computed apart (`tier3.md`, re-opening 1; "A closed box" above).
- Tier 4, A4.3: an isolated system's momentum includes its field's (`tier4.md`, re-opening 3).
- Tier 4, A4.5: an instant collision is the limit of a push at the speed of sound (`tier4.md`, re-opening 4).
- Tier 5, A5.1: instantaneous action is gravitation's assumption (`tier5.md`, re-opening 11).
- Tier 7, A7.5: a rigid contact is the limit of a chain, its band counting the spin (`tier7.md`, re-opening 3).
- Tier 11a, A11.8: the instantaneous field's error, bounded (`tier11a.md`, re-opening 1).
- Tier 11b, A11.26: the quasi-static field's error, bounded. Tier 11b's lesson, `tier11b.md`, is on `wip/tier11b`
  and not yet on main, so its entry stands here, to be moved there when it merges:

  **The quasi-static field's error, bounded by 11c (2026-10-07; its bound corrected the same day).** A11.26 read the
  ratio ε = ℓ/(c T) and flagged it past a tolerance, without saying how large an error a given ε makes. For a source
  moving uniformly across the scene, T = ℓ/|v|, so ε = |v|/c = β exactly, and the exact field is the source's rest
  field carried by Lorentz's transformation (`retarded.boosted_floats`, A11.48). The first statement of this
  re-opening gave one bound, β²/(1 − β²), for every source; that bound is proven for a point charge alone. The magnet
  that 11b drops through its ring is a point dipole, and on its axis, moving along its moment, its present field errs
  by exactly 1 − γ⁻³, near 1.5 β²: at β = 0.1 that is 0.014962, above the charge's 0.010101. The bound is now the
  source's own, each proven in Tier 11a's re-opening: β²/(1 − β²) for a point charge, (γ − 1)(1 + 6γ), near 3.5 β²,
  for a point magnet at every place, and 1 − γ⁻³ for a ring's field on its axis while it moves along it. For a ring
  off its axis the error is estimated, of order ε²: four places of a 5 cm ring at c/10 give at most 1.10 β². For a
  source that changes in place, T = 1/ω, the retarded dipole field expanded in r/c has no term of first order:
  p(t − r/c)/r³ + ṗ(t − r/c)/(c r²) = p(t)/r³ − p̈(t)/(2 c² r) + …, the two first-order terms cancelling. The error's
  leading term is therefore ε² there as well, estimated. The plan's table called the bound's leading term "its ratio
  ℓ/(c T)"; it is the ratio's square, times a factor set by the source.

  `quasi_static.field_error(ε, source)` returns the size with `proven` beside it, True for the three proven kinds and
  False for a ring off its axis and a changing source, so a reader of the result sees which it is. The check on
  A11.26's line refuses a ratio not surely below 1, where light is slower than the source's change and no
  quasi-static limit exists, and refuses a source of no named kind, for which no bound is proven. A magnet dropped
  0.1 m in the Earth's pull passes a ring at 1.40047 m/s: ε = 4.6715 × 10⁻⁹, and B's error is at most 7.64 × 10⁻¹⁷,
  proven (`tests/test_tier11b_brakes_and_machines.py`).

  Each bound is on B. The magnet's E needs a word of its own. Its exact E is −v × B, while 11b's carried magnet has E
  = (v · ∇)A = −v × B₀ + ∇(v · A). The extra gradient is minus the field of the electric dipole p = v × m/c² that a moving
  magnet carries, which 11b leaves out: v · A is exactly that dipole's potential, since (μ₀/4π)(v × m) · r/r³ = p ·
  r/(4π ε₀ r³). At a place this share is as large as E itself: for a 1 A m² magnet at 1 m/s it is of E's size at two
  places tested. Its curl is zero, so its work round every closed loop is zero, and every EMF, ring current and push
  in 11b is unchanged: round a 5 cm ring its work vanishes to a part in 10¹². Ref: Jackson, *Classical
  Electrodynamics*, 3rd ed., §9.2 (the near zone's expansion) and §11.10 (the fields' transformation); Feynman,
  *Lectures* Vol. II, §21-4 and §26-3.

### Re-openings

Tier 11c is closed. Each change made to it since is logged here.

1. **Foucault's speed in space, and the speeds apart from the apparatus (2026-10-07, for Tier 11d's data).** `LIGHT_SPEED` now holds the speeds read from Fizeau's and Foucault's pages in
   place of the summaries' figures, and speeds alone; the apparatus is `LIGHT_SPEED_APPARATUS`. Foucault 1862 is a speed
   in space and meets c (6.21σ, was 6.04σ against c / n); the sheets' preset lost its c / n branch, which no row used.
   Made in the merge of main into the Tier 11d data branch (cc9a9d1), where the two datasets met.

2. The largest float under the Courant limit (2026-10-07). `YeeGrid((10, 10), 0.01, 0.7071067811865475)` stopped
   with a math domain error. The check of A11.36 accepted the float, which lies below 1/√2 by the exact comparison
   n² d ≤ m², but `GridRounding` then formed 1 − S√d in floats from S√d rounded up, 1.0000000000000002, and took the
   root of a negative number. κ is now (1 + S√d)/√(1 − S²d), its divisor from the exact gap (m² − n² d)/m²
   (`grid_rounding.courant_bounds`), positive for every float below the limit. The check itself moved to
   `yee.checked_courant`, which also takes S as a range: wholly at or below the limit it is accepted, wholly above it
   or straddling it refused, with the reason (A11.36, A11.39). `yee.courant_limit(d)` returned 1/√d rounded to
   nearest, and in space that float, 0.5773502691896258, lies above 1/√3 and the grid refused it; it now returns the
   largest float the check accepts, judged the same exact way: 1.0, 0.7071067811865475 and 0.5773502691896257. κ is
   bounded upward through both of its roundings, and a grid's reading shows it (`rounding_growth`).
3. Two charges at one place (2026-10-07). Two driven charges at one place stopped the force reading with an
   IndeterminateError from inside the square root: R² = 0, or a range of R² reaching below zero, met
   `calculus.sqrt`. A point charge's field has no value at its own place, so the reading is now refused there by
   `retarded._apart` with a `SourcePlaceError` citing A11.43, checked first at the charge's present place, where
   R = c (t − t_r) vanishes, and again on the retarded R². `heaviside_field` and so `coulomb_field` refuse the same way.
   `FieldSpace.field_at` names the charge, and `FieldSpace.forces` names both: the push between two charges at one
   place is undefined. Away from them the readings superpose as before, the field of their sum.
4. The absorbing layer, matched and measured (2026-10-07). A11.41 said the layer's reflection was measured and
   declared, and no code measured it; the book's `inte.layer_return` found a third of a short pulse's energy coming
   back. The layer was a graded electric loss alone, whose impedance falls to a short circuit for a wave's slow part.
   c B now takes the same graded loss, matched (`YeeGrid(matched=True)`, `grading`), and
   `layer_reflection.measure_reflection` measures what returns: on a line 35.32% before and 2.213 × 10⁻¹⁰ after, on a
   plane for the antenna's wave 32.71% before and 0.7599% after, estimates. The energy H falls with both losses, so A11.39's proof
   stands; Poynting's account counts the layer's drink and closes on both sides, where it held before on one side only,
   and `run_preset.py` prints its verdict from that comparison. The Scene's `add_field_grid` takes `loss` and
   `matched_layer`; `readings.layer_reflection` reads each layer and shows one above 1% failing. The antenna's
   explainer is re-read: 78.81 V/m at 2 m, 2.8% high, and 4.57644 μJ/m given; a grid of 260 × 260 cells with no
   return by 40 ns reads 81.76 V/m, so the layer's return lowers the reading by 2.95 V/m (review, 2026-10-07).

### The triggers to leave

- **To 11d.** A plane wave at normal incidence on glass of refractive index 1.5 should reflect (n − 1)²/(n + 1)² = 4%
  of its energy. The grid holds vacuum alone: it has no permittivity to set.
- **To 13b.** A plane wave E_y = E₀ f(x − ct), carried to a frame moving at v along x by Galileo's rules, satisfies
  Faraday's law and fails Ampère–Maxwell's by (c² − (c − v)²) ∂B′/∂x′, 0.75 c² ∂B′/∂x′ at v = c/2.

### Concept to code

| Concept | Code |
|---|---|
| The Yee grid, its half-steps, sources, walls | `engine/tier11c_fields_that_move/yee.py` |
| The rounding radius | `engine/tier11c_fields_that_move/grid_rounding.py` |
| Exact dispersion and the pulse's proven bound | `engine/tier11c_fields_that_move/dispersion.py` |
| Refinement | `engine/tier11c_fields_that_move/refinement.py` |
| Retarded time, Liénard–Wiechert, Heaviside | `engine/tier11c_fields_that_move/retarded.py` |
| Larmor, the dipole, radiation reaction | `engine/tier11c_fields_that_move/radiation.py` |
| Crossing ratios, the rigid push's bound, Laplace's delayed pull | `engine/tier11c_fields_that_move/propagation.py` |
| Maxwell under Galileo | `engine/tier11c_fields_that_move/galilean.py` |
| The layer's reflection, measured | `engine/tier11c_fields_that_move/layer_reflection.py` |
| The scene's grids, sources, probes, what ifs | `simulation/fields_that_move.py` |

### Literature

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 18, the displacement current; Lecture 22, Maxwell's equations; Lecture 28,
  the Poynting vector.
- MIT 8.03 Fall 2004 (W. Lewin): Lecture 13, electromagnetic waves; Lecture 14, accelerated charges, the Poynting
  vector, Rayleigh scattering.
- R. P. Feynman, *The Feynman Lectures on Physics*, Vol. II, ch. 18 (§18-4, a travelling field), 21, 26 and 27.
- J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 6, 9 and 14.
- A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), ch. 2 to 4 and 7; K. S. Yee, *IEEE
  Trans. Antennas Propag.* 14, 302 (1966).
- J. C. Maxwell, *Phil. Trans. R. Soc.* 155, 459 (1865); O. Heaviside, *Phil. Mag.* 27, 324 (1889); J. Larmor, *Phil.
  Mag.* 44, 503 (1897); A. Liénard (1898); E. Wiechert (1900).
- The register of data, D11c.1 to D11c.12, with what was verified: `docs/plans/tier11c.md`.
