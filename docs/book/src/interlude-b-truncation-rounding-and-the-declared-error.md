# Truncation, rounding and the declared error

Ask a computer for the slope of the potential φ(r) = −G M / r at r = 10 m, with G M = 66.743 m³/s², and give it only the means to evaluate φ. The exact slope is G M / r² = 0.66743 m/s². The obvious method takes a small step h and forms the difference quotient

(φ(r + h) − φ(r)) / h.  {#eq:quotient}

With h = 1 m the quotient errs by 0.061 m/s², nine per cent. With h = 10⁻⁴ m it errs by 6.7 × 10⁻⁶ m/s². With h = 10⁻⁷ m it errs by 1.3 × 10⁻⁸ m/s², and that is the best it does: at h = 10⁻¹⁰ m the error has grown again to 5.6 × 10⁻⁷ m/s², and at h = 10⁻¹⁴ m to 0.043 m/s² ({{ref:fig:quotient}}). Two errors are at work, one that shrinks with the step and one that grows as the step shrinks, and the arithmetic of binary64 cannot be made to give more than about half its digits by this route.

The two are the subject of this interlude. *Truncation* is what a formula leaves out of the mathematics it stands for: the curvature the difference quotient ignores, or the change in the pull that a step of an integrator does not follow. *Rounding* is what the machine leaves out of the formula's arithmetic, the subject of {{ref:ch:1}} and {{ref:ch:IA}}. Part III's integrators commit both at every step, and the engine's ranges must hold the motion in spite of both. The interlude derives the size of each, the order of a method and how a step's error becomes a run's ({{ref:sec:local}} and {{ref:sec:global}}), Richardson's estimate with its conditions ({{ref:sec:extrapolation}}), the stability that decides whether errors grow or stay bounded ({{ref:sec:stability}}), and closes on how each enters the engine's declared error ({{ref:sec:declared}}).

## Two errors in one quotient {#sec:quotient}

We bound the truncation first. Taylor's theorem with the remainder in Lagrange's form gives, for some ξ between r and r + h,

φ(r + h) = φ(r) + h φ′(r) + ½ h² φ″(ξ),  {#eq:taylor-remainder}

so the quotient differs from the slope by ½ h φ″(ξ). For φ = −G M / r, φ″ = −2 G M / r³, largest in size at the near end, and for h > 0 the truncation is at most

|truncation| ≤ G M h / r³.  {#eq:quotient-truncation}

It is proportional to h, and it is proven: at h = 1 m the bound is 0.0667 m/s² against the error of 0.0607 m/s².

The rounding comes from evaluating φ twice and subtracting. Each evaluation is correct to a few units in the last place of |φ| = 6.67 J/kg, about 10⁻¹⁵ J/kg, and the subtraction of two nearly equal numbers keeps those absolute errors while the difference itself shrinks with h. Divided by h, they give an error of order u |φ| / h, u = 2⁻⁵³ the unit roundoff: inversely proportional to h. The total error is roughly

E(h) = G M h / r³ + 2 u |φ| / h,  {#eq:quotient-total}

least where the two terms are equal, at h* = √(2 u |φ| r³ / (G M)) ≈ 1.5 × 10⁻⁷ m, where E is about 2 × 10⁻⁸ m/s². The engine's run found its least error, 1.3 × 10⁻⁸ m/s², at h = 10⁻⁷ m. Since h* is of the order √u, the best the quotient can do is to keep about half the sixteen digits binary64 holds.

::: figure quotient
{{svg:ch08.difference_quotient}}
The error of the difference quotient (equation {{ref:eq:quotient}}) for the slope of φ = −G M / r at 10 m, against the step h, on log scales. The black dots are the errors against the exact G M / r²; the dashed pink line is the truncation bound G M h / r³; the blue line is the radius of the range the engine's arithmetic gives the quotient, which bounds the rounding. For large h the error follows the truncation bound; for small h it lies under the blue line, and it is least, 1.3 × 10⁻⁸ m/s², near h = 10⁻⁷ m.
:::

The engine computes the quotient's rounding without estimating it. Worked in its arithmetic, each evaluation of φ carries a range that holds every rounding, and the quotient's range is wider in proportion to 1/h: its radius is the blue line of {{ref:fig:quotient}}, always above the error once the step is small enough for rounding to dominate. The truncation it cannot see; a range for the slope must add equation {{ref:eq:quotient-truncation}} by hand. That is the general shape of what follows. Rounding the engine proves by interval arithmetic; truncation has to be bounded from the mathematics, or estimated. {{ref:ch:9}} avoids both for slopes, with dual numbers, which carry the derivative exactly and leave only rounding.

::: figure quotient-applet
{{applet:ch08.quotient}}
Interactive. The difference quotient for the slope of φ = −G M / r at 10 m, in the engine's arithmetic, for steps from 1 m to 10⁻¹⁶ m. Slide the step down from 1 m and watch the error fall with the truncation bound, then, past 10⁻⁷ m, rise with the range's radius. At every step the range widened by the truncation bound holds the exact slope.
:::

## Local error and the order of a method {#sec:local}

An integrator's truncation is found the same way, from Taylor's theorem. Let x(t) be the exact motion under the acceleration a(x), and write ȧ for the rate at which the acceleration changes along it. Over one step,

x(t + h) = x + v h + ½ a h² + ⅙ ȧ h³ + O(h⁴),  v(t + h) = v + a h + ½ ȧ h² + O(h³).  {#eq:exact-step}

The *local error*{{define:local error}} of a method is the difference between its step and equation {{ref:eq:exact-step}} from the same start. Forward Euler's step, x + v h and v + a h, misses ½ a h² on the place and ½ ȧ h² on the velocity: a local error of order h². Symplectic Euler's place, x + (v + a h) h = x + v h + a h², overshoots by ½ a h², and its local error is also of order h². Velocity Verlet's place, x + v h + ½ a h², is right through h²; its velocity, v + ½ (a + a(x₁)) h, uses a(x₁) = a + ȧ h + O(h²), so it equals v + a h + ½ ȧ h² + O(h³), right through h² as well. Verlet's local error is of order h³.

A method whose local error is of order h^{p+1} has *order* p. Under a constant acceleration ȧ = 0, and Verlet's step is exact; the Euler methods' place errs by exactly ½ a h² per step, the truncation the engine declares in that case and proves (A5.6).

## From one step to a run {#sec:global}

A run of N steps to the time t = N h accumulates the local errors, and each is carried forward by the steps that follow. Let e_n be the error after n steps, and suppose the method's step is Lipschitz in the state with constant 1 + L h: two states a distance d apart are at most (1 + L h) d apart after a step. Let τ bound the local error. Then

|e_{n+1}| ≤ (1 + L h) |e_n| + τ,  {#eq:error-recurrence}

and since e₀ = 0, summing the geometric series,

|e_N| ≤ τ ((1 + L h)^N − 1) / (L h) ≤ (τ / (L h)) (e^{L t} − 1).  {#eq:global-bound}

With τ of order h^{p+1}, the *global error*{{define:global error}} after a fixed time is of order hᵖ: one power of h is lost to the number of steps, t/h. That is why a method of local order h³ is called second order, and why halving Verlet's step quarters its error after one period ({{ref:fig:8/halving}}).

The factor e^{L t} is the price of the bound's generality. It allows every error to grow at the fastest rate the equations permit, and in an orbit L is of the order of ω, so the bound grows by e^{2π} ≈ 535 a turn. Tier 5's World meets the same growth in its proven part, where it appears as the wrapping effect, and tames it by following the error in a frame that turns with the motion (`docs/tier_notes/tier5.md`, "The rest, carried").[@hairer1993solving, sec. I.14] The errors of a symplectic method in an orbit grow far more slowly than equation {{ref:eq:global-bound}} allows, the energy's not at all; the bound is true and loose.

## Richardson's estimate, and when it holds {#sec:extrapolation}

{{ref:ch:8}} derived the estimate from the expansion x_h − x = C hᵖ + O(h^{p+1}). Two consequences follow from the same algebra. The estimate of the error is

x_h − x ≈ (x_h − x_{h/2}) 2ᵖ / (2ᵖ − 1),  {#eq:richardson-again}

and the improved value

x ≈ x_{h/2} + (x_{h/2} − x_h) / (2ᵖ − 1),  {#eq:extrapolated}

whose error is of order h^{p+1}. Richardson called the second the deferred approach to the limit: the limit h → 0 is approached by computing at two finite steps and extrapolating.[@richardson1927deferred] The engine declares the first, taken one column further with a third run ({{ref:ch:8}}, equation {{ref:eq:8/richardson-table}}); it keeps its answer at the run, because a value moved by an estimate would no longer be the run the ranges were built about.

The estimate rests on three conditions. The error must have an expansion in powers of h, which holds where the motion is smooth over the step. The leading term must dominate, which holds once h is small enough. And p must be the exponent the error in fact follows. Each can fail, and {{ref:ch:8}} met two failures.

When the error falls as h^q with q ≠ p, the true error is (x_h − x_{h/2}) 2^q / (2^q − 1), and the estimate is off by the ratio

(2ᵖ / (2ᵖ − 1)) / (2^q / (2^q − 1)).  {#eq:wrong-order}

Symplectic Euler is of order 1, so equation {{ref:eq:richardson-again}} takes the factor 2; on a circle, after whole periods, its error falls as h², for which the factor is 4/3, and the estimate overstates the miss by 2 / (4/3) = 1.5, as the applet of {{ref:fig:8/integrators-applet}} shows. An overestimate is safe. Forward Euler's first step on a circle errs across the track by r θ³/6, θ = ω h, a term of third order that the two runs at h and h/2 do not separate: both reach the same place across the track. The two-run estimate falls short there, and the World's range built from it failed to hold the circle from the first step. An underestimate is a failure of the range. A third run, at h/4, takes the second term of the expansion out as well, and its size, the error of the two-run estimate, serves as the margin for what is left ({{ref:fig:8/declared}}). The engine labels the truncation as estimated wherever it rests on Richardson's extrapolation (A5.6).

## Stability {#sec:stability}

Whether errors grow or stay bounded is a property of the method applied to the equation, and for an oscillation it can be computed exactly. Take the harmonic pull a = −ω² x, the model of any motion near a stable equilibrium, and of an orbit's small departures from its circle. One step of a linear method multiplies the state (x, v) by a matrix; the sizes of its eigenvalues decide everything. For forward Euler the matrix is [[1, h], [−ω² h, 1]], with eigenvalues 1 ± i ω h, each of size

|λ| = √(1 + ω² h²) > 1.  {#eq:euler-growth}

Every oscillation grows at every step, whatever the step: forward Euler is unstable for undamped oscillation at every h. Over a period of 2π/(ω h) steps the growth is (1 + ω² h²)^{π/(ω h)} ≈ e^{π ω h}, which is the spiral of {{ref:ch:8}}.

For symplectic Euler the matrix is [[1 − ω² h², h], [−ω² h, 1]]; Verlet's has the same trace and determinant. Its determinant is 1, as {{ref:ch:8}} proved for any composition of kicks and drifts, so the eigenvalues' product is 1, and their sum is the trace, 2 − ω² h². The characteristic equation λ² − (2 − ω² h²) λ + 1 = 0 has complex roots of size exactly 1 when |2 − ω² h²| ≤ 2, that is when

ω h ≤ 2.  {#eq:stability-limit}

Below that limit an oscillation neither grows nor decays; above it one eigenvalue exceeds 1 in size and the run explodes ({{ref:fig:stability}}). The satellite of {{ref:ch:8}}, at ω h = 0.063, is thirty times inside the limit. A stiff spring in {{ref:ch:13}}, with ω large, can be stepped by Verlet only at h < 2/ω.

::: figure stability
{{svg:ch08.stability}}
The factor by which one step multiplies the size of an oscillation x″ = −ω² x, against ω h. Forward Euler's, √(1 + ω² h²), exceeds 1 for every step. Symplectic Euler's and Verlet's is exactly 1 up to ω h = 2, the stability limit of equation {{ref:eq:stability-limit}}, and grows rapidly beyond it.
:::

## How each error enters a range {#sec:declared}

The engine's declared error is the sum of what it proves and what it estimates, each labelled. The following table gathers the sources of error met in Parts I to III, and how each enters a body's range.

| Error | Size | How it enters the range | Status |
|---|---|---|---|
| rounding of each operation | u = 2⁻⁵³ of the result | interval arithmetic rounds every radius up ({{ref:ch:1}}, {{ref:ch:IA}}) | proven |
| a measured input (G, a planet's G M) | three standard uncertainties | the inputs' derivatives, carried by dual numbers, with the second order and a bound on the rest (A5.23 to A5.25) | proven |
| the World's own float sums | γ_n s, γ_n = n u / (1 − n u) | added to the rest[@higham2002accuracy, lemma 3.1] | proven |
| truncation, uniform field | ½ a h² a step for either Euler, 0 for Verlet | added at each step (A5.6) | proven |
| truncation, a pull that depends on place | C hᵖ + D h^q | Richardson's table from runs at h, h/2 and h/4, equation {{ref:eq:8/richardson-table}} (A5.6) | estimated |
| a uniform field standing in for a planet's | g h²/R | added to the closed form's range (A5.21, {{ref:ch:7}}) | proven |

Every entry but one is proven. The estimated truncation is the declared error's weak part. {{ref:ch:8}} showed the two-run estimate fail for forward Euler, and the table's second column hold the closed form while the run's error is small beside the orbit; once forward Euler's run has left the orbit, on a coarsely stepped ellipse or on the circle after enough turns, its range can miss. The repair is known: each step's local error is the remainder of the Taylor expansion of equation {{ref:eq:exact-step}}, and the World already carries a box that holds every place the true run can reach; bounding the third derivative of the motion over that box would bound the truncation of each step, and equation {{ref:eq:error-recurrence}}, worked with the step's Jacobian in place of 1 + L h, would carry it. Interval methods for differential equations do this, at a cost, in the mean value form of Moore and in Lohner's method.[@moore2009introduction, sec. 6.4] It is the open step of Tier 5.

## Conclusion {-}

Truncation falls as a power of the step and rounding grows as the step shrinks, so a computation has a best step and a floor below which it cannot go; for a difference quotient in binary64 the floor is about half the digits. A method of local order h^{p+1} has global error of order hᵖ, and Richardson's estimate recovers that error from two runs when the error has the order assumed; when it falls faster the estimate is safe, and when a higher-order term dominates the estimate falls short. A third run takes the next term out, and the engine declares the error from three. Forward Euler multiplies every oscillation by √(1 + ω² h²) per step; symplectic Euler and Verlet preserve its size exactly below ω h = 2. The engine proves its rounding, its inputs' effect and its truncation under a uniform field, and it estimates the truncation of an orbit, labelled as estimated. Interlude D returns to the symplectic methods with the theory of the modified Hamiltonian, which explains why their energy error stays bounded for exponentially long times.

## Problems

::: problem two-errors conceptual
In {{ref:fig:quotient}} the error at h = 10⁻¹⁴ m is 0.043 m/s², and at h = 10⁻¹⁶ m it equals the slope itself. Explain the second figure from the arithmetic of binary64.
::: shows
That at h = 10⁻¹⁶ m, r + h rounds to r (the spacing of binary64 at 10 is 1.8 × 10⁻¹⁵), so the two evaluations of φ are equal and the quotient is 0, an error of the whole slope.
:::

::: problem central-quotient derivation
Show that the central quotient (φ(r + h) − φ(r − h)) / (2h) has truncation of order h², and find the step that minimizes its total error and the least error, in the form of equation {{ref:eq:quotient-total}}.
::: shows
The odd terms of the Taylor series cancelling, truncation h² |φ‴| / 6; total h² |φ‴| / 6 + u |φ| / h; the least at h of order u^{1/3}, near 10⁻⁵ m here, with an error of order u^{2/3}, about two-thirds of the digits.
:::

::: problem verlet-local derivation
Expand velocity Verlet's step in h and confirm that its local error on the place and the velocity is of order h³; find the coefficient of h³ in the place's local error.
::: shows
x₁ = x + v h + ½ a h² against x + v h + ½ a h² + ⅙ ȧ h³, a local error of −⅙ ȧ h³; the velocity's error of order h³ from a(x₁) = a + ȧ h + ½ ä h² + ….
:::

::: problem geometric derivation
Derive equation {{ref:eq:global-bound}} from equation {{ref:eq:error-recurrence}}, and show that the inequality (1 + L h)^N ≤ e^{L N h} holds for every L h ≥ 0.
::: shows
The sum τ Σ_{k=0}^{N−1} (1 + L h)^k as a geometric series, and ln(1 + y) ≤ y for y ≥ 0.
:::

::: problem wrong-order estimate
A method of order 2 is applied to a problem whose error in fact falls as h⁴ after whole periods. By what factor does Richardson's estimate with p = 2 misstate the error? And one of order 1 whose error falls as h³?
::: shows
From equation {{ref:eq:wrong-order}}, (4/3)/(16/15) = 1.25, an overestimate; and 2/(8/7) = 1.75.
:::

::: problem stiff estimate
A mass of 0.1 kg on a spring of stiffness 10⁴ N/m is stepped by velocity Verlet. Find the largest step that keeps the oscillation bounded, and the number of steps per period at that step.
::: shows
ω = √(k/m) = 316 s⁻¹, h < 2/ω = 6.3 ms; at the limit a period of 2π/ω = 19.9 ms takes π steps, a run at the edge of stability and far from accurate.
:::

::: problem quotient-range computational
In Python, with the engine's `Quantity`, form the difference quotient of equation {{ref:eq:quotient}} at h = 10⁻³, 10⁻⁷ and 10⁻¹¹ m, and widen each range by the bound of equation {{ref:eq:quotient-truncation}}. Confirm that each widened range holds 0.66743 m/s², and say which part of the widened radius dominates at each step.
::: shows
The three quotients with their radii; the truncation dominating at 10⁻³ m, the two comparable near 10⁻⁷ m, and the rounding radius dominating at 10⁻¹¹ m; each widened range holding the exact slope.
:::

::: problem euler-stability computational
In the applet of {{ref:fig:8/integrators-applet}}, run forward Euler for 10 periods at 400 steps a period and read the energy change. Predict it from equation {{ref:eq:euler-growth}}, treating the orbit's departures as an oscillation at the orbital frequency, and compare.
::: shows
A growth of the oscillation's size by about e^{π ω h} a period, with ω h = 2π/400, a factor of about 1.05 a period and 1.6 over ten, so an energy change of order tens of per cent; the applet's 48 %, of that order, the estimate being rough because the orbit's frequency falls as it widens.
:::

## Further reading

- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (2002), Chapters 1 to 3: rounding, its accumulation in sums, and the difference quotient's two errors.
- Ernst Hairer, Syvert P. Nørsett and Gerhard Wanner, *Solving Ordinary Differential Equations I*, 2nd ed. (1993), Sections II.3 and I.14: local and global error, convergence, and the variational equation.
- Ernst Hairer, Christian Lubich and Gerhard Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), Chapter I: stability of symplectic methods for oscillations.
- Ramon E. Moore, R. Baker Kearfott and Michael J. Cloud, *Introduction to Interval Analysis* (2009), Chapters 6 and 10: interval methods for differential equations, the mean value form and Lohner's method.
- Lewis Fry Richardson and J. Arthur Gaunt, "The Deferred Approach to the Limit" (1927).
