# Stepping a law

A body of 1 kg moves about a fixed centre that pulls it with the force μ/r², μ = 1 m³/s², toward the centre. Started 0.5 m from the centre at √3 m/s across the line to the centre, it runs on an ellipse of semi-major axis 1 m and eccentricity 0.5, and returns to its start after 2π s with its energy unchanged at −0.5 J. Step the same world through one orbit in 100 equal steps of 2π/100 s, by four rules:

| rule | miss of the start after one orbit | change of the energy |
|---|---|---|
| Euler's method | 4.61 m | +0.369 J |
| Störmer–Verlet | 0.180 m | +0.000 75 J |
| implicit midpoint | 0.220 m | −0.000 89 J |
| fourth-order Runge–Kutta | 0.000 55 m | −0.000 015 J |

Euler's method, the rule of {{ref:ch:12}}, has lost the ellipse altogether: its body ends 4.6 m from where it started, on an orbit with a third of the binding energy it had ({{ref:fig:paths}}). The others keep the ellipse, and one of them misses by a few tenths of a millimetre, at the same cost in evaluations of the force within a factor of four. The step is the same, the law is the same, and the errors differ by four orders of magnitude.

::: figure paths
{{svg:intb.kepler_paths}}
The first orbit of the ellipse of eccentricity 0.5 (grey), stepped in 100 steps of 2π/100 s by four rules, from the dot at the perihelion on the right. Euler's method (amber) gains energy at every pass of the perihelion and spirals out; Störmer–Verlet (blue), the implicit midpoint rule (green) and the fourth-order Runge–Kutta rule (pink) stay on the ellipse at this scale.
:::

The way the error of a run depends on its step has a general answer, the order of the rule, which {{ref:ch:12}} found for Euler's method alone by halving the step. The error of a run can be estimated from the run itself, repeated at a smaller step, where no closed form is at hand to compare with. The energy of Euler's run grows without limit while the energies of two of the others wander and come back, and the cause lies in the geometry of a single step.

## Truncation and rounding {#sec:two-errors}

A computed motion differs from the true one for two reasons, and they behave in opposite ways. The first is *truncation*{{index:truncation error}}: a rule of stepping replaces the motion over a step by a formula that keeps a few terms of its series and drops the rest, and the dropped terms are the error. It is a property of the mathematics, and it shrinks as the step shrinks. The second is *rounding*{{index:rounding error}}: binary64 holds 53 bits of each number, Interlude A showed how each operation rounds its result to the nearest number it can hold, and the rounded part is the error. It is a property of the machine, and it does not shrink with the step; a smaller step means more steps, and more roundings.

Both can be seen at once in the simplest computation that has a step, the slope of a function from two of its values. Take the potential per unit mass of a point mass, φ(r) = −G M/r, with G M = 66.743 m³/s², at r = 10 m. Its slope there is G M/r² = 0.667 43 m/s². The quotient

(φ(r + h) − φ(r))/h  {#eq:quotient}

approaches the slope as h shrinks. Computed in binary64 its error falls from 0.061 m/s² at h = 1 m to 6.7 × 10⁻⁶ m/s² at h = 10⁻⁴ m, in proportion to h, reaches about 10⁻⁸ m/s² near h = 10⁻⁷ m, and then grows again: 5.6 × 10⁻⁷ m/s² at h = 10⁻⁹ m, 0.043 m/s² at h = 10⁻¹⁴ m ({{ref:fig:quotient}}). At h = 10⁻¹⁶ m the quotient is zero, an error of the whole slope, because 10 + 10⁻¹⁶ rounds to 10: the spacing of binary64 numbers between 8 and 16 is 2⁻⁴⁹ = 1.8 × 10⁻¹⁵.

The truncation of the quotient follows from Taylor's theorem with the remainder in the form Lagrange gave it, which {{ref:ch:11}} states with the series. Its proof is short, and the rest of this interlude leans on it.

::: proof Taylor's theorem with Lagrange's remainder, to the second term
Claim: if φ has a continuous second derivative between r and r + h, then φ(r + h) = φ(r) + h φ′(r) + ½ h² φ″(ξ) for some ξ between r and r + h.

The remainder, divided by ½ h², is a number K; a function built to vanish at both ends of the step has, by Rolle's theorem, a point between them where its derivative vanishes, and at that point φ″ equals K.

1. Define K by φ(r + h) = φ(r) + h φ′(r) + ½ h² K.
2. Let g(s) = φ(r + h) − φ(s) − (r + h − s) φ′(s) − ½ (r + h − s)² K for s between r and r + h. Then g(r + h) = 0, and g(r) = 0 by step 1.
3. By Rolle's theorem, a differentiable function that takes equal values at two points has a derivative that vanishes somewhere between them: g′(ξ) = 0 for some ξ between r and r + h.
4. Differentiating, g′(s) = −φ′(s) + φ′(s) − (r + h − s) φ″(s) + (r + h − s) K = (r + h − s)(K − φ″(s)).
5. At ξ the factor r + h − ξ is not zero, so K = φ″(ξ).
:::

With φ″(r) = −2 G M/r³, largest in size at the near end of the step, the quotient differs from the slope by ½ h |φ″(ξ)|, and for h > 0

|truncation| ≤ G M h/r³.  {#eq:quotient-truncation}

At h = 1 m the bound is 0.0667 m/s², against the error of 0.0607 m/s².

The rounding of the quotient comes from the two values of φ, each rounded to the nearest binary64 number, which lies within u |φ| of the true value, u = 2⁻⁵³ being the unit roundoff of Interlude A. Their difference keeps both errors, up to 2u|φ|, while the difference itself shrinks with h, and division by h makes the rounding of the quotient up to

|rounding| ≤ 2u|φ|/h.  {#eq:quotient-rounding}

The sum of the two bounds is least where they are equal, G M h/r³ = 2u|φ|/h:

h⋆ = √(2u|φ| r³/(G M)) = √(2 × 1.11 × 10⁻¹⁶ × 6.674 × 1000/66.743) m = 1.5 × 10⁻⁷ m,

and the least sum is 2 G M h⋆/r³ = 2.0 × 10⁻⁸ m/s². The quotient computed in binary64 does no better than that, to within the luck of single roundings: its least errors lie between 10⁻⁹ and 1.3 × 10⁻⁸ m/s² for steps near 10⁻⁷ m. Since h⋆ is of the order of √u, the best a forward quotient can give is about half of binary64's sixteen digits.

::: figure quotient
{{svg:intb.quotient_errors}}
The error of the quotient (φ(r + h) − φ(r))/h for the slope of φ = −G M/r at 10 m, G M = 66.743 m³/s², computed in binary64, against the step h on logarithmic axes. The dashed pink line is the truncation bound G M h/r³ and the dashed blue line the rounding bound 2u|φ|/h. For large steps the error follows the first, for small steps it lies under the second, and it is least near h = 10⁻⁷ m.
:::

A run of a stepped law has the same two errors. Each step of a rule truncates by an amount that falls as a power of the step, and each step rounds by an amount of the order of u times the size of the state. A run to a fixed time takes more steps the smaller the step, so the truncation of the run falls and its rounding grows, and there is a best step here too. For the rules of the table it lies below every step taken here. The Runge–Kutta rule's miss after one orbit at N = 800 steps is 7.9 × 10⁻⁸ m, and it falls as N⁻⁴ ({{ref:sec:global}}). Each step rounds the place, which is of the order of 1 m, by up to u × 1 m = 1.1 × 10⁻¹⁶ m, and N steps round it by at most N times that, if every rounding falls the same way. The two are equal where

7.9 × 10⁻⁸ m × (800/N)⁴ = N × 1.1 × 10⁻¹⁶ m,

N⁵ = 7.9 × 10⁻⁸ × 800⁴/(1.1 × 10⁻¹⁶) = 2.9 × 10²⁰,

N = 1.2 × 10⁴,

fifteen times the finest step of the sweep. At the steps of this interlude the truncation is the error that matters, and rounding a floor still out of reach.

::: sim
The engine's arithmetic computes the rounding of each operation as it goes. A quantity carries its value with an enclosure whose ends are rounded outward (Interlude A), so the enclosure of the quotient widens as 1/h and holds every rounding without an estimate. The truncation it cannot see, since it is a property of the formula and not of the arithmetic: a range for the slope adds the bound of equation {{num:eq:quotient-truncation}} by hand. That division runs through every stepped law of the book: rounding is proven by the arithmetic, truncation is bounded or estimated from the mathematics.
:::

## Local error and the order of a rule {#sec:order}

Euler measured his rule by the terms it leaves out. The rule of his Problem 85, which {{ref:ch:12}} set out, holds V constant across each interval. In the next problem of the *Institutiones* he lets V change across the interval, by writing y as its series about the start of the interval, and keeps as many terms of it as he likes.

::: forms Institutiones calculi integralis, Volume I, Problem 86 and its corollaries, §§656–659
"The preceding method for approximating the integral is to be perfected more, so that it differs less from the true value." For dy/dx = V, the error of the first method "arises thus, since through the individual intervals the function V is considered as constant". With x = a and y = b at the start of an interval, and dy/dx = A, ddy/dx² = B, d³y/dx³ = C, d⁴y/dx⁴ = D there, the value at x = a + ω is

y = b + A ω + (1/2) B ω² + (1/6) C ω³ + (1/24) D ω⁴ + etc.,

where, V being a function of x and y, B = (dV/dx) + V (dV/dy), the brackets marking differentials taken with one variable alone. "If we take only the first two terms of the series found, so that there shall be y = b + Aω, the preceding determination will be in place, from which likewise it is apparent that the whole error here to be equal to the sum of the following terms together" (§658). With more terms the intervals may be larger, but not too large, "especially if the quantities B, C, D etc. are not very great" (§659).[@euler1768institutiones, §§656–659]
::: modern
With the step h, f(x, y) = V and its partial derivatives $f_x$ and $f_y$, all taken at $(x_n, y_n)$,

y_{n+1} = y_n + h f + (h²/2)(f_x + f f_y) + (h³/6) y‴ + ⋯.

Kept to the term in hᵖ it is the Taylor-series rule of order p. The error of one step of the rule y_{n+1} = y_n + h f from an exact start is the sum of the terms dropped, of which the first is $½ B h²$: Euler's corollary 2 is the statement that Euler's method has a local error of the order of h².
:::

His second example shows the price of the improvement. For dy/dx = x² + y² he writes the derivatives of y out to the fifth, and at x = a, y = b they give[@euler1768institutiones, §662]

A = a² + b²,  B = 2a + 2a²b + 2b³,  C = 2 + 4ab + 2a⁴ + 8a²b² + 6b⁴.

Each comes from the one before by the same rule. With $V = x² + y²$, $B = V_x + V V_y = 2a + (a² + b²) 2b$. C is the rate of B along the solution, $C = B_x + V B_y$; here $B_x = 2 + 4ab$ and $B_y = 2a² + 6b²$, so

C = 2 + 4ab + (a² + b²)(2a² + 6b²) = 2 + 4ab + 2a⁴ + 8a²b² + 6b⁴,

as Euler has it. His D has six terms and his E eight, and each term of the series costs the derivatives of the one before it. For the equation of motion the term in h² of the velocity is ½ h² d𝐚/dt, with d𝐚/dt = (𝐯·∇)𝐚, and it needs the derivative of every component of the force along every axis. For the pull of a centre, $𝐚 = −μ 𝐫/r³$, that is the matrix

∂a_i/∂x_j = −μ (δ_{ij} r² − 3 x_i x_j)/r⁵,

nine entries in three dimensions, and the term after it needs twenty-seven. The rules that replaced Euler's series reach the same order without differentiating the force. They evaluate it at more than one point of the step and combine the values so that their expansion in h agrees with the exact one through the required term.

The four rules of the table, written for a body of acceleration 𝐚(𝐫) and a step h from the state (𝐫, 𝐯), are:

1. Euler's method: 𝐫₁ = 𝐫 + h 𝐯, 𝐯₁ = 𝐯 + h 𝐚(𝐫).
2. Störmer–Verlet: $𝐯_{½} = 𝐯 + ½ h 𝐚(𝐫)$, then $𝐫₁ = 𝐫 + h 𝐯_{½}$, then $𝐯₁ = 𝐯_{½} + ½ h 𝐚(𝐫₁)$; a half kick, a drift, a half kick.
3. The implicit midpoint rule: the state y = (𝐫, 𝐯) moves by h times the rate at the midpoint of the step, y₁ = y + h f((y + y₁)/2), with f(y) = (𝐯, 𝐚(𝐫)); y₁ stands on both sides and is found by iteration.
4. The fourth-order Runge–Kutta rule: four rates k₁ = f(y), k₂ = f(y + ½ h k₁), k₃ = f(y + ½ h k₂), k₄ = f(y + h k₃), and y₁ = y + (h/6)(k₁ + 2k₂ + 2k₃ + k₄).

The second is older than the calculus in one sense. Hairer, Lubich and Wanner point out that Newton's proof of Kepler's law of areas, the polygon of blows of Book I, Proposition 1, with which {{ref:ch:12}} opened, is this scheme: a kick at each vertex and a straight drift between them.[@hairer2003geometric, §1.3] Carl Störmer used variants of it early in the twentieth century to compute the paths of charged particles in the Earth's magnetic field, and Loup Verlet used it in 1967 for a fluid of molecules, where it is still the rule most used.[@hairer2003geometric, §1.3; @verlet1967computer] The fourth is the rule that Martin Kutta gave in 1901, after Carl Runge's of 1895, among a family of rules that evaluate the rate at several points inside the step.[@runge1895numerische; @kutta1901beitrag]

The measure of a rule is how far one step from an exact state departs from the exact motion. The exact motion over a step has, by Taylor's theorem,

𝐫(t + h) = 𝐫 + h 𝐯 + ½ h² 𝐚 + (h³/6) (d𝐚/dt) + O(h⁴),

𝐯(t + h) = 𝐯 + h 𝐚 + ½ h² (d𝐚/dt) + O(h³),  {#eq:exact-step}

where d𝐚/dt is the rate at which the acceleration changes along the motion, and O(hᵏ) stands for terms bounded by a constant times hᵏ for small h. The departure of one step of a rule from these two series, from the same start, is the rule's local error ({{ref:ch:12}}). A rule whose local error is of the order of h^{p+1} is said to be of {{define:order of a method|order}} p.

Euler's method keeps the first two terms of each series and drops ½ h² 𝐚 from the place: its local error is of the order of h², and its order is 1. Störmer–Verlet keeps one more term in each.

::: proof The local error of Störmer–Verlet is of the order of h³
Expand each stage in h and compare with the two series of the exact step term by term.

1. The place: 𝐫₁ = 𝐫 + h (𝐯 + ½ h 𝐚) = 𝐫 + h 𝐯 + ½ h² 𝐚. It agrees with the exact place through h² and lacks ⅙ h³ d𝐚/dt.
2. The acceleration at the new place: 𝐫₁ − 𝐫 = h 𝐯 + O(h²), so by Taylor's theorem in each component 𝐚(𝐫₁) = 𝐚 + h (𝐯·∇)𝐚 + O(h²) = 𝐚 + h d𝐚/dt + O(h²), since along the motion d𝐚/dt = (𝐯·∇)𝐚.
3. The velocity: 𝐯₁ = 𝐯 + ½ h 𝐚 + ½ h (𝐚 + h d𝐚/dt + O(h²)) = 𝐯 + h 𝐚 + ½ h² d𝐚/dt + O(h³), in agreement with the exact velocity through h².
4. Both departures are of the order of h³, so the order is 2.
:::

Step 2 is where the rule earns its order. The term ½ h² d𝐚/dt of Euler's series, which his Problem 86 would compute from the nine derivatives of the force, enters the velocity through the force taken at the new place, with no derivative computed.

The implicit midpoint rule is of order 2 as well, and the Runge–Kutta rule of order 4. Both claims can be checked in full on the equation dy/dt = λ y, whose exact step multiplies y by e^{z}, z = λ h. The midpoint rule multiplies it by (1 + z/2)/(1 − z/2), and the Runge–Kutta rule by 1 + z + z²/2 + z³/6 + z⁴/24.

::: proof The two factors against e^z
Expand each factor in powers of z and find the first term where it departs from e^z = 1 + z + z²/2 + z³/6 + z⁴/24 + z⁵/120 + ….

1. The midpoint rule: y₁ = y + z (y + y₁)/2, so y₁ (1 − z/2) = y (1 + z/2) and the factor is (1 + z/2)/(1 − z/2).
2. For |z| < 2, 1/(1 − z/2) = 1 + z/2 + z²/4 + z³/8 + …, and multiplying by 1 + z/2 gives 1 + z + z²/2 + z³/4 + …. It departs from e^z at z³, by z³/4 − z³/6 = z³/12: a local error of the order of h³, order 2.
3. The Runge–Kutta rule: k₁ = λ y, k₂ = λ y (1 + z/2), k₃ = λ y (1 + z/2 + z²/4), k₄ = λ y (1 + z + z²/2 + z³/4).
4. y₁ = y + (z/6)(1 + 2(1 + z/2) + 2(1 + z/2 + z²/4) + (1 + z + z²/2 + z³/4)) y = (1 + z + z²/2 + z³/6 + z⁴/24) y. It departs from e^z at z⁵, by z⁵/120: order 4 on this equation.
:::

On this equation, the model of every motion near equilibrium, the orders are proven. For a general force the Runge–Kutta rule's order 4 rests on eight conditions on its coefficients, which it meets; the proof is in Hairer, Nørsett and Wanner.[@hairer1993solving, sec. II.1–II.2]

## From a step to a run {#sec:global}

Euler saw what happens next. With smaller intervals each point comes out more accurate, "yet meanwhile the errors in the individual points are joined together, and even if they are much smaller, on account of the multitude of these they add up".[@euler1768institutiones, §652] A run of N steps to the time T = N h adds a local error at each step, and carries each forward through the steps that follow. If the rule's step does not move two nearby states apart by more than a factor 1 + L h, with L a constant fixed by the force (a Lipschitz constant), and if each local error is at most τ, the error e_n after n steps obeys

|e_{n+1}| ≤ (1 + L h) |e_n| + τ.  {#eq:recurrence}

::: proof The bound on the global error
Unroll the recurrence into a geometric series, and bound the series by an exponential.

1. With e₀ = 0, equation {{num:eq:recurrence}} gives

   |e_N| ≤ τ (1 + (1 + L h) + (1 + L h)² + … + (1 + L h)^{N−1}) = τ ((1 + L h)^N − 1)/(L h).
2. For y ≥ 0, ln(1 + y) ≤ y, since the two sides are equal at y = 0 and the derivative of the left side, 1/(1 + y), is at most 1, the derivative of the right side. So $(1 + L h)^N = e^{N ln(1 + L h)} ≤ e^{L N h} = e^{L T}$.
3. Hence

   |e_N| ≤ (τ/(L h)) (e^{L T} − 1).
:::

With τ of the order of h^{p+1}, the error at the fixed time T is of the order of hᵖ,

|e_N| ≤ C hᵖ (e^{L T} − 1)/L,  {#eq:global-bound}

with C the constant of the local error. One power of h is lost to the number of steps, T/h, and this is why a rule whose local error goes as h³ is called second order: halving the step quarters the error at the end, as halving it halved Euler's error in {{ref:ch:12}}.

The sweep of the Kepler world tests the claim on runs ({{ref:fig:convergence}}). Each rule was run for one orbit at N = 25, 50, 100, 200, 400 and 800 steps an orbit, and Euler's method on to 12 800. The order read from two runs whose steps differ by a factor 2 is log₂ of the ratio of their misses, as {{ref:eq:12/observed-order}} has it:

| steps an orbit | Euler | Störmer–Verlet | implicit midpoint | Runge–Kutta 4 |
|---|---|---|---|---|
| 50 to 100 | 0.50 | 1.98 | 1.81 | 4.58 |
| 100 to 200 | 0.51 | 2.02 | 1.97 | 4.39 |
| 200 to 400 | 0.56 | 2.01 | 2.00 | 4.24 |
| 400 to 800 | 0.64 | 2.00 | 2.00 | 4.13 |
| 3200 to 6400 | 0.96 | | | |
| 6400 to 12 800 | 0.99 | | | |

Störmer–Verlet and the midpoint rule show their order 2 from 100 steps an orbit on, and the Runge–Kutta rule approaches 4 from above, the next term of its error having the opposite sign to the first. Euler's method shows its order only past three thousand steps an orbit. Equation {{num:eq:global-bound}} says why. Its constant C is set by the acceleration and its rate, which on this ellipse are largest at the perihelion, where the pull is μ/r² = 4 m/s², nine times its value at the aphelion; and its factor e^{L T} lets every error grow at the fastest rate the force allows. While the run's error is as large as the orbit itself, the expansion in powers of h, on which the order rests, does not describe it.

::: figure convergence
{{svg:intb.convergence}}
The miss of the start after one orbit of the ellipse against the step, for the four rules, on logarithmic axes, from runs at 25 to 800 steps an orbit (Euler's method to 12 800). The dotted guides have slopes 1, 2 and 4. Störmer–Verlet (blue) and the implicit midpoint rule (green) fall as h², the Runge–Kutta rule (pink) as h⁴, and Euler's method (amber) bends toward slope 1 only at the smallest steps.
:::

::: sim
`worlds/book/KEPLER_STEP_SWEEP.scene` holds the body, the centre and the potential −μ m/r; the compiler forms its Lagrangian and the Euler–Lagrange equations by automatic differentiation. A program names the rule of an action world by a line `integrator forward_euler` (or `stormer_verlet`, `implicit_midpoint`, `rk4`) under its `theory newtonian`; this world names none, and the solver chooses Störmer–Verlet, since its energy is a kinetic term in the velocities plus a potential in the places (A10.9). The sweep in `tools/book_figures/part2_motion_runs.py` sets each rule on the world's system by `Scene.set_system_integrator` (`forward-euler`, `stormer-verlet`, `implicit-midpoint`, `rk4`; A10.7 to A10.9) and rewrites the program's step for each N; it reads the end state and the energy from the system's trajectory. The runs were repeated this session, in parts under three minutes each, and gave the same end places and energies to the last bit; the 28 runs of one orbit took 26 s together on the reference engine.
:::

## Richardson's estimate {#sec:richardson}

A run whose error goes as hᵖ carries a measure of its own error, if it is run twice. Lewis Fry Richardson, computing the stresses in a masonry dam by finite differences in 1910, supposed that the error of his results had the form h² f₂ + h⁴ f₄ + …, computed at two spacings, and extrapolated to h = 0; in 1927 he called the procedure the deferred approach to the limit.[@richardson1911approximate, §1.2; @richardson1927deferred] Let x_h be the result at the step h and x the exact value, and suppose

x_h = x + C hᵖ + O(h^{p+1}).

At half the step, x_{h/2} = x + C hᵖ/2ᵖ + O(h^{p+1}). Subtracting, x_h − x_{h/2} = C hᵖ (1 − 2⁻ᵖ) + O(h^{p+1}), and the error of the better run is

x_{h/2} − x = (x_h − x_{h/2})/(2ᵖ − 1) + O(h^{p+1}).  {#eq:richardson}

This is {{define:Richardson's estimate}}. The same subtraction gives an improved value,

x ≈ x_{h/2} − (x_h − x_{h/2})/(2ᵖ − 1),  {#eq:extrapolated}

whose error is of the order of h^{p+1}.

Applied to the end places of the Kepler sweep, with the difference of two end places taken as a vector and its length as the estimate:

| rule, p | runs | estimate of the error of the second run | its true miss | estimate ÷ miss |
|---|---|---|---|---|
| Störmer–Verlet, 2 | 200 and 400 steps | 0.011 144 m | 0.011 075 m | 1.006 |
| Störmer–Verlet, 2 | 400 and 800 steps | 0.002 770 m | 0.002 765 m | 1.002 |
| implicit midpoint, 2 | 400 and 800 steps | 0.003 511 m | 0.003 514 m | 0.999 |
| Runge–Kutta 4, 4 | 400 and 800 steps | 8.66 × 10⁻⁸ m | 7.85 × 10⁻⁸ m | 1.103 |
| Euler, 1 | 100 and 200 steps | 1.77 m | 3.22 m | 0.550 |
| Euler, 1 | 6400 and 12 800 steps | 0.115 m | 0.116 m | 0.992 |

Where the order shows in the runs, the estimate is right to a few parts in a thousand for the second-order rules and to ten per cent for the Runge–Kutta rule, whose observed order, 4.13, is still above 4. The extrapolated place of equation {{num:eq:extrapolated}}, from Störmer–Verlet at 400 and 800 steps, misses the start by 2.2 × 10⁻⁵ m, against 2.8 × 10⁻³ m for the better of the two runs.

Where the order does not show, the estimate fails. Euler's method at 100 and 200 steps an orbit estimates its error at 1.77 m when it is 3.22 m: an estimate that falls short by almost half. The cause is the condition under which equation {{num:eq:richardson}} was derived. If the error in fact goes as h^q with q ≠ p, the true error of the second run is $(x_h − x_{h/2})/(2^q − 1)$, and the estimate errs by the factor

(2^q − 1)/(2ᵖ − 1).  {#eq:wrong-order}

Euler's runs at 100 and 200 steps fell off as $h^{0.51}$; with q = 0.51 and p = 1, equation {{num:eq:wrong-order}} gives $(2^{0.51} − 1)/(2 − 1)$ = 0.42, close to the 0.55 found. An estimate whose order is taken too high falls short, and one whose order is taken too low overstates. The remedy is to check the order before trusting the estimate: three runs at h, h/2 and h/4 give two differences, whose ratio is $2^q$ by {{ref:eq:12/observed-order}}, and the estimate is trusted only when q is near p.

::: example richardson-three-grid
*Certifying Richardson extrapolation on three step sizes.* Suppose three runs of a second-order integrator (Störmer–Verlet, theoretical order p = 2) on one Kepler orbit at N = 200, 400, and 800 steps return end-position misses (relative to the true perihelion) with successive differences |x_{200} − x_{400}| = 0.033 432 m and |x_{400} − x_{800}| = 0.008 310 m.
1. *Observed order check:* Compute q = log₂(0.033 432 / 0.008 310) = log₂(4.023) = 2.008. Because |q − 2| < 0.01, the runs are squarely inside the asymptotic O(h²) regime and Richardson's hypothesis x_h = x + C h² + O(h⁴) is empirically verified.
2. *Error estimate:* Equation {{num:eq:richardson}} gives the error of the 800-step run as 0.008 310 / (2² − 1) = 0.002 770 m, matching the true analytical miss (0.002 765 m) to 0.2 %.
3. *Extrapolated improvement:* Forming x_ext = (4 x_{800} − x_{400})/3 cancels the O(h²) term identically, leaving only the O(h⁴) remainder (~2.2 × 10⁻⁵ m—a 125-fold accuracy boost without shrinking the step further).
:::

::: sim
The solver declares the truncation of a world it steps in this way. A watch on an action world is computed from runs at h, h/2 and h/4 and printed with the window of Richardson around its time, labelled "estimated" (A10.13); `python tools/world.py run worlds/book/PROJECTILE_WITH_DRAG.scene` printed, in a run made this session, the ball's landing at 11.033 141 770 929 s within ±4 × 10⁻¹² s, so labelled. A world with a dissipation keeps a ledger of the energy it loses, integrated by the trapezoid rule with the end correction of Euler–Maclaurin over the same three runs, and judges the balance of its energy by the window of Richardson (`simulation/mechanics/subsystems.py`).
:::

## Stability {#sec:stability}

Equation {{num:eq:global-bound}} allows every error to grow by e^{L T}. Whether errors in fact grow is a property of the rule applied to the equation, and for an oscillation it can be computed exactly. Take the body on a spring, d²x/dt² = −ω² x, the model of every motion near a stable equilibrium. Each of the four rules is linear in the state for this force, so one step multiplies the state (x, v/ω) by a fixed matrix, and the size of the oscillation is multiplied, step after step, by the largest size among the matrix's eigenvalues. Write y = ω h.

Euler's method gives x₁ = x + h v and v₁ = v − ω² h x, the matrix [[1, y], [−y, 1]] on (x, v/ω), with eigenvalues 1 ± i y. Each has the size

|λ| = √(1 + y²) > 1,  {#eq:euler-growth}

and every oscillation grows at every step, whatever the step. Over one period, 2π/y steps, the size grows by $(1 + y²)^{π/y}$, close to $e^{π y}$ for small y. This is the spiral of {{ref:fig:paths}}: the orbit's departures from its ellipse are oscillations, and Euler's method feeds them.

Störmer–Verlet has a matrix of determinant 1, as every composition of kicks and drifts does, and of trace 2 − y². Its eigenvalues have the product 1 and the sum 2 − y², so they are the roots of

λ² − (2 − y²) λ + 1 = 0.

For |2 − y²| < 2, that is for 0 < y < 2, the roots are complex conjugates whose product is 1, so each has the size 1: the oscillation neither grows nor decays. At y = 2 the two roots meet at −1 and the oscillation grows in proportion to the number of steps. For y > 2 the roots are real, one of size

|λ| = (y² − 2 + √((y² − 2)² − 4))/2 > 1,  {#eq:verlet-growth}

and the run explodes. The limit

ω h < 2  {#eq:stability-limit}

is a property of the rule and has nothing to do with the accuracy: at ω h = 1.9 the Störmer–Verlet run keeps the size of its oscillation and gets its phase badly wrong, with three steps and a third to a period.

The implicit midpoint rule multiplies the state by (1 + i y/2)/(1 − i y/2) in the complex form x + i v/ω, and that factor has the size 1 for every y. The Runge–Kutta rule multiplies it by 1 + z + z²/2 + z³/6 + z⁴/24 at z = i y, whose size is

|λ| = √(1 − y⁶/72 + y⁸/576),  {#eq:rk4-growth}

just below 1 for small y, so that every oscillation is damped a little at every step, and above 1 for y > 2√2 = 2.83.

A body of 1 kg on a spring of 1 N/m, ω = 1 rad/s, was stepped by each rule at eight values of ω h from 0.5 to 2.9, forty steps each. The factor per step read from each run agrees with equations {{num:eq:euler-growth}} to {{num:eq:rk4-growth}} to the four figures printed ({{ref:fig:stability}}): Euler's method 1.1180 at ω h = 0.5 and 2.1471 at 1.9; Störmer–Verlet 1 below 2 and 1.2213 at 2.01; the midpoint rule 1 throughout; the Runge–Kutta rule 0.8009 at 1.9, 0.9307 at 2.8 and 1.1931 at 2.9.

::: figure stability
{{svg:intb.stability}}
The factor by which one step multiplies the size of an oscillation d²x/dt² = −ω² x, against ω h, for the four rules: the closed forms (lines) and the factors read from runs of the spring at eight steps (rings). Euler's method (amber) grows at every step; Störmer–Verlet (blue) keeps the size exactly up to ω h = 2 and grows fast beyond; the implicit midpoint rule (green) keeps it at every step; the Runge–Kutta rule (pink) damps it below ω h = 2.83 and grows above.
:::

::: sim
The spring runs are the world `worlds/book/SPRING_STABILITY.scene`, stepped by each of the four rules at the eight values of ω h, forty steps each.
:::

A stiff spring is where the limit binds. A mass of 0.1 kg on a spring of 10⁴ N/m has ω = √(10⁵) s⁻¹ = 316 s⁻¹, and Störmer–Verlet must take steps shorter than 2/ω = 6.3 ms, whatever accuracy the rest of the world needs; the implicit midpoint rule has no such limit, at the price of solving an equation at every step.

::: example stiff-oscillator-stability
*Comparing stability ceilings and amplitude growth across four integrators.* For the stiff spring m = 0.1 kg, k = 10⁴ N/m (ω = 316.23 s⁻¹, period T = 2π/ω = 19.87 ms), evaluate a step size h = 5.0 ms (y = ω h = 1.581):
- *Forward Euler:* |λ| = √(1 + y²) = √(3.500) = 1.871 per step. Over just one period (4 steps), the amplitude inflates by 1.871⁴ = 12.25×, destroying the solution immediately.
- *Störmer–Verlet:* Since y = 1.581 < 2, |λ| = 1 identically—amplitude stays bounded forever! Increasing h slightly to 6.5 ms pushes y = 2.055 > 2, switching to a real root |λ| = 1.592 and triggering exponential explosion.
- *RK4:* Since y = 1.581 < 2√2 = 2.828, |λ| = √(1 − y⁶/72 + y⁸/576) = 0.923: the run stays stable, but loses 7.7 % of its amplitude every step (27 % per period!) due to numerical damping.
- *Implicit midpoint:* |(1 + i y/2)/(1 − i y/2)| = 1 for *every* h > 0, preserving exact harmonic energy even at h = 20 ms (y = 6.32 > 2√2), though phase lags by (arctan(y/2) − y/2).
:::

## The energy over long runs {#sec:drift}

The table at the head of this interlude gave the change of the energy after one orbit. Over many orbits the four rules part company in kind as well as in size ({{ref:fig:energy}}). Over ten orbits at 100 steps an orbit, Euler's run gains 0.57 J and is unbound, with a positive energy, after the eighth perihelion. The energy of the Runge–Kutta run falls by 1.5 × 10⁻⁵ J an orbit, the same amount each orbit, a drift in proportion to the time. The energies of the Störmer–Verlet and implicit midpoint runs rise or fall by up to 5.4 × 10⁻³ and 6.6 × 10⁻³ J at each perihelion and come back after it, with no drift in ten orbits.

At 50 steps an orbit and over a hundred orbits the difference decides which rule to use. The Runge–Kutta rule, the most accurate over one orbit, has lost 0.048 J by the hundredth, about a tenth of the binding energy, and loses more with every orbit. Störmer–Verlet's error has stayed between 0 and +0.022 J, and the midpoint rule's between 0 and −0.027 J, for all hundred orbits.

::: figure energy
{{svg:intb.energy_long}}
The energy of the ellipse less its starting value, −0.5 J, over a hundred orbits at 50 steps an orbit. Störmer–Verlet (blue) and the implicit midpoint rule (green) depart from it at each perihelion and return; the Runge–Kutta rule (pink) loses 4.8 × 10⁻⁴ J an orbit, steadily.
:::

The two rules that keep the energy within bounds share a property that the other two lack: each step is a canonical transformation of the phase space, which keeps its areas, as the exact flow of a Hamiltonian system does. Such a rule is called symplectic. A symplectic rule follows exactly, to within terms smaller than any power of h, the flow of a modified energy that differs from the true one by a term of the order of hᵖ; the true energy therefore oscillates about a fixed level and does not drift, over times that grow exponentially as the step shrinks.[@hairer2003geometric, §§4–5] The proof uses Hamiltonian phase space and is the subject of Interlude D. The Runge–Kutta rule is not symplectic; its error of energy, small at each step, has one sign, and adds up.

## How each error enters a declared range {#sec:declared}

A computed number is printed with a range, and each of the errors met here enters it in its own way:

| error | its size | how it enters the range | label |
|---|---|---|---|
| rounding of each operation | at most u = 2⁻⁵³ of each result | the arithmetic rounds the ends of every enclosure outward (Interlude A) | proven |
| truncation under a force that does not change along the step | ½ h² a in each step of Euler's method, zero for Störmer–Verlet | added at each step from the closed form of the local error | proven |
| truncation under a general force | C hᵖ, of the order of the step to the rule's power | Richardson's estimate from runs at h, h/2 and h/4, the order checked from the same three | estimated |
| instability | growth by a factor above 1 a step | no range: a run outside the stability limit is refused or rerun at a smaller step | — |
| model error (a uniform pull for the planet's, a constant drag coefficient) | the first term the model drops | stated beside the run with the model it belongs to | estimated |

The first two rows are proven: no run can leave them. The third is the weak one. Richardson's estimate is right where the order shows in the runs and falls short where it does not, as Euler's method on the ellipse showed at 100 steps an orbit. A range built from it is labelled as estimated, and trusted when the three runs show the rule's order. The rule that follows for every run of the book is the one the Kepler sweep makes plain: the step is taken small enough that the estimated truncation is below the last figure printed, and the order read from the runs is the order of the rule.

::: sim
In the general solver, lowered `.scene` actions and force laws avoid finite-difference cancellation altogether by evaluating exact derivatives through forward-mode dual numbers (`mathematics/analysis/duals.py`) and symbolic Euler–Lagrange differentiation (`simulation/language/lowering/`). Both pure-Python reference runs and compiled ISO C99 + OpenMP native binaries (`simulation/api/engineering.py`) step identical equations, verified by `compare_python_vs_c` and convergence-order checks (`asme_vv20_gci`).
:::

## Problems

::: problem central-quotient derivation
Show that the central quotient (φ(r + h) − φ(r − h))/(2h) has a truncation of the order of h², and find the step that makes the sum of its truncation and rounding least, for φ = −G M/r at r = 10 m with G M = 66.743 m³/s².
::: shows
The terms in h² of the two Taylor series cancel, leaving a truncation of at most h² |φ‴|/6 with φ‴ = 6 G M/r⁴; the rounding is at most u |φ|/h; the sum is least near $h = (u |φ| r⁴/(2 G M))^{1/3}$, about 5 × 10⁻⁶ m, with an error of the order of $u^{2/3}$: about two thirds of the digits.
:::

::: problem verlet-two-step derivation
Eliminate the velocities from Störmer–Verlet and show that the places obey $𝐫_{n+1} − 2𝐫_n + 𝐫_{n−1} = h² 𝐚(𝐫_n)$. Explain why this is a difference quotient for the second derivative, and find its truncation.
::: shows
From $𝐯_{n+½} = 𝐯_{n−½} + h 𝐚(𝐫_n)$ and $𝐫_{n+1} − 𝐫_n = h 𝐯_{n+½}$; by Taylor's theorem $(𝐫(t + h) − 2𝐫(t) + 𝐫(t − h))/h² = d²𝐫/dt² + (h²/12) d⁴𝐫/dt⁴ + …$.
:::

::: problem richardson-euler computational
From the landing places of {{ref:ch:12}}'s musket ball by Euler's method, 441.893 m at 0.04 s, 441.752 m at 0.02 s and 441.681 m at 0.01 s, estimate the error of the last run by equation {{num:eq:richardson}} with p = 1, form the extrapolated value, and check the order from all three.
::: shows
0.071 m; 441.610 m, against 441.609 m by RK4 at 0.001 s; q = log₂(0.1404/0.0712) = 0.98.
:::

::: problem stiff estimate
A mass of 0.1 kg on a spring of 10⁴ N/m is stepped by Störmer–Verlet. Find the largest step that keeps the oscillation bounded, and the number of steps a period at that step. What happens at the same step with the implicit midpoint rule?
::: shows
ω = 316 s⁻¹, h < 6.3 ms; a period of 19.9 ms takes π steps; the midpoint rule keeps the size at any step, with the phase wrong.
:::

::: problem rk4-damping computational
From equation {{num:eq:rk4-growth}}, by what factor does the Runge–Kutta rule damp an oscillation over one period at 100 steps a period? Compare with the energy lost an orbit in the Kepler run at 100 steps an orbit, and say why the two need not agree.
::: shows
y = 2π/100 = 0.0628, |λ| = 1 − y⁶/144 = 1 − 4.3 × 10⁻¹⁰ a step, about 4 × 10⁻⁸ a period in size; the orbit's loss, 3 × 10⁻⁵ of its energy an orbit, is larger, because near the perihelion the ellipse's motion turns fast beside the step, far from the gentle oscillation of the linear model.
:::

## Further reading

- Ernst Hairer, Syvert P. Nørsett and Gerhard Wanner, *Solving Ordinary Differential Equations I*, 2nd ed. (1993), Chapters I and II: local and global error, the order conditions of the Runge–Kutta rules, and Richardson's extrapolation.
- Ernst Hairer, Christian Lubich and Gerhard Wanner, "Geometric Numerical Integration Illustrated by the Störmer–Verlet Method", *Acta Numerica* 12 (2003): the method's history, its symplecticity and its long-time energy.
- Leonhard Euler, *Institutiones calculi integralis*, Volume I (1768), Section II, Chapter 7, §§650–663, in Ian Bruce's translation with the Latin beside it: the first stepping rule, its error, and the rule of the Taylor series.
- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (2002), Chapters 1 to 3: rounding and its accumulation.
