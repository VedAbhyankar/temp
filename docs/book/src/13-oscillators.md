# Oscillators

On Saturday 10 June 2000 London opened its first new bridge across the Thames in more than a century, a shallow suspension footbridge of 325 m.[@taylor-millennium; @belykh2021bridge, table 1] By Douglas Taylor's{{index:Taylor, Douglas P.}} account nearly 100,000 people crossed it that day; at the peak about 2,000 stood on the deck at once, 1.5 to the square metre, and the deck swayed sideways at frequencies between 0.5 and 1.1 Hz with accelerations up to a quarter of g. People held the handrails to stay upright. The crowd was cut down on 11 June, the sway came back, and on 12 June the bridge was closed.[@taylor-millennium] {{experiment:millennium2000-sway}}{{chronology:millennium2000-sway}} The engineers' tests later traced the sway on opening day at about 50 mm on the south span and 70 mm on the centre span.[@strogatz2005crowd, Supplementary Information, 14] A footbridge is designed against the steady weight of a crowd many times over; this one was undone by a sideways force a walker makes with each step, which Strogatz and colleagues model as at most 30 N.[@strogatz2005crowd, Supplementary Information, 1] A force that small moves a span of hundreds of tonnes by centimetres only when it comes in time with a motion the span already has.

This chapter is about such motions. A body near a place of stable balance, disturbed, swings about it; the force that returns it is proportional to the displacement, for any smooth law of force, near enough to the balance. That law, Hooke's, gives simple harmonic motion, whose period does not depend on the size of the swing: the property Galileo saw in the pendulum and Huygens built clocks on. Friction takes the energy away at a rate the motion sets, and a periodic force can put it back, most of all at the oscillator's own frequency. The Millennium Bridge and the Tacoma Narrows bridge are both told as cases of that resonance. The record shows two cases of something else, a force in step with the velocity, which acts as a damping below zero. The chapter ends where the linear law ends: a pendulum swung through 80 degrees, whose period Gauss's arithmetic-geometric mean gives exactly.

Three threads of the book run through it. The energy of the oscillator, kinetic and potential traded every quarter swing, is the conserved quantity of {{ref:ch:5}} in its simplest working form (thread 2). The oscillator is the test bed of the integrators of {{ref:ch:8}}, and the place where a symplectic method's bounded energy can be computed in closed form (thread 4). The history runs from Hooke's anagram of 1676 to the bridges of 1940 and 2000 (thread 5). The order is logical: the general law first, the instances after, each with its history where it enters.

## Every balance is a spring {#sec:hooke}

Take any body at rest in a stable balance: a block hanging from a spring, a bob below its pivot, an atom between its neighbours, a bridge deck between its towers. Describe its configuration by one coordinate x, with x = 0 at the balance, and let U(x) be its potential energy ({{ref:ch:5}}). The balance is a minimum of U, so U′(0) = 0 and U″(0) ≥ 0. Taylor's theorem with the Lagrange form of the remainder gives, for some ξ between 0 and x,

U(x) = U(0) + ½ U″(0) x² + ⅙ U‴(ξ) x³,  {#eq:taylor}

and the force on the body, F = −dU/dx, is

F(x) = −U″(0) x − ½ U‴(ξ′) x²,  {#eq:force-near}

for some ξ′ between 0 and x. Write k = U″(0). Near any minimum the force is

F = −k x,  {#eq:hooke}

{{define:Hooke's law}}, with an error at most ½ max|U‴| x², which shrinks as the square of the displacement while the force itself shrinks only as its first power. The constant k is the {{define:stiffness}}, the force per unit displacement, in N/m. No property of springs went into the derivation. Every smooth potential has this shape near its bottom, which is why one law describes springs, pendulums, bridges and molecules.

The error term has a size. A spring whose force is F = −k x − c x³, with k = 100 N/m and c = 10⁴ N/m³, has its cubic term equal to 10⁻⁴ of the linear one at 1 mm and equal to it at 10 cm. The first is a spring obeying Hooke's law to one part in ten thousand; the second is a different law.

::: sim
The spring is `Spring` in `engine/tier9_oscillation/spring.py`, its stiffness surely positive in our universe (A9.1) and its own mass left out (A9.2). The cubic spring's exact period is `cubic_period` in `closed_form.py` (A9.23): 3.75 × 10⁻⁵ shorter than the harmonic 0.628319 s at 1 mm, 24.1 % shorter at 10 cm. {{index:Hooke's law}}
:::

The sign of k is the sign of the curvature. At a maximum of U, k < 0, and the force pushes the body away from the balance: x″ = |k| x/m, whose solutions grow as cosh(√(|k|/m) t). Matter that holds its shape sits at minima of its energy, so its springs pull back; a universe with springs that push would hold no shape at all.

::: sim
[Springs that push away](preset:NEGATIVE_STIFFNESS) bends A9.1 through the Scene: a 1 kg block on −100 N/m, nudged 1 mm, is 74.2099 mm out at 0.5 s, the spring's energy at −0.275356 ± 4 × 10⁻⁷ J and the system's total at 6.9 × 10⁻⁸ ± 4.8 × 10⁻⁷ J, which holds its starting zero. The block beside it on +100 N/m is 0.28 mm out.
:::

## Ut tensio sic vis {#sec:anagram}

Robert Hooke announced the law before he stated it. At the end of his *Description of Helioscopes* of 1676 he listed ten inventions he meant to publish, the third "The true Theory of Elasticity or Springiness, and a particular Explication thereof in several Subjects in which it is to be found: And the way of computing the velocity of Bodies moved by them", followed by fourteen letters, "ceiiinosssttuu".[@hooke1676helioscopes, 31] {{chronology:hooke1676-anagram}}{{index:Hooke, Robert}} An anagram fixed priority without giving the secret away. Two years later, in *Lectures de Potentia Restitutiva, or of Spring*, he solved it:

> About two years since I printed this Theory in an Anagram at the end of my Book of the Descriptions of Helioscopes, viz. c e i i i n o s s s t t u u, id est, Ut tensio sic vis; That is, The Power of any Spring is in the same proportion with the Tension thereof: That is, if one power stretch or bend it one space, two will bend it two, and three will bend it three, and so forward.[@hooke1678potentia, 1]

{{chronology:hooke1678-spring}}The Latin reads "as the stretch, so the force". In the same lecture Hooke says he had found the theory "about eighteen years since" and shown it to the King at Whitehall about three years before, and he describes the trial: a wire coiled into a helix, hung from a nail, and loaded in a scale with weights in the proportions 1, 2, 3, 4, 5, 6, 7, 8, which stretch it by equal steps.[@hooke1678potentia, 1–2] He prints no table of readings; the claim rests on the description.

The mapping to equation {{num:eq:hooke}} goes term by term. Hooke's "power" is the weight in the scale, the force applied to the spring; the modern F is the force the spring exerts, equal and opposite by the third law ({{ref:ch:6}}), hence the minus sign. His "tension" is the stretch, the "space" the scale descends beyond the length the spring takes under its own weight; the modern x is the displacement from the unstretched length, or from any balance once a constant force is counted in the balance (Section {{num:sec:shm}}). His law is a proportion between two loadings, power₁ : power₂ = space₁ : space₂, in the style of Euclid's Book V; it names no constant. The modern form adds k, a quantity with its own unit, N/m, which makes the law a statement about one spring and lets two springs be compared. It also adds the domain: Hooke claimed the law "in all other springy bodies whatsoever, whether Metal, Wood, Stones, baked Earths, Hair, Horns, Silk, Bones, Sinews, Glass, and the like";[@hooke1678potentia, 4] equation {{num:eq:force-near}} says it holds near a balance, to an error that grows as x².

Hooke drew the consequence that matters here in the same lecture: from the law "it will be easie to give the reason of the Isochrone motion of a Spring or extended string", and "why a Spring applied to the balance of a Watch doth make the Vibrations thereof equal, whether they be greater or smaller".[@hooke1678potentia, 5] Equal vibrations whatever their size is the property the next section derives.

## Simple harmonic motion {#sec:shm}

A body of mass m on a spring of stiffness k, with no other force along the line, obeys Newton's second law with the force of equation {{num:eq:hooke}}:

m x″ = −k x,  or  x″ = −ω₀² x,  ω₀ = √(k/m).  {#eq:shm}

The constant ω₀ is a rate, in 1/s: √((kg/s²)/kg). A spring and a mass make a clock, and nothing else in the pair carries a time.

We can solve equation {{num:eq:shm}} two ways, and each teaches something. The first uses the energy. Multiply both sides by x′ and use the chain rule, x′ x″ = d(½x′²)/dt and x x′ = d(½x²)/dt:

d/dt (½ m x′² + ½ k x²) = 0.  {#eq:energy-rate}

The quantity in the parentheses is constant along every solution. This is the energy integral, the indefinite integral of equation {{num:eq:energy-rate}}, with a constant E fixed by the start:

½ m v² + ½ k x² = E.  {#eq:energy}

The kinetic energy ½ m v² and the spring's potential energy ½ k x² trade, and their sum stays: thread 2 in its plainest form ({{ref:fig:swing}}). At the turning points v = 0 and x = ±A with E = ½ k A²; at the balance x = 0 and |v| = ω₀ A.

The second way finds x(t). Solve equation {{num:eq:energy}} for the speed, v = ±ω₀ √(A² − x²), separate the variables and integrate, now as a definite integral from the start x(0) = A, where the body is at rest, to the place x at the time t, the body moving toward smaller x:

∫_{A}^{x} dx′ / √(A² − x′²) = −ω₀ ∫_{0}^{t} dt′.  {#eq:separate}

The left side is arccos(x/A) − arccos 1 up to its sign; the passage from the antiderivative arccos to the definite integral is the fundamental theorem of calculus, evaluated at the two ends. So arccos(x/A) = ω₀ t, and

x(t) = A cos ω₀t.  {#eq:cosine}

For a start with any position x₀ and velocity v₀, the equation is linear, so the sum of two solutions is a solution, and x = x₀ cos ω₀t + (v₀/ω₀) sin ω₀t meets both starting conditions, as substitution at t = 0 shows. Its period is

T₀ = 2π/ω₀ = 2π √(m/k),  {#eq:period}

and A appears nowhere in it. That is {{define:simple harmonic motion}}: a sinusoid of any amplitude, all at one period, the property of {{define:isochronism}} that Hooke claimed for his watch spring.

::: figure swing
{{svg:ch13.swing_and_energy}}
A 1 kg block on a 100 N/m spring, let go 0.1 m from its balance. Left: its displacement, the calculator's −0.1 cos 10t m, with the period 0.62832 s marked. Right: the kinetic energy ½ m v² (solid) and the spring's energy ½ k x² (dashed) trade twice a swing, and their sum stays at 0.5 J.
:::

A constant force leaves the period alone. Hang the block in the Earth's pull, g = 9.82022 m/s² at the latitude the scene uses: the spring's energy plus the weight's, ½ k x² − m g x, is a parabola of the same curvature k with its bottom moved down by m g/k = 0.0982022 m. Measured from that new balance the motion is equation {{num:eq:cosine}} again, with the same ω₀. A spring scale hung in a lift therefore keeps its period whatever the lift does at constant acceleration.

::: sim
[A block bounces on a spring](preset:SPRING_AND_MASS) hangs 1 kg from 100 N/m in the Earth's pull and lets it go 0.1 m below its balance, stepped by symplectic Euler at dt = 1 ms beside the oscillator's closed form, `harmonic` in `engine/tier9_oscillation/closed_form.py`, checked every step (A9.25). A watch on the vertical velocity finds it at zero at 0.314 ± 0.002 s and 0.6285 ± 0.0035 s, holding the half and whole periods, 0.31416 s and 0.62832 s. At 0.7 s the run has the block 0.07506 ± 0.0035 m below the balance, the calculator 0.0753902 m, which is −0.1 cos 7 m. {{index:simple harmonic motion}}
:::

::: example energy-check The block's speed at the balance
The strategy is to use the energy equation {{num:eq:energy}} once, with no time in it. The block of {{ref:fig:swing}} has E = ½ k A² = ½ × 100 N/m × (0.1 m)² = 0.5 J. At the balance all of it is kinetic: ½ × 1 kg × v² = 0.5 J, so |v| = 1 m/s, which is ω₀ A = 10 /s × 0.1 m.

The time to get there is a quarter period, T₀/4 = 0.15708 s, from equation {{num:eq:period}}. A body falling freely from rest reaches 1 m/s in 1/9.82 s = 0.102 s; the spring's force is largest at the start and falls to zero at the balance, so the block takes half as long again.

The energy equation answers questions about speed and place without the solution x(t), and it holds for any force with a potential. It fails as a description only where something takes energy away, the subject of Section {{num:sec:damping}}.
:::

## The pendulum, in the small and in the large {#sec:galileo}

A bob of mass m on a light rod of length L, swinging through the angle θ from the vertical, has the potential energy m g L (1 − cos θ) and the kinetic energy ½ m L² θ′². Its equation of motion, from Newton's second law along the arc, is

θ″ = −(g/L) sin θ.  {#eq:pendulum}

Near the bottom sin θ = θ − θ³/6 + …, the force is Hooke's with k/m = g/L, and the pendulum swings with T₀ = 2π √(L/g), its mass absent and its amplitude absent. This is the isochronism Galileo described in 1638. His Salviati lets a lead bob and a cork bob go together: "Each vibration, whether of ninety, fifty, twenty, ten, or four degrees occupies the same time".[@galileo1914twonew, 85 (Ed. Naz. VIII, 129)] {{chronology:galileo1638-discorsi}}{{index:Galilei, Galileo}} Later on the same day he states that descents along arcs "provided these do not exceed 90°" are "all traversed in equal times", and that the times of vibration of pendulums of different lengths stand "as the square roots of the lengths of the thread".[@galileo1914twonew, 95–96 (Ed. Naz. VIII, 139–140)]

Galileo's statements in his own form and the modern form part ways at one point. His second statement is T ∝ √L, which equation {{num:eq:period}} carries over unchanged, with the constant 2π/√g that his proportion does not name. His first is T independent of the amplitude up to 90°, which the linear law grants and equation {{num:eq:pendulum}} denies: the restoring force m g sin θ falls short of the linear m g θ, more the wider the swing, and a wide swing takes longer. Thirty-five years later Huygens wrote it plainly in the *Horologium Oscillatorium*: "oscillationes exiguae, puta 5 vel 6 partium, satis aequalia tempora habent, magnae vero non item", small swings, say of 5 or 6 degrees, keep times equal enough, and large ones do not.[@huygens1673horologium, pt. 4, prop. 25] {{chronology:huygens1673-horologium}}{{index:Huygens, Christiaan}} He found the curve that does keep exact time. A bob sliding on a cycloid with its vertex down reaches the bottom in the same time from any starting point, a time that stands to the free fall down the cycloid's axis as half the circumference of a circle to its diameter.[@huygens1673horologium, pt. 2, prop. 25] On the cycloid the restoring force along the path is exactly proportional to the arc length from the bottom, so the motion along the arc is equation {{num:eq:shm}} with no error term. The circle is the curve on which the error term of equation {{num:eq:force-near}} is present, and Section {{num:sec:agm}} computes what it costs.

## Damping {#sec:damping}

A real oscillator loses its energy. The simplest loss is a force against the velocity and proportional to it, −b v, the force of a piston in oil, a dashpot, with the damping coefficient b in N s/m = kg/s. It takes energy at the rate b v², since the rate of work of a force is F · v. Newton's second law becomes

m x″ + b x′ + k x = 0,  or  x″ + 2γ x′ + ω₀² x = 0,  γ = b/(2m).  {#eq:damped}

The equation is linear with constant coefficients, so it has solutions $e^{λt}$; substituting gives λ² + 2γλ + ω₀² = 0, with roots

λ = −γ ± √(γ² − ω₀²).  {#eq:roots}

The sign under the root sorts the motions into three regimes, set by the {{define:damping ratio}} ζ = γ/ω₀ = b/(2√(k m)).

Below critical, ζ < 1, the roots are complex, −γ ± i $ω_d$ with $ω_d$ = √(ω₀² − γ²), and the real solutions are

x = e^{−γt} (x₀ cos ω_d t + ((v₀ + γ x₀)/ω_d) sin ω_d t).  {#eq:under}

The body rings down inside the envelope $e^{−γt}$ at a slightly lower frequency. Above critical, ζ > 1, both roots are real and negative, and the body creeps back as the sum of two decaying exponentials, the slower one, $e^{(−γ + √(γ² − ω₀²))t}$, setting the pace. At ζ = 1 the roots meet at −γ, and $e^{−γt}$ alone misses one starting condition; the second solution is t $e^{−γt}$, as substitution shows, and

x = (x₀ + (v₀ + γ x₀) t) e^{−γt}.  {#eq:critical}

{{define:critical damping}} returns the body to the balance with no overshoot, faster than any heavier damping: the slow root −γ + √(γ² − ω₀²) rises toward zero as γ grows past ω₀, so more damping makes the creep slower. Car suspensions and the needles of meters are damped near ζ = 1 for this reason.

The three formulas are one function of γ² − ω₀², and there is one formula that holds on both sides of critical. Write μ² = γ² − ω₀² and C = cosh μt, S = (sinh μt)/μ: then x = $e^{−γt}$(x₀ C + (v₀ + γ x₀) S) for every sign of μ², with C and S summed as power series in μ²t², which contain only even powers of μ and need no square root. Below critical they are cos $ω_d$ t and (sin $ω_d$ t)/$ω_d$; at critical, 1 and t.

::: figure damping
{{svg:ch13.damped_three_ways}}
One spring and mass, ω₀ = 10 rad/s, let go 0.1 m below its balance under three dashpots: γ = 2 /s rings down inside the dashed envelope ±$0.1 e^{−2t}$ m at $ω_d$ = 9.79796 rad/s; γ = 10 /s, critical, returns with no overshoot; γ = 25 /s creeps back at the slow rate 2.0871 /s. Drawn from the calculator, equations {{num:eq:under}} and {{num:eq:critical}} and the over-damped pair.
:::

::: sim
[Damped three ways](preset:DAMPED_THREE_WAYS) hangs three 1 kg blocks on 100 N/m with dashpots of 4, 20 and 50 kg/s, stepped by velocity Verlet at 1 ms. `damped` in `engine/tier9_oscillation/closed_form.py` decides the regime on the range of γ − ω₀ and sums the series of C and S where that range holds zero or μ²t² is small (A9.15). At 1.5 s the runs stand 1.7828 mm above, 0.002 mm above and 4.57 mm below their balances, each within 7 µm of its closed form; the dashpots' heat, summed over each step, is 1.49779 ± 0.00068 J, and the blocks have lost 1.4979 J of the 1.5 J they started with (A9.18). {{index:critical damping}}
:::

The damping of a structure is usually given as ζ. The Millennium Bridge as built had 0.6 to 0.8 % of critical damping in its modes, as measured after the closure, against the 0.5 % assumed in its design; the retrofit's viscous dampers and tuned mass dampers raised the lateral modes past 20 %.[@dallard2001footbridge, 17, 21] An oscillator with ζ = 0.005 rings for about 1/(2πζ) = 32 cycles before its amplitude falls by the factor e.

## Driving and resonance {#sec:resonance}

A periodic force F₀ cos Ωt added to equation {{num:eq:damped}} gives

x″ + 2γ x′ + ω₀² x = f cos Ωt,  f = F₀/m.  {#eq:driven}

Its solution is the free motion of equation {{num:eq:under}}, which dies away, plus a steady motion at the drive's frequency, $x_s = P cos Ωt + Q sin Ωt$. Substituting and matching the cosine and sine terms gives two linear equations for P and Q, whose solution is

P = f (ω₀² − Ω²)/D²,  Q = 2γΩ f/D²,  D² = (ω₀² − Ω²)² + (2γΩ)².  {#eq:steady}

The steady amplitude is √(P² + Q²) = f/D. Divided by the stretch the force would give if it were steady, F₀/k = f/ω₀², it is the response of {{ref:fig:response}}: 1 at Ω = 0, a peak near ω₀ of height 1/(2ζ√(1 − ζ²)), and a fall as 1/Ω² far above. The peak is {{define:resonance}}. At ζ = 0.05 it is 10.01; at ζ = 0.005, the bridge's design value, 100.

The peak's height and its width are one number. The {{define:quality factor}} Q = ω₀/(2γ) = 1/(2ζ) is 2π times the energy stored over the energy the dashpot takes in one cycle: at amplitude A the stored energy is ½ m ω₀² A², and the dashpot takes ∫ b v² dt = b ω₀² A² (π/ω₀) = 2π m γ ω₀ A² per cycle, whose ratio times 2π is ω₀/(2γ). The width is measured between the two drive frequencies at which the steady swing's energy is half its peak, where D² is twice its least value. The least value of D² is 4γ²(ω₀² − γ²), at Ω² = ω₀² − 2γ², and setting D² equal to twice it gives a quadratic in Ω² with the roots

Ω² = ω₀² − 2γ² ± 2γ √(ω₀² − γ²).  {#eq:half-power}

For small damping these are Ω ≈ ω₀ ± γ, so the width is Δω ≈ 2γ = ω₀/Q: the sharper the peak, the longer the ringing. At ω₀ = 10 rad/s and ζ = 0.05 (γ = 0.5 /s, Q = 10), equation {{num:eq:half-power}} gives 9.46110 and 10.46363 rad/s, a width of 1.00253 rad/s against 2γ = 1 rad/s. The design's Q of 100 at 0.8 Hz makes a peak 0.008 Hz wide.

::: figure response
{{svg:ch13.driven_response}}
The steady swing of a driven oscillator over the static stretch F₀/k, against the drive's frequency over the oscillator's, for damping ratios 0.05, 0.1, 0.25 and 0.5, from the calculator's (P, Q), equation {{num:eq:steady}}. The peaks stand at 1/(2ζ√(1 − ζ²)): 10.01, 5.03, 2.07 and 1.15.
:::

With no damping and the drive exactly in tune, D = 0 and equation {{num:eq:steady}} fails. The steady motion is then x = (f/(2ω₀)) t sin ω₀t, as substitution into equation {{num:eq:driven}} with γ = 0 confirms: the swing grows in proportion to the time, by f/(2ω₀) each second. The drive does work on every cycle because its force and the velocity stay in step. Off tune and undamped, the drive slides in and out of step, and the swing from rest beats: x = (f/(ω₀² − Ω²))(cos Ωt − cos ω₀t), bounded by 2f/|ω₀² − Ω²|, its envelope repeating every 2π/|ω₀ − Ω|.

::: sim
[Driven at its own frequency](preset:RESONANCE) drives two 1 kg blocks on 100 N/m with 1 N, one at 10 rad/s and one at 8 rad/s, stepped by velocity Verlet at 1 ms; `driven` in `engine/tier9_oscillation/closed_form.py` is the calculator (A9.4, A9.25). At 1.6 s the tuned block is at −0.0230352 ± 9.2 × 10⁻⁶ m beside the closed form's −0.0230323 m, on an envelope that has grown at 0.05 m a second; the other is at 0.0536237 ± 6 × 10⁻⁶ m, inside its bound of 0.0556 m, its beat lasting π s. The drives have done 0.483542 ± 6.2 × 10⁻⁵ J of work and the blocks hold 0.483546 ± 0.00019 J (A9.18). {{index:resonance}}
:::

## Growth without a drive: the two bridges {#sec:bridges}

Resonance needs a rhythm from outside at the structure's frequency. A second kind of growth needs none. Suppose the force on the oscillator depends on its own velocity, F = +$c_w$ v, in step with the motion. It enters equation {{num:eq:damped}} as a damping −$c_w$: the net damping coefficient is b − $c_w$, and when it falls below zero the roots of equation {{num:eq:roots}} have a positive real part, σ = ($c_w$ − b)/(2m). Every small motion then grows as $e^{σt}$, by a fixed factor each period, from whatever start chance gives it. This is {{define:self-excitation}}. The two kinds of growth differ in form: resonance grows in a line, self-excitation by a factor ({{ref:fig:growth}}). The energy for self-excitation still comes from outside, from the walkers' muscles or the wind, but its timing comes from the structure.

On the Millennium Bridge, Arup's crowd tests found that the walkers' combined sideways force followed the deck's velocity: the more the deck moved, the harder the crowd pushed it on. Strogatz{{index:Strogatz, Steven H.}} and colleagues report the result as "the crowd drives the bridge with a force proportional to the bridge's velocity", F ≈ kV, from Dallard and colleagues' tests.[@strogatz2005crowd, 43; @strogatz2005crowd, Supplementary Information, 16–17] Each walker added acts as a small damping below zero, and the bridge's own damping is spent once the crowd passes a critical size $N_c$; below it a sway dies, above it the sway grows.[@belykh2021bridge, Introduction] In a stepwise test on the north span, its lateral mode at 1.03 Hz, the sway after the critical crowd was passed took about 60 s to reach 20 mm, as Strogatz and colleagues read Dallard's figure.[@strogatz2005crowd, Supplementary Information, 14 and 16] Why the walkers act so is disputed. Strogatz and colleagues model them as falling into step with the deck and with each other; Belykh{{index:Belykh, Igor}} and colleagues argue that each walker's balance correction alone gives a negative damping on average, and that the crowd's coherence is a consequence of the sway.[@strogatz2005crowd, 43; @belykh2021bridge, abstract] Both accounts agree on the bridge's side: a damping that the crowd drives below zero.

::: figure growth
{{svg:ch13.two_growths}}
Two kinds of growth. Left: one mode, ω₀ = 10 rad/s, driven at its own frequency by f = 1 m/s² with no damping grows in a line, x = (f/2ω₀) t sin ω₀t; the same mode with γ = −0.5 /s grows from 10 mm by the factor e every 2 s. Right: the bridge model, a 0.77 Hz mode of 500,000 kg at 1 % damping, from 10 mm: with 120 walkers of −300 N s/m it dies to 4.76 mm in 60 s, with 200 it grows to 20.1 mm. Both panels are the calculator's.
:::

::: example threshold The critical crowd of a model span
The strategy is to set the net damping to zero. A mode of modal mass M, angular frequency ω₀ and damping ratio ζ has the damping coefficient b = 2ζω₀M. With each walker contributing −$c_w$, the net is b − N $c_w$, zero at

$N_c = 2ζω₀M/c_w$.

The solution takes a model span: M = 500,000 kg, k = 11,703,400 N/m, so ω₀ = 4.8381 rad/s and f = 0.770001 Hz, near the south span's first lateral frequency, which Dallard and colleagues measured at 0.80 Hz;[@dallard2001footbridge, 21, 33, table 3] b = 48,381 kg/s, so ζ = 0.0100; and $c_w$ = 300 N s/m, the lateral walking force coefficient Dallard and colleagues found in the tests on the deck, "approximately 300Ns/m over the frequency range 0.5 to 1.0 Hz".[@dallard2001footbridge, 27] Then $N_c$ = 48,381/300 = 161.27. With 120 walkers σ = (36,000 − 48,381)/(2 × 500,000) = −0.012381 /s, and a sway of 10 mm falls to $10 e^{−0.7429}$ = 4.757 mm in 60 s; with 200 walkers σ = +0.011619 /s, and it grows to 20.08 mm.

What it signifies: the modal mass and the damping are chosen, and $N_c$ scales with both. The model fixes the kind of growth, exponential above a threshold and decay below it, which is what the bridge showed. It also puts every walker where the mode's motion is largest. Dallard and colleagues spread the walkers evenly along a span whose mode shape φ is a sine normalised to 1; a walker at φ moves with φ times the modal velocity and adds φ times its force to the modal force, so the crowd's term is the walker's coefficient times the mean of φ², which is ½. Their limiting number is therefore twice the one above, $N_L = 8πfMζ/c_w$, and they note that its coefficient changes where the walkers are confined to part of the span.[@dallard2001footbridge, 27–28]
:::

::: sim
[The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD) runs the two crowds for 60 s, stepped by velocity Verlet at 0.01 s, the walkers a dashpot below zero whose source the Scene names, as A9.3 requires. The run ends with the decks at (1.36 ± 0.62) mm and (5.63 ± 2.5) mm moving at −22.1 ± 3 mm/s and −93.2 ± 12 mm/s; the amplitudes √(x² + (v/ω₀)²) are 4.8 ± 0.8 mm and 20.1 ± 3.1 mm, holding the closed form's 4.757 mm and 20.08 mm. The evidence rows set the model's 161.27 beside the critical crowd of 165 the dataset holds and its 0.770001 Hz beside the printed 0.77 Hz; both figures are printed without an uncertainty, so each verdict is undecided (A0.40). {{index:self-excitation}}
:::

The Tacoma Narrows bridge is the older and more famous case. Opened on 1 July 1940, its slender deck gained the name "Galloping Gertie" for vertical oscillations in moderate winds, which it survived. On 7 November 1940, in a wind of 42 mph, it went into a twisting oscillation at 12 cycles a minute, 0.2 Hz, by Professor F. B. Farquharson's{{index:Farquharson, F. B.}} observation, and twisted itself apart.[@billah1991resonance, 119–120] {{experiment:tacoma1940-twist}}{{chronology:tacoma1940-collapse}} The textbook account calls this resonance with the vortices the wind sheds behind the deck. Billah and Scanlan's{{index:Billah, K. Yusuf}}{{index:Scanlan, Robert H.}} 1991 paper, written by two engineers who had studied the bridge's aerodynamics, takes that account apart with the record's numbers.[@billah1991resonance, 118] A bluff body sheds vortices at the Strouhal frequency $f_s = S U/D$, U the wind speed, D the body's depth and S a number near 0.11 for this deck, with D = 8 ft.[@billah1991resonance, 119–120] At U = 42 mph = 18.78 m/s that is $f_s$ = 0.11 × 18.78/2.438 = 0.85 Hz, "close to 1 Hz" in their words, "wholly out of synch" with the 0.2 Hz twist.[@billah1991resonance, 120] A drive at five times a mode's frequency moves it, by equation {{num:eq:steady}} with damping neglected, by 1/(1 − 25) = −1/24 of the static twist.

What fed the twist was the wind's moment on the twisting deck, which depended on the deck's angle and its angular velocity. Billah and Scanlan write the torsional equation as $I[α″ + 2ζ_α ω_α α′ + ω_α² α] = A₁ α′ + A₂ α$, with coefficients from wind-tunnel tests of a section model, and the term in α′ "was able to impart a net negative damping characteristic to the system"; the right side holds no function of time, and the equation is homogeneous.[@billah1991resonance, 121] Scanlan and Tomko's measurements showed the coefficient of α′ changing sign as the reduced wind speed rose, and the catastrophic mode was what they named "single-degree-of-freedom torsional flutter".[@billah1991resonance, 121] {{define:flutter}} is self-excitation by the flow of air. A 1/50 scale model of the whole bridge had already shown one torsional mode, at 1.44 Hz, growing without limit as the wind rose; divided by √50, the model's frequency scale, that is 0.20 Hz, the frequency Farquharson timed.[@billah1991resonance, 121] The paper's conclusion for teachers is that "forced resonance and self-excitation are fundamentally different phenomena".[@billah1991resonance, 118] This book takes the same position, for the reasons above: the frequency of the vortices does not match the twist, the equation of the twist has no outside rhythm, and a scaled model reproduced the instability from the deck's own motion.

::: sim
[Tacoma Narrows twists](preset:TACOMA_TWIST) sets three copies of a 0.2 Hz mode side by side for 40 s, stepped by velocity Verlet at 0.01 s: one driven at 1 Hz, which the closed form holds to 1/24 of its static twist; one fed by a wind dashpot of −50 kg/s against its own 12.566 kg/s, which grows from 10 mm to 21.14 ± 0.03 mm, the closed form's $10 e^{0.018717 × 40}$ mm; and one damped eight times harder, which dies to 3.64 mm. A9.3 allows a damping below zero only where the Scene names its source, here the wind, and the energy account flags the energy as fed from outside (A9.18). {{index:flutter}}
:::

## The oscillator as a test of integrators {#sec:integrators}

The oscillator is the integrator's proving ground, because its exact motion is known and its energy is conserved. {{ref:ch:8}} found forward Euler's orbit spiralling out and symplectic Euler's staying put ({{ref:sec:8/symplectic}}); on the oscillator the same contrast can be computed in closed form.

Write one step of length h for x″ = −ω₀² x, with the state (x, v). Forward Euler takes x₁ = x + h v, v₁ = v − h ω₀² x. Its energy per unit mass, E = ½v² + ½ω₀²x², becomes

E₁ = ½(v − hω₀²x)² + ½ω₀²(x + hv)² = (1 + ω₀²h²) E,  {#eq:euler-energy}

the cross terms cancelling. The energy grows by the same factor every step, whatever the state. Symplectic Euler updates the velocity first and moves with the new one: v₁ = v − hω₀² x, x₁ = x + h v₁. It does not keep E, but it keeps exactly the nearby quantity

H̃ = ½v² + ½ω₀²x² − ½ hω₀² x v,  {#eq:shadow}

as one can verify by substituting the step and expanding. The term in h makes the level curves of H̃ ellipses tilted against the true ones, and E oscillates within a fixed band about its start: with u = ω₀h/2, E/H̃ lies between 1/(1 + u) and 1/(1 − u), since |ω₀ x v| ≤ E. Velocity Verlet keeps ½v²/(1 − u²) + ½ω₀²x², by a similar computation, and its energy lies between (1 − u²) and 1 of its start.

At ω₀h = 0.2 the three predictions are: forward Euler's energy multiplied by 1.04 each step, 4.98 × 10¹⁰ after 628 steps; symplectic Euler's within 0.9091 and 1.1111 of its start, forever; Verlet's within 0.99 and 1. {{ref:fig:band}} runs the three. Both symplectic methods keep an exact conserved quantity, which is what puts a bound on their energy for all time; Interlude D takes up why ({{ref:ch:ID}}). A 10 rad/s spring stepped every millisecond has ω₀h = 0.01, and Verlet's band is then 2.5 × 10⁻⁵ of the energy.

::: figure band
{{svg:ch13.energy_band}}
The energy of the 1 kg, 100 N/m oscillator over 20 periods at ω₀h = 0.2, as a share of its true 0.5 J: forward Euler (amber) gains 4 % a step and leaves the panel within 0.2 s; symplectic Euler (blue) stays between 0.9091 and 1.111, equation {{num:eq:shadow}}'s band; velocity Verlet (pink) between 0.99 and 1. All three start from the same state.
:::

::: sim
`scheme` in `engine/tier9_oscillation/linear.py` is the step on a line, the same arithmetic as the SpringWorld's. A run of a body held alone on a line carries a proven bound in place of an estimate: the exact flow and the step written as matrices with ranges, the local error of each step grown by the flow's norm to the end (A9.6), and a step with ω₀h ≥ 2 refused for Verlet and symplectic Euler, which are unstable past it (A9.7). {{index:symplectic Euler}}{{index:velocity Verlet}}
:::

## The exact period of a finite swing {#sec:agm}

Equation {{num:eq:pendulum}} has no solution in elementary functions, but its period has an exact formula, and a fast way to compute it. The energy integral of the pendulum, found as equation {{num:eq:energy}} was, is

½ L² θ′² − g L cos θ = −g L cos θ₀,  {#eq:pendulum-energy}

for a swing let go from rest at θ₀. So θ′ = √(2g/L) √(cos θ − cos θ₀), and the period, four times the time from θ = 0 to θ₀, is the definite integral

T = 4 √(L/(2g)) ∫₀^{θ₀} dθ / √(cos θ − cos θ₀).  {#eq:period-integral}

The integrand grows without bound at the upper end, where the bob stops, and the integral converges because the growth is as 1/√(θ₀ − θ). We remove it by a change of variable. Let k = sin(θ₀/2) and define φ by sin(θ/2) = k sin φ, so that φ runs from 0 to π/2 as θ runs from 0 to θ₀. Since cos θ = 1 − 2 sin²(θ/2), the root becomes √(cos θ − cos θ₀) = √2 k cos φ, and differentiating, ½ cos(θ/2) dθ = k cos φ dφ, with cos(θ/2) = √(1 − k² sin² φ). The factors k cos φ cancel, and

T = 4 √(L/g) ∫₀^{π/2} dφ / √(1 − k² sin² φ) = (2T₀/π) K(sin(θ₀/2)),  {#eq:elliptic}

where K is the {{define:complete elliptic integral of the first kind}}. At θ₀ → 0, k → 0 and K → π/2, and T → T₀: the small-swing period is the limit, with its correction now computable. Expanding the integrand in powers of k and integrating term by term gives the series T/T₀ = 1 + θ₀²/16 + 11θ₀⁴/3072 + …, good for small swings and slow for large ones: at 80° its first two corrections give 1.13546, short of the true ratio by 0.002.

Gauss found the fast way. For two positive numbers a > b, form the arithmetic and geometric means and repeat:

a_{n+1} = (a_n + b_n)/2,  b_{n+1} = √(a_n b_n).  {#eq:agm}

In a manuscript the editors of his works printed as "De origine proprietatibusque generalibus numerorum mediorum arithmetico-geometricorum", Gauss shows that each $b_n$ is less than $a_n$, that the upper sequence falls and the lower rises, and that the gap $a_n$ − $b_n$ falls by more than half each step, so that both have one limit: "Hunc limitem vocamus numerum medium arithmetico-geometricum inter a et b, et per M(a, b) designamus", "this limit we call the arithmetic-geometric mean between a and b, and designate it M(a, b)".[@gauss1876werke3, 361–362] {{index:Gauss, Carl Friedrich}}{{index:arithmetic-geometric mean}} The 98th entry of his diary, dated 30 May 1799, reads in Cox's translation: "We have established that the arithmetic-geometric mean between 1 and √2 is π/ϖ to the eleventh decimal place; the demonstration of this fact will surely open an entirely new field of analysis", ϖ being Gauss's name for twice the integral ∫₀¹ dz/√(1 − z⁴), half the length of the lemniscate.[Gauss, Werke X.1, 542, as quoted in @cox1984arithmetic, 280–281] He published the link to the integral in 1818, in a paper on secular perturbations.[@cox1984arithmetic, 281] {{chronology:gauss1799-agm}}{{chronology:gauss1818-agm}}

Gauss's halving, in modern form, is faster than it looks. Since $a_{n+1} − b_{n+1} = (√a_n − √b_n)²/2$,

a_{n+1} − b_{n+1} = (a_n − b_n)² / (4 (a_{n+1} + b_{n+1})),  {#eq:quadratic}

the gap is squared each step: the number of correct digits doubles. And M is bracketed throughout, $b_n ≤ M ≤ a_n$, so the bracket at any step is a proven range for M. The link to equation {{num:eq:elliptic}} is Gauss's: the integral I(a, b) = ∫₀^{π/2} dφ/√(a² cos² φ + b² sin² φ) is unchanged when (a, b) is replaced by ((a + b)/2, √(a b)), under the substitution sin φ = 2a sin ψ/(a + b + (a − b) sin² ψ) (Problem {{num:prob:landen}}). Applied without end, the pair closes on (M, M), where the integral is π/(2M). With K(k) = I(1, √(1 − k²)) and √(1 − sin²(θ₀/2)) = cos(θ₀/2),

T / T₀ = 1 / M(1, cos(θ₀/2)).  {#eq:ratio}

::: example eighty The period at 80 degrees by hand
The strategy is equation {{num:eq:ratio}} with the means of equation {{num:eq:agm}}. At θ₀ = 80°, b₀ = cos 40° = 0.766044443119 and a₀ = 1.

| n | $a_n$ | $b_n$ | $a_n − b_n$ |
|---|---|---|---|
| 0 | 1.000000000000 | 0.766044443119 | 2.34 × 10⁻¹ |
| 1 | 0.883022221559 | 0.875239648964 | 7.78 × 10⁻³ |
| 2 | 0.879130935262 | 0.879122323244 | 8.61 × 10⁻⁶ |
| 3 | 0.879126629253 | 0.879126629242 | 1.06 × 10⁻¹¹ |

The gaps follow equation {{num:eq:quadratic}}: 0.233956²/(4 × 1.758262) = 7.78 × 10⁻³, and (7.78257 × 10⁻³)²/(4 × 1.758253) = 8.61 × 10⁻⁶. After three steps M = 0.87912662925, and T/T₀ = 1.137492559924. For a 1 m pendulum in g = 9.82022 m/s², T₀ = 2.005023 s and T = 2.280698 s.

Gauss's own table checks the result. It lists M(1, sin φ) for every half degree of φ, and cos 40° = sin 50°: the entry for 50° reads 0.8791266.[@gauss1876werke3, 403] {{experiment:gauss1799-agm-table}} The value computed here rounds to the same seven places, and 1/0.8791266 = 1.137493.

What it signifies: three steps of a mean give the period of a wide swing to eleven figures, where the series needs many terms for two. The pendulum let go at 80° runs 13.7 % slow on one let go at a few degrees, and falls a whole swing behind it after 2.00518/(2.28070 − 2.00518) = 7.28 of the narrow pendulum's swings.
:::

::: figure period
{{svg:ch13.pendulum_period}}
A pendulum's period over its small-swing period against the amplitude: the exact 1/M(1, cos(θ₀/2)) (solid), the first correction of the series, 1 + θ₀²/16 (dashed), and four entries of Gauss's table of M(1, sin φ) as printed, read at θ₀ = 180° − 2φ (dots): 1/0.8791266 at 80° and 1/0.9828890 at 30°. The ratio grows without bound as θ₀ nears 180°, where the bob would balance upright.
:::

::: figure period-applet
{{applet:ch13.period}}
Gauss's mean computing a pendulum's period. Move the amplitude and watch the gap between $a_n$ and $b_n$ square itself each step until the two values meet, after five steps at 170°; the ratio T/T₀ is shown with its range, beside the series 1 + θ₀²/16, which falls behind past 30°. Every number carries its range.
:::

::: sim
`arithmetic_geometric_mean` in `engine/tier9_oscillation/elliptic.py` carries both sequences as ranges and returns the bracket [b_n, a_n] of its last step as M's range; `pendulum_period_ratio` in `closed_form.py` gives T/T₀ = 1.137492559923922 ± 5.1 × 10⁻¹⁴ at 80° and 1.0000761596715666 ± 2.7 × 10⁻¹⁴ at 2° (A9.23). Every check that sets a linear frequency beside a finite swing states this correction (A9.24). [Galileo's pendulums at 80 and 2 degrees](preset:GALILEO_AT_EIGHTY_DEGREES) swings two 1 kg bobs on 1 m cords of 100,000 N/m in the Earth's pull, stepped by velocity Verlet at 0.5 ms; a watch on each bob's crossing under its pivot gives the periods 2.2810 ± 0.0005 s and 2.0055 ± 0.0005 s, holding the exact 2.28070 s and 2.00518 s. The narrow bob's window holds the harmonic 2.00502 s as well: at 2° the run cannot tell the exact period from the linear one, at 80° it can. The applet above runs `docs/book/port/tier9.js`, which `tests/test_book.py` holds to the engine bit for bit. {{index:arithmetic-geometric mean}}
:::

## What oscillators establish {#sec:conclusion}

Near any stable balance the restoring force is Hooke's, to an error that grows as the square of the displacement, and the motion it gives is a sinusoid whose period depends on the stiffness and the mass alone. The energy of that motion is traded between two forms and kept; a dashpot takes it at the rate b v², and a drive at the oscillator's frequency feeds it, with a peak response set by the damping. A force in step with the velocity feeds an oscillation with no rhythm from outside, and on the two most famous bridges in the subject that, and not a drive, is what the record shows. Past the linear law, the pendulum's period lengthens with its swing by a factor that Gauss's mean computes in a few steps.

Every oscillator in this chapter was one body on one line. Join many such bodies by springs, and a push given to one end reaches the other only after a time: the chain carries waves, and its speed of sound is the subject of {{ref:ch:14}}.

## Problems

::: problem lift-period conceptual
A block hangs from a spring in a lift. Does its period change when the lift accelerates upward at a constant rate? When the lift falls freely?
::: shows
A constant force, the weight in the lift's frame plus the fictitious force, moves the minimum of ½ k x² − m $g_eff$ x and leaves its curvature k alone; the period 2π√(m/k) is unchanged in both cases, and in free fall the balance is the spring's unstretched length.
:::

::: problem resonance-not conceptual
Explain, using equation {{num:eq:steady}} and the figures of Section {{num:sec:bridges}}, why vortex shedding at 0.85 Hz could not drive the Tacoma Narrows bridge's 0.2 Hz twist to destruction by resonance.
::: shows
The ratio Ω/ω₀ ≈ 4.2 puts the drive far above the peak; the steady response is about 1/((Ω/ω₀)² − 1) ≈ 1/17 of the static twist, and the twist that grew had no outside rhythm: its growth was exponential, the sign of a negative damping.
:::

::: problem cycloid conceptual
Why is the cycloidal pendulum isochronous at every amplitude, while the circular pendulum is so only in the limit of small swings?
::: shows
On the cycloid the tangential component of gravity is proportional to the arc length s from the bottom, so s″ = −(g/4a) s exactly; on the circle it is m g sin(s/L), which falls below the linear term by an amount growing as s³.
:::

::: problem euler-energy derivation
Derive equation {{num:eq:euler-energy}}, and show that symplectic Euler keeps the quantity H̃ of equation {{num:eq:shadow}} exactly.
::: shows
The cross terms −hω₀²xv and +hω₀²xv cancel in forward Euler's energy; for symplectic Euler, substituting v₁ = v − hω₀²x and x₁ = x + hv₁ into H̃(x₁, v₁) and expanding returns H̃(x, v) term by term.
:::

::: problem landen derivation
Show that I(a, b) = ∫₀^{π/2} dφ/√(a² cos² φ + b² sin² φ) equals I((a + b)/2, √(a b)), using Gauss's substitution sin φ = 2a sin ψ/(a + b + (a − b) sin² ψ), and conclude equation {{num:eq:ratio}}.
::: shows
The substitution maps ψ from 0 to π/2 onto φ from 0 to π/2; the differential and the root combine to dψ/√(a₁² cos² ψ + b₁² sin² ψ) with a₁, b₁ the two means; iterating and taking the limit gives π/(2M(a, b)), and K(k) = I(1, √(1 − k²)).
:::

::: problem critical-fastest derivation
Show that for a given ω₀ the slowest decay rate of an over-damped oscillator, γ − √(γ² − ω₀²), falls as γ grows, and that critical damping gives the fastest return without overshoot.
::: shows
The derivative of γ − √(γ² − ω₀²) with respect to γ is 1 − γ/√(γ² − ω₀²) < 0; at γ = ω₀ the rate is ω₀, the largest; below critical the motion crosses the balance.
:::

::: problem bridge-threshold estimate
Strogatz and colleagues give the north span's lateral mode as M = 113,000 kg, ω₀ = 6.47 rad/s and ζ = 0.0075. Estimate the critical crowd if each walker contributes −300 N s/m, first with every walker at the mode's largest motion and then spread evenly along the span as Dallard and colleagues assume, and compare both with the crowd of 160 they take for the stepwise test on that span. What does the comparison say about where the test's walkers stood?
::: shows
b = 2ζω₀M = 1.10 × 10⁴ kg/s, so $N_c$ ≈ 37 walkers at the antinode; spread evenly over a sinusoidal mode each walker counts on average for half, and $N_L$ = 8πfMζ/c_w ≈ 73 at f = 1.03 Hz. Both lie below 160. In the crowd tests Dallard and colleagues describe, the walkers circled two marker poles whose spacing set where on the span they walked, and the authors state that the coefficient changes where walkers are confined to part of the span; walkers kept away from the antinode count for less, and more of them are needed.
:::

::: problem tacoma-strouhal estimate
At what wind speed would the Tacoma Narrows deck, D = 8 ft and S = 0.11, shed vortices at its 0.2 Hz twist? Was such a wind unusual at the site?
::: shows
U = f D/S = 0.2 × 2.438/0.11 = 4.4 m/s, about 10 mph, a light wind; the bridge met such winds often without failing, which is further evidence against vortex resonance as the cause of the collapse.
:::

::: problem damping-run computational
Load [Damped three ways](preset:DAMPED_THREE_WAYS), run it to 0.5 s, and check the under-damped block's displacement from its balance against equation {{num:eq:under}} by hand.
::: shows
With x₀ = −0.1 m, v₀ = 0, γ = 2 /s and $ω_d$ = 9.79796 rad/s, x(0.5) = $e^{−1}$(−0.1 cos 4.899 − 0.2/9.798 sin 4.899) = 0.000554 m, so the block is at −0.0976 m beside its balance at −0.0982 m; the run reads −0.0976488 ± 4.5 × 10⁻⁶ m.
:::

::: problem bridge-run computational
Load [The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD), change the crowds to 155 and 168 walkers, and run each for 60 s. Read each sway's amplitude, √(x² + (v/ω₀)²), with its range, and say whether the run can tell growth from decay on either side of the threshold of Example {{num:ex:threshold}}.
::: shows
The closed form gives σ = (300 N − 48,381)/10⁶ /s, −0.00188 /s at 155 and +0.00202 /s at 168, so a 10 mm sway ends near 8.9 mm and 11.3 mm; the answer compares each with the run's range, about ±0.8 mm at 120 walkers in the preset, and states whether the two ranges exclude 10 mm.
:::

::: problem agm-run computational
Using the applet of {{ref:fig:period-applet}} or a short script, find the amplitude at which a pendulum's period is 1 % longer than T₀, and the number of steps of the mean needed at 170°.
::: shows
T/T₀ = 1.01 at θ₀ = 22.81°, where the series gives θ₀²/16 = 0.01 at θ₀ = 0.4 rad = 22.92°; at 170° five steps bring the gap below 4 × 10⁻¹⁶ of the mean, and T/T₀ = 2.43936.
:::

## Further reading

- [@hooke1678potentia, 1–5]: the law, its anagram, and Hooke's own trial of it, in a lecture of twenty pages.
- [@billah1991resonance]: two engineers on what the Tacoma Narrows record shows, with the wind-tunnel evidence for torsional flutter.
- [@strogatz2005crowd]: the Millennium Bridge as a problem of crowds; its Supplementary Information gives the north span's figures and the test that fixed the critical crowd.
- [@belykh2021bridge]: a later analysis in which the walkers' balance, and not their synchrony, makes the negative damping.
- [@cox1984arithmetic]: the arithmetic-geometric mean, Gauss's diary and his proofs, with the elliptic integrals behind them.
- [@gauss1876werke3, 361–403]: Gauss's own treatment of the mean and his table.
