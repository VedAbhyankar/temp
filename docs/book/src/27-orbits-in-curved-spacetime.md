# Orbits in curved spacetime

::: sim
The numbers of this chapter are worked out as the book is built, by the functions of `tools/book_figures/ch26.py` on `physics/relativity/general`, the record `MERCURY_PERIHELION` and Clemence's table as Berche and Medina print it; the century's run is the preset's own.

{{session}}
>>> import math
>>> from book_figures import ch26
>>> from book_figures.ch0_marks import number
{{/session}}
:::

The clocks of {{ref:ch:26}} tested the metric with bodies that stand still or move slowly for a day. A planet tests it for centuries. Mercury goes round the Sun {{eval:number(ch26.orbits_a_century(), 3)}} times a century, at about {{eval:number(ch26.mercury_speed(), 2)}} km/s, and at each passage its perihelion, the point of the orbit nearest the Sun, falls at a slightly different place. Newton's law for the Sun and one planet gives an ellipse that closes on itself, and the perihelion of a lone planet stays where it is. Mercury's moves. Most of the motion was explained in the nineteenth century, by the pulls of the other planets and by the motion of the reference frame astronomers measure in; a small part was left over. This chapter tells how the part left over was found, what Einstein computed for it in November 1915, and how the computation follows from the metric: the orbit is a geodesic, the path of a body on which no force acts, and its equation in the Schwarzschild field has one term more than Newton's. Near a black hole the same equation gives orbits that Newton's law cannot hold at all.

## The forty-three seconds {#sec:residual}

The perihelion of a planet is measured as a longitude: an angle along the ecliptic from the vernal equinox, the point where the Sun crosses the celestial equator in March. The equinox itself moves. The Earth's axis turns round the pole of the ecliptic once in about {{eval:"{:,.0f}".format(round(ch26.precession_period(), -3)).replace(",", " ")}} years under the pulls of the Sun and the Moon on its equatorial bulge, and the equinox slides backward along the ecliptic with it. A perihelion that stood still among the stars would therefore appear to advance, measured from the equinox, by the general precession, about {{eval:number(ch26.PRECESSION[0], 4)}} arcseconds a century. The first change of representation in the question is this one: the observations give an angle from a moving origin, and the physics asks for an angle in a frame that does not turn.

Gerald Clemence of the U.S. Naval Observatory set out the account in 1947, in a table that Bertrand Berche and Ernesto Medina reprint.[@clemence1947relativity, table 2; @berche2024advance, table 2] The observed advance was {{eval:f"{ch26.OBSERVED[0]:.2f}"}} ± {{eval:f"{ch26.OBSERVED[1]:.2f}"}} arcseconds a century. The general precession took {{eval:f"{ch26.PRECESSION[0]:.3f}"}} ± {{eval:f"{ch26.PRECESSION[1]:.2f}"}} of it. Each planet's pull turns Mercury's ellipse a little, as the chapter on the long run shows for any perturbing force, and Clemence computed each share from the masses and orbits of the time: {{eval:", ".join(("the " if name == "Earth" else "") + f"{name} {share:.3f}" for name, share, _ in ch26.PLANET_SHARES)}}, and {{eval:f"{ch26.perihelion.SUN_ASPHERICITY_ARCSECONDS[0]:.3f}"}} ± {{eval:f"{ch26.perihelion.SUN_ASPHERICITY_ARCSECONDS[1]:.2f}"}} for the Sun's own flattening ({{ref:fig:budget}}). The table prints the precession and the planets together as {{eval:f"{ch26.TABLE_TOTAL[0]:.2f}"}} ± {{eval:f"{ch26.TABLE_TOTAL[1]:.2f}"}}. The rows as listed add to {{eval:f"{ch26.explained()[0]:.2f}"}} ± {{eval:f"{ch26.explained()[1]:.2f}"}}, the uncertainties in quadrature; the printed sum exceeds them by {{eval:f"{ch26.TABLE_TOTAL[0] - ch26.explained()[0]:.2f}"}}, far inside its σ, and the residual is the observed advance less the printed sum. The remaining difference, in arcseconds a century, was{{experiment:clemence1947-mercury}}{{chronology:clemence1947}}

Δϖ = 42.56 ± 0.94.  {#eq:residual}

::: figure budget
{{svg:ch26.budget}}
The turning of Mercury's perihelion a century after the general precession, in arcseconds, as Clemence computed it in 1947: the shares of Venus, Jupiter, the Earth, Saturn and Mars, each from that planet's pull (Uranus and Neptune add {{eval:f"{ch26.PLANET_SHARES[5][1] + ch26.PLANET_SHARES[6][1]:.2f}"}} together, too small to draw), and below them the residual that no planet accounts for, {{eval:number(ch26.residual().value.value, 4)}} ± {{eval:number(ch26.residual().sigma.value, 2)}}. The upright mark on the residual's bar is the advance of the Schwarzschild orbit from the century's run, {{eval:number(ch26.century_run()[0], 4)}}.
:::

The residual is a measured number with its standard uncertainty, and Newton's theory predicts a number for it: zero. The chapter on universal gravitation showed why. For two bodies under an inverse-square force the vector e = (v × h)/(G M) − x/r, which points from the Sun to the perihelion with the length of the eccentricity, is constant; the perihelion of a lone planet stands still. The pulls of the other planets turn e, and the turning was computed into the table. What Newton's law leaves, set beside {{ref:eq:residual}}, stands {{eval:number(ch26.verdict_newton().separation, 3)}} standard deviations away. The theory disagrees with the measurement.

The disagreement was found long before Clemence's figure. Urbain Le Verrier{{index:Le Verrier, Urbain}}, who had predicted Neptune from the irregularities of Uranus, worked out a theory of Mercury from its observed positions and reported in 1859 that it left about 38 arcseconds a century unexplained; he proposed unseen matter inside Mercury's orbit, a planet or a ring of small bodies, and the planet was searched for at eclipses for decades without success.[@leverrier1859theorie]{{chronology:leverrier1859-mercury}} Simon Newcomb{{index:Newcomb, Simon}} redid the reduction with more observations and better masses and in 1882 found 43.[@newcomb1882discussion] Both figures stood against Newton's law; neither had a theory to set beside it.

## Einstein's computation of November 1915 {#sec:einstein-1915}

Einstein presented his field equations to the Prussian Academy in four weekly communications in November 1915. In the third, on 18 November, he computed the orbit of a planet in the field of the Sun to the order the planets need, and found that its perihelion advances. His result, written in his own symbols, gives the turning per revolution as

ε = 24π³ a²/(T² c² (1 − e²)),  {#eq:einstein-epsilon}

with T the period of the orbit in seconds, a its semi-major axis, e its eccentricity and c the speed of light. "For the planet Mercury," he wrote, "the calculation gives an advance of the perihelion of 43″ a century, while the astronomers give 45″ ± 5″ as the unexplained difference between observation and Newtonian theory."[@einstein1915perihel, eq. 14]{{chronology:einstein1915-mercury}}{{index:Einstein, Albert!Mercury's perihelion}}

The form is a planetary astronomer's: it uses the period and the size of the orbit, the two quantities the observations give, and no mass. Kepler's third law in Newton's form, T² = 4π² a³/(G M), turns it into the form used today. Replace T² in {{ref:eq:einstein-epsilon}}:

ε = 24π³ a² G M/(4π² a³ c² (1 − e²)) = 6π G M/(c² a (1 − e²)).  {#eq:advance}

Term by term: Kepler's ellipse, with its a and e and the period they fix, carries over unchanged as the orbit the advance is reckoned on; the factor 6π G M/(c² a(1 − e²)) is what Einstein added, and it is small because G M/c² for the Sun, half its Schwarzschild radius, is {{eval:number(ch26.sun_lengths()[0], 3)}} km, against Mercury's semi-latus rectum p = a(1 − e²) of {{eval:number(ch26.sun_lengths()[1], 3)}} million km. Their ratio is G M/(c² p) = {{eval:number(ch26.semi_latus_ratio(), 3)}}. With the Sun's G M of the IAU's nominal value and Mercury's elements at the epoch J2000, {{ref:eq:advance}} gives {{eval:number(ch26.closed_form()[0], 4)}} arcseconds a revolution and, over the {{eval:number(ch26.orbits_a_century(), 4)}} revolutions of a Julian century, {{eval:number(ch26.closed_form()[1], 5)}} arcseconds a century. The 45 ± 5 that Einstein quoted and Clemence's later {{eval:number(ch26.residual().value.value, 4)}} ± {{eval:number(ch26.residual().sigma.value, 2)}} both hold it.

Einstein reached {{ref:eq:einstein-epsilon}} by an approximation to his own equations, carried to the order the problem needed, in a week. The rest of this chapter derives it again from the metric Schwarzschild found two months later ({{ref:sec:26/schwarzschild}}), in three steps: the law a free body obeys in a metric, the two quantities the Schwarzschild metric conserves, and the orbit equation they leave.

## The path of greatest proper time {#sec:geodesic}

In {{ref:part:VI}} two twins part and meet again, and the one who stayed in an inertial frame has aged more than the one who travelled out and back. In a frame without gravity, the straight world line between two events is the one along which a clock counts the most time. The equivalence principle makes that a statement about gravity, since a body in free fall is the body that, in a small enough box, stays at rest in an inertial frame: a body that falls freely, acted on by gravity alone, follows the world line of extremal proper time between any two of its events. Such a world line is a {{define:geodesic}}.

The weak metric of {{ref:ch:26}} shows what the principle means near the ground. A clock is thrown up and caught at the same place a time T later. Among all the paths it could take between the throw and the catch, which one makes it count the most time? Rising helps, since a clock higher up runs faster ({{ref:eq:26/redshift-first}}); moving costs, since a moving clock runs slow. For the family of paths z(t) = 4 h t(T − t)/T², which rise to a height h and return in the time T, the proper time of {{ref:eq:26/proper-time}} to first order in g z/c² and v²/c² is τ = T + (1/c²) ∫₀ᵀ (g z − ½ ż²) dt, with g z the rise of the potential. The two integrals are ∫₀ᵀ z dt = (2/3) h T and ∫₀ᵀ ż² dt = 16 h²/(3T), so

c² (τ − T) = (2/3) g h T − 8 h²/(3T).  {#eq:throw}

The gain is a parabola in h, greatest where its derivative (2/3) g T − 16 h/(3T) is zero, at h = g T²/8. That is the height a body thrown up reaches when it returns after the time T under the pull g: the free throw ({{ref:fig:throw}}). For a throw of 2 s at the Earth's surface, with g = {{eval:number(ch26.surface_g(), 4)}} m/s², it is {{eval:number(ch26.throw_best()[0], 3)}} m, and the thrown clock gains {{eval:number(ch26.throw_best()[1], 2)}} s on one held still. A path that rises higher pays more in speed than it gains in height; a lower one gains less.

::: figure throw
{{svg:ch26.throw}}
The proper time of a clock thrown up and caught 2 s later, against the height h its path reaches, for paths z(t) = 4h t(T − t)/T², written as c² (τ − T), equation {{num:eq:throw}}. A clock held still counts T. The curve is greatest at h = gT²/8 = {{eval:number(ch26.throw_best()[0], 3)}} m, the height of a free throw under the Earth's pull, where the clock gains {{eval:number(ch26.throw_best()[1], 2)}} s. The inset draws three of the paths as height against time: lower, free, and higher.
:::

The result holds for every path and every weak field, and it gives back Newton's law. To first order the proper time along any slow path is

τ = ∫ (1 + Φ/c² − v²/(2c²)) dt = T − (1/c²) ∫ (½ v² − Φ) dt,  {#eq:tau-action}

so a path makes τ greatest where it makes the integral of ½ v² − Φ least: Hamilton's action for a body of unit mass in the potential Φ, the subject of {{ref:part:III}}. Its stationary paths obey the Euler–Lagrange equation, which comes from comparing a path x(t) with a neighbour x(t) + η(t) that has the same ends, η(t₀) = η(t₁) = 0. For the integrand L(x, v) the change of the integral to first order in η is ∫ (∂L/∂x · η + ∂L/∂v · η̇) dt; integrating the second term by parts, and using the fixed ends, makes it ∫ (∂L/∂x − d/dt ∂L/∂v) · η dt. A stationary path makes this zero for every η, which is possible only if the bracket is zero at every t: were it nonzero at some instant, an η concentrated near that instant with the bracket's sign would make the integral nonzero. With L = ½ v² − Φ, ∂L/∂v = v and ∂L/∂x = −∇Φ, and the equation reads

dv/dt = −∇Φ.  {#eq:newton-from-geodesic}

That is Newton's law of gravitation, with no mass in it. The mass of the body never entered: the proper time of a clock does not depend on what the clock is made of. In Newton's theory the equality of inertial and gravitational mass, tested from Newton's pendulums to MICROSCOPE (the chapter on force and mass), is a coincidence of two numbers that cancel in $m_i$ a = $m_g$ g. In the geodesic law there is nothing to cancel. The path is a property of spacetime, and every body follows it. The thread of the kinds of mass, which the chapter on force and mass left as a fact without a reason, reaches here the reason Einstein gave it.

The derivation used the time part of the metric alone, and to first order. A planet moves fast enough, and long enough, that the next terms count. They come from the metric of a mass in full.

## What the Schwarzschild metric conserves {#sec:conserved}

Outside a single spherical mass at rest, Schwarzschild's metric, written in the plane of an orbit, is

ds² = −(1 − rₛ/r) c² dt² + dr²/(1 − rₛ/r) + r² dφ²,  {#eq:schwarzschild-metric}

with rₛ = 2 G M/c² the Schwarzschild radius of {{ref:eq:26/schwarzschild-rate}}, r the radius, φ the angle in the plane and t the time of a clock far away. Its time part is the static clock's rate of {{ref:ch:26}}; its radial part is the share of space, here exact.

The geodesics of {{ref:eq:schwarzschild-metric}} follow from the variational principle of {{ref:sec:geodesic}}, applied now with the full metric. It is convenient to vary the integral of $½ g_{μν} ẋ^μ ẋ^ν$ over the proper time, with the dot a derivative in τ, which has the same stationary paths as the proper time itself and no square root; the integrand here is Λ = ½[−(1 − rₛ/r) c² ṫ² + ṙ²/(1 − rₛ/r) + r² φ̇²]. Two of the coordinates, t and φ, do not appear in Λ, only their rates. For such a coordinate the Euler–Lagrange equation d/dτ(∂Λ/∂q̇) = ∂Λ/∂q has a zero right side, and ∂Λ/∂q̇ is constant along the orbit. The two constants are, per unit mass,

E = c² (1 − rₛ/r) dt/dτ,  L = r² dφ/dτ.  {#eq:constants}

The first is the energy: far from the mass, at low speed, E ≈ c² + ½ v² − G M/r, the rest energy and Newton's orbital energy. The second is the angular momentum per unit mass, h of the chapter on universal gravitation. That a quantity is conserved because the law does not change when a coordinate is shifted is Noether's theorem of {{ref:part:III}}: a metric unchanged under a shift of t conserves an energy, one unchanged under a turn in φ conserves an angular momentum. The symmetry of the field is what keeps them.

A third relation comes free. The proper time is defined by ds² = −c² dτ², so dividing {{ref:eq:schwarzschild-metric}} by dτ² gives −c² = −(1 − rₛ/r) c² ṫ² + ṙ²/(1 − rₛ/r) + r² φ̇². Putting in ṫ and φ̇ from {{ref:eq:constants}} and multiplying by 1 − rₛ/r,

(dr/dτ)² = E²/c² − (1 − rₛ/r)(c² + L²/r²).  {#eq:radial}

Multiplied out, the right side is (E²/c² − c²) + 2 G M/r − L²/r² + rₛ L²/r³. The first three terms are Newton's: twice the orbital energy, the pull, and the centrifugal barrier of an orbit with angular momentum L. The last, rₛ L²/r³, is new. It falls off faster than the others and lowers the centrifugal barrier: an extra pull inward that grows close to the mass.

## The orbit equation and its advance {#sec:orbit-equation}

The shape of the orbit, r as a function of φ, follows by the substitution Binet used for Newton's orbits: u = 1/r. Since dφ/dτ = L u², the radial rate is dr/dτ = −(1/u²) (du/dφ) L u² = −L du/dφ, and {{ref:eq:radial}} becomes

(du/dφ)² = (E²/c² − c²)/L² + (2 G M/L²) u − u² + rₛ u³.  {#eq:first-integral}

Differentiating in φ and dividing by 2 du/dφ, which vanishes only at the turning points,

d²u/dφ² + u = G M/L² + 3 G M u²/c².  {#eq:orbit}

Without its last term this is the orbit equation of Newton's theory, whose solution is the conic of the chapter on universal gravitation: u = (1 + e cos φ)/p with p = L²/(G M), and, since cos φ returns to its value after 2π, the orbit closes. The term 3 G M u²/c² is the whole of the relativistic effect on the shape. Beside G M/L² = 1/p it stands in the ratio 3 (G M/(c² p)) (p u)², and since p u lies between 1 − e and 1 + e, for Mercury it is at most 3 × {{eval:number(ch26.semi_latus_ratio(), 2)}} × {{eval:number(ch26.relativistic_share()[0], 3)}} = {{eval:number(ch26.relativistic_share()[1], 2)}}, at the perihelion.

A small term can be followed by perturbation. Write δ = G M/(c² p) and u = u₀ + u₁, with u₀ = (1 + e cos φ)/p the Newtonian ellipse and u₁ of order δ. Putting this into {{ref:eq:orbit}} and keeping the terms of first order in δ,

d²u₁/dφ² + u₁ = (3δ/p)(1 + 2e cos φ + e² cos² φ).  {#eq:perturbation}

The constant term and the cos² φ = ½(1 + cos 2φ) term force responses that stay small and repeat with φ: a slight change in the size of the ellipse and a slight change in its shape. The term in cos φ is different. It drives the equation at its own natural frequency, and the response to a force at resonance grows without bound: u₁ holds the term (3δ e/p) φ sin φ, as differentiating twice confirms. To first order in δ, then,

u ≈ (1/p)[1 + e cos φ + 3δ e φ sin φ] ≈ (1/p)[1 + e cos((1 − 3δ) φ)],  {#eq:precessing}

the last step using cos(φ − 3δφ) = cos φ + 3δφ sin φ to first order in δ φ. The perihelion, where the cosine is 1, comes round when (1 − 3δ) φ = 2π, at φ = 2π/(1 − 3δ) ≈ 2π + 6πδ. The orbit turns forward by

Δφ = 6π G M/(c² p) = 6π G M/(c² a(1 − e²))  {#eq:advance-derived}

a revolution: Einstein's {{ref:eq:advance}}. The bound on what this first order leaves out comes from an orbit close to a circle, where {{ref:eq:orbit}} can be solved for the frequency of small radial swings exactly. About the circular radius it is ω² = 1 − 6 G M u/c², and the angle from one perihelion to the next is 2π/ω = 2π(1 − 6x)^{−1/2} with x = G M/(c² r), which is 2π(1 + 3x + (27/2) x² + …). The first term after 6πx, 27π x² a revolution, is the model error of {{ref:eq:advance-derived}}: for Mercury {{eval:number(ch26.second_order(), 2)}} arcseconds a century, ten million times smaller than the advance.

::: figure turning
{{svg:ch26.turning}}
Newton's ellipse beside an orbit whose perihelion turns, both stepped from the same perihelion through three revolutions by Runge and Kutta's method on equation {{num:eq:orbit}}. Left: without the term 3GMu²/c², every perihelion (the dots) falls at the first, and the orbit closes. Right: with the term, each perihelion falls further round. The term is enlarged here to GM/(c²p) = 0.01, so that the turning, 6π × 0.01 = {{eval:number(6 * math.pi * 0.01, 2)}} radians a revolution, can be seen; for Mercury the ratio is {{eval:number(ch26.semi_latus_ratio(), 2)}}.
:::

## Mercury's century, computed {#sec:century}

The orbit equation {{num:eq:orbit}} can also be integrated as it stands, with no perturbation theory, and the integration then holds every order in δ. Written as two first-order equations for u and w = du/dφ, it is stepped through {{eval:number(ch26.orbits_a_century(), 3)}} revolutions, a Julian century, from Mercury's perihelion, by the classical Runge–Kutta method of order four, whose error after a fixed span of φ falls as the fourth power of the step; the step is 2π/4000 of a revolution. Each perihelion is found where w passes from positive to zero, between two steps. The step is then doubled and the run repeated: since the error goes as h⁴, the difference of the two runs divided by 2⁴ − 1 estimates the error of the finer one. A second run with the term 3 G M u²/c² switched off, Newton's twin of the orbit, should give no advance at all, and what it gives measures the method's own floor.

The century's run gives an advance of {{eval:number(ch26.century_run()[0], 7)}} arcseconds a century, with a width of {{eval:number(ch26.century_run()[1], 2)}} from the step-doubling estimate and the twin's floor of {{eval:number(ch26.century_run()[2], 2)}} together; both are estimates, the width an estimate of the error of a computation in floats. The closed form {{ref:eq:advance-derived}} gives {{eval:number(ch26.closed_form()[1], 7)}}, and the two agree within the run's width, as the model error says they must. Set beside Clemence's residual, the run lies {{eval:number(ch26.verdict_run().separation, 2)}} standard deviations away, and the two agree: the forty-three seconds that Le Verrier found are the turning of a geodesic in the Sun's field. The analysis of radio ranging to the MESSENGER spacecraft in orbit about Mercury gives general relativity's share as 42.9799 arcseconds a century, with the planets and the Sun's flattening fitted alongside.[@park2017precession]

Three idealizations sit under the computation, each with its limit. Mercury is a test particle: its own mass is neglected, and its G M is {{eval:number(ch26.mercury_ratio(), 2)}} of the Sun's, which changes the advance by about that fraction. The Sun is a sphere at rest: its flattening, which Clemence's table gives as 0.010 ± 0.02, moves the perihelion by at most {{eval:number(ch26.perihelion.sun_quadrupole_bound(), 1)}} arcseconds a century, beyond the run's width and far inside the residual's uncertainty. And the planets' share is taken from the table, computed with Newton's law; the run adds to it the single term that Newton's law lacks.

::: sim
[Mercury's perihelion](preset:MERCURY_PERIHELION) puts the Sun and Mercury on Newton's orbit in the scene, the ellipse that closes, and sets beside Clemence's residual (the record `MERCURY_PERIHELION`, `simulation/datasets/mercury_perihelion.py`) two runs of `perihelion.run` in `physics/relativity/general/perihelion.py`: the Schwarzschild orbit and Newton's twin. `orbit.rk4_step` steps {{ref:eq:orbit}} as the pair (u, w); `perihelion._hermite_crossing` places each perihelion by the cubic Hermite interpolant of w over its step; `perihelion.step_doubling` gives the estimate (A15b.4). `orbit.check_test_particle` refuses a body whose G M exceeds 10⁻⁶ of the central one's (A15b.1); `perihelion.sun_quadrupole_bound` states the Sun's {{eval:number(ch26.perihelion.sun_quadrupole_bound(), 1)}} arcseconds (A15b.2); the planets' share is the record's (A15b.3). The first integral {{ref:eq:first-integral}} serves as the run's energy check and stays at the rounding, below 2 × 10⁻¹⁵ relative over a revolution. `python tools/run_preset.py MERCURY_PERIHELION` prints both verdicts.
:::

## Near a black hole {#sec:strong-field}

At Mercury the new term in {{ref:eq:radial}} is a part in ten million. Close to a mass whose radius lies inside its own Schwarzschild radius, a black hole, it dominates. Measure the radius in Schwarzschild radii, x = r/rₛ, the proper time in the time light takes to cross one, σ = cτ/rₛ, and write λ = L²/(c² rₛ²) for the angular momentum and Ê = E/c² for the energy. Then {{ref:eq:radial}} becomes

(dx/dσ)² = Ê² − V(x),  V(x) = (1 − 1/x)(1 + λ/x²),  {#eq:effective-potential}

an equation of the form of a particle's energy in one dimension: the radial motion is that of a body of kinetic energy (dx/dσ)² in the effective potential V. The radius can only lie where V(x) ≤ Ê², and turns back at the points where V(x) = Ê². A circular orbit sits at a stationary point of V. Differentiating,

V′(x) = (x² − 2λx + 3λ)/x⁴,  {#eq:potential-slope}

which is zero where x² − 2λx + 3λ = 0, at x = λ ± √(λ² − 3λ). For λ > 3 there are two circular orbits ({{ref:fig:potential}}): the outer one at a minimum of V, stable, and the inner one at a maximum, from which the least push sends the body inward or outward. In Newton's theory, V would be 1 − 1/x + λ/x², whose centrifugal barrier rises without bound at small x, and every angular momentum has its stable circle.

Solving the circular condition for λ gives the angular momentum that holds a circle at x, λ(x) = x²/(2x − 3), whose derivative 2x(x − 3)/(2x − 3)² is negative for 3/2 < x < 3 and positive for x > 3. The angular momentum needed for a circle is therefore least at x = 3, where λ = 3, and there the two circular orbits of {{ref:eq:potential-slope}} merge into one, a double root of x² − 6x + 9. Inside x = 3 no circular orbit is stable. This is the {{define:innermost stable circular orbit}}, at r = 3rₛ = 6GM/c². The sign of 2x(x − 3) at a rational point is decided in whole numbers, so the bracket 2.9 < 3 < 3.1, where the derivative changes sign from negative to positive, is a proof with no rounding in it. As λ grows without bound, V/λ approaches (1 − 1/x)/x², whose derivative x⁻⁴(3 − 2x) changes sign at x = 3/2: the radius at which the barrier peaks for the fastest bodies, and at which light itself can go round in a circle, the photon sphere at 1.5 rₛ = 3GM/c².

::: figure potential
{{svg:ch26.potential}}
The effective potential V(x) = (1 − 1/x)(1 + λ/x²) of a body near a black hole, against the radius in Schwarzschild radii, for four angular momenta λ = L²/(c²rₛ²). For λ = 4 (violet) it has a maximum and a minimum, an unstable circular orbit (the hollow dot) and a stable one (the filled dot). At λ = 3 (green) the two merge at x = 3, the innermost stable circular orbit, and V has an inflection there. For λ = 2.99 (amber) V rises everywhere: a body has no circle to keep and falls in. The dotted line at 1.5 rₛ is the photon sphere, where the barrier peaks for the fastest bodies and light can circle.
:::

A black hole of ten solar masses has rₛ = {{eval:number(ch26.black_hole()[0], 3)}} km. A body at its periapsis 4 rₛ from it, moving at the speed that Newton's law would give an ellipse of eccentricity 0.7, has λ = {{eval:number(ch26.black_hole_swing()[0], 2)}}, just above the innermost stable orbit's 3. Newton's law keeps it on that ellipse forever. The Schwarzschild orbit from the same state, with Ê² = V(4) = {{eval:number(ch26.black_hole_swing()[1], 3)}}, stepped by the same Runge–Kutta method, swings between 4 rₛ and {{eval:number(ch26.black_hole_swing()[2], 3)}} rₛ and turns its periapsis by {{eval:number(ch26.black_hole()[1][1], 5)}}° a revolution, the same at 2000 and at 4000 steps a revolution; the first-order formula {{ref:eq:advance-derived}} gives {{eval:number(ch26.black_hole()[2], 4)}}° ({{ref:fig:rosette}}). At four Schwarzschild radii the first order is no guide, and the expansion that gave Mercury its 43 seconds has broken down: the model error is larger than the term it follows.

::: figure rosette
{{svg:ch26.rosette}}
An orbit about a black hole of ten solar masses, in units of its Schwarzschild radius, {{eval:number(ch26.black_hole()[0], 3)}} km. Starting at periapsis 4 rₛ with the speed of a Newtonian ellipse of eccentricity 0.7, the Schwarzschild orbit (solid) swings between 4 and {{eval:number(ch26.black_hole_swing()[2], 3)}} rₛ and turns by {{eval:number(ch26.black_hole()[1][1], 5)}}° a revolution, three revolutions drawn; Newton's ellipse through the same state (dashed) reaches {{eval:number(ch26.newton_apoapsis(), 3)}} rₛ and closes. The black circle is the horizon at rₛ, the dotted one the innermost stable circular orbit at 3 rₛ.
:::

A body with less angular momentum than the innermost orbit needs has no barrier at all. Released at rest at 2.9 rₛ with λ = 2.99, it has Ê² = V(2.9) = {{eval:number(ch26.plunge_release()[0], 3)}}, and since V rises everywhere inside, it falls. Its proper time to the horizon is a definite integral that {{ref:eq:effective-potential}} gives directly, $σ_h$ = ∫ dx/√(Ê² − V(x)) from 1 to 2.9; the integrand is infinite at the release, where Ê² = V, and the substitution x = 2.9 − s² removes the infinity, after which Simpson's rule gives $σ_h$ = {{eval:number(ch26.plunge_horizon()[0], 5)}}, {{eval:number(ch26.plunge_release()[1], 2)}} ms for this black hole. Meanwhile the body winds {{eval:number(ch26.plunge_turns(), 3)}} times round it. The time of a clock far away tells another story ({{ref:fig:plunge}}). By {{ref:eq:constants}}, dt/dτ = Ê/(1 − 1/x), which grows without bound as x approaches 1, and near the horizon each tenfold approach adds about ln 10 = {{eval:number(ch26.tenfold_approach(), 2)}} rₛ/c to the far clock's time: the far observer never sees the body arrive. The coordinates t and r, which serve well far away, fail at the horizon, while the body's own clock passes it in a finite time.

::: figure plunge
{{svg:ch26.plunge_figure}}
A plunge into a black hole from rest at 2.9 rₛ with λ = 2.99, the radius against time in units of rₛ/c. Blue: against the body's proper time σ, which reaches the horizon at {{eval:number(ch26.plunge_horizon()[0], 4)}}. Pink: against the time of a far clock, which grows without bound as the body nears the horizon; the dots are the run's stopping radii, from 2.88 rₛ to 1.001 rₛ, stepped by Runge and Kutta's method at 10⁻³ in σ.
:::

::: sim
[A black hole's orbits](preset:BLACK_HOLE_ORBITS) holds a test body at 4 rₛ from a black hole of ten solar masses, on Newton's law in the scene; the Schwarzschild orbit beside it is `perihelion.run` at 2000 and 4000 steps a revolution. `radii.isco_proof` and `radii.photon_proof` in `physics/relativity/general/radii.py` decide the sign of dλ/dx and of the photon slope at rational points in integer arithmetic (A15b.1), and `plunge.plunge` and `plunge.horizon_proper_time` step and integrate the fall (A15b.4). At the explainer's step of 10⁻⁴ in σ the plunge reaches 1.01 rₛ at σ = {{eval:number(ch26.plunge_at_explainer_step()[0][0], 5)}} and a far clock's {{eval:number(ch26.plunge_at_explainer_step()[0][1], 4)}}, the same to the digits printed as the step of 10⁻³ in the figure, which gives {{eval:number(ch26.plunge_at_explainer_step()[1][0], 5)}} and {{eval:number(ch26.plunge_at_explainer_step()[1][1], 4)}}.
:::

::: proof Exact Schwarzschild Binet equation, perihelion advance, and the ISCO at r = 3 r_s
1. *Orbit equation in u = 1/r.* In the equatorial plane (θ = π/2) of the Schwarzschild metric with f(r) = 1 − r_s/r (r_s = 2 G M/c²), the conserved energy per unit rest mass E = f c² dt/dτ and angular momentum h = r² dφ/dτ substituted into the normalization −c² = −f c² (dt/dτ)² + f⁻¹ (dr/dτ)² + r² (dφ/dτ)² give

(dr/dτ)² + f(r) (c² + h²/r²) = E²/c².

Change variable from τ to φ via dr/dτ = (dr/dφ)(h/r²) = −h du/dφ (where u = 1/r), divide by h², and expand f(r) = 1 − r_s u:

(du/dφ)² + u² = (E² − c⁴)/(c² h²) + (2 G M/h²) u + r_s u³.

Differentiating with respect to φ and cancelling 2 du/dφ yields the exact Schwarzschild Binet equation:

d²u/dφ² + u = G M / h² + (3 G M / c²) u².  {#eq:schwarzschild-binet}

2. *First-order secular perihelion advance.* Write ε = 3 (G M / (h c))² ≪ 1 and substitute the Newtonian ellipse u₀(φ) = (G M / h²)(1 + e cos φ) into the relativistic perturbation term (3 G M/c²) u₀² = (G M/h²) ε (1 + 2 e cos φ + e² cos² φ). The resonant forcing term 2 ε e (G M/h²) cos φ drives a secularly growing particular solution u_res(φ) = ε e (G M/h²) φ sin φ (since (d²/dφ² + 1)(φ sin φ) = 2 cos φ). Combining with u₀ gives

u(φ) = (G M/h²) [1 + e (cos φ + ε φ sin φ) + O(ε)] ≈ (G M/h²) [1 + e cos((1 − ε) φ)],

using cos((1 − ε)φ) = cos φ + ε φ sin φ + O(ε²). Perihelion returns when (1 − ε) φ = 2π, i.e., φ = 2π/(1 − ε) ≈ 2π(1 + ε), yielding the exact advance per orbit (recalling h² = G M a (1 − e²)):

Δφ = 2π ε = 6π G M / [a (1 − e²) c²].  {#eq:perihelion-exact}

3. *Innermost stable circular orbit (ISCO).* From the effective potential V_eff(r) = (1 − r_s/r)(1 + h²/(c² r²)), circular orbits satisfy dV_eff/dr = 0:

r_s / r² − 2 h² / (c² r³) + 3 r_s h² / (c² r⁴) = 0   ⟹   h² / c² = r_s r² / (2 r − 3 r_s).

Differentiating a second time and substituting h²/c² = r_s r² / (2 r − 3 r_s) into d²V_eff/dr² = −2 r_s/r³ + 6 h²/(c² r⁴) − 12 r_s h²/(c² r⁵) = 0 simplifies directly to

−2 r_s (2 r − 3 r_s) + 6 r_s r − 12 r_s² = 2 r_s (r − 3 r_s) = 0   ⟹   r_ISCO = 3 r_s = 6 G M / c²,

with corresponding specific angular momentum h_ISCO = √3 r_s c = 2√3 G M/c and specific binding energy 1 − √(8/9) = 5.719 per cent of m c².
:::

::: example ch27-mercury-psr Perihelion advance of Mercury and periastron advance of PSR B1913+16
Apply {{num:eq:perihelion-exact}} to two radically different relativistic binaries:
1. *Mercury around the Sun:* G M_⊙ = 1.3271244 × 10²⁰ m³/s², a = 5.790905 × 10¹⁰ m, e = 0.205630, orbital period T = 87.9691 days (415.205 orbits per Julian century). Equation {{num:eq:perihelion-exact}} gives Δφ = 6π (1.3271244 × 10²⁰) / [5.790905 × 10¹⁰ × (1 − 0.205630²) × (2.99792458 × 10⁸)²] = 5.0186 × 10⁻⁷ rad/orbit = 0.10352″/orbit. Over a century, 415.205 × 0.10352″ = 42.98″/century—matching Clemence's and MESSENGER's residual cleanly.
2. *Hulse–Taylor binary pulsar PSR B1913+16:* Total mass M = m₁ + m₂ = 2.828 M_⊙, semi-major axis a = 1.950 × 10⁹ m, eccentricity e = 0.61713, period P_b = 7.7519 h (1130.8 orbits/year). Plugging into {{num:eq:perihelion-exact}} gives Δφ = 6.526 × 10⁻⁵ rad/orbit, or 1130.8 × 6.526 × 10⁻⁵ × (180/π) = 4.226° per year—more than 35 000 times faster than Mercury's advance!
:::

## A ray past a mass {#sec:next-ray}

Every orbit in this chapter was the orbit of a body with mass, moving slower than light. The metric holds light too: a ray is a geodesic along which ds² = 0, whose proper time is zero. The photon sphere at 1.5 rₛ is where such a geodesic closes on itself in a circle, and far from the mass, at the Sun's limb, {{eval:"{:,.0f}".format(round(ch26.limb_in_schwarzschild_radii(), -3)).replace(",", " ")}} Schwarzschild radii from the centre, a ray is deflected a little and passes on. How far it is deflected depends on both coefficients of the metric, the time part that the clocks of {{ref:ch:26}} measured and the share of space that no clock at rest could see. Newton's theory, treating light as a stream of fast corpuscles, gives one answer, and Einstein's two answers, of 1911 and 1915, differ from each other by a factor of two. Which one the Sun obeys was settled at a solar eclipse in 1919, the subject of {{ref:ch:28}}.

## Problems

::: problem ch27-p1 derivation
Verify that along a circular Schwarzschild orbit of radius r > 3 r_s/2, the coordinate angular velocity measured by a distant observer obeys Kepler's third law identically, Ω = dφ/dt = √(G M / r³), while the ratio of proper time to coordinate time is dτ/dt = √(1 − 3 G M / (r c²)).
::: shows
From h/c = r √(r_s / (2 r − 3 r_s)) and E/c² = (1 − r_s/r) / √(1 − 3 r_s/(2r)), computing Ω = (dφ/dτ)/(dt/dτ) = (h/r²) / (E / (c² f)) cancels all factors of (1 − 3 r_s/(2r)) to give Ω = √(r_s c² / (2 r³)) = √(G M / r³), and dt/dτ = E/(c² f) = (1 − 3 r_s/(2r))^{−1/2}.
:::

::: problem ch27-p2 derivation
Show that for the unstable circular orbit at the photon sphere r = 3 G M / c² = 1.5 r_s, the impact parameter of an incoming photon asymptotically approaching the photon sphere is b_crit = (3√3 / 2) r_s = 3√3 G M / c². Any photon aimed inside b < b_crit is captured by the black hole.
::: shows
Null geodesics satisfy (dr/dλ)² = E²/c² − (1 − r_s/r) L²/r², so the peak of the photon potential (1 − r_s/r)/r² sits at r = 1.5 r_s with height 4/(27 r_s²). Setting E²/(c² L²) = 1/b_crit² = 4/(27 r_s²) yields b_crit = (3√3/2) r_s.
:::

::: problem ch27-p3 estimate
Evaluate the maximum efficiency η_max = 1 − E_ISCO / (m c²) of converting rest mass into radiation by matter spiralling down a thin Schwarzschild accretion disc to r_ISCO = 6 G M / c², and compare it with hydrogen-to-helium nuclear fusion (η_fusion ≈ 0.007).
::: shows
At r = 3 r_s, E_ISCO/(m c²) = (1 − 1/3)/√(1 − 1/2) = (2/3)√2 = √(8/9) = 0.94281, so η_max = 5.719 per cent—more than eight times the energy efficiency of stellar nuclear fusion.
:::

::: problem ch27-p4 estimate
The star S2 orbits the Galactic Centre supermassive black hole Sagittarius A* (M ≈ 4.30 × 10⁶ M_⊙) with semi-major axis a = 1031 AU and eccentricity e = 0.8846 (period 16.05 years). Compute its relativistic periastron advance per orbit in arcminutes and verify why the GRAVITY interferometer detected it cleanly in 2020.
::: shows
r_s = 2 G M/c² = 1.270 × 10¹⁰ m = 0.0849 AU; a(1 − e²) = 1031 × 0.2175 = 224.2 AU. Equation {{num:eq:perihelion-exact}} gives Δφ = 3π r_s / [a(1 − e²)] = 3π (0.0849 / 224.2) = 3.57 × 10⁻³ rad = 12.27 arcminutes per orbit—roughly 7000 times Mercury's shift per orbit.
:::

## Further reading

- A. Einstein, "Erklärung der Perihelbewegung des Merkur aus der allgemeinen Relativitätstheorie" (1915): the computation of November 1915, with the 43 seconds, in nine pages.
- B. Berche and E. Medina, "The advance of Mercury's perihelion", *European Journal of Physics* (2024): Clemence's table and a reading of the residual's history.
- S. Weinberg, *Gravitation and Cosmology* (1972), Chapter 8: the orbit equation and its perturbation.
- R. S. Park and others, "Precession of Mercury's Perihelion from Ranging to the MESSENGER Spacecraft" (2017): the measurement as it now stands.
