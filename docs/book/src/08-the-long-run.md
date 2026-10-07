# The long run

A satellite circles the Earth 765 km above the ground, at 7136.57 km from the Earth's centre and 7473.4 m/s, with a period of 6000 s. {{ref:ch:7}} derived the circle from Newton's law, and nothing in the law lets the satellite leave it. Step the same satellite every 60 s with the integrator of {{ref:ch:2}}, forward Euler, which moves the body with the velocity it had at the start of each step and then changes the velocity with the pull it felt there. After one period the satellite is 12 251 km from the Earth's centre, 5114 km farther out than it started. After three it has swung out to 15 806 km, and its energy, −27.93 GJ at the start, has risen to −18.20 GJ after the first turn, −15.57 GJ after the second and −13.31 GJ after the third. Nothing pushed it. The integrator added the energy, a little at every step, and each addition put the satellite where the next addition was larger ([Satellite under forward Euler](preset:SATELLITE_EULER)).

{{ref:ch:5}} met the same fault in a fall: a ball dropped from 490 m and stepped by forward Euler gains 48.02 J in 10 s. A fall ends at the ground. An orbit goes on, and the error that is a nuisance in a fall decides the outcome of an orbit. This chapter asks how a computer can follow an orbit for a long time, and how a simulation can say how far its answer may lie from the motion the law prescribes. It is built around a numerical failure and its repair. It derives why forward Euler gains energy in an orbit ({{ref:sec:spiral}}), introduces the two integrators the engine adds, symplectic Euler and velocity Verlet, and proves the property that keeps their energy from drifting ({{ref:sec:symplectic}}). It measures how each method's error falls as the step is halved ({{ref:sec:order}}), derives Richardson's estimate, which the engine uses to declare the error of an orbit it cannot check against a formula, and shows where that estimate holds and where it falls short ({{ref:sec:richardson}}). It ends on three bodies, which have no formula to check against at all ({{ref:sec:three}}). Interlude B takes up the theory of the error at length.

## An orbit that spirals out {#sec:spiral}

The integrator's fault can be computed in one step. Take a body on a circle of radius r about a mass M, at the place x with the velocity v, v perpendicular to x and of size v = √(G M / r). Forward Euler moves it to

x₁ = x + v h,  v₁ = v + a h,  {#eq:euler-step}

where h is the step and a = −G M x / r³ the pull at the start. Because v is perpendicular to x, the new distance from the centre satisfies

|x₁|² = r² + v² h² = r² (1 + ω² h²),  ω = v / r,  {#eq:euler-radius}

and because a is perpendicular to v, the new speed satisfies |v₁|² = v² + a² h² = v² (1 + ω² h²) as well. Both grow by the factor √(1 + ω² h²) at every step. The body ends each step farther out and faster than a body on a circle at that distance should be, and the energy per unit mass, ½ v² − G M / r, has risen by

ΔE = ½ v² ω² h² + G M (1/r − 1/|x₁|) ≈ ½ v² ω² h² + ½ (G M / r) ω² h² = ω² h² v²,  {#eq:euler-energy}

to first order in ω² h², since G M / r = v² on the circle. Each step adds 2 ω² h² of the kinetic energy ½ v², and the additions have one sign. For the satellite, ω h = 2π × 60 / 6000 = 0.0628, so the first step adds 0.79 % of the kinetic energy, 220 MJ for the satellite of 1000 kg, as the run confirms (−27.926 GJ to −27.706 GJ). The orbit at once stops being a circle, and the steps of the first turn add less each, 9.73 GJ in all. The orbit is then an ellipse that carries the satellite outward, the pull at the far end is weaker, and the growth compounds ({{ref:fig:spiral}}).

::: figure spiral
{{svg:ch08.spiral}}
The satellite's three turns stepped every 60 s from the same start by the three integrators the engine holds. Forward Euler's path spirals out to 15 806 km. Symplectic Euler's stays between 6926 and 7375 km, and velocity Verlet's between 7136.6 and 7150.7 km, close on the circle of 7136.57 km. The grey disc is the Earth, 6371 km.
:::

## Symplectic Euler and velocity Verlet {#sec:symplectic}

The repair is a change of order. *Symplectic Euler*{{define:symplectic Euler}} changes the velocity first and moves the body with the new velocity:

v₁ = v + a(x) h,  x₁ = x + v₁ h.  {#eq:symplectic-euler}

*Velocity Verlet*{{define:velocity Verlet}} moves the body with the start's velocity and half the start's acceleration, then changes the velocity with the average of the accelerations at the two ends:

x₁ = x + v h + ½ a(x) h²,  v₁ = v + ½ (a(x) + a(x₁)) h.  {#eq:verlet}

Under a constant acceleration Verlet's two lines are the exact motion, and a ball dropped from 490 m keeps its 4802 J to a radius of 6.4 × 10⁻¹¹ J ([Velocity Verlet keeps a fall's energy](preset:VERLET_ENERGY_KEPT)). Symplectic Euler runs ahead of the exact fall by ½ a h² each step, as forward Euler lags by the same amount, so after a time t its ball is ½ g t h below the true one ([Symplectic Euler's fall](preset:SYMPLECTIC_FALL)). In an orbit the difference between the methods is of another kind. Under symplectic Euler the satellite's energy swings within each turn, up to 0.40 % above its start, and returns at the end of each turn; under Verlet it swings by 3.9 × 10⁻⁶ ({{ref:fig:drift}}). Neither drifts. The property that prevents the drift can be proved.

::: figure drift
{{svg:ch08.energy_drift}}
The relative change of the satellite's energy over its three periods under each integrator, on a log scale, from the runs of {{ref:fig:spiral}}. Forward Euler's rises in the first steps and climbs every turn, to 52 % after three. Symplectic Euler's swings up to 4.0 × 10⁻³ within each turn and returns to the start's energy near each turn's end; Verlet's does the same at 3.9 × 10⁻⁶. The dips to the bottom of the scale are the moments the energy crosses its starting value.
:::

### Kicks and drifts

We split each step into two kinds of move on the state (x, v). A *kick* changes the velocity by the pull at the present place, v ← v + c h a(x), and leaves the place alone. A *drift* moves the place with the present velocity, x ← x + c h v, and leaves the velocity alone. Symplectic Euler is a kick of 1 followed by a drift of 1; Verlet is a kick of ½, a drift of 1 and a kick of ½ at the new place; forward Euler is a drift of 1 and a kick of 1 whose pull is taken at the place before the drift. That last clause is the whole difference between forward and symplectic Euler.

Consider one axis, with x and v as coordinates of a plane, the *phase plane*{{define:phase plane}}. A kick maps (x, v) to (x, v + c h a(x)). Its Jacobian matrix, the matrix of partial derivatives of the new coordinates with respect to the old,

[[1, 0], [c h a′(x), 1]],  {#eq:kick-jacobian}

has determinant 1. So does a drift's, [[1, c h], [0, 1]]. A map whose Jacobian has determinant 1 carries every small patch of the phase plane to a patch of the same area, and a composition of such maps keeps the property, since determinants multiply. Symplectic Euler and Verlet are compositions of kicks and drifts, so each of their steps preserves area in the phase plane, as the exact motion of a body under a force that depends on its place does (Liouville's theorem, {{ref:ch:16}}). In several dimensions the corresponding property is that each step is a *symplectic map*, which gives the methods their name.

Forward Euler's step is a drift and a kick taken from the same starting place, and its Jacobian for a harmonic pull a = −ω² x is

[[1, h], [−ω² h, 1]],  det = 1 + ω² h²,  {#eq:euler-jacobian}

greater than 1: each step enlarges every patch of the phase plane by the factor 1 + ω² h², the square of the factor in equation {{ref:eq:euler-radius}}. Over N steps the area grows by (1 + ω² h²)^N, and an orbit's area in the phase plane measures its energy.

### The energy symplectic Euler keeps

For the harmonic pull the conservation can be made exact. Under symplectic Euler with a = −ω² x, one step gives v₁ = v − ω² h x and x₁ = x + h v₁. We look for a quadratic K = v² + ω² x² + β x v that one step leaves unchanged. Substituting the step and collecting terms, K(x₁, v₁) = K(x, v) holds for every x and v when β = −ω² h:

K = v² + ω² x² − ω² h x v.  {#eq:modified-energy}

The reader can verify it in three lines ({{ref:prob:modified}}). For ω h < 2 the quadratic K is positive definite, its level curves are ellipses, and the motion stays on one of them for every step, however many. The true energy E = ½ (v² + ω² x²) differs from ½ K by ½ ω² h x v, a term bounded on that ellipse, so E swings about a fixed value with an amplitude proportional to h; it does not drift. The swing has the shape {{ref:fig:drift}} shows. For a general pull the same holds to every order in h: a symplectic method follows exactly, up to terms that can be made exponentially small, the motion of a slightly different system whose energy it keeps. That result, the method's *modified Hamiltonian*, is proved in Hairer{{index:Hairer, Ernst}}, Lubich{{index:Lubich, Christian}} and Wanner's{{index:Wanner, Gerhard}} *Geometric Numerical Integration* and is the subject of Interlude D.[@hairer2006geometric, chaps. 1 and 9]

Verlet and symplectic Euler are closer than their formulas suggest. Writing K(c) for a kick and D for a drift, Verlet's step is K(½) D K(½) and symplectic Euler's D K(1). Hence

symplectic Euler = K(−½) ∘ Verlet ∘ K(½),  {#eq:conjugate}

read from right to left: half a kick, a Verlet step, and half a kick undone. N steps of symplectic Euler are N steps of Verlet begun from a velocity changed by half a kick, with the half kick undone at the end. The places of a symplectic Euler run are those of a Verlet run from a start whose velocity differs by ½ a h.

## Halving the step {#sec:order}

How fast does each method's error shrink as the step does? A method has *order* p{{define:order of a method}} when its error after a fixed time falls as hᵖ. Forward and symplectic Euler are of order 1, Verlet of order 2; Interlude B derives the orders from Taylor's series. {{ref:fig:halving}} measures them on a body circling 10¹² kg at 10 m, G M = 66.743 m³/s², with a period of 24.3208 s, stepped N times per period. After one period forward Euler misses its start by 22.56 m at N = 100 and 8.21 m at N = 400; Verlet by 0.08256 m and 0.005167 m, a sixteenth for a quarter of the step.

::: figure halving
{{svg:ch08.halving}}
How far each method's run ends from its start after one period of the 10 m circle, against the number of steps per period, on log scales. Verlet's miss falls by a factor of 4 for each doubling of N, from 1.294 m at N = 25 to 0.005167 m at N = 400. Forward Euler's falls more slowly, still far from its asymptotic factor of 2 at N = 400. Symplectic Euler's falls by 4 per doubling as well, from 2.809 m to 0.01098 m, on this circle, for the reason equation {{ref:eq:conjugate}} gives.
:::

Symplectic Euler's miss falls as fast as Verlet's. Equation {{ref:eq:conjugate}} explains it: its run is a Verlet run whose start velocity was changed by half a kick, and on a circle the kick is directed at the centre, at right angles to the velocity, so it changes the speed only by a term of order h², and with it the orbit's energy and period. The miss after a whole period, which measures the period's error, then falls as h². The order of the method still shows in the places along the way, which lag or lead the circle by terms of order h within each turn.

## Richardson's estimate of the World's error {#sec:richardson}

For two bodies the engine checks every step against the closed form of {{ref:ch:7}}. For three it has none, and for a body pulled by a planet and a thrust it has none; and a simulation that cannot say how far its answer may be from the law's motion has not computed that motion. The engine's World, the object that steps every body with a mass under gravitation, declares an error in each body's range, built from two parts: an estimate of the truncation, the error each step makes by replacing the motion with the method's formula, and a proven bound on how far the ranges of the inputs and the rounding can carry the run.

### The estimate

Suppose the error of a method of order p after a fixed time behaves as

x_h − x = C hᵖ + O(h^{p+1}),  {#eq:error-expansion}

where x_h is the run with step h, x the exact motion and C a constant that depends on the motion and the time but not on h. A second run with step h/2 has the error C hᵖ / 2ᵖ + O(h^{p+1}). Subtracting the two runs eliminates the unknown x:

x_h − x_{h/2} = C hᵖ (1 − 2⁻ᵖ) + O(h^{p+1}),

and solving for C hᵖ gives the error of the first run in terms of the two runs alone,

x_h − x ≈ (x_h − x_{h/2}) 2ᵖ / (2ᵖ − 1).  {#eq:richardson}

This is *Richardson's estimate*,{{define:Richardson's estimate}} after Lewis Fry Richardson{{index:Richardson, Lewis Fry}}, who used the cancellation in 1911[@richardson1911approximate, 310–311] and set it out with J. Arthur Gaunt{{index:Gaunt, J. Arthur}} as "the deferred approach to the limit" in 1927.{{chronology:richardson1927}}[@richardson1927deferred] It needs two runs: the run itself, and a shadow of the bodies stepped from the same start at half the step. For Verlet the factor is 4/3; for either Euler it is 2.

On the 10 m circle with 200 Verlet steps per period, equation {{ref:eq:richardson}} gives 0.020661 m across the track after one period, and the nominal run lies 0.020663 m from the circle. At 100 steps it gives 0.08253 m of a miss of 0.08256 m, short by 4 parts in 10⁴. That shortfall is the next term of the expansion, which the equation discards. For Verlet the next term is of order h⁴: a method that retraces its step when the step is reversed, as Verlet does, has an error expansion in even powers of h alone.[@hairer1993solving, sec. II.8] A range built from an estimate that is short by any amount leaves the truth outside it, and the World therefore carries the extrapolation one column further, as the end of this section derives.

### The proven part

Beside the estimate the World declares what it can prove: how far the run would move if every input took any value in its range. The inputs with wide ranges are seeded: G, whose range is 67 parts per million, the start's speed computed from G, and the step computed from the period. Their effect is carried to first order by the derivatives of the run with respect to each input, taken exactly by dual numbers ({{ref:ch:9}}), to second order by the second derivatives, and beyond that by a bound on the remainder of Taylor's theorem over a box that holds every place the true run can reach; the rounding of each step is bounded by the engine's interval arithmetic and by Higham's{{index:Higham, Nicholas J.}} lemma on sums.[@higham2002accuracy, lemma 3.1] Tier 5's notes give the derivation in full. On the circle at 200 Verlet steps the World declares, across the track after one period:

| Part | Size | Basis |
|---|---|---|
| first order in the inputs | 0.0254 m | proven (A5.23) |
| second order | 9.0 × 10⁻⁶ m | proven (A5.24) |
| the rest, with rounding | 5.5 × 10⁻⁵ m | proven (A5.24, A5.25) |
| truncation | 0.0207 m | estimated, equation {{ref:eq:richardson-table}} (A5.6) |
| the declared range | 0.046 m | |

The first order is the shift along the track that G's range allows: a body under a slightly stronger pull goes round slightly faster. Run from each of the eight corners of the three inputs' ranges in 50-digit arithmetic, the farthest corner lies at the declared first, second and remaining orders to three digits. With every input made exact, the proven part shrinks to the rounding, 1.2 × 10⁻¹³ m after 200 steps against a bound of 3.3 × 10⁻¹² m, and the range is the truncation's estimate and that rounding. The circle then lies inside the range at every step at 100 and at 200 steps, for each of the three integrators; under equation {{ref:eq:richardson}} alone it lay outside at both.

### Where the estimate falls short

Equation {{ref:eq:richardson}}, applied axis by axis, fails forward Euler from its first step. On the 10 m circle at 100 steps per period, the pull at the start points along −x. Across the track, on y, one step of h reaches y = v h, and two steps of h/2 reach the same y = v h, since the first half step's pull has no y part. The gap on y is zero, so the estimate on y is zero, while the circle lies r (θ − sin θ) ≈ r θ³/6 = 4.13 × 10⁻⁴ m short of the run, θ = ω h = 2π/100. The error on y is of third order in h, and a first-order estimate cannot see it. Along the track the error vector's length is estimated well, 1.13 times short at half a period and 1.0016 times at 10 000 steps; its direction is not, and an axis where the leading term C hᵖ is small gets a range too small for the error it carries. Every one of the 100 steps fell outside the range. Symplectic Euler fell outside at 90.

The repair is the second column of Richardson's table. The error's expansion has a second term,

x_h − x = C hᵖ + D h^q + O(hʳ),  {#eq:two-terms}

with q = 2 and r = 3 for either Euler, and q = 4 and r = 6 for Verlet. A third run, at h/4, gives three equations for x, C and D. Write a, b and c for the runs at h, h/2 and h/4. Equation {{ref:eq:richardson}}'s cancellation, applied to each pair, takes C hᵖ out:

T₁(h) = b + (b − a)/(2ᵖ − 1),  T₁(h/2) = c + (c − b)/(2ᵖ − 1),

each equal to x plus a multiple of D h^q, the multiple at h/2 smaller by 2^q. The same cancellation applied to the two takes D h^q out:

T₂ = T₁(h/2) + (T₁(h/2) − T₁(h))/(2^q − 1) = x + O(hʳ).  {#eq:richardson-table}

The World declares on each axis the size of a − T₂, the run's error to order hʳ, and adds, on every axis, the length of T₁(h) − T₂. That length is the error of the two-run estimate a − T₁(h), the D h^q term. The term T₂ − x that remains is smaller by a factor of order h^(r−q), and its direction is unknown, so it is bounded by a length on every axis.

On Euler's first step the table is exact on y. Stepped n times at h/n, Euler reaches y = v h − ω² v h³ (n − 1)(n − 2)/(6 n²) to order h³, an error of v ω² h³ (s/2 − s²/3) with s = 1/n: a first and a second power of the step and nothing more. Its values at n = 1, 2 and 4 are 1/6, 1/6 and 5/48 of v ω² h³, and the table returns the first whole, a − T₂ = r θ³/6 = 4.13 × 10⁻⁴ m on y. The margin adds as much again, and the declared truncation on y is 8.3 × 10⁻⁴ m. The circle lies inside it, and inside every later step's range, for each integrator at 25 to 200 steps per period. After one period at 100 steps forward Euler's run is 22.56 m from the circle, and the declared radius is 36.89 m.

::: figure declared
{{svg:ch08.declared_error}}
The radius the World declares on the 10 m circle at 100 steps per period, as a band, and the nominal run's distance from the circle, dashed, on a log scale. For velocity Verlet the distance runs below the radius throughout, ending at 0.0826 m inside a radius of 0.108 m. For forward Euler it ends at 22.56 m inside 36.89 m. Under equation {{ref:eq:richardson}} alone, forward Euler's distance ran above its radius from the first step and ended above it, 22.56 m against 20.77 m.
:::

The table is an estimate still, and the engine labels it so (A5.6). It holds where the expansion {{ref:eq:two-terms}} holds, which requires a step that turns the body through a small angle and a run whose error is small beside the orbit. On an ellipse of eccentricity 0.8 at 200 steps per period, a step turns the body 0.47 rad at the near end; forward Euler's run is flung out there, and 183 steps in it is 92 m from the centre of an orbit whose far end is 18 m out, 91 m from the truth, with a range of 74 m. At 400 steps per period, 0.24 rad a step, the range holds the truth at every step. A small step does not save forward Euler for long: its spiral grows the error at any step, and on the circle at 50 steps per period, 0.13 rad a step, the run is 40 m from the centre at the start of the ninth period and 35 m from the truth on y, outside a range of 33 m. A proven truncation, each step's error bounded by the remainder of Taylor's theorem over the box the World already carries, is the open step in Tier 5's notes, and Interlude B returns to the conditions.

::: figure integrators-applet
{{applet:ch08.integrators}}
Interactive. A body on the 10 m circle about 10¹² kg, stepped by the chosen integrator with the engine's arithmetic ported, beside a shadow at half the step. The upper chart draws the run with the circle; the lower the relative change of its energy. The applet draws equation {{ref:eq:richardson}}'s two-run estimate. Try forward Euler at 100 steps: the estimate over the miss is 0.92. Velocity Verlet at 200 steps for 10 periods gives 0.9999. Symplectic Euler at 25 steps for 3 periods gives 1.51, an overestimate by the factor 2 / (4/3) = 1.5 that Interlude B derives, because its miss falls as h² while the estimate assumes h.
:::

## Three bodies, and no closed form {#sec:three}

For two bodies Kepler's{{index:Kepler, Johannes}} laws give the motion. For three, no formula does. Heinrich Bruns{{index:Bruns, Heinrich}} proved in 1887 that the three-body problem has no first integrals algebraic in the coordinates and velocities and free of the time, beyond the ten that follow from energy, momentum, angular momentum and the steady motion of the centre of mass,[@bruns1887vielkoerper, 59] and Henri Poincaré{{index:Poincaré, Henri}}, in the memoir he reworked from his entry for King Oscar II's prize of 1889 and printed in 1890, found the tangle of orbits near an unstable periodic one that now goes under the name of chaos.{{chronology:poincare1890}}[@poincare1890, 226–227; @barrowgreen1997poincare] Sensitivity to initial conditions is the subject of {{ref:ch:16}}. What matters here is that without a formula, a simulation of three bodies is checked by what the law conserves and by the World's declared error.

Some three-body motions are periodic, and one of them is a figure of eight. Cristopher Moore{{index:Moore, Cristopher}} found it in 1993 by a numerical search; Alain Chenciner{{index:Chenciner, Alain}} and Richard Montgomery{{index:Montgomery, Richard}} proved in 2000 that it exists, by minimizing the action over paths with its symmetry.{{chronology:moore1993-eight}}{{chronology:chenciner2000-eight}}[@moore1993braids; @chenciner2000remarkable, 881] Three equal masses chase one another round one curve shaped like an 8, each passing through the centre in turn. With G m = 1 m³/s², the masses at (±0.97000436, ∓0.24308753) m and at the origin, and the velocities that Chenciner and Montgomery's paper gives from Carles Simó's{{index:Simó, Carles}} computation, the period is 6.3259 s ([Figure eight](preset:FIGURE_EIGHT)). The engine steps the three bodies by Verlet every 0.01 s, each pulled by the other two at the same instant. After 6.33 s body A is at (0.9719, −0.2414) m, against its start of (0.9700, −0.2431) m; the energy swings within 5.9 × 10⁻⁵ of its start and returns to it within 1.4 × 10⁻⁸ ({{ref:fig:eight}}). The total momentum, zero at the start, stays zero to rounding, because each pair's pulls are equal and opposite and cancel in the sum whatever the integrator's error.

::: figure eight
{{svg:ch08.figure_eight}}
The figure-eight orbit of three equal masses, stepped by the engine's velocity Verlet every 0.01 s for 6.33 s under their mutual pulls. The three paths lie on one curve; the dots mark the starts. The labels give body A's return and the energy's largest excursion and its value after the period.
:::

In a run of many periods the energy and momentum stay kept to the integrator's swing, and the World's declared range widens as the proven bound grows, which is the subject of the next interlude and of Part VI.

## Conclusion {-}

Forward Euler adds 2 ω² h² of the kinetic energy at every step of a circular orbit, with one sign, and the satellite spirals out. Symplectic Euler and velocity Verlet are compositions of kicks and drifts, each of which preserves area in the phase plane, and for a harmonic pull symplectic Euler keeps the exact quadratic v² + ω² x² − ω² h x v, so the energy swings about its start without drifting. Halving the step halves forward Euler's error and quarters Verlet's. Where no formula exists, the engine declares each body's error as Richardson's estimate of the truncation, from a shadow run at half the step, plus a proven bound for the inputs' ranges and the rounding; the estimate is short by parts in 10⁴ for Verlet and fails for forward Euler, and the book shows both.

The law in this chapter is a force, computed body by body. {{ref:ch:9}} rewrites it as a field, a function of place with a potential, and asks what the field's derivatives say about whether a force keeps energy.

## Problems

::: problem euler-turn conceptual
Equation {{ref:eq:euler-energy}} says forward Euler adds 2 ω² h² of the kinetic energy at every step of a circular orbit. Explain why halving the step halves the energy gained in one period, and why that does not make forward Euler acceptable for a run of many periods.
::: shows
That a period has 2π/(ω h) steps, so the gain per period is about 2π ω h times the kinetic energy, proportional to h; and that the gain compounds from turn to turn, so the energy error over a run of n periods grows faster than n at any fixed h.
:::

::: problem modified derivation
Verify that one step of symplectic Euler on x″ = −ω² x leaves K = v² + ω² x² − ω² h x v unchanged, and that K is positive definite exactly when ω h < 2.
::: shows
K(x₁, v₁) expanded with v₁ = v − ω² h x and x₁ = x + h v₁, the terms in h and h² cancelling; and the discriminant of the quadratic form, ω⁴ h² − 4 ω², negative for ω h < 2.
:::

::: problem verlet-constant derivation
Show that velocity Verlet, equation {{ref:eq:verlet}}, is exact under a constant acceleration, and that symplectic Euler leads the exact fall by ½ a h² at each step, so that after a time t its ball is ½ a t h ahead.
::: shows
x₁ = x + v h + ½ a h² and v₁ = v + a h, the exact motion; for symplectic Euler, x₁ = x + v h + a h², ahead by ½ a h² per step, summed over t/h steps.
:::

::: problem conjugacy derivation
Prove equation {{ref:eq:conjugate}} by composing the maps, and deduce that symplectic Euler's places after N steps are those of a Verlet run from (x₀, v₀ + ½ h a(x₀)).
::: shows
K(−½) K(½) D K(½) K(½) = D K(1), and the telescoping of N such products.
:::

::: problem richardson-ratio estimate
On the 10 m circle, {{ref:fig:halving}} gives Verlet's misses after one period as 0.08256 m at N = 100 and 0.020663 m at N = 200. Apply equation {{ref:eq:richardson}} to these two numbers alone to estimate the miss at N = 100, and compare with the World's estimate across the track.
::: shows
(0.08256 − 0.020663) × 4/3 = 0.08253 m, the World's figure to the digits shown; the estimate short by 3 × 10⁻⁵ m, the O(h³) term.
:::

::: problem euler-third estimate
For forward Euler on a circle, show that after the first step the error across the track is r (θ − sin θ) ≈ r θ³ / 6, θ = ω h, and evaluate it for the 10 m circle at 100 steps per period. Explain why a first-order Richardson estimate does not capture it.
::: shows
The exact place r (cos θ, sin θ) beside Euler's (r, r θ); the error 4.1 × 10⁻⁴ m at θ = 2π/100; and that the term is of third order in h, so its share of x_h − x_{h/2} is multiplied by the factor for order 1, which assumes it falls as h.
:::

::: problem satellite-three computational
Load [Satellite under symplectic Euler](preset:SATELLITE_SYMPLECTIC) and [Satellite under velocity Verlet](preset:SATELLITE_VERLET), and read the energy each reports at 6000, 12 000 and 18 000 s. Halve the step to 30 s in each and read them again. By what factor does the largest swing within a turn change for each method?
::: shows
Swings of 4.0 × 10⁻³ and 3.9 × 10⁻⁶ of the energy at 60 s; about a half for symplectic Euler and a quarter for Verlet at 30 s, the orders of the two methods; and the energy at each turn's end back to its start in both.
:::

::: problem eight-momentum computational
Load [Figure eight](preset:FIGURE_EIGHT), and from the sandbox's readings find the total momentum and the energy after one period. Then change the step to 0.05 s and to 0.002 s and repeat. Which quantity depends on the step and which does not, and why?
::: shows
The momentum zero to rounding at every step, because the pulls cancel pair by pair in any integrator; the energy's swing shrinking as h² with Verlet; and body A's return approaching (0.9700, −0.2431) m as h falls.
:::

## Further reading

- Ernst Hairer, Christian Lubich and Gerhard Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), Chapter I: symplectic Euler, the Störmer–Verlet scheme and why their energy does not drift, with the Kepler problem as the example.
- Lewis Fry Richardson and J. Arthur Gaunt, "The Deferred Approach to the Limit", *Philosophical Transactions* A 226 (1927): the extrapolation, in its authors' words.
- Alain Chenciner and Richard Montgomery, "A Remarkable Periodic Solution of the Three-Body Problem in the Case of Equal Masses", *Annals of Mathematics* 152 (2000): the figure eight.
- June Barrow-Green, *Poincaré and the Three Body Problem* (1997): the prize, the error in the first memoir and its correction.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y′ = f(x, y)": forward Euler's first-order error.
- The engine's reference: Tier 5's notes, `docs/tier_notes/tier5.md`, "Three integrators", "What each step leaves out" and "The World's error, derived".
