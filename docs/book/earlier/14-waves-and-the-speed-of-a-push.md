# Waves, and the speed of a push

In 2012 R. C. Cross and M. S. Wheatland{{index:Cross, R. C.}}{{index:Wheatland, M. S.}} of the University of Sydney hung a plastic slinky from a tripod by its top turns, let it go, and filmed the fall at 300 frames a second. The slinky had a mass of 48.7 g and 39 turns, and it hung 1.14 m long. Its top fell at once. Its bottom stayed where it was. The turns collapsed onto the falling top one after another, from the top down, and the bottom turn did not move until the collapsed stack reached it, 0.27 s after the release. That time comes from the fit of their model to the film, and is set largely by the collapse read from the frames; they take the interval between their readings, 0.01 s, as its standard uncertainty.[@cross2012slinky, 1, 12–16] {{experiment:cross2012-slinky}} {{chronology:cross2012-slinky}} A rigid body let go from rest in the Earth's pull falls ½ g t² = 0.358 m in 0.27 s. The bottom of the slinky fell nothing.

The bottom waits because nothing has told it that the top was released. Below the collapse front each turn still hangs between the tension above it and the weight below it, exactly as before the release, and is in balance; the release is news that has to cross the slinky, and the slinky carries it at a finite speed. The treatment of contact between rigid bodies took every body as rigid, a push at one place moving every other place at the same instant, and called that the limit of a material in which sound travels infinitely fast. This chapter computes the finite speed. It builds a body from masses and springs, finds the waves such a chain carries and the speed at which a push travels along it, takes the limit of a fine chain to reach the wave equation of a continuous body, and works the speed of sound in a steel bar and in air, where Newton's{{index:Newton, Isaac}} calculation in the Principia fell a sixth short of the measured speed until Laplace{{index:Laplace, Pierre-Simon}} found the missing heat in 1816. Then it returns to the slinky, derives the time its bottom waits and sets it beside the film, and closes by recovering the rigid body as the limit of an elastic one, with a bound on the error of treating a real bar as rigid.

The order is logical: the chain, its continuum limit, the speeds in solids and in air, the slinky, the rigid limit. The history enters where its physics does, and each historical statement is shown in its own form beside the modern one. Two threads of the book carry the chapter. Thread 3, action at a distance: the contact forces of Chapters 10 to 12 acted across a body at once, and here they act at the speed of sound. Thread 5, the history, runs from Newton's pulses through d'Alembert's{{index:Alembert, Jean le Rond d'}} vibrating string of 1747 and Laplace's correction to the cannon shots of 1823 and the slinky of 2012. From {{ref:ch:13}} the chapter takes a single result: a mass m on a spring of stiffness k oscillates at the angular frequency ω₀ = √(k/m), whatever its amplitude, as long as the spring keeps to Hooke's law.

{{ref:fig:chronology}} sets out the people and results of the chapter.

::: figure chronology
{{svg:ch14.chronology}}
The chapter's chronology, from the third edition of Newton's Principia in 1726 to the filmed slinky of 2012. Each date is the one its source prints; Euler's is the year his paper was written, as the Euler Archive records it.
:::

## A chain of masses {#sec:chain}

Take N equal masses m in a line, a apart at rest, each joined to the next by a spring of stiffness k. Let uⱼ(t) be the displacement of the j-th mass from its place at rest, along the line. The chain's state is then a list of N numbers at each instant, one function of time for each mass. The spring between masses j and j + 1 is stretched by uⱼ₊₁ − uⱼ and pulls mass j forward with the force k (uⱼ₊₁ − uⱼ); the spring behind pulls it back with k (uⱼ − uⱼ₋₁). Newton's second law for mass j is

m d²uⱼ/dt² = k (uⱼ₊₁ − uⱼ) − k (uⱼ − uⱼ₋₁).  {#eq:chain}

Every term is linear in the displacements, so the sum of two solutions is a solution: the principle of {{define:superposition}} holds for the chain, and a complicated motion can be built from simple ones. The simplest are travelling waves. Try uⱼ = A cos(q j a − ωt), a wave of {{define:wavenumber}} q, wavelength 2π/q, and angular frequency ω. Write θ = q j a − ωt. The two neighbours are A cos(θ + qa) and A cos(θ − qa). The sum formula for the cosine gives cos(θ + qa) + cos(θ − qa) = 2 cos θ cos qa, and 1 − cos qa = 2 sin²(qa/2), so

uⱼ₊₁ − 2uⱼ + uⱼ₋₁ = 2A cos θ (cos qa − 1) = −4A sin²(qa/2) cos θ.

The left side of {{ref:eq:chain}} is −m ω² A cos θ. The two sides agree for every j and every t when m ω² = 4k sin²(qa/2), that is when

ω(q) = 2 √(k/m) |sin(qa/2)|.  {#eq:dispersion}

Equation {{num:eq:dispersion}} is the chain's {{define:dispersion relation}}: the frequency at which a wave of each wavenumber oscillates. Three of its features matter. First, it is periodic in q with period 2π/a, because a wave of wavenumber q + 2π/a gives every mass the same displacement as a wave of wavenumber q: cos((q + 2π/a) j a − ωt) = cos(q j a + 2π j − ωt). Between masses the two waves differ, but there is nothing between the masses to show it. The shortest wavelength a chain can carry is therefore 2a, with neighbouring masses in opposite phase, at qa = π. Second, there is a highest frequency, $ω_max$ = 2√(k/m), reached at that shortest wave; a mass shaken faster than $ω_max$ cannot launch a wave at all, and its push dies away along the chain, the faster the farther its frequency lies above $ω_max$. Third, the crest of a wave of wavenumber q travels at the {{define:phase speed}} ω/q, while a pulse made of waves with wavenumbers near q travels at the {{define:group speed}}, the derivative

dω/dq = a √(k/m) cos(qa/2),  {#eq:group}

for 0 < qa < π. Both speeds depend on q, so a pulse made of many wavelengths spreads as it goes: the chain is dispersive. For long waves, qa ≪ 1, sin(qa/2) is close to qa/2, the relation becomes ω = a √(k/m) q, and every long wave travels at the one speed

c = a √(k/m).  {#eq:chain-speed}

The shortfall of the long waves is bounded. For 0 ≤ y ≤ π/2 the series for the sine alternates with terms that decrease, so y − y³/6 ≤ sin y ≤ y, and the phase speed falls short of c by a share 1 − sin(y)/y ≤ y²/6 with y = qa/2, that is by at most (qa)²/24. The group speed falls short by 1 − cos y ≤ y²/2, at most (qa)²/8.

{{ref:fig:dispersion}} draws equation {{num:eq:dispersion}} for a chain, and the straight line ω = c q that the long waves follow. The two part company where the wavelength becomes comparable with a few spacings.

::: figure dispersion
{{svg:ch14.dispersion}}
The chain's dispersion relation, ω/$ω_max$ = |sin(qa/2)| (solid, blue), against the long-wave line ω = c q (dashed, pink), for qa from 0 to π. The dots are the six normal modes of a free chain of six beads, at qa = nπ/6 for n = 0 to 5: the highest, n = 5, oscillates at 0.966 $ω_max$, where the line would give 1.31 $ω_max$. The frequencies are computed by the chain's closed forms with their ranges, each a few parts in 10¹⁶.
:::

A chain of finite length has ends, and the ends select standing waves from the travelling ones. Consider a chain whose two ends are free, with no spring beyond the first and the last mass. The first mass obeys m ü₁ = k (u₂ − u₁), which is equation {{num:eq:chain}} with an imaginary mass u₀ beside it that moves with u₁, so that the missing spring is never stretched. The standing wave uⱼ = A cos(q (j − ½) a) cos ωt satisfies u₀ = u₁, since cos(−qa/2) = cos(qa/2), and satisfies the bulk equation for every q with ω from {{ref:eq:dispersion}}. The far end asks the same, $u_{N+1} = u_N$, that is cos(q(N + ½)a) = cos(q(N − ½)a), which holds when sin(qNa) sin(qa/2) = 0, so qNa = nπ for a whole number n. The free chain's {{define:normal mode|normal modes}} are therefore

ω_n = 2 √(k/m) sin(nπ/(2N)),  uⱼ ∝ cos(nπ (2j − 1)/(2N)),  n = 0, 1, …, N − 1.  {#eq:free-modes}

The mode n = 0 has ω₀ = 0: the whole chain moves as one, the translation that a free body allows. The shapes of different modes are orthogonal, Σⱼ cos(nπ(2j − 1)/(2N)) cos(n′π(2j − 1)/(2N)) = 0 for n ≠ n′, so any starting state of the chain is a unique sum of modes, its share in each found by projection, and each mode then oscillates as a single oscillator of {{ref:ch:13}} at its own $ω_n$. The chain's motion from any start is a sum of N harmonic closed forms.

::: example beads How many beads make a steel bar
A steel bar 1 m long and of 1 kg is modelled as N beads of 1/N kg, a = 1/N m apart, joined by springs chosen so that the long waves travel at the speed the handbook gives for sound along a thin bar of mild steel, 5200 m/s.[@crc-sound] The question is how many beads the model needs before its lowest note is that of the continuous bar.

The strategy is to read the lowest note from {{ref:eq:free-modes}} with n = 1, write it in terms of c, and bound its shortfall. With k/m = (c/a)² and L = Na, the lowest mode has ω₁ = 2(c/a) sin(π/(2N)), so f₁ = ω₁/2π = (c/2L) sin(x)/x with x = π/(2N). The continuous bar's lowest note, found in {{ref:sec:continuum}}, is c/2L = 2600 Hz.

Six beads give x = 0.2618 and f₁ = 2570.40 Hz, 1.14 per cent low; twenty-four give 2598.14 Hz, 7.1 × 10⁻⁴ low. The bound x²/6 is 1.142 × 10⁻² and 7.139 × 10⁻⁴, holding each shortfall. A million beads would miss by 4.11 × 10⁻¹³ of the note.

The result signifies that the lowest notes of a body need few beads, and that the continuum is the right description of a chain so fine that its spacing is invisible to the waves on it. The million-bead chain is better computed as a continuum than stepped mass by mass.
:::

::: sim
`normal_modes`, `dispersion`, `group_speed` and `long_wave_error` in `physics/oscillation/chain.py` compute {{ref:eq:free-modes}}, {{ref:eq:dispersion}}, {{ref:eq:group}} and the bound (qa)²/8 with their ranges; the sum of the modes is a chain's calculator, checked against the stepped chain at every step (A9.16), and a step at or beyond Verlet's limit $ω_max$ dt = 2 is refused (A9.7). [How many beads make a bar](preset:A_MILLION_BEADS) builds the six- and twenty-four-bead bars of the example and gives their lowest notes as 2570.40 and 2598.14 Hz, each with a range of 2 × 10⁻¹² Hz. [A pulse along a chain](preset:CHAIN_WAVE_SPEED) kicks the first of 10 and of 25 masses over 5 m, with k a = 25 N and 1 kg/m, so that c = 5 m/s: read by when the masses a fifth and four fifths of the way along have moved 1 mm, the push crosses at 5.34 and 5.04 m/s, nearer 5 m/s on the finer chain. Each spring acts on both its masses at once, so a mass far ahead of the front stirs by a minute amount from the first step, and a reading by a threshold finds the front early; the error shrinks as the chain grows finer.
:::

{{ref:fig:beads-applet}} lets the reader raise the number of beads toward the continuum.

::: figure beads-applet
{{applet:ch14.beads}}
A 1 m, 1 kg steel bar as N beads, free at both ends. Choose N and the mode n: the applet gives $ω_n$ from {{ref:eq:free-modes}} with its range, the continuous bar's n c/2L, and the shortfall beside its bound (nπ/2N)²/6. Raise N with n fixed and watch the shortfall fall as 1/N²; raise n with N fixed and watch the highest modes fall far below the bar's notes, as the shortest waves feel the spacing. Play animates the shape.
:::

## The continuum limit and the wave equation {#sec:continuum}

The chain's state is a list of numbers uⱼ(t). A continuous body has a displacement at every point, a function u(x, t) of position along the body and of time: a field. The step from one representation to the other is the identification uⱼ(t) = u(ja, t), the field sampled at the masses. Two pictures of the field must be kept apart. A snapshot along x at a fixed t shows the body's displacement at one instant; an x-t picture shows the displacement over the whole plane of place and time, and in it a travelling wave is a pattern along a line whose slope is its speed.

Expand the field about x = ja by Taylor's theorem, for a field smooth enough to have four derivatives in x, writing primes for the derivatives in x at the fixed time t:

u(x ± a) = u ± a u′ + (a²/2) u″ ± (a³/6) u‴ + (a⁴/24) u⁗ + ⋯.

Adding the two expansions cancels the odd terms:

uⱼ₊₁ − 2uⱼ + uⱼ₋₁ = a² ∂²u/∂x² + (a⁴/12) ∂⁴u/∂x⁴ + ⋯.  {#eq:second-difference}

Now let the chain become finer while the body it models stays the same. Its mass per unit length μ = m/a is held fixed, and so is the product κ = k a. A spring of stiffness k and length a, cut in half, gives two springs each of stiffness 2k, so the stiffness of a piece of the body is inversely proportional to its length, and k a is the property of the material that does not depend on how finely the chain divides it. Divide {{ref:eq:chain}} by a and use {{ref:eq:second-difference}}:

μ ∂²u/∂t² = κ ∂²u/∂x² + κ (a²/12) ∂⁴u/∂x⁴ + ⋯.

The {{define:continuum limit}} is the limit a → 0 with μ and κ fixed, so that each mass m = μa tends to zero and each stiffness k = κ/a grows without bound. The correction term tends to zero for every field with a bounded fourth derivative, and what remains is the {{define:wave equation}}

∂²u/∂t² = c² ∂²u/∂x²,  c² = κ/μ = k a²/m.  {#eq:wave-equation}

The speed c is the chain's long-wave speed {{ref:eq:chain-speed}}. A field changing over lengths ℓ has a fourth derivative of order u/ℓ⁴ against a second of u/ℓ², so the correction is a share of order (a/ℓ)²/12 of the main term; this is the same shortfall (qa)²/24 that the dispersion relation gave, read in the field's language with q ≈ 1/ℓ.

Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}} found the general solution of the wave equation in 1747, for a stretched string.[@alembert1747recherches, 214–216] {{chronology:alembert1747-string}} His supposition 4° and article III give the force on a point M of the string as "F ddy/ds²", the tension F times the curvature, and article V turns it into a relation between two second differences of the ordinate. Choosing the unit of time so that the coefficient is one, he concluded in article VII:

> l'equation generale de la courbe est donc y = Ψ (t + s) + Γ (t − s).[@alembert1747recherches, 216]

That is, "the general equation of the curve is therefore y = Ψ(t + s) + Γ(t − s)". Mapped term by term: d'Alembert's y, the ordinate PM, is the string's sideways displacement, our u; his s, the abscissa AP, is the position along the string, our x; his t is the time, measured in a unit chosen so that the waves travel one unit of length in one unit of time. His α and β are the second differences of y in t and in s, our ∂²u/∂t² and ∂²u/∂s², and he writes the law of motion as α = β · 2aml/θ², where F = pml is the tension, p the gravity, m the ratio of the tension to the string's weight, l its length, and a the distance a heavy body falls in the time θ, so that p = 2a/θ². For a string of unit mass per length his coefficient 2aml/θ² = pml is F/μ, our c², and his choice θ² = 2aml sets c = 1. What carries over unchanged is the equation and its solution: any two functions, one moving each way. What the modern form adds is the speed made explicit, c = √(F/μ) for the string and √(κ/μ) for the chain, and the recognition that the longitudinal waves of a chain obey the same equation as the transverse waves of a string.

In modern form, every solution of {{ref:eq:wave-equation}} is

u(x, t) = f(x − ct) + g(x + ct),  {#eq:dalembert}

a shape f moving toward +x at the speed c and a shape g moving toward −x. The check is the chain rule: ∂²/∂t² of f(x − ct) is c² f″ and ∂²/∂x² is f″, and likewise for g. Given the field's start, u(x, 0) = u₀(x) and ∂u/∂t(x, 0) = v₀(x), the two shapes follow: f + g = u₀, and c(−f′ + g′) = v₀, whose integral with the first gives

u(x, t) = ½ [u₀(x − ct) + u₀(x + ct)] + (1/2c) ∫_{x−ct}^{x+ct} v₀(s) ds.  {#eq:dalembert-formula}

Equation {{num:eq:dalembert-formula}} says how far news travels. The displacement at x at time t depends only on the start between x − ct and x + ct: a disturbance anywhere else has not had time to arrive. Leonhard Euler{{index:Euler, Leonhard}} took up the vibrating string in a paper written in 1748 and printed in the Berlin Mémoires in 1750,[@euler1750vibration] {{chronology:euler1748-string}} and Daniel Bernoulli{{index:Bernoulli, Daniel}} argued in 1753 that every motion of a string is a sum of its simple modes, each sounding its own note: the superposition with which {{ref:sec:chain}} built the chain's motion from its normal modes.

A body of length L free at both ends has the continuum's version of {{ref:eq:free-modes}}: u = cos(nπx/L) cos($ω_n t$), with $ω_n$ = nπc/L and frequencies n c/2L. The chain's $ω_n$ = 2(c/a) sin(nπ/(2N)) tends to nπc/(Na) = nπc/L as N grows with L = Na fixed, which is the limit {{ref:ex:beads}} computed.

## The speed of sound in a solid {#sec:solid}

A thin bar is such a chain made of a material. Let it have cross-section A, density ρ, and Young's modulus E, the stress per unit strain in a stretched bar. A slice between x and x + dx stretched to the strain ∂u/∂x carries the tension E A ∂u/∂x, so the net force on the slice is E A (∂²u/∂x²) dx, and its mass is ρ A dx. Newton's second law for the slice is the wave equation with

c = √(E/ρ),  {#eq:bar-speed}

the {{define:speed of sound}} along a thin bar: κ = EA and μ = ρA in the chain's terms. The handbook gives 5200 m/s for mild steel, printed without an uncertainty; its digits bound it within ±50 m/s, a standard uncertainty of 50/√3 = 28.9 m/s when the bound is read as a rectangular distribution.[@crc-sound] {{experiment:crc-steel-sound}} Sound crosses a steel bar 1 m long in τ = L/c = 192.31 μs.

A body wide compared with the wavelength carries a faster wave. A thin bar bulges sideways as it is compressed, and Young's modulus measures its stiffness with that bulge allowed; in a wide body the material round each slice prevents the bulge, and the plane longitudinal wave sees the larger modulus M = E(1 − ν)/((1 + ν)(1 − 2ν)), ν being Poisson's ratio, the sideways contraction per unit stretch. The handbook gives mild steel 5960 m/s for this wave.[@crc-sound]

::: example poisson Poisson's ratio from two speeds of sound
The handbook prints two speeds for mild steel: 5960 m/s for the plane longitudinal wave in bulk and 5200 m/s for the extensional wave in a thin rod. The question is what Poisson's ratio the two together imply, and how well.

The strategy is to divide the two speeds, since the density cancels: (5960/5200)² = M/E = (1 − ν)/((1 + ν)(1 − 2ν)). Write r for the left side. Multiplying out gives the quadratic 2rν² + (r − 1)ν − (r − 1) = 0, whose positive root is ν = [−(r − 1) + √((r − 1)² + 8r(r − 1))]/(4r).

The printed speeds give r = 1.3137 and ν = 0.291. The bounds the digits allow, 5960 ± 5 and 5200 ± 50 m/s, put r between 1.287 and 1.342 and ν between 0.283 and 0.299.

The result signifies that the two printed speeds fix Poisson's ratio of mild steel between 0.283 and 0.299 with no other measurement, and that the spread comes almost wholly from the rod's speed, whose printed digits are the coarser.
:::

A slinky obeys the same equation with very different numbers. Cut a uniform spring of mass M and stiffness k into pieces by the share ξ of its mass: a piece holding the share dξ has stiffness k/dξ, and its mass is M dξ. The spring's waves therefore cross it in the time τ = √(M/k), whatever its length, when the distance along it is counted by mass. For the slinky of the next section but one, M = 48.7 g and k = 0.249 N/m, τ is 0.44 s: a push takes nearly half a second to cross a toy that a hand holds.

## The speed of sound in air: Newton and Laplace {#sec:air}

A gas carries the same waves with its pressure as the stress. Let a column of gas of cross-section A and density ρ₀ at rest be displaced by u(x, t). A slice of length dx at rest is stretched to dx (1 + ∂u/∂x), so its density falls to ρ₀/(1 + ∂u/∂x) ≈ ρ₀(1 − ∂u/∂x). The net force on it is A [P(x) − P(x + dx)] = −A (∂P/∂x) dx, and its mass is ρ₀ A dx. With the pressure a function of the density, ∂P/∂x = (dP/dρ) ∂ρ/∂x = −(dP/dρ) ρ₀ ∂²u/∂x², and Newton's second law is the wave equation with

c² = dP/dρ.  {#eq:fluid-speed}

The speed depends on how the pressure rises when the gas is squeezed, and that depends on what happens to its temperature. Newton{{index:Newton, Isaac}} assumed the simplest law. Book II of the Principia, in the translation of 1729, states:

> The velocities of pulses propagated in an elastic fluid are in a ratio compounded of the subduplicate ratio of the elastic force directly, and the subduplicate ratio of the density inversely; supposing the elastic force of the fluid to be proportional to its condensation.[@newton1846principles, 365 (bk. II, prop. 48)]

and then:

> The density and elastic force of a medium being given, to find the velocity of the pulses. … let A be the height of a homogeneous medium, whose weight is equal to the incumbent weight, and whose density is the same with the density of the compressed medium in which the pulses are propagated. Suppose a pendulum to be constructed whose length between the point of suspension and the centre of oscillation is A: and in the time in which that pendulum will perform one entire oscillation composed of its going and returning, the pulse will be propagated right onwards through a space equal to the circumference of a circle described with the radius A.[@newton1846principles, 366 (bk. II, prop. 49)] {{chronology:newton1726-sound}}

Mapped term by term: Newton's "elastic force" is the pressure P; "condensation" is the density ρ; a "subduplicate ratio" is a ratio of square roots. Proposition 48 says c ∝ √(P/ρ), and its supposition, the elastic force proportional to the condensation, is Boyle's law at a fixed temperature, P ∝ ρ, for which dP/dρ = P/ρ. Proposition 49 fixes the constant with a pendulum. A homogeneous atmosphere of the same density whose weight equals the pressure has the height A = P/(ρg). A pendulum of length A completes a swing out and back in 2π√(A/g), and in that time the pulse goes 2πA, so

c = 2πA / (2π √(A/g)) = √(gA) = √(P/ρ),  {#eq:newton-sound}

which is {{ref:eq:fluid-speed}} with the isothermal law. What carries over is the dependence on pressure and density; what the modern form adds is the derivative dP/dρ, which leaves the law relating P to ρ open, and Laplace's correction lives in that opening.

Newton's own numbers, in the scholium to Proposition 50 of the third edition: water to quicksilver "about 1 to 13⅔", air to water "about 1 to 870" with the barometer at 30 inches, so the homogeneous air is "356700 inches, or 29725 feet" high; "a pendulum 39⅕ inches in length completes one oscillation, composed of its going and return, in two seconds of time", so a pendulum of 29725 feet completes one oscillation in 190¾ seconds, and "in one second 979 feet".[@newton1846principles, 368] In modern terms the seconds pendulum gives g = π² L/(1 s)², and {{ref:eq:newton-sound}} is c = π √(A L)/(1 s): with A = 356 700 in and L = 39.2 in, 11 747 in/s, or 979.0 ft/s, 298.4 m/s. Newton then added 979/9, "or about 109 feet, to compensate for the crassitude of the solid particles of the air", supposing that sound crosses the particles themselves in no time, and multiplied by √(11/10) for vapours that "will hardly, if at all, partake of the motion of the true air", which gave "1142 feet in one second of time", and he wrote that by experiments sounds "advance in one second of time about 1142 feet of English measure, or 1070 feet of French measure".[@newton1846principles, 368–369] The measurement is quoted without its experimenters, its temperature or its uncertainty, so no verdict can be read from it. Both corrections rest on suppositions about the air's particles and vapours, which Newton states and does not measure.

Pierre-Simon Laplace{{index:Laplace, Pierre-Simon}} gave the cause in a note read to the Academy of Sciences on 23 December 1816. Newton's speed, he wrote, is "plus petite d'environ un sixième" (smaller by about a sixth) than the one the Academy's members measured in 1738; the cause is "la chaleur que l'air dévelope par sa compression" (the heat that air gives out on being compressed), which the vibration is too quick to let escape, so that two neighbouring molecules pressed together repel each other more strongly than at a fixed temperature.[@laplace1816vitesse, 238–239] {{chronology:laplace1816-sound}} His theorem:

> La vitesse réelle du son est égale au produit de la vitesse que donne la formule newtonienne, par la racine carrée du rapport de la chaleur spécifique de l'air soumis à la pression constante de l'atmosphère et à diverses températures, à sa chaleur spécifique lorsque son volume reste constant.[@laplace1816vitesse, 239]

That is, "the real speed of sound is equal to the product of the speed that the Newtonian formula gives by the square root of the ratio of the specific heat of air at the constant pressure of the atmosphere to its specific heat when its volume stays constant". Mapped term by term: the Newtonian speed is √(P/ρ); the ratio of the specific heats is γ = $c_P/c_V$; the theorem is

c = √(γ P/ρ).  {#eq:laplace-sound}

What carries over is the factor √γ, exactly. What was reinterpreted is the heat. Laplace's caloric was a fluid, part of it "latente", that compression squeezed out of the air; in the modern account the work done in compressing the gas raises its internal energy, and a compression too fast for heat to leave follows the adiabatic law $P ρ^{−γ}$ = const, for which dP/dρ = γP/ρ in {{ref:eq:fluid-speed}}. Laplace took γ = 3/2 from Delaroche and Bérard's measurements of the heat given out by air at two pressures, multiplied Newton's 282.42 m/s at 6 °C by √(3/2), and printed 345.35 m/s against the Academicians' 337.18; turning the argument round, he found that the measured speed implies γ = 1.4254, and suggested that the speed of sound might be the most precise way to measure γ.[@laplace1816vitesse, 240–241] The product of his two printed factors is 345.89 m/s, so the printed 345.35 carries a slip of 0.54 m/s; his conclusion stands either way.

The comparison can now be made with numbers of known uncertainty. The cannon shots of G. Moll and A. van Beek{{index:Moll, G.}}{{index:Beek, A. van}} in Holland, fired in both directions on 27 and 28 June 1823, gave 332.05 m/s for dry air at 0 °C; their two nights differed by 0.66 m/s, which makes the standard error of the mean of the two 0.33 m/s, with a single degree of freedom.[@moll1824velocity] {{experiment:moll1823-cannon}} An interferometer of 1942 gave 331.44 ± 0.05 m/s.[@hardy1942velocity] {{experiment:hardy1942-interferometer}} With the standard atmosphere, P = 101 325 Pa exactly, and the density of dry air at 0 °C, 1.2929 kg/m³,[@weast1980crc] Newton's isothermal √(P/ρ) is 279.947 m/s. Laplace's √γ with Delaroche and Bérard's γ = 1.4954 gives 342.338 m/s, and with Gay-Lussac and Welter's later γ = 1.3748, 328.243 m/s; the kinetic theory of a gas of rigid two-atom molecules, which {{ref:ch:21}} derives, gives γ = 7/5 and 331.24 ± 0.34 m/s, the range allowing 10⁻³ of the speed for what that model leaves out. {{ref:fig:air}} and the table set them side by side.

| Prediction, dry air at 0 °C | Speed, m/s | Against Moll and van Beek, 332.05 ± 0.33 | Against Hardy et al., 331.44 ± 0.05 |
|---|---|---|---|
| Newton, isothermal, γ = 1 | 279.947 | 158σ, disagrees | 1030σ, disagrees |
| Laplace, γ = 1.4954 | 342.338 | 31.2σ, disagrees | 218σ, disagrees |
| Laplace, γ = 1.3748 | 328.243 | 11.5σ, disagrees | 63.9σ, disagrees |
| kinetic theory, γ = 7/5 | 331.24 ± 0.34 | 2.46σ, agrees | 4.04σ at the nominal value, agrees within its range |

The separations are statistical, in the measurement's standard uncertainty at the nominal values; a prediction agrees when some value its range allows lies within 3σ. Newton's isothermal speed fails by a sixth, as Laplace said. Laplace's adiabatic law, with the specific heats measured in his day, fails too, by 3 and 1 per cent, and the failure lies in the calorimetry: with γ = 7/5 the same law agrees with both measurements. The verdict on Laplace's physics is the last row.

::: figure air
{{svg:ch14.sound_in_air}}
The speed of sound in dry air at 0 °C as four theories predict it (pink dots) and as two measurements found it (blue dots, the band three standard uncertainties either side). Newton's isothermal speed lies 52 m/s low; Laplace's correction with Delaroche and Bérard's ratio of specific heats overshoots, and with Gay-Lussac and Welter's later one undershoots; γ = 7/5 lands within the measurements' bands. The predictions use the standard atmosphere and the density 1.2929 kg/m³.
:::

::: sim
`air_evidence` and `argon_evidence` in `simulation/presets/tier12_piston.py` work these predictions from `simulation/datasets/sound.py` and `sound_history.py`, and `simulation.data.compare` gives each verdict (A0.40, A12.98); `newton_from_his_data` runs Newton's own figures to 298.39 m/s, 978.96 ft/s. [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE) pushes twelve channels of argon-like discs with a piston at 100 m/s and shows the push arriving at the adiabatic speed. Beside it, Moldover's resonator measured sound in argon at 273.16 K and zero pressure as 307.82491 ± 0.00023 m/s; Laplace's √(5kT/3m) for argon gives 307.825 ± 0.00037 m/s, 0.66σ, and Newton's √(kT/m) 238.44 m/s, three hundred thousand σ away.
:::

## A push takes time: the falling slinky {#sec:slinky}

A slinky is a spring whose turns touch when it is unstretched and can be pressed no closer. The ideal slinky of the model has zero length when its turns touch and obeys Hooke's law for every stretch, so that its tension is never negative and its turns, once together, move as one. Label each point of it by ξ, the share of the slinky's mass M above the point, from ξ = 0 at the top to ξ = 1 at the bottom. A piece holding the share dξ has stiffness k/dξ, so the tension where the slinky is stretched is T = k ∂x/∂ξ, with x the point's distance below the top's starting place.

Hung from its top, the slinky is in balance when the tension at ξ carries the weight below it, T = M g (1 − ξ). Then ∂X/∂ξ = (Mg/k)(1 − ξ) and

X(ξ) = (Mg/k)(ξ − ξ²/2),  {#eq:hanging}

so the slinky hangs to the length Mg/(2k), stretched most at the top, where it holds the whole weight, and not at all at the bottom.

At t = 0 the top is let go. The equation of motion of the piece at ξ is M ∂²x/∂t² = k ∂²x/∂ξ² + M g, a wave equation in the mass coordinate with the crossing time τ = √(M/k), driven by the uniform pull. Its linear solution, with the top's tension set to zero, would compress the slinky behind the front, and the ideal slinky cannot be compressed: the turns come together and stay together. Calkin{{index:Calkin, M. G.}} modelled the fall in 1993 by a collapse front at $ξ_c$(t), behind which the turns are pressed together into a lump, and ahead of which the slinky is as it hung.[Calkin (1993), as described in @cross2012slinky, 4–7] Ahead of the front nothing has changed: each piece has the hanging tension above and below it and its weight, which balance, so it stays at rest. The lump holds the mass M $ξ_c$ and, having no length, sits where the front is, at X($ξ_c$). Its velocity is

v = dX(ξ_c)/dt = (Mg/k)(1 − ξ_c) dξ_c/dt.

The only force on the slinky from outside, once the top is let go, is its weight Mg, so the slinky's momentum at time t is Mg t, and all of it is the lump's: M $ξ_c$ v = Mg t. Substituting v,

ξ_c (1 − ξ_c) dξ_c/dt = (k/M) t,

and integrating from the release, when $ξ_c$ = 0,

ξ_c² (1 − 2ξ_c/3) = (k/M) t².  {#eq:front}

The front reaches the bottom when $ξ_c$ = 1, at 1/3 = (k/M) $t_c^2$, so the bottom waits

t_c = √(M/(3k)).  {#eq:collapse}

The pull g has cancelled. A stronger pull stretches the slinky further in proportion, and drives the lump harder in the same proportion, and the two effects leave the time unchanged; on the Moon the same slinky hangs a sixth as long and waits as long.

The front arrives before small waves would. Small waves cross the slinky in τ = √(M/k), and $t_c$ = τ/√3 = 0.577 τ. The collapse front is a shock: behind it the turns are pressed solid, which in the ideal model is a material of infinite stiffness carrying the news through the lump at once, and ahead of it the slinky is stretched and soft. A shock runs faster than the small waves in the medium ahead of it and slower than those behind it, and the slinky's front does both.

The time is best compared with a measurement through the slinky's lowest note. Hung from the top and free at the bottom, the slinky's lowest mode is a quarter wave, sin(πξ/2), still at the fixed top and swinging most at the free bottom, at ω₁ = (π/2)√(k/M), so its period is T₀ = 4√(M/k) = 4τ. Substituting into {{ref:eq:collapse}},

t_c = T₀/√48.  {#eq:collapse-period}

::: example slinky-b The plastic slinky against its film
Cross and Wheatland measured slinky B's mass, 48.7 g, and the period of its lowest mode as it hung, 1.77 s, and read its collapse time from the film as 0.27 ± 0.01 s.[@cross2012slinky, 13–15] The question is whether the ideal slinky's {{ref:eq:collapse-period}} agrees with the film.

The strategy is to predict the wait from the period, which was measured separately from the fall, and to compare the prediction with the film in the film's standard uncertainty. The period gives k = 16M/T₀² = 0.2487 N/m and the wait T₀/√48 = 1.77 s/6.928 = 0.2555 s.

The film's 0.27 s lies 0.0145 s, 1.45σ, above the prediction: the two agree, as a statistical statement. A second route checks the model's consistency. The ideal slinky hangs to Mg/(2k) beyond its touching length; slinky B hung 1.14 m with a collapsed length of 0.066 m, a stretch s = 1.074 m, and {{ref:eq:collapse}} becomes $t_c$ = √(2s/(3g)): the time a body takes to fall a third of the stretch from rest. With the Earth's pull at its mean radius, 9.820 m/s², this gives 0.2700 s, and the Earth's turning, which lowers the pull at Sydney by at most 0.034 m/s², moves it by less than 0.0005 s. The stretch and the collapse time entered the same fit in the paper, so this route is a check of consistency, and the period's route is the independent test.

The result signifies that the bottom's wait is the crossing of news through the body, and that the ideal model, a spring with no length when closed and no limit on its stiffness when closed, predicts it to within 6 per cent. The paper's own finer model lets the turns behind the front take time to close, and with it fits the fall of the top.
:::

{{ref:fig:slinky}} sets the predictions beside the film.

::: figure slinky
{{svg:ch14.slinky_verdict}}
How long slinky B's bottom waits: the film's 0.27 ± 0.01 s (blue, the bar one standard uncertainty either side, the band three), the ideal slinky's T₀/√48 = 0.2555 s from the measured period, √(2s/3g) = 0.2700 s from the hanging stretch, and, for comparison, the crossing time of small waves T₀/4 = 0.4425 s. The collapse front outruns small waves by the factor √3.
:::

::: sim
`slinky_collapse_time` in `physics/oscillation/closed_form.py` gives {{ref:eq:collapse}}; `Scene.add_slinky` in `simulation/oscillation.py` builds a slinky as a chain of masses whose springs, once their masses meet, join them by a perfectly inelastic collision (A9.13). [The falling slinky](preset:FALLING_SLINKY) hangs a slinky of 0.25 kg and 1 N/m as 20 masses in the Earth's pull, steps it at 1 ms by velocity Verlet, and lets it go: the bottom mass moves its first millimetre at 0.2885 ± 0.0005 s against √(M/3k) = 0.288675 s, while a free body beside it falls 0.409 m in the same time. [A slinky dropped on the Moon](preset:SLINKY_ON_THE_MOON) takes slinky B to the Moon: its bottom moves its first 0.1 mm at 0.25525 ± 0.00025 s, holding T₀/√48 = 0.255477 s, and its evidence row reads 1.45σ against the film, agrees.
:::

## The rigid body as a limit {#sec:rigid}

A push on one end of a body reaches a point a distance d away no sooner than d/c. A rigid body moves every point at the instant of the push, and is the limit c → ∞. The useful question is how far a real body's motion lies from the rigid one while c is finite, and the answer is a bound.

Take a uniform bar of length L and mass M, at rest, its sound speed c and its crossing time τ = L/c, free at both ends; s runs along the bar from the pushed end, s = 0, to the far end, s = L. Push the end s = 0 with a steady force F from t = 0. A rigid bar would move with the acceleration a = F/M, every point by ½ a t². The elastic bar's displacement obeys the wave equation with the end conditions E A ∂u/∂s = −F at s = 0, where the push compresses the bar, and ∂u/∂s = 0 at the free end s = L.

Write u = ½ a t² + φ(s) + w(s, t). The part ½ a t² + φ(s) solves the problem with its end conditions when a = c² φ″, φ′(0) = −F/(EA) and φ′(L) = 0. Since F = ρAL a and EA = ρA c², the first end condition is φ′(0) = −aL/c², and the solution with zero mean over the bar is

φ(s) = a (L − s)²/(2c²) − aL²/(6c²),

the bar's steady compression while it accelerates, ranging from −aτ²/6 at the far end to aτ²/3 at the pushed end. The rest, w, solves the wave equation with free ends, starts at −φ, and starts at rest. A free end reflects a wave as a mirror, so w is given by {{ref:eq:dalembert-formula}} applied to −φ extended evenly about each end, with v₀ = 0: at every point and time it is the mean of two values of −φ, and so lies between −aτ²/3 and aτ²/6. The displacement from the rigid motion, φ + w, then lies between −aτ²/2 and aτ²/2. Every point of a steadily pushed bar stays within

|u − ½ a t²| ≤ ½ a τ²  {#eq:steady-bound}

of the rigid motion, and, from the derivative of the same formula, its velocity within aτ of a t. A blow is the other case. Strike the end so that the bar as a whole gains the velocity Δv. The blow's compression runs along the bar at c, reflects at each end, and each time it passes a point it moves that point forward by Δv τ, twice per round trip of 2τ. A point's displacement is a staircase of steps Δv τ, and the rigid bar's Δv t is a ramp through the middle of it, so every point stays within

|u − Δv t| ≤ Δv τ  {#eq:blow-bound}

of the rigid motion. Both bounds vanish as c grows without bound, as τ² and as τ: the rigid body is the limit, and the error of the limit is proven for a bar.

::: example steel-bar A steel bar pushed at one end
A steel bar of 1 kg and 1 m is pushed at one end with 1000 N. The question is how far it departs from a rigid bar, and when its far end first moves.

The strategy is to compute τ and apply {{ref:eq:steady-bound}}. With c = 5200 m/s, τ = 192.31 μs, and a = 1000 m/s². The bound is ½ a τ² = 18.5 μm, and the velocity's aτ = 0.192 m/s.

Until τ the far end has not moved at all, while a rigid bar's far end has gone ½ a τ² = 18.5 μm, so at that instant the bound is reached. After it the far end rings about the rigid motion and stays within 18.5 μm of it.

The result signifies that a steel bar is rigid to within a hair's breadth under a push of a hundred times its weight: 18.5 μm. A 30 m rail pushed at the same 1000 m/s² would stray by 900 times as much, 17 mm, and a slinky by more than its own length.
:::

::: sim
`steady_push_bound`, `steady_push_speed_bound` and `blow_bound` in `physics/oscillation/rigid_limit.py` give the bands (A9.14); the engine declares the steady band as (2/3) a τ², twice the larger extreme of φ, which holds the sharper ½ a τ² derived here. A body given a material in the Scene carries its τ, and after each contact the band Δv τ in its record; a body with no material is flagged rigid by assumption (A9.20, A7.21). [A steel bar pushed at one end](preset:STEEL_ROD_PUSHED) builds the bar of the example as 20 cells of 5 cm, a 50 g mass at each cell's centre and springs of k = E A/a between them, so that the chain has the bar's 1 kg/m and its length, 1 m, and pushes the first: the far mass, 2.5 cm short of the end, moves its first micrometre at 188.46 ± 1.9 μs, as sound reaches it at 187.5 μs. Read at every step, the largest departure from the rigid bar is 17.68 μm, at the pushed mass at 578.8 μs, inside ½ a τ² = 18.49 μm and the 24.65 μm the preset declares. Twenty masses spaced 1/19 m from end to end would stand for a bar of twenty spacings, 1.053 m. [A rod to the Moon, its sound faster than light](preset:SOUND_FASTER_THAN_LIGHT) bends the bound that no material's sound reaches the speed of light (A9.26).
:::

A bound is useful when it is compared with something. {{ref:fig:rigid}} sets the steady push's band beside the error a numerical step itself makes. Forward Euler, the simplest integrator, leaves out ½ a dt² of a body's motion each step; when the bar's ½ a τ² is smaller, the bar is rigid within the step's own error, which happens when τ < dt, that is L < c dt. At dt = 1 ms a steel body shorter than 5.2 m is rigid within the step, by the sharper bound, and 4.5 m by the declared (2/3) a τ². A soft rod in which sound travels at 5 m/s is rigid only below 5 mm.

::: figure rigid
{{svg:ch14.rigid_bound}}
The band (2/3) a τ² within which every point of a steadily pushed bar keeps to the rigid motion, against the bar's length, for steel (blue, c = 5200 m/s) and for a soft rod (pink, c = 5 m/s), each pushed at 1 m/s². The dashed line is forward Euler's own truncation ½ a dt² at dt = 1 ms; steel crosses it at L = (√3/2) c dt = 4.50 m. The band grows as L²: a bar ten times longer strays a hundred times farther.
:::

The finite speed of a push is the first place in the book where an influence takes time to arrive, and every force so far is touched by it. A contact force between bodies is carried by sound through each of them, and the impulses of rigid contact are the limit in which a collision lasts many crossings of sound; a cradle of touching steel balls is the case where it does not. Relativity forbids the limit itself: no signal outruns light, and a rod whose sound reached the speed of light would let a moving observer see its far end move before it was struck.

## What waves establish {#sec:conclusion}

A chain of masses on springs carries waves whose frequency depends on their wavenumber by ω = 2√(k/m)|sin(qa/2)|; long waves all travel at c = a√(k/m), short ones more slowly, and none above the frequency 2√(k/m). The chain's motion from any start is a sum of normal modes, each a single oscillator. In the limit of a fine chain with its mass and stiffness per length fixed, the chain becomes a continuous body obeying the wave equation, whose solutions are two shapes running apart at c, as d'Alembert found in 1747. The speed is √(E/ρ) along a steel bar, 5200 m/s, and √(γP/ρ) in air, 331 m/s at 0 °C: Newton's isothermal speed fell a sixth short, and Laplace's factor √γ closed the gap once γ was measured well. A slinky let go at its top keeps its bottom still for √(M/3k), T₀/√48, which for slinky B is 0.2555 s against the film's 0.27 ± 0.01 s. And the rigid body of the earlier chapters is the limit c → ∞ of an elastic body, departing from a real bar by at most ½ a τ² under a steady push and Δv τ after a blow.

The bounds close one account of action at a distance and open another. Contact forces travel at the speed of sound; the forces of the fields in {{ref:part:VII}} and {{ref:part:IX}} travel at the speed of light, and the same reasoning, a disturbance that arrives at d/c, applies to them.

## Problems

::: problem shortest-wave conceptual
Explain why a chain of masses a apart carries no wave shorter than 2a, and what a wave of wavenumber q = 3π/(2a) looks like on the masses.
::: shows
That waves with q and q + 2π/a give identical displacements at every mass; that 3π/(2a) is indistinguishable on the masses from −π/(2a), a wave of wavelength 4a running the other way; and that 2a, with neighbours in opposite phase, is the shortest.
:::

::: problem faster-than-sound conceptual
The slinky's collapse front reaches the bottom at τ/√3, before small waves could cross. Explain why this breaks no rule that news travels at the speed of sound.
::: shows
That the front is a shock between two media: the pressed lump behind it, rigid in the ideal model, carries news at once, and the stretched slinky ahead is soft; that a shock runs between the small-wave speeds on its two sides; and that a real slinky's closed turns carry sound fast but at a finite speed.
:::

::: problem rigid-relativity conceptual
A rod is struck at one end in a frame where its sound travels at u > c, the speed of light. Show that an observer moving along the rod at a speed w with c²/u < w < c sees the far end move before the strike.
::: shows
The Lorentz transformation of the two events, strike at (0, 0) and far end moving at (L, L/u), giving t′ = γ (L/u − w L/c²), which is negative when w > c²/u.
:::

::: problem dispersion-derive derivation
Derive the group speed {{ref:eq:group}} and show that its shortfall from c is at most (qa)²/8 of c. Find the qa at which the group speed falls to half of c.
::: shows
The derivative of 2√(k/m) sin(qa/2); 1 − cos y ≤ y²/2 from the alternating series; cos(qa/2) = ½ at qa = 2π/3.
:::

::: problem dalembert-derive derivation
Derive d'Alembert's formula {{ref:eq:dalembert-formula}} from {{ref:eq:dalembert}} and the two starting conditions, and use it to show that a bar struck at its middle, with a velocity given to a short length there, keeps its ends still until L/(2c).
::: shows
f + g = u₀ and −f′ + g′ = v₀/c, integrated to f and g with one constant that cancels; the support of v₀ spreading at c, reaching an end at L/2c.
:::

::: problem hanging-period derivation
For the ideal slinky hung from its top, find the normal modes of small oscillation in the mass coordinate ξ and show that the lowest has period T₀ = 4√(M/k). Then derive {{ref:eq:collapse-period}}.
::: shows
The wave equation in ξ with x fixed at ξ = 0 and ∂x/∂ξ = 0 at ξ = 1 for the oscillation about the hanging shape; modes sin((2n − 1)πξ/2), ω = (2n − 1)(π/2)√(k/M); $t_c$ = √(M/3k) = (T₀/4)/√3.
:::

::: problem sharper-bound derivation
Show that φ in {{ref:sec:rigid}} has zero mean, ranges from −aτ²/6 to aτ²/3, and that φ + w lies within ±½ a τ². Show that the far end reaches the bound at t = τ.
::: shows
The integral of (L − s)²/(2L) over the bar, L²/6; the even extension and the mean of two values of −φ; at t = τ and s = L, u = 0 while the rigid motion is ½ a τ².
:::

::: problem newton-estimate estimate
From Newton's own figures, recompute his 979 ft/s, and estimate the temperature at which the isothermal speed √(P/ρ) of today's air would equal it, given that √(P/ρ) grows as the square root of the absolute temperature.
::: shows
c = π√(AL)/s with A = 356 700 in and L = 39.2 in, 979.0 ft/s = 298.4 m/s; (298.4/279.95)² × 273 K = 310 K, about 37 °C: Newton's air, or his ratio 1/870, was lighter than air at 0 °C, and no temperature of an English spring makes the isothermal speed reach 1142 ft/s.
:::

::: problem rail-estimate estimate
A steel rail 25 m long lies free on rollers, and a hammer blow at one end gives it, as a whole, the velocity 0.01 m/s. Taking the handbook's 5200 m/s for its sound, find when the far end first moves, how far a rigid rail would have moved by then, and the largest departure from the rigid motion at any later time.
::: shows
τ = 25/5200 = 4.81 ms; a rigid rail moves 0.01 × 4.81 × 10⁻³ = 48 μm in that time; by {{ref:eq:blow-bound}} no point ever strays more than Δv τ = 48 μm, the far end reaching the bound at τ and again at each odd multiple of it.
:::

::: problem chain-run computational
Load [A pulse along a chain](preset:CHAIN_WAVE_SPEED) and read the arrival times at the masses a fifth and four fifths of the way along for both chains. Repeat with a threshold of 0.1 mm and of 5 mm by script, and explain how the speed read depends on the threshold and the spacing.
::: shows
The four windows and the speeds 5.34 and 5.04 m/s; a lower threshold finds earlier arrivals, the stirring ahead of the front, and a higher one later; the dependence shrinking as the spacing falls, toward c = 5 m/s.
:::

::: problem slinky-run computational
Run [The falling slinky](preset:FALLING_SLINKY) with 10, 20 and 40 masses and compare the bottom's first movement with √(M/3k) = 0.2887 s. Predict how the error should shrink with the number of masses.
::: shows
Three arrival windows approaching 0.2887 s as the chain grows finer; the error read against N from the three runs, and the order of its decrease estimated from them.
:::

## Further reading

- I. Newton, *The Mathematical Principles of Natural Philosophy*, trans. A. Motte, Book II, Section VIII, Propositions 41 to 50 and the scholium: the motion propagated through fluids, and the speed of sound.
- P.-S. Laplace, "Sur la vitesse du son dans l'air et dans l'eau", *Annales de chimie et de physique* 3 (1816), 238–241: four pages that settled a century's discrepancy.
- J. le R. d'Alembert, "Recherches sur la courbe que forme une corde tenduë mise en vibration", *Histoire de l'Académie royale des sciences et belles-lettres de Berlin*, année 1747, 214–219: the wave equation and its solution.
- R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *American Journal of Physics* 80 (2012), 1051–1060: the film, the ideal model and a finer one.
- A. P. French, *Vibrations and Waves* (Norton, 1971), chapters 5 to 7: coupled oscillators, normal modes and the continuum.
- L. Brillouin, *Wave Propagation in Periodic Structures* (McGraw-Hill, 1946), chapter 1: the chain of masses and its dispersion, at length.
- MIT 8.03 Vibrations and Waves, Walter Lewin, Lectures 5 to 7: coupled oscillators, normal modes and waves on a chain and a string.
