# Tier 5: gravitation between bodies, forces from potentials, and real integrators

Tier 3 closed on a measured failure. A 1 kg ball dropped from 490 m and stepped every 0.1 s by forward Euler had 48.02 J more mechanical energy after 10 s than it started with, and 480.2 J more after 100 s: the integrator, Tier 0's, adds energy at every step. Tier 4 closed on bodies that act on one another only when they touch. Tier 5 answers both. It adds the first force that depends on where another body is, Newton's gravitation, and with it two integrators that keep an orbit: symplectic Euler and velocity Verlet. Under velocity Verlet the falling ball keeps its 4802 J to rounding; a satellite circles the Earth three times on its circle; Mercury runs its ellipse; three equal bodies chase one another round a figure eight.

The mathematics is Newton's constant with its measured range, the force law, the potential φ and the field g = −∇φ, vector calculus (the gradient, the divergence and the curl) taken exactly in the engine's own arithmetic, the uniform field derived from Newton's law near a planet's surface, and three integrators with the truncation each leaves out (`engine/tier5_gravitation/`). The physics is universal gravitation, Kepler's laws, escape, and the many-body problem, which has no closed form. The simulation steps every body with a mass by the integrator a scene chooses, lets the bodies pull one another when the scene asks, and, where no closed form exists to check each body against, checks the system's momentum and energy (`simulation/scene.py`, `simulation/readings.py`, the sandbox's toolbar and Energy tab).

## Scope

**In.** Newton's law of universal gravitation, F = G m₁ m₂ / r², along the line between two bodies, equal and opposite. Its potential φ = −G M / r, a scalar field, its field g = −∇φ, a vector field, the potential energy U = m φ and the force F = −∇U. The curl that decides whether a force law has a potential, and the divergence of Gauss's law. The uniform field as Newton's law to first order in the height. The many-body sum of pulls, every pair. Three integrators: forward Euler kept as the known-bad baseline, symplectic Euler and velocity Verlet. The two-body orbits Kepler described, and the three-body motion no formula gives.

**Forbidden at this tier** (spec, Tier 5). A step that adapts to the motion. Orientation, spin and torque: the trigger to leave.

**Trigger to leave.** An elongated asteroid tumbling past a planet has its spin changed by the difference of the pulls on its two ends; Tier 5's bodies are points with no orientation (`tests/test_tier5_tumbling_asteroid.py`, see *The trigger to leave*).

## The mathematics

### G, measured

Newton's constant is a measurement. The engine holds CODATA 2018's value, G = 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻², with three of its standard uncertainties, 3 × 0.00015 × 10⁻¹¹, as its range (A5.2), the project's convention for a measured figure (A0.40). Every gravitational force and energy carries that range, 67 parts per million, beside its rounding. Its dimension is length³ / (mass time²), and the units algebra checks it: G m₁ m₂ / r² comes out in newtons.

### A planet, given by G M

A planet's pull is G M / r², and G and M are each known far less well than their product. The geocentric constant G M of the Earth is measured from satellites' orbits to two parts in a billion: 3.986004418 × 10¹⁴ m³/s², standard uncertainty 8 × 10⁵ (IERS Conventions 2010, table 1.1). G alone is known to 22 parts per million. So a planet a scene stands on is given by its G M and its radius (A5.27), each G M with three standard uncertainties as its range (A5.2):

| Planet | G M (m³/s²) | Standard uncertainty | Mean radius (m) | Sources |
|---|---|---|---|---|
| the Earth | 3.986004418 × 10¹⁴ | 8 × 10⁵ | 6 371 008.8 | IERS 2010; Moritz, Geodetic Reference System 1980 |
| the Moon | 4.9028001 × 10¹² | 1 × 10⁵ | 1 737 400 | GRAIL |

The Earth's radius is its mean radius R₁, the radius of a sphere of the Earth's volume. The real Earth is flattened by 21 km at the poles; the sphere is a model, exact by choice (`units.PLANETS`).

### The force law

Two bodies at x₁ and x₂ attract each other along the line between them (A5.3):

F on 1 = −G m₁ m₂ (x₁ − x₂) / |x₁ − x₂|³,  F on 2 = −F on 1.

Its size is G m₁ m₂ / r². The Earth pulls the Moon with 1.9805 × 10²⁰ N, and a 1 t ball pulls another 1 m away with 6.674 × 10⁻⁵ N. The acceleration a body is given does not depend on its own mass: G m₂ / r² toward the other, 9.82 m/s² at the Earth's surface.

### The potential, the field and the force

The same law can be written from one number at each place. A mass M at x_M sets up a **potential**

φ(x) = −G M / |x − x_M|,

in joules per kilogram (J/kg, which is m²/s²). φ is a **scalar field**: a function that gives one number at each place, zero infinitely far away and negative everywhere else. Ten metres from 10¹² kg, at (6, 8) m from a mass at the origin, φ = −6.6743 × 10⁻¹¹ × 10¹² / 10 = −6.6743 J/kg.

Its **gradient** collects its slopes along the axes, ∇φ = (∂φ/∂x, ∂φ/∂y), a vector at each place: a **vector field**. It points the way φ rises fastest, and its length is that rise per metre, in J/kg per metre, which is N/kg or m/s². For φ = −G M / r, ∇φ = G M (x − x_M) / r³, pointing away from the mass: (0.400458, 0.533944) m/s² at (6, 8) m. The **field** of the mass is the negative gradient,

g(x) = −∇φ(x) = −G M (x − x_M) / r³,

pointing toward the mass, of size G M / r², 0.66743 m/s² there: the acceleration of any body placed there, whatever its mass. A body of mass m at x has the potential energy U = m φ(x), in joules, and feels the force

F = m g = −∇U.

The force is the *negative* gradient of the potential energy: it points down the slope of U, toward where U is lower. The sign is what keeps energy. Along a path x(t) the potential energy changes at the rate dU/dt = ∇U · v, and the force's power, the rate it gives kinetic energy, is dK/dt = F · v (A3.6). With F = −∇U the two cancel, d(K + U)/dt = 0. With +∇U they would add, and a ball would speed up as it climbed.

| Quantity | Symbol | Kind | Unit |
|---|---|---|---|
| the potential | φ = −G M / r | scalar field | J/kg = m²/s² |
| the field | g = −∇φ | vector field | m/s² = N/kg |
| a body's potential energy | U = m φ | scalar field | J |
| the force on it | F = m g = −∇U | vector field | N |

The engine takes every one of these derivatives exactly (A5.18). A **dual number** a + b ε, with ε² = 0, carries a value and its slope together: (a + b ε)(c + d ε) = a c + (a d + b c) ε, and every function applied to it applies the chain rule on the way. Evaluating φ at x + ε u_k, u_k the unit vector of axis k, gives φ and ∂φ/∂x_k in one pass, in the engine's interval arithmetic, with no difference quotient and no step to choose (`calculus.partial`, `calculus.gradient`; `potential.force_from(U, x)` is −`gradient(U, x)`). A dual whose parts are themselves duals of an earlier seed carries second derivatives: ∂²φ/∂x∂y at (6, 8) m comes out −0.0961099 J/kg/m² taken in either order, as −3 G M x y / r⁵ gives. Each seed has its own tag, so a derivative taken inside another never mixes with it: d/dx [x · d/dx′ (x + x′)] comes out 1 (Siskind and Pearlmutter's test).

**When a force has a potential.** Given a force as a law, F(x), is there a U with F = −∇U? In a plane the test is the **curl**, the number

curl F = ∂F_y/∂x − ∂F_x/∂y,

and in three axes the vector (∂F_z/∂y − ∂F_y/∂z, ∂F_x/∂z − ∂F_z/∂x, ∂F_y/∂x − ∂F_x/∂y). Round a small loop of area A about a place, a field's circulation ∮ F · dl is its curl there times A (Green's theorem in a plane, Stokes's in space): for a force, the work it does round the loop. If F = −∇U, then curl F = −(∂²U/∂x∂y − ∂²U/∂y∂x) = 0 wherever U is twice continuously differentiable, since its mixed second derivatives are equal; so a force law whose curl is nonzero anywhere is the negative gradient of no energy, and it does net work round a closed path. Conversely, on a region where every loop can shrink to a point, a field whose curl is zero everywhere is −∇ of the potential U(x) = −∫ F · dl from a reference point, the same along every path (A5.19). The engine computes curls by duals (`calculus.curl`, `Field.curl_at`), and the environment decides whether each force law it holds keeps energy from the curl where each of its bodies is (A5.13).

The taxicab metric of the re-openings shows both cases. Its force law pulls with G M m / |d|₁² along the unit d / |d|₁, where d is the separation from the body to the mass and |d|₁ = |d_x| + |d_y|. Per kilogram, its field has the curl

curl g = 3 G M (d_y sgn d_x − d_x sgn d_y) / |d|₁⁴.

At (6, 8) m from 10¹² kg, d = (−6, −8) m and |d|₁ = 14 m: curl g = 3 × 66.743 × 2 / 38 416 = 0.0104243 1/s². The engine computes 0.0104243 ± 1.6 × 10⁻⁶ 1/s², its range G's 22 parts per million, clear of zero: the law is proven the negative gradient of no energy, and an orbit under it loses half its energy in 20 s. The Euclidean law's curl there agrees with zero, 0 ± 4.3 × 10⁻⁶ 1/s². The taxicab potential, φ = −G M / |d|₁, has a field whose curl, taken by nested duals, agrees with zero; its failure is the lines through the mass parallel to the axes, where |d_x| or |d_y| has a kink and φ no slope, and there the engine refuses the force (A5.17).

**Divergence.** The other derivative of a vector field is its divergence, div g = ∂g_x/∂x + ∂g_y/∂y (+ ∂g_z/∂z), what a small box lets out per unit volume. Gauss's law says div g = −4π G ρ in three axes, zero where there is no mass: 13 m from 10¹² kg, at (3, 4, 12) m, the engine computes 0 ± 2.7 × 10⁻⁶ 1/s². A flat scene keeps the inverse square of space: its bodies move in a plane through space (A5.20). In the plane that field spreads less than it would in space, and its divergence away from the mass is G M / r³, 0.066743 1/s² at 10 m; a world of two dimensions, where Gauss's law held in the plane, would pull with a force falling as 1 / r.

### Where the uniform field comes from

Tiers 2 and 3 used a **uniform acceleration field**: one vector g at every place, a potential φ = −g · x, zero at the origin, and a potential energy U = −m g · x. With g = (0, −g) pointing down, −m g · x = −m (0 · x − g y) = +m g y: m g h at a height h above the origin. The minus sign belongs to the vector form, where g points down; in the scalar form, with g the field's size, U = +m g h rises with height. Its force is −∇U = m g, the weight.

That field is Newton's, seen from near a planet's surface. A planet of mass M and radius R has the potential −G M / r outside it. At a height h above the surface, r = R + h, and for h < R

φ(R + h) = −(G M / R) (1 + h / R)⁻¹ = −G M / R + g h − g h² / R + g h³ / R² − …,  g = G M / R².

The first term is a constant, and a constant added to a potential changes no force. The second is the uniform field's g h. So the uniform field is Newton's law to first order in h / R, with g = G M / R². The terms alternate in sign and shrink while h < R, so what g h leaves out lies between −g h² / R and 0; the remainder itself is −g h² / (R + h) (A5.21).

For the Earth, M = 5.972 × 10²⁴ kg and R = 6371 km, G M = 3.98589 × 10¹⁴ m³/s² and g = G M / R² = 9.819973 ± 0.00022 m/s² (`gravity.surface_gravity`). The 9.8 m/s² a uniform field is typed with is the standard value, 9.80665 m/s², rounded: a convention fixed in 1901, near the fall measured at sea level at 45° of latitude. The measured fall folds in the Earth's spin, whose centrifugal term ω² R cos² (latitude) takes 0.017 m/s² off at 45°, and its flattening; Newton's law for a sphere at rest gives 9.82.

For a 1 kg ball 490 m up, Newton's rise in potential energy is m G M h / (R (R + h)) = 4811.4169 ± 0.108 J (`gravity.potential_rise`), and m g h = 4811.7870 ± 0.108 J. They differ by 0.3701 J, and their ranges, each G's 22 parts per million, disagree. The truncation g h² / R = 0.37008 J/kg (`gravity.surface_truncation`), declared in m g h's range, makes them agree. The rise is written with G once for a reason: worked as two potentials, φ(R + 490 m) − φ(R), each carries G's range of its whole size, 1406 J/kg out of 6.26 × 10⁷, and the difference's range, 2800 J, cannot resolve the joule in question. Interval arithmetic treats the two G's as two measurements; written once, G's range is a range of the rise alone.

Over a fall from H the pull runs from G M / (R + H)² at the top to G M / R² at the ground: from 9.818463 to 9.819973 m/s² over 490 m, 154 parts per million. A uniform field built for that stretch, `gravity.surface_field(M, R, H)`, takes g = 9.819218 ± 0.00142 m/s², a range that holds the pull at every height in it. A body whose acceleration stays in [g_low, g_high] all the way falls between the falls at those two accelerations, so the uniform field's closed form, its range from g's, holds the Newtonian motion. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) drops the two balls side by side: the uniform ball's calculator lands it at 9.99021 ± 0.0029 s, and the ball pulled by an Earth body 6371 km below lands at 9.990465 s, inside.

### The planet's pull

A scene may stand on a planet (A5.27, `fields.PlanetField`). The planet is the scene's background: a fixed sphere of geocentric constant G M and radius R, its centre a depth R straight below the origin. The origin is then on its surface, and y is the height above the ground beneath it. Its potential is Newton's, shifted to be zero at that ground:

φ(x) = G M / R − G M / r = G M (r − R) / (r R),

r the distance from the centre by the scene's metric. G M is written once, so its range carries G M's share of the rise alone, as in `gravity.potential_rise` (A5.21). The field g = −∇φ points to the centre and falls as 1 / r²: G M / R² at the ground, 9.82022 m/s² for the Earth. A body's potential energy is m φ, and the force on it m g.

No pull in nature is uniform. A uniform field is this one's stand-in near the ground (A5.21). A closed form with the field at one place stands in for it over a stretch, its error bounded by how far the field varies over the places the body visits (A5.28). `PlanetField.variation(region, at)` gives that bound: the field worked on a place whose ranges span the region holds the field at every place in it (A0.8), so its difference from the field at `at` bounds the variation, axis by axis. Where the law G M / r² and −∇φ are one field (Euclidean space, or the force formulation), the law is used on the wide place, since it encloses the field far more tightly than dual numbers do.

### Three integrators

Each steps every body together, from all their positions at once (A5.5). With a(x) the accelerations the positions give:

- **Forward Euler**, Tier 0's: x ← x + v dt, then v ← v + a(x) dt. Kept as the known-bad baseline.
- **Symplectic Euler**: v ← v + a(x) dt, then x ← x + v dt, with the new velocity. The same two lines in the other order.
- **Velocity Verlet**: x ← x + v dt + ½ a(x) dt², then v ← v + ½ (a(x) + a(x_new)) dt. Second order: halving the step quarters its error.

Under a constant acceleration Verlet's two lines are the exact motion. Forward Euler falls short by ½ a dt² each step and symplectic Euler runs ahead by as much, so after a time t forward Euler's ball is ½ g t dt above the true one and symplectic Euler's ½ g t dt below it; their energies are off by ½ m g² t dt either way.

### What each step leaves out

Where the acceleration is the same everywhere, a uniform field, the truncation is known exactly: ½ |a| dt² on the position for either Euler, nothing for Verlet. It is declared in the ranges, as at Tier 0 (A5.6).

Where the acceleration depends on position, the truncation has no simple bound through an orbit, and the engine estimates it from the run itself. After a fixed time t, the global error of a one-step method of order p has an expansion in powers of the step h (Hairer, Nørsett and Wanner, Solving Ordinary Differential Equations I, section II.8):

  x_h − x = C hᵖ + D h^q + O(hʳ),

with C and D vectors that depend on the motion and on t and not on h. For either Euler p = 1, q = 2 and r = 3. Velocity Verlet is symmetric: a step of −h undoes a step of h. The expansion of a symmetric method holds even powers alone (the same section), so for Verlet p = 2, q = 4 and r = 6.

The World carries two shadows of the bodies from the same start, one stepped at h/2 and one at h/4, each from its own state, so the estimate compounds through the forces as the error does. Write a, b and c for a body's place in the run and in the two shadows at the same moment. Taking C hᵖ out of each pair gives (Richardson's extrapolation)

  T₁(h) = b + (b − a)/(2ᵖ − 1) = x + κ D h^q + O(hʳ),
  T₁(h/2) = c + (c − b)/(2ᵖ − 1) = x + κ D (h/2)^q + O(hʳ),   κ = (2^(p−q) − 1)/(2ᵖ − 1),

and taking D h^q out of the two,

  T₂ = T₁(h/2) + (T₁(h/2) − T₁(h))/(2^q − 1) = x + O(hʳ).

So a − T₂ is the run's error to O(hʳ). The difference T₁(h) − T₂ = κ D h^q + O(hʳ) is the error of a − T₁(h) = (a − b) 2ᵖ/(2ᵖ − 1), the two-run estimate the World declared until re-opening 12. On each axis k of each body's place the World declares

  |a_k − T₂,k| + |T₁(h) − T₂|,

the second term the length of the vector, set on every axis. The truth is x = a − (a − T₂) − (T₂ − x). The last term is O(hʳ), smaller than |T₁(h) − T₂| by a factor of order h^(r−q), h for either Euler and h² for Verlet, wherever the expansion holds; its direction is unknown, so its bound goes on every axis by length. Each velocity is declared the same way (`World._declared`).

Worked on forward Euler's first step round the 10 m circle at 100 steps a period, θ = ω h = 2π/100 = 0.0628 rad. The pull at the start points along −x. Across the track, on y, one step of h reaches y = v h, and two steps of h/2 reach the same y = v h, since the first half step's pull has no y part. The two-run estimate on y is zero, while the true place is r sin θ, r (θ − sin θ) = r θ³/6 = 4.13 × 10⁻⁴ m short of the run. Stepped n times at h/n, Euler reaches y = v h − ω² v h³ (n − 1)(n − 2)/(6 n²) to order h³, so its error on y is v ω² h³ (s/2 − s²/3) with s = 1/n: v ω² h³ times 1/6, 1/6 and 5/48 for n = 1, 2 and 4. That error is a first and a second power of s and nothing more, so the table returns it whole: a − T₂ = v ω² h³/6 = r θ³/6 = 4.13 × 10⁻⁴ m on y, and the margin adds |T₁(h) − T₂| ≥ 4.13 × 10⁻⁴ m. The declared truncation on y is 8.3 × 10⁻⁴ m, and the circle lies inside it.

It is an estimate (A5.6). Checked against the closed form at every step for two periods, it holds the circle at 25, 50, 100 and 200 steps a period for each integrator with G's range, and at 100 and 200 with every input exact; it holds the ellipses of eccentricity 0.5 and 0.8 under symplectic Euler and Verlet at the same step counts. Forward Euler on the ellipses shows where it stops: the expansion holds while a step turns the body through a small angle. At 25 steps a period on the ellipse of eccentricity 0.5, a step turns the body 0.87 rad at periapsis; at 200 steps a period on the ellipse of eccentricity 0.8, 0.47 rad. In both, forward Euler's run leaves the orbit at periapsis and is thrown out: after 183 steps of the second it is 92 m from the centre of an orbit whose far end is 18 m out, 91 m from the truth, and its range there is 74 m. At 50, 100 and 200 steps on the first ellipse and 400 on the second, the range holds the truth at every step of two periods. A small turn a step is not enough: what the expansion needs is a run whose error is small beside the orbit, and forward Euler's spiral grows its error at every step size. On the 10 m circle at 50 steps a period, 0.13 rad a step, the run is 23 m from the centre after one period; at the start of the ninth period, 40 m from the centre, it is 35 m from the truth on y with a range of 33 m. On the ellipse of eccentricity 0.8 at 300 steps a period, 0.31 rad a step, it escapes in the second period, and on one of eccentricity 0.9 at 1000 steps, 0.27 rad a step, in the first, each by a few per cent of its range once the run is thrown out to several times the orbit's size. Forward Euler's estimate grows with its spiral until the ranges cannot say where the body is, and then the engine refuses to state the energy (A0.11).

### The World's error, derived

Under gravitation a World makes one run, the **nominal run**, from the middle of every range: the start's places and velocities, G, each mass, a planet's G M, the step. The inputs' true values lie somewhere in their ranges, and the same integrator, stepping from them in exact arithmetic, makes another run. A body's range must hold that run as well as the truncation. The World bounds the distance between the two runs step by step (`engine/tier5_gravitation/sensitivity.py`, `slopes.py`, `enclosure.py`).

**The inputs.** An input whose range is wider than 2⁻⁴⁰ of it is *seeded*: G, whose range is 6.7 × 10⁻⁵ of it at three standard uncertainties; the Earth's G M, 6 × 10⁻⁹; a speed or a step computed from G. Write seeded input i as its middle plus eᵢ times its radius rᵢ, with |eᵢ| ≤ 1. A narrower range, such as the gap of the decimal 2.58 m/s, at most 2⁻⁵³ of it, is carried in each step's rounding (A5.23).

**Shears.** Each integrator is a sequence of two moves on the state z = (x, v). A *kick* is v ← v + c h a(x); a *drift* is x ← x + c h v. Velocity Verlet is a kick of ½ with the places at the step's start, a drift of 1, and a kick of ½ with the new places. Symplectic Euler is a kick of 1 and a drift of 1, and explicit Euler a drift of 1 and a kick of 1 with the start's places. A drift is linear in z and moves every deviation exactly. The error is made at the kicks.

**The deviation, expanded.** After k steps the true run's deviation from the nominal run is

  d = Σᵢ uᵢ eᵢ + ½ Σᵢⱼ wᵢⱼ eᵢ eⱼ + r.

Each input has a first-order column uᵢ (A5.23), each pair of inputs a second-order column wᵢⱼ (A5.24), and the rest r lies in a set the World carries (A5.25). On each number of the state, |d| ≤ F + Q + R, with F = Σᵢ |uᵢ|, Q = ½ Σᵢⱼ |wᵢⱼ| and R the reach of the rest.

**A kick.** Let x̂ be the nominal run's places and p̃ the inputs' middles. The true run's velocity gains c h a(x̂ + dₓ; p̃ + δp), the nominal run's c h a(x̂; p̃). Taylor's theorem, in the deviation and the inputs together, writes the difference as

  A dₓ + B δp + ½ D²a[(dₓ, δp), (dₓ, δp)] + the third order,

with A = ∂a/∂x and B = ∂a/∂p the slopes and D²a the second derivatives. The World takes each by dual numbers (A5.18): A and B by one seed each, and the second derivative along two inputs' directions, Kᵢⱼ = D²a[(uᵢ, rᵢ), (uⱼ, rⱼ)], by two nested seeds. Each column takes its own share: uᵢ's velocity gains c h (A uᵢ + B rᵢ), and wᵢⱼ's gains c h (A wᵢⱼ + Kᵢⱼ). What no column holds is the kick's remainder, bounded on each velocity by |c h| (E + X + P):

- **E**, the third order. Kᵢⱼ is worked on a **box**: the nominal places widened on each axis by F + Q + R, which holds every place the true run can be in, with every parameter over its range. So the radius of Kᵢⱼ bounds how far the second derivative anywhere in the box can be from the middle used, and E = ½ Σᵢⱼ (the radius of Kᵢⱼ).
- **X**, the slopes' spread. The second order and the rest move with the slope A(ξ) at some place ξ of the box, where the columns used A. By the mean value theorem |A(ξ) − A| ≤ Σₖ Hₖ |ξₖ − x̂ₖ|, with Hₖ the size of the Hessian ∂²a/∂xₖ∂x over the box, by two nested seeds along each pair of coordinates. X is that spread times Q + R. Where X leads the remainder, the World works it both ways, by the Hessian and by the slopes evaluated over the whole box, and keeps the smaller; elsewhere the second alone, which for three bodies in a plane takes 6 evaluations of the pull where the Hessian takes 21.
- **P**, the slopes' own rounding: dA F + Σᵢ dBᵢ rᵢ, dA and dB the radii of A and B.

The box holds the true run only where the pull has a slope at every place of it. Where it has none, as when the box reaches a body's centre or a kink of the taxicab metric, the slopes are taken at the nominal places and the remainder is an estimate; the World counts each step where it was (A5.24, `Sensitivity.estimated`).

**The step's range.** A step computed from G carries G's range: T / 400 is 0.0608019 ± 4.1 × 10⁻⁶ s for the circle below. It is an input like the others. Its column gains c a r_h at each kick and c v r_h at each drift, and each pair with it c r_h times the other input's change of the pull.

**Rounding** (A5.25). Two arithmetics round. The nominal step is worked in interval arithmetic from its point state, so its result's radius ρ holds every rounding of the step, and every range too narrow to seed. Its places are stored rounded, within ρ of the exact ones, so Verlet's second kick takes its slopes over the places widened by ρ, where A ± dA holds the slopes at the exact nominal places, and widens its box by ρ. The World's own float arithmetic on the columns rounds too. Each entry of a column is a sum of at most n d + 4 terms, n bodies in d axes, and a float sum of N terms lies within γ_N = N u / (1 − N u) of the sum of its terms' sizes, u = 2⁻⁵³ (Higham, Lemma 3.1). The World carries s, the sum of the sizes it adds, so three shears round by at most 3.01 γ_(nd+4) s. Both bounds are proven.

**The rest, carried** (A5.25). Each step adds fresh deviations to the rest: the kicks' remainders, ρ and the rounding. The step's Jacobian J carries the rest on. Boxed axis by axis, a set of deviations round an orbit grows by about e^(2π) ≈ 535 a turn, the **wrapping effect**: the deviations turn with the orbit, and a box square to the axes swells to hold the turned set. The World holds the rest in a parallelepiped C [−w, w] whose columns turn with the motion (Lohner's QR method). Each step it moves the columns, J C, makes them orthonormal again by Gram–Schmidt run twice, and takes the new widths

  w′ = |Q⁻¹ J C| w + |Q⁻¹| f,

Q the new basis and f the fresh deviations. Q is orthonormal to rounding: with ‖QᵀQ − I‖ ≤ ε < ½, Q⁻¹ = (I + E)⁻¹ Qᵀ lies within ε / (1 − ε) of Qᵀ, and the World adds that. After each block of eight steps the parallelepiped's columns, each times its width, are frozen: from then on each step moves them by J exactly, and the rounding of that move is in γ s. After 64 blocks the block doubles to 16 steps, and so on, so few columns are kept.

**Worked on the circle.** A 1 kg body circles 10¹² kg at 10 m (`tests/test_tier5_gravitation.py`). G M = 66.743 m³/s², the speed √(G M / r) = 2.58347 ± 0.00017 m/s and the period 2π √(r³ / G M) = 24.3208 ± 0.0016 s, each range G's three standard uncertainties. Velocity Verlet steps it at T / 200 = 0.121604 ± 8.2 × 10⁻⁶ s, and three inputs are seeded: the start's speed, G and the step. After one orbit the nominal run is at (9.99998, −0.02066) m and the circle with G's middle at (10, 0). Across the track, on y, the World declares:

| Part | On y after one orbit | |
|---|---|---|
| First order, F | 0.0254 m | proven (A5.23) |
| Second order, Q | 9.0 × 10⁻⁶ m | proven (A5.24) |
| Rest, R | 5.5 × 10⁻⁵ m | proven (A5.24, A5.25) |
| Truncation | 0.0207 m | estimated by Richardson's table from runs at h, h/2 and h/4 (A5.6) |
| The declared range | 0.046 m | |

The first order is the shift along the track that the three inputs' ranges allow. Run from each of the eight corners of their ranges in 50-digit decimal arithmetic, the farthest corner lies at the declared F + Q + R to three digits. Along G alone, half the sum of the runs at G's two ends is ½ w to 1 part in 10⁸. With every input exact, the rest is the rounding alone: 1.2 × 10⁻¹³ m after 200 steps at 0.125 s, inside a bound of 3.3 × 10⁻¹² m (`tests/test_tier5_world_error.py`).

**Where the bound grows.** Three orbits at 400 steps each take the first order to 0.076 m along the track and the second to 2.9 × 10⁻⁴ m. The rest reaches 0.012 m on x and 0.034 m on y: 4.7 × 10⁻⁵ m after the first orbit, 1.8 × 10⁻³ m after the second. For two orbits the third order, E, feeds it; in the third the rest feeds itself through X, since a wider box widens the slopes' spread. Before the Hessian, X took the slopes evaluated over the whole box, which overstated the spread up to eightfold, and the rest reached 6.6 m (re-opening 7). The bound stays proven; over more orbits at ranges as wide as G's it grows loose. One body's step costs 3 to 4.5 ms on this machine.

The truncation, estimated. On y after one orbit at 200 steps, the table declares 0.020669 m, and the nominal run is 0.020663 m from the circle; at 100 steps it declares 0.08265 m of a 0.08256 m miss. The two-run estimate gave 0.020661 m and 0.08253 m, 4 parts in 10⁴ short at 100 steps, and with every input exact the circle lay outside the range at both (re-opening 12). The table's own estimate, a − T₂, is short by the O(h⁶) term alone, and its margin, the h⁴ term, covers that. With every input exact the range now holds the circle at every step at 100 and at 200 steps, for each integrator (`tests/test_tier5_world_error.py`). A proven truncation, each step's local error bounded over the box by its Taylor remainder, is the open step.

### Kepler's laws, from Newton's

For two bodies the motion has a closed form, and the presets check the simulation against it:

- A **circular orbit** of radius r about a mass M has speed v = √(GM/r) and period T = 2π √(r³/GM). A satellite 765 km up, r = 7136.57 km, moves at 7473.4 m/s and goes round in 6000 s.
- An **ellipse** keeps r v the same at its nearest and farthest points (the second law, equal areas in equal times) and has a period set by its semi-major axis a, T = 2π √(a³/GM) (the third law). Mercury at 46.0 million km and 58.98 km/s swings out to 69.8 million km at 38.9 km/s in 44 days.
- Its **energy** is −GMm/2a, and a body **escapes** when its energy is zero or more: from the Earth's surface, at √(2GM/R) = 11 186 m/s.
- For two bodies of comparable mass M is the total mass, and each body circles their centre of mass.
- A body falling straight in from rest at r₀ follows a degenerate ellipse: it reaches r after √(r₀³/2GM) [√(x(1 − x)) + arccos √x], with x = r/r₀.

For three or more bodies no such formula exists. That fact, the spec notes, is what makes numerical integration necessary.

## The physics

**Universal gravitation.** Every mass attracts every other, along the line between them, with a force in proportion to both masses and to the inverse square of their distance (Newton, *Principia*, Book III). The same law holds a satellite in orbit, keeps Mercury on its ellipse, binds two stars to each other, and pulls two lead balls together as they fall, by a seventh of a micrometre in 2 s.

**Momentum and energy in a gravitating system.** The pulls come in equal and opposite pairs, so an isolated system's total momentum is kept, and its centre of mass moves steadily: the Earth and the Moon drift on together at 12.44 m/s while the Earth swings round a point 4670 km from its centre. The force comes from a potential, so the system's mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, is kept too.

**Why the integrator matters.** An orbit tests an integrator the way a long fall does not. Forward Euler's error in an orbit feeds on itself: each step's excess energy moves the satellite outward, where the next step adds more, and in three turns its energy goes from −27.93 GJ to −13.31 GJ. Symplectic Euler and Verlet are symplectic: each step is an exact motion of a slightly different system, near the real one, so their energy oscillates about its true value and does not drift, however long the run. The integrator's character, more than its order, decides whether an orbit survives.

### The tides

Twice a day the sea at Honolulu rises and falls by 0.389 m on average, and at Eastport, Maine, at the mouth of the Bay of Fundy, by 5.593 m (NOAA's mean ranges of tide, 1983–2001). The high waters come about 12 hours 25 minutes apart, half the time the Moon takes to come back over the same meridian, and they are highest a day or two after new and full Moon. A single pull toward the Moon would raise one heap of water under it, and one high tide a day. Why two?

**Two pulls, one difference.** The Earth falls freely toward the Moon. Its centre accelerates at G M / d² toward the Moon, d = 384 400 km, and so does every part of it, to first approximation; in the Earth's own frame that common fall is felt by nothing. What is left at a point of the surface is the Moon's pull there less its pull at the centre (A5.41):

a_tide(r) = a(D + r) − a(D),   a(x) = −G M x / |x|³,

with D the line from the Moon to the Earth's centre and r the point's offset from the centre. The water on the side facing the Moon is pulled harder than the centre and falls ahead of it; the centre is pulled harder than the far side, which falls behind. Both sides move away from the centre, and the sea makes two bulges.

**Its first term, derived.** Write u = D / d for the unit vector from the Moon to the Earth's centre and expand a(D + r) to first order in r / d. The derivative of −G M x / |x|³ along r is −(G M / d³)(r − 3 (u · r) u), so

a_tide ≈ (G M / d³) (3 (u · r) u − r).

Along the line, r = ±R u, it is 2 G M R / d³ outward on both sides; across it, r ⊥ u, it is G M R / d³ inward. For the Moon at the Earth's mean radius, 6371.0088 km, the first term is 1.09985 × 10⁻⁶ m/s² along the line and 5.49923 × 10⁻⁷ m/s² across it. The engine works the difference itself from two calls to `gravity.acceleration`: 1.12781 × 10⁻⁶ m/s² under the Moon, 1.0731 × 10⁻⁶ m/s² on the far side and 5.49697 × 10⁻⁷ m/s² across (`tides.tidal_acceleration`). The near side's tide is larger than the far side's by the second term, 3 G M R² / d⁴.

How far can the first term be from the truth? Taylor's theorem bounds the remainder by half r² times the largest second derivative of the field along the segment from D to D + r. For a pull −k x / |x|ⁿ⁺¹, with k = G M (1 m)ⁿ⁻² (A5.3), the second derivative along a unit vector w at a distance ρ is −k (n + 1) ρ⁻ⁿ⁻² [((n + 3) c² − 1) x̂ − 2 c w], with c = w · x̂. Its length squared, in units of (k (n + 1) ρ⁻ⁿ⁻²)², is (m² − 4) c⁴ + (4 − 2m) c² + 1 with m = n + 1: a quadratic in c² with a positive leading coefficient, so its largest value on [0, 1] lies at an end, 1 at c = 0 and (m − 1)² = n² at c = 1. So the second derivative is at most n (n + 1) k / ρⁿ⁺², and

|a_tide − a₁| ≤ n (n + 1) k r² / (2 (d − r)ⁿ⁺²),

6 G M R² / (2 (d − R)⁴) = 2.92335 × 10⁻⁸ m/s² for the Moon, 2.7 % of the first term. The engine's exact differences lie within it: under the Moon 1.12781 − 1.09985 = 0.02796 × 10⁻⁶ m/s², inside 0.0292. For the Sun the bound is 3.22717 × 10⁻¹¹ m/s² on a first term of 5.05096 × 10⁻⁷ m/s², 64 parts per million. The test `tests/test_tier5_tides.py` checks every axis of the three points for both sources and for the inverse cube.

[The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH) shows the field as motion. Four 1 kg drops on a ring of the Earth's radius and a 1 kg marker at the Earth's centre are pulled by the Moon, 384 400 km away along x. The scene is set in the frame of the Earth's centre, which falls toward the Moon: there that fall, reversed, is a uniform field, −a(D) = (−3.3180 × 10⁻⁵, 0) m/s², and the Earth's own pull is left out so that the tide alone moves the drops. After an hour the drop under the Moon moves outward at 0.00406011 m/s, the far drop at 0.00386315 m/s the other way, and the two drops across the line inward at 0.00197891 m/s: 1.1278 × 10⁻⁶, 1.0731 × 10⁻⁶ and 5.497 × 10⁻⁷ m/s² sustained for 3600 s. The marker at the centre stays where it is, its velocity 0 ± 1.6 × 10⁻⁵ m/s. The ring stretches along the line and squeezes across it.

**Newton's equilibrium tide.** How high is the bulge? Newton's answer (*Principia*, Book III, Props. 36–37) takes the sea to settle at every moment where it would rest if the pull held still: on a surface of equal potential. The tidal acceleration is −∇ of the tidal potential, whose first term is

φ_tide = −(G M / (2 d³)) (3 (u · r)² − r²).

On the surface, r = R, the sea's height h above the mean satisfies g h + φ_tide = constant, with g = G M_E / R² the Earth's own pull (A5.42). High water under the Moon, u · r = R, and low water across, u · r = 0, differ by

H = 3 G M R² / (2 g d³) = (3/2)(M / M_E) R⁴ / d³.

For the Moon, M / M_E = 1/81.3006 from the G M of each, H = **0.535156 m**; for the Sun, 1 au away, **0.245766 m**. The ratio is 0.459. The general power n gives H = (n + 1) k R² / (2 g dⁿ⁺¹), with g = k_E / Rⁿ; for n = 2 it is the formula above. The test checks the engine's range against (3/2)(M / M_E) R⁴ / d³ worked by hand.

**Spring and neap.** Each source raises a bulge of the form (H/2) cos 2θ, θ measured from its line. Two sources an angle ψ apart add as two waves of the same period in θ: H² = H₁² + H₂² + 2 H₁ H₂ cos 2ψ. At new and full Moon, ψ = 0 or 180°, the ranges add, 0.535 + 0.246 = **0.781 m**, the spring tide; at the quarters, ψ = 90°, they subtract, **0.289 m**, the neap. Spring over neap is (1 + 0.459)/(1 − 0.459) = **2.70**. [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES) runs the Sun, the Earth and the Moon through a synodic month, 29.53 days, and reads the range from the bodies' places at each moment: 0.780899 m at new Moon, 0.290693 m at the first quarter (7.42 days), 0.825486 m at full Moon (14.79 days, the Moon then 374 145 km away, nearer than at the start, so its own tide is 0.580 m), 0.28842 m at the last quarter and 0.78211 m at the next new Moon, the last ± 0.17 m from the World's declared error over 709 hourly steps.

**Newton weighs the Moon.** Newton knew the Sun's mass from the planets and its distance; he did not know the Moon's. He found the Sun's force to move the sea, raising plus depressing, 3 G M R / d³, "to the force of gravity as 1 to 12868200". Modern masses give 1 to 1.29615 × 10⁷: his Sun is right within 0.72 %. For the Moon he turned the argument round. Samuel Sturmy saw the water at the mouth of the Avon rise "about 45 feet" at the syzygies and "25 only" at the quadratures; with L the Moon's force and S the Sun's, L + S is to L − S as 9 to 5. Newton corrected the proportion for the tide's lag behind the syzygies, the Moon's declination and its distance, and found S to L "as 1 to 4,4815". The modern masses give L / S = 2.18. His Moon is 2.06 times too strong, and from it he made the Moon's mass 1/39.788 of the Earth's, where the modern figure is 1/81.30. [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON) sets his four figures beside the engine's. His method is sound; his data come from a harbour whose basin answers the Moon's 12.42 hour pull more strongly than the Sun's 12 hour pull. NOAA's harmonic constants at Eastport show the same unequal answer: the solar semidiurnal amplitude S2 over the lunar M2 is 0.415 m / 2.648 m = 0.157, where the equilibrium tide gives 0.459.

**Measured ranges beside the equilibrium tide.** In the open Pacific the equilibrium tide is the right size. NOAA's mean range of tide is 0.389 m at Honolulu and 0.263 m at Midway, 0.73 and 0.49 of the Moon's equilibrium 0.535 m; S2 over M2 is 0.327 and 0.176. At Eastport the mean range is 5.593 m, 10.5 times the equilibrium. In the Minas Basin, at the head of the Bay of Fundy, secondary sources give a mean spring range near 14.5 m and an extreme of 16.3 m at Burntcoat Head; the primary measurement is unread (`docs/sources/TO_READ.md`), and those figures stay out of the datasets. NOAA prints no uncertainty on its datums, so each comparison reads *undecided* (DATA.md); the gap is a factor, and a factor of ten needs no σ.

The equilibrium tide fails at the coast because of what it assumes (A5.42). It takes the sea to stand still on its equipotential at every moment. To stay under the Moon the bulge must sweep the equator at 2π R / 24.84 h = 448 m/s, and a long wave in an ocean 4 km deep runs at √(g h) = 198 m/s: the sea cannot keep up, and the tide becomes a wave the Moon drives, rotating about points of zero range in each ocean basin (Laplace's dynamic theory, 1775). A bay whose own period of sloshing lies near the 12.42 hour forcing resonates and multiplies the range; the Bay of Fundy and the Gulf of Maine together are such a basin (C. Garrett's analysis of 1972, listed to read). The rest of the list: continents that block the bulge, the solid Earth's own tide and the bulge's own pull (Love's numbers, which reduce the ocean's tide relative to the ground by a factor near 0.69), and the Moon's declination, which makes the two daily tides unequal. Each is later work. So are tidal friction, which carries the bulge ahead of the Moon, slows the Earth's turning and lifts the Moon's orbit, and the precession of the equinoxes, the Sun's and Moon's torque on the Earth's equatorial bulge (a body with a shape, Tier 6).

**What breaks without the inverse square.** The tide falls one power faster than the pull. Under 1/r² it falls as 1/d³, and since M / d³ is the density times the cube of the angular size (Newton's Book I, Prop. 66, Cor. 14), the Sun and the Moon, nearly the same size in the sky, raise comparable tides. In [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE) the scene bends A5.3 to n = 3 and the tide falls as 1/d⁴: the Moon raises 0.0118262 m and the Sun 1.39537 × 10⁻⁵ m, 0.00118 of the Moon's, and spring and neap tides are the same to 28 µm. In [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE), our law with the Moon at 192 200 km, the Moon's tide is eight times larger, 4.28125 m; the Sun's is unchanged, and spring over neap falls from 2.70 to 1.12: the scene reads 4.527 m at new Moon, 4.03526 m at the quarter and 4.56423 m at full Moon, 4.96 days later.

## Force or potential: what the choice changes

Tier 2 took the force as the cause: a law gives it, and the acceleration follows. Tier 5 can also take the potential energy as the fundamental thing, a number at each arrangement of the bodies, and derive the force from it as its negative gradient, F = −∇U. Each field of the environment is written one way or the other (A5.12), and the choice shows only when the metric is not Euclidean (A5.14).

**What each formulation guarantees.** A force that is a gradient does no work round a closed loop, so the kinetic energy it gives is what the potential energy loses: energy is kept. A force along the line between two bodies has no torque about either, so angular momentum is kept. Noether's theorem says why the two go together in ordinary space: energy is kept because the law does not change with time, angular momentum because space looks the same turned any way, and momentum because it looks the same moved anywhere. Euclidean space has all three symmetries, and its gravitation, G m₁ m₂ / r² along the line and −∇ of −G m₁ m₂ / r at once, keeps all three quantities.

**In taxicab space they part.** The distance |Δx| + |Δy| changes when the scene is turned (a 10 m rod reads 10 m along an axis, 14.1 m on a diagonal), so taxicab space has no rotational symmetry, and no law in it can keep both energy and angular momentum.

- *The potential formulation*, U = −G M m / (|Δx| + |Δy|): the places of equal potential are diamonds, and −∇U is at right angles to their sides, along (±1, ±1), off the line to the planet. Energy is kept; angular momentum is not. TAXICAB_ORBIT_BY_POTENTIAL measures it: over 73 s the energy holds −1.430 J within its range, and the angular momentum swings between 21.5 and 35.0 kg m²/s from its start of 25.83.
- *The force formulation*, G M m / r² along the line, r by taxi: along the line, so angular momentum is kept, 25.83464 kg m²/s at every step; but its strength depends on the direction (on a diagonal it is 1/(2√2) of its strength on an axis at the same straight distance), so round a loop it does work, and it is the gradient of no energy. TAXICAB_ORBIT_BY_FORCE measures it: the energy reading moves from −1.430 to −0.481 J and the moon climbs out to 74 m.

**How the simulation shows it.** The engine's environment says which laws each field promises from its formulation and the metric (A5.13); the scene checks each law's total at every step against its total when the present stretch began (A5.16), and the Environment panel's Laws table shows *kept*, *changes, as the environment allows*, or BROKEN in red where a promised law fails: the flag that the run and the environment disagree. Where the potential has a corner (the taxicab distance on an axis) its gradient has no value; the pull is shown as undefined and the step refused (A5.17). A law may also be watched, from the Run menu or the boxes above the Laws table: then a setting under which the environment does not promise it, or the first step that breaks it, pops up a warning at once, and the run pauses at that step (A5.22).

**A universe where gravitation falls as 1/r³.** Under 1/r² a body launched a little below the circular speed swings in and out on an ellipse. In [Inverse-cube gravity: the orbit spirals in](preset:INVERSE_CUBE_SPIRAL) a body launched at 99% of the circular speed 1 m from a 10¹⁰ kg body does not come back out: it spirals in, down to 0.723 m in 6 s, and would reach the centre at 8.68 s, while every conservation law is kept. Under 1/r³ the pull and the turning's need, L²/(m r³), fall alike with r, so once the balance is lost neither wins it back: no orbit near a circle is stable.

## The simulation

**The integrator** is the scene's choice before a run (A5.7): `set_integrator("explicit euler")`, the default, `"symplectic euler"` or `"velocity verlet"`; in the sandbox, the scene toolbar's *Forward Euler*, *Symplectic Euler* or *Velocity Verlet*. Every body with a mass is then stepped by the engine's World, all together. Under a uniform field and named forces alone, the calculator still follows each body in closed form, and every step is checked as before: a ball falling 100 s under Verlet passes every check.

**Gravitation between bodies** is the scene's choice before a run too (A5.8): `set_gravitation(True)`, or the toolbar's *gravitation between bodies*. Every body with a mass then pulls every other, beside the scene's field and its named forces. Each pull is a force on the body (`Scene.pulls`), drawn dashed in the views and listed in the Inspector, and the net force includes them.

**No calculator under gravitation** (A5.9). Bodies pulling one another have no closed-form motion the scene can follow, so they are not checked against a calculator: their calculator columns read "none", their events are undetermined, and their ranges are the World's: the truncation estimated, the inputs' ranges and the rounding proven (A5.6, A5.23 to A5.25). The acceleration read for such a body is the one the World's next step applies, from the bodies' nominal places. A copy of the scene, made to run ahead and close an event's window, carries its own World.

**The system is checked instead** (A5.10). `readings.system(scene)` gives the bodies with a mass as one system: their total momentum and their mechanical energy now, each beside its start and whether it is kept within its range, and the run's own nominal energy beside its start, for when the ranges are too wide to decide. `readings.system_history` gives the energies at every recorded step for the Energy graph. In the sandbox the system's line sits beneath the clock in the Readings, and under gravitation the Energy tab reads the system; the Error tab says why it has no error to show.

**The presets** (`simulation/presets/tier5.py`, and `simulation/presets/tier5_surface.py` for the fourteenth), each built by the Scene's public calls alone, each with an explainer whose numbers were read from a run of it:

1. [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT): Tier 3's trigger answered
2. [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL)
3. [A satellite under velocity Verlet](preset:SATELLITE_VERLET): the spec's first scenario
4. [A satellite under symplectic Euler](preset:SATELLITE_SYMPLECTIC)
5. [A satellite under forward Euler](preset:SATELLITE_EULER): the spec's second, the known-bad baseline
6. [Mercury's ellipse](preset:MERCURY_ELLIPSE)
7. [Escape speed](preset:ESCAPE_SPEED)
8. [Binary stars](preset:BINARY_STARS)
9. [The Earth and the Moon](preset:EARTH_AND_MOON)
10. [Three bodies on a figure eight](preset:FIGURE_EIGHT): the spec's third, many bodies with no closed form
11. [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE)
12. [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL)
13. [An orbit-raising burn](preset:ORBIT_RAISING_BURN)
14. [A circular orbit in Euclidean space](preset:EUCLIDEAN_ORBIT): the environment's control case
15. [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL): energy kept, angular momentum not
16. [A taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE): angular momentum kept, energy not
17. [A field acts on its members alone](preset:FIELD_WITH_MEMBERS)
18. [The field turned off mid-flight](preset:FIELD_TURNED_OFF): the laws checked from the moment the environment changed
19. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON): the uniform field beside the Newton's law it stands in for
20. [The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH): the tidal field as the motion of a ring of drops (`simulation/presets/tier5_tides.py`, as are the next four)
21. [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES): Newton's equilibrium tide over a synodic month, beside NOAA's gauges
22. [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON): his 4.4815 to 1 from Sturmy's Bristol tides beside the modern 2.18
23. [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE): A5.3 bent, the Sun's tide gone
24. [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE): eight times the tide

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| A long fall's energy kept by an integrator exact under a constant force | Tier 3's trigger; A5.5 | `VERLET_ENERGY_KEPT` |
| Symplectic Euler's error under a constant force, declared | A5.5, A5.6 | `SYMPLECTIC_FALL` |
| A circular orbit kept for several turns | the spec's first Tier 5 scenario | `SATELLITE_VERLET` |
| Energy oscillating without drift | the spec's second | `SATELLITE_SYMPLECTIC` |
| Forward Euler spiralling outward, energy gained every turn | the spec's second | `SATELLITE_EULER` |
| An ellipse: Kepler's first, second and third laws | two-body closed form | `MERCURY_ELLIPSE` |
| Escape, and a bound climb that turns back | energy | `ESCAPE_SPEED` |
| Two comparable masses circling their centre | two-body problem | `BINARY_STARS`, `EARTH_AND_MOON` |
| The centre of mass drifting steadily | A4.3 with gravitation | `EARTH_AND_MOON` |
| Three bodies, no closed form | the spec's third | `FIGURE_EIGHT` |
| A radial fall, slow and then fast | degenerate ellipse | `FALL_FROM_THE_MOONS_DISTANCE` |
| Gravitation between ordinary bodies on the Earth's real pull | A5.3 with A5.27 | `BALLS_PULL_AS_THEY_FALL` |
| A named force under gravitation: thrust changes an orbit | Tier 2's forces with A5.3 | `ORBIT_RAISING_BURN` |
| The uniform field as Newton's law to first order in h / R | A5.21 | `UNIFORM_FIELD_FROM_NEWTON` |
| Two bulges: the Moon's pull at a point less its pull at the centre | A5.41 | `TIDAL_FIELD_ROUND_THE_EARTH` |
| Spring and neap tides; the equilibrium range beside measured ranges | A5.42 | `SPRING_AND_NEAP_TIDES` |
| Newton's estimate of the Moon's force, from Sturmy's tides | A5.42; Principia III, Props. 36–37 | `NEWTONS_SUN_TO_MOON` |
| Tides in a universe whose pull falls as 1 / r³ | A5.3 bent, A5.41 | `TIDES_IN_AN_INVERSE_CUBE_UNIVERSE` |
| The tide's 1 / d³ | A5.42 | `TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check it. The registries in `engine/tier5_gravitation/assumptions.py` and `simulation/assumptions.py` (`TIER5_ASSUMPTIONS`) are authoritative. A5.1 is the spec's Foundational Assumptions Registry entry that first holds here. The assumptions of Tiers 0 to 4 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A5.1** | Forces act instantly at a distance | A body's gravitational pull on another depends on where the other is at the same moment, however far apart they are: the force has no speed and no delay. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.integrators.mutual_gravitation` |
| **A5.2** | G is a measured constant | Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range CODATA's standard uncertainty: a measurement's range, carried into every gravitational force and energy. | `tier5_gravitation.units` |
| **A5.3** | Gravitation is G m1 m2 over r squared | Two bodies attract each other along the line between them with a force of size G m1 m2 / r^2, equal and opposite: the first force that depends on where another body is. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.gravity.force` |
| **A5.4** | A force is the negative gradient of its potential | A force that comes from a potential energy U is -grad U; the engine derives it exactly, by differentiating U forward in its own interval arithmetic, with no difference quotient and no step to choose. | `tier5_gravitation.potential.force_from`, `tier5_gravitation.gravity.potential_energy` |
| **A5.5** | Three integrators, one of them known bad | A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; or by velocity Verlet, second order and exact under a constant acceleration. | `tier5_gravitation.integrators.World`, `tier5_gravitation.integrators.World._advance` |
| **A5.6** | Truncation proven where it can be, estimated where it cannot | Under a uniform field a step's truncation is known exactly and declared in the ranges. Under forces that depend on position it is estimated: shadow runs at half and a quarter of the step are carried beside the full-step run, and Richardson's table takes out the error's first two powers of h, h^p and h^q (1 and 2 for either Euler, 2 and 4 for Verlet, whose expansion is even). The run's error is declared as the table's estimate on each axis, with the second column's length, the term a two-run estimate leaves out, on every axis as the margin for the rest. It holds the closed-form circle and ellipse at every step where the expansion holds, while the run's error is small beside the orbit. It is an estimate: once forward Euler's run has left the orbit, its error as large as the orbit itself, its range may miss, at any step size given time. On an ellipse of eccentricity 0.8 at 200 steps a period (0.47 rad a step at periapsis) it is 91 m from the truth with a range of 74 m after 183 steps; on the 10 m circle at 50 steps a period (0.13 rad a step) it is 35 m from the truth on y with a range of 33 m at the start of the ninth period. Beside it the World declares how far the run its inputs' true values make can be from its own, proven (A5.23 to A5.25). | `tier5_gravitation.integrators.World._proven_truncation`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World._declared`, `tier5_gravitation.integrators.World.restart`, `tier5_gravitation.integrators.World.applied_accelerations` |
| **A5.7** | An integrator is chosen before a run | Every body with a mass is stepped by the scene's integrator, chosen before a run: explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the engine's World stepping them together. | `simulation.scene.Scene.set_integrator`, `simulation.scene.Scene.step`, `simulation.scene.Scene.world`, `simulation.scene.Scene._own_world` |
| **A5.8** | Gravitation between bodies is a field of the environment | The bodies with a mass may pull one another by Newton's gravitation, chosen before a run; the scene's field and their named forces act beside it. Each pull is read as a force on the body, and the net force on it includes them. | `simulation.scene.Scene.set_gravitation`, `simulation.scene.Scene._law`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.net_force` |
| **A5.9** | Under gravitation there is no calculator | Bodies pulling one another have no closed-form motion: they are not checked against a calculator, their events are undetermined, and their ranges are the World's: its truncation estimated (A5.6), its inputs' ranges and its rounding proven (A5.23 to A5.25). The acceleration read for such a body is the one the World's next step applies, taken at the bodies' nominal places. | `simulation.scene.Scene._calculated`, `simulation.scene.Scene._validate`, `simulation.scene.Scene._calculator_roots`, `simulation.scene.Scene._run_ahead`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.reading`, `simulation.scene.Scene.calculator_state` |
| **A5.10** | The system's momentum and energy are read instead | Where nothing checks each body, the whole system's total momentum and mechanical energy, kinetic plus the field's and every pair's potential, are read after each step: diagnostics, and no step uses them. | `simulation.readings.system_energy`, `simulation.readings.system`, `simulation.readings.system_history`, `simulation.scene.Scene.total_momentum` |
| **A5.11** | Fields are properties of the environment, with members | An environment is space with its metric and the fields acting in it, each with the set of bodies registered to it; a body's net force is the sum over the fields that are on and hold it. | `tier5_gravitation.fields.Environment` |
| **A5.12** | A field is formulated as a force or as a potential | A field gives its force as a law, or as −∇ of its potential energy; it is read at any place as φ, a scalar field in J/kg, and g, a vector field in m/s². | `tier5_gravitation.fields.Field`, `Gravitation` |
| **A5.13** | The laws a field keeps follow from its formulation and the metric | Energy is kept where every force is the negative gradient of an energy; a force law whose curl at a member's place has a range clear of zero is proven to be none. Momentum and angular momentum follow the fields' symmetries. | `tier5_gravitation.fields.Environment.laws` |
| **A5.14** to **A5.17** | the scene's metric and fields, the laws checked, a law undefined at a place | the simulation's side of A5.11 to A5.13; see `simulation/assumptions.py` | `simulation.scene.Scene` |
| **A5.18** | Vector calculus by dual numbers | The gradient of a scalar field, the divergence and the curl of a vector field, each partial by one dual number seeded along its axis, exact within its range; nested duals carry second derivatives, each seed tagged so that seeds never mix. | `tier5_gravitation.calculus` |
| **A5.19** | A force law with a curl has no potential | A field that is −∇φ has no curl where φ is twice continuously differentiable; a force law whose curl has a range clear of zero somewhere is the negative gradient of no energy. The taxicab kinks are where φ fails the condition. | `tier5_gravitation.fields.Field.curl_at`, `Environment.curl_found`, `Environment.laws` |
| **A5.20** | A flat scene is a plane through space | In two axes gravitation keeps the inverse square of three; its divergence in empty space is zero in three axes, Gauss's law, and G M / r³ in the plane. | `tier5_gravitation.gravity.acceleration`, `fields.Gravitation.field_at` |
| **A5.21** | A uniform field stands in for a planet's pull near its surface | φ(R + h) − φ(R) = g h − g h² / R + …, g = G M / R²; what g h leaves out is at most g h² / R for 0 ≤ h < R; a field built for heights 0 to H holds G M / (R + h)² at each. | `tier5_gravitation.gravity.surface_gravity`, `surface_field`, `surface_truncation`, `potential_rise` |
| **A5.23** | A World carries its inputs' ranges to first order | Where the forces depend on position a World makes one run, from the middle of every range, and carries beside it the run's change along each input whose range is wider than 2^-40 of it: the start's places and velocities, G, a planet's G M, each mass, a field's g, a named force, the step. Each change is a column of first derivatives, carried through every step by the slopes of the pull, worked by dual numbers (A5.18). A narrower range, a decimal's gap, is carried in each step's rounding (A5.25). | `tier5_gravitation.sensitivity.significant`, `Sensitivity.__init__`, `_Step._kick_pushes`; `tier5_gravitation.integrators.World.seeded`, `stand_in` |
| **A5.24** | The second order carried, the third bounded over every place the run can be in | Beside the first order a World carries the second, a column for each pair of inputs, by nested dual numbers. What the two leave out, the remainder, is bounded at each kick by the curvatures' ranges over a box that holds every place the true run can be in, and by the slopes' spread over it, taken from the Hessian by the mean value theorem where that spread leads. The bound is proven where the pull has a slope at every place of the box. Where it has none, at a body's centre or a kink of the metric, the remainder is estimated from the slopes at the nominal places, and the World counts each such step. | `tier5_gravitation.sensitivity._Step.kick`, `_Step._kick_remainder`, `_Step.finish`, `_Pull.spread`; `tier5_gravitation.slopes._along`, `hessian` |
| **A5.25** | Every rounding counted, carried in a box that turns with the motion | The nominal step is worked in interval arithmetic from its point state, so its radius holds the step's rounding; the sensitivity's own float arithmetic rounds by at most gamma_n of the sizes it adds (Higham). These fresh deviations and the remainder gather in a parallelepiped whose columns turn with the motion and are made orthonormal again each step (Lohner's QR method), its inverse bounded while it stays near orthonormal. After each block of steps its columns are frozen, each times its width, and carried exactly from then on. The bound is proven. | `tier5_gravitation.enclosure.Enclosure.advance`, `Enclosure._freeze`, `sizes`; `tier5_gravitation.sensitivity._Step.__init__`; `tier5_gravitation.integrators.World._nominal_step` |
| **A5.26** | The scene's measured numbers are the World's inputs | The scene's law of motion names the numbers its accelerations are made of: every acting field's (G, a planet's G M), the uniform field's g and each named force. It takes from the World a stand-in for any of them, so that the World carries each one's range through the run (A5.23). | `simulation.scene.Scene._law`, `Scene._forces_on` |
| **A5.41** | The tide is the difference of two pulls, its leading term bounded | a_tide = a(point) − a(centre), each `gravity.acceleration`'s; its first term (k / dⁿ⁺¹)((n + 1)(u · r) u − r), 2 G M r / d³ along the line and −G M r / d³ across it; what the first term leaves out at most n (n + 1) k r² / (2 (d − r)ⁿ⁺²); a point as far out as the source refused. | `tier5_gravitation.tides.tidal_acceleration`, `leading_term`, `remainder_bound` |
| **A5.42** | The equilibrium tide: the sea stands level on the tidal potential at every moment | H = (n + 1) k R² / (2 g dⁿ⁺¹), 0.535 m from the Moon and 0.246 m from the Sun; two sources at ψ give √(H₁² + H₂² + 2 H₁ H₂ cos 2ψ). Left out: the sea's motion and resonance, coasts, the solid tide and the bulge's own pull, the Moon's declination, tidal friction. | `tier5_gravitation.tides.equilibrium_range`, `combined_range` |

## Measured and logged

Each figure was read from a run of its preset, or from the engine's tests.

| Run | Measured | Exact |
|---|---|---|
| 1 kg dropped from 490 m, dt = 0.1 s, 10 s | Verlet: 4802 J ± 6.4e-11 J, the ball at 1.5e-12 m. Euler: 4850.02 ± 48.02 J | 4802 J at y = 0 |
| Same, symplectic Euler | 4753.98 ± 48 J; the ball at −4.9 ± 4.9 m | −½ m g² t dt = −48.02 J |
| Satellite, dt = 60 s, three orbits, Verlet | distance 7136.6 to 7150.7 km; energy within 3.9e-6 of its start, back each orbit; 1.4° behind after three orbits | a circle of 7136.57 km, period 6000 s |
| Same, symplectic Euler | distance 6926 to 7375 km; energy up to +0.40% within a turn, back at each turn's end | the same |
| Same, forward Euler | energy −27.93, −18.20, −15.57, −13.31 GJ at 0, 6000, 12 000, 18 000 s; out to 15 806 km | −27.93 GJ throughout |
| Mercury, dt = 2 h | aphelion 69.782 million km at 38.880 km/s after 43.9 days; energy kept to 5.6e-10 | r_p v_p = r_a v_a = 2.713e15 m²/s |
| Escape, dt = 10 s | slow probe turns back at 31 720 km; fast probe at 56 088 km moving at 3769 m/s | 31 726 km; √(2GM/r) = 3770 m/s |
| Earth and Moon, dt = 1 h, 27.29 days | separation 384 400 to 384 419 km; energy kept to 2.6e-15 | period 27.28 days; the centre drifting at 12.44 m/s |
| Figure eight, dt = 0.01 s, one period | Body A back at (0.9719, −0.2414) m; energy kept to 1.4e-8 | (0.9700, −0.2431) m |
| Radial fall, dt = 120 s | halfway at 343 200 s; geostationary radius at 412 680 s | 343 111 s; 412 602 s |
| Curl of the field 10 m from 10¹² kg, at (6, 8) m | taxicab force law 0.0104243 ± 1.6e-6 1/s²; Euclidean law 0 ± 4.3e-6; the potential formulation's, by nested duals, 0 in all three metrics | 3 G M (2 m) / (14 m)⁴ = 0.0104243 1/s²; 0 |
| Divergence of the field, 10¹² kg | 0 ± 2.7e-6 1/s² at (3, 4, 12) m; 0.066743 1/s² in a plane at 10 m | 0 (Gauss); G M / r³ |
| 1 kg, 490 m above the Earth | m g h = 4811.7870 ± 0.108 J; Newton's rise 4811.4169 ± 0.108 J; the ranges disagree, and agree with g h² / R = 0.37008 J declared | the remainder −m g h² / (R + h) = −0.37005 J |
| Two balls from 490 m, dt = 0.01 s, Verlet | uniform ball's calculator 9.99021 ± 0.0029 s; both windows 9.99 to 10.00 s; Newton's ball 2.5 cm above the uniform ball at 10 s, inside ± 0.071 m | the radial fall 9.990465 s |
| Circle of 10 m about 10¹² kg, Verlet, 200 steps an orbit, one orbit | on y: first order 0.0254 m, second 9.0e-6 m, rest 5.5e-5 m, truncation estimated 0.020661 m; the energy −3.33715 ± 0.0016 J | the run is 0.020663 m from the circle |
| Same, 400 steps an orbit, three orbits | first order 0.076 m on y; rest 0.012 m on x, 0.034 m on y; x to ± 0.0128 m; the energy ± 0.027 J | before the Hessian: x to ± 6.58 m |
| Same, the eight corners of G's, the speed's and the step's ranges, 50 digits | the farthest corner at the declared F + Q + R to three digits at every step | |
| Same with every input exact, at 0.125 s | the rounding 1.2e-13 m after 200 steps, inside a bound of 3.3e-12 m | |

A run's cost on this machine: a step of two bodies under gravitation, with its half-step shadow, took about 0.75 ms before the World carried its inputs' ranges; one body's step took 3 to 4.5 ms, and three bodies' about 15 ms. The shadow at a quarter of the step (re-opening 12) adds a quarter to a half: on the machine that measured it, one body's step went from 8.9 ms to 11 to 13 ms.

## Deliberately left out

- A step that adapts to the motion. Every scene keeps one step for its whole run, so a fall that speeds up a hundredfold, as the probe's from the Moon's distance does near the Earth, outruns its step; that preset stops at the geostationary radius.
- RK4, which the spec allows for checking two-body orbits. Velocity Verlet with the closed forms of Kepler's laws does that check here, and keeps energy, which RK4 does not.
- Orientation, spin and torque: Tier 6.
- The speed of gravity: forces act instantly at any distance (A5.1). A finite speed would need a tier beyond the spec's thirteen.
- Oblate planets and the precession of Mercury's perihelion: each needs a body with a shape, or general relativity (Tier 13).
- The tides' dynamics: the sea's motion, resonance in basins, Love's numbers, the Moon's declination, tidal friction and the Moon's recession (A5.42). The equilibrium tide itself is here, worked from Tier 5's pulls (*The tides*).

## Departures from the spec

1. **Gravitation as a scene's choice, beside Tier 4's collisions.** The spec says two gravitating bodies that overlap expose Tier 4's collision code as deliberately not carried forward. Here a scene chooses both independently: under gravitation bodies pass through one another unless the scene also collides them. No preset collides gravitating bodies.
2. **Estimated truncation under gravitation.** Earlier tiers prove every range. Under position-dependent forces Tier 5 declares an estimate of the truncation, said so in A5.6, and checks it against the closed-form circle in its tests; beside it the World proves how far its inputs' ranges and its rounding can carry the run (A5.23 to A5.25). On the circle with every input exact the estimate falls 4 parts in 10⁴ short, a strict expected failure.
3. **A uniform field still has its calculator.** The spec's World steps every body; here a scene keeps checking each body against its closed form whenever one exists, under any integrator, and drops the check only under gravitation (A5.9).
4. **No RK4.** See *Deliberately left out*.
5. **The curl and the divergence at Tier 5.** The spec names neither before Tier 11, which forbids a curl and divergence field-equation solver. Here the curl and the divergence of a given field are evaluated at a place, by dual numbers, as diagnostics: the curl decides whether a force law has a potential, and the divergence shows Gauss's law. No field equation is solved. They were added at the user's request (see *Re-openings*).

## The trigger to leave

`tests/test_tier5_tumbling_asteroid.py` asks Tier 5 for what it cannot do. An elongated asteroid, two 10⁹ kg lumps joined 100 m apart, drifts past a planet turning end over end once a minute. Gravitation pulls each lump a little differently, so the asteroid's spin changes: a torque about its centre, from the difference of the pulls. Tier 5's bodies are points with no orientation, no spin and no moment of inertia, so the test asks for the asteroid's angular velocity and fails, marked as an expected failure, strictly. Rotation and rigid bodies are Tier 6's.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| G | a measured constant with its range | `tier5_gravitation.units.G` (engine) |
| Gravitation | F = −G m₁ m₂ (x₁ − x₂)/\|x₁ − x₂\|³ | `tier5_gravitation.gravity.force`, `acceleration` (engine) |
| Gravitational potential energy | U = −G m₁ m₂ / r | `tier5_gravitation.gravity.potential_energy` (engine) |
| The potential and the field | φ = −G M / r, a scalar field; g = −∇φ, a vector field; U = m φ, F = −∇U | `tier5_gravitation.fields.Field.potential_at`, `field_at` (engine); `Scene.potential_at`, `field_at` (simulation) |
| Vector calculus | ∇φ, div g, curl g, each partial exact by dual numbers, nested for second derivatives | `tier5_gravitation.calculus.partial`, `gradient`, `divergence`, `curl`, `Dual` (engine) |
| A force from its potential | F = −∇U | `tier5_gravitation.potential.force_from` (engine) |
| Whether a force law has a potential | curl F = 0 where F = −∇U | `Field.curl_at`, `Environment.curl_found`, `Environment.laws` (engine); the laws in the Readings (sandbox) |
| The uniform field, derived | g = G M / R², its range over 0 to H; remainder ≤ g h² / R | `tier5_gravitation.gravity.surface_gravity`, `surface_field`, `surface_truncation`, `potential_rise` (engine); `UNIFORM_FIELD_FROM_NEWTON` (preset) |
| The tides | a(point) − a(centre); its first term (G M / d³)(3 (u · r) u − r); H = (3/2)(M / M_E) R⁴ / d³ | `tier5_gravitation.tides` (engine); `simulation/tide_readings.py`; `simulation/presets/tier5_tides.py` |
| A law of motion for many bodies | accelerations from all positions | `tier5_gravitation.integrators.Law`, `uniform_field`, `fixed_masses`, `mutual_gravitation` (engine) |
| Integrators | explicit Euler, symplectic Euler, velocity Verlet | `tier5_gravitation.integrators.World` (engine) |
| Truncation | proven, or estimated by Richardson's table from shadows at h/2 and h/4 | `World._proven_truncation`, `World._estimated_step`, `World._declared` (engine) |
| The inputs' ranges, carried | d = Σ uᵢ eᵢ + ½ Σ wᵢⱼ eᵢ eⱼ + r: first and second order by dual numbers, the third bounded over the box | `tier5_gravitation.sensitivity.Sensitivity`, `slopes.slopes`, `slopes.curvature`, `slopes.hessian` (engine) |
| The rest, carried | a parallelepiped that turns with the motion, frozen block by block | `tier5_gravitation.enclosure.Enclosure` (engine) |
| The scene's inputs | each field's G or G M, g, the named forces, stood in for | `Scene._law`, `Scene._forces_on` (simulation) |
| The scene's integrator and gravitation | chosen before a run | `Scene.set_integrator`, `Scene.set_gravitation`, `Scene.world` (simulation); the toolbar (sandbox) |
| A pull as a force | read, drawn, summed into the net force | `Scene.pulls`, `Scene.net_force` (simulation); dashed arrows (sandbox) |
| The system's check | momentum and energy beside their start | `readings.system`, `readings.system_history` (simulation); the Readings and the Energy tab (sandbox) |

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11, whose recording ends with "Newton's Law of Universal Gravitation"; Lecture 14, "Escape Velocities - Bound and Unbound Orbits - Circular Orbits - Various Forms of Energy - Power"; Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits"; Lecture 23, "Doppler Effect - Binary Stars - Neutron Stars and Black Holes". The titles are quoted from the listing at archive.org/details/MIT8.01F99.
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": forward Euler's first-order error.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), Chapter I, §1: the symplectic Euler method and the Störmer–Verlet scheme, and why their energy does not drift.
- A. Chenciner and R. Montgomery, "A remarkable periodic solution of the three-body problem in the case of equal masses", *Annals of Mathematics* 152 (2000), 881–901: the figure eight.
- E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, "CODATA recommended values of the fundamental physical constants: 2018", *Reviews of Modern Physics* 93 (2021), 025010: G and its uncertainty.
- MIT 18.02 *Multivariable Calculus*, Fall 2007, Denis Auroux: Lecture 12 (the gradient), Lectures 20 and 21 (conservative fields; gradient fields and potential functions), Lecture 22 (Green's theorem), Lecture 24 (regions in which every loop shrinks to a point), Lecture 28 (the divergence theorem), Lecture 30 (curl, exactness and potentials in space), Lecture 31 (Stokes' theorem). Numbered as the OCW course page lists them.
- MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 38 (Taylor's series): the expansion of −G M / (R + h) in h / R.
- E. Hairer, S. P. Nørsett and G. Wanner, *Solving Ordinary Differential Equations I*, 2nd ed. (Springer, 1993), Section I.14: the derivatives of a solution with respect to its initial values and parameters, the variational equation the World's first order follows.
- R. J. Lohner, "Enclosing the solutions of ordinary initial and boundary value problems", in E. Kaucher, U. Kulisch and C. Ullrich (eds.), *Computer Arithmetic* (Teubner, 1987), 255–286: the parallelepiped that turns with the motion, and the wrapping effect it tames.
- R. E. Moore, R. B. Kearfott and M. J. Cloud, *Introduction to Interval Analysis* (SIAM, 2009), Section 6.4: the mean value form, the slopes' spread by the Hessian.
- N. J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (SIAM, 2002), Chapter 3, Lemma 3.1: γ_n, the rounding of a sum of n terms.
- A. Griewank and A. Walther, *Evaluating Derivatives*, 2nd ed. (SIAM, 2008), Chapter 3: forward-mode differentiation, the dual numbers' method. J. M. Siskind and B. A. Pearlmutter, "Perturbation confusion and referential transparency" (IFL 2005): why nested derivatives need a tag for each seed.
- E. Hairer, S. P. Nørsett and G. Wanner, *Solving Ordinary Differential Equations I*, 2nd ed. (Springer, 1993), Section II.8, the asymptotic expansion of the global error in powers of h, in even powers for a symmetric method; Section II.9, the extrapolation table that takes its terms out one by one.
- L. F. Richardson and J. A. Gaunt, "The deferred approach to the limit", *Philosophical Transactions of the Royal Society A* 226 (1927), 299–361: the extrapolation to a step of zero from runs at several steps.
- 3rd Conférence Générale des Poids et Mesures (1901), declaration on the unit of mass and the definition of weight: the standard acceleration of gravity, 980.665 cm/s².
- I. Newton, *The Mathematical Principles of Natural Philosophy*, tr. A. Motte (1729), ed. N. W. Chittenden (New York, 1846), Book III, Props. 36 and 37 (pp. 449–452): the Sun's force to move the sea, the Moon's from Sturmy's and Colepress's tides; Book I, Prop. 66, Cor. 14. Read in the Internet Archive's text of the 1846 edition (`simulation/datasets/files/principia_book3_props36_37_motte1846.txt`).
- NOAA CO-OPS, tidal datums (epoch 1983–2001) and harmonic constants for stations 1612340 (Honolulu), 1619910 (Midway) and 8410140 (Eastport), retrieved 2026-10-07 (`simulation/datasets/files/noaa_tides/`).
- G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, IERS Technical Note 36, Table 1.1: the G M of the Sun, the Earth and the Moon. IAU 2012 Resolution B2: the astronomical unit.
- D. E. Cartwright, *Tides: A Scientific History* (Cambridge, 1999): the history of the equilibrium and dynamic theories (the chapters to read are listed in `docs/sources/TO_READ.md`).
- MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 38 (Taylor's series): the tidal expansion in r / d and its remainder.

## Re-openings

1. **The environment: fields with members, each a force or a potential (2026-10-06, the user's environment).** The user asked that potentials become properties of the environment, each with the bodies registered to it, and that a scene show how taking the force as the cause, or the potential as the fundamental thing, changes what the simulation does. `engine/tier5_gravitation/fields.py` adds `Field` with two formulations (A5.12), `UniformField` and `Gravitation`, and `Environment`: space with its metric and the fields acting in it, each with its set of members, giving each body the sum of the forces of the fields that are on and hold it, and a law of motion for a World (A5.11). Gravitation's force law points along the line between two bodies, its length and direction by the metric; its potential energy is U = −G m₁ m₂ / r, r by the metric, and its force the negative gradient, −∇U, by dual numbers. In Euclidean space they agree. In taxicab space the force −∇U of U = −G M m / (|dx| + |dy|) points along (±1, ±1), off the line between the bodies: an orbit in the potential formulation keeps its energy to 0.2% and loses 1.9% of its angular momentum in 20 s; the same orbit in the force formulation keeps its angular momentum to rounding and loses half its energy. `Environment.laws` says which laws an environment promises from its fields and metric (A5.13), and the simulation checks them against the run.

2. **The potential, the field and the force, by vector calculus (2026-10-06, the user's correction).** The user asked that the potential be treated as the scalar field it is, the force as its gradient, and the vector operations built. The force is the *negative* gradient: the potential φ(x), in J/kg, is a scalar field; the field g = −∇φ, in m/s² (N/kg), is a vector field; a body of mass m there has the potential energy U = m φ and the force F = m g = −∇U. `engine/tier5_gravitation/calculus.py` adds `gradient`, `divergence`, `curl` and `partial`, of any function of a place, each partial by one dual number seeded along its axis, exact within its range (A5.18). `Dual` moved there from `potential.py` and gained a tag for its seed; its parts may be duals of an earlier seed, so a field that is itself a gradient can be differentiated again. ∂²φ/∂x∂y for 10¹² kg at the origin, read at (6, 8) m, comes out −0.0961099 J/kg/m² in either order, as −3 G M x y / r⁵ gives. `potential.force_from(U, x)` is now −`gradient(U, x)`; `potential.Dual` and `potential.sqrt` still name the same objects.

3. **The curl decides whether a force law has a potential (2026-10-06, the user's correction).** A5.13's verdict on energy was read from the metric's name. The curl decides it: the curl of a gradient is zero wherever φ is twice continuously differentiable, since ∂²φ/∂x∂y = ∂²φ/∂y∂x, so a force law with a curl anywhere is −∇ of no potential; and a field whose curl is zero on a region in which every loop can shrink to a point is −∇ of one (A5.19). `Field.curl_at` computes a field's curl at any place by `calculus.curl`, and `Environment.laws`, given the bodies' places, computes each force law's curl where each of its members is. The taxicab force law's curl at (6, 8) m from 10¹² kg is 0.0104243 ± 1.6 × 10⁻⁶ 1/s², its range clear of zero, so the law is proven the negative gradient of no energy, and the energy row of the sandbox's laws quotes the number. The Euclidean law's curl agrees with zero; the potential formulation's, taken by nested duals, agrees with zero in all three metrics, off the lines through each body parallel to the axes, where the taxicab φ has a kink. In three axes div g agrees with zero 13 m from the mass, Gauss's law in empty space; a flat scene keeps the inverse square of space, whose divergence in the plane is G M / r³, 0.066743 1/s² at 10 m (A5.20).

4. **The uniform field, derived from Newton's law (2026-10-06, the user's question).** The user asked how −m g h can be a gravitational field, and to see the uniform field derived from the Earth's mass and radius, or named for what it is. It is a uniform acceleration field: φ = −g · x, zero at the origin, and U = −m g · x. With g = (0, −g) pointing down, U = +m g y, so m g h at a height h above the origin; the minus sign belongs to the vector form, where g points down. Near a planet's surface Newton's potential is a constant plus g h to first order in h / R: φ(R + h) = −G M / (R + h) = −G M / R + g h − g h² / R + …, with g = G M / R², and what g h leaves out is at most g h² / R for 0 ≤ h < R (A5.21). `gravity.surface_gravity`, `surface_field`, `surface_truncation` and `potential_rise` build the field and its bound. For the Earth g = 9.819973 ± 0.00066 m/s², G's three standard uncertainties (re-opening 6). A 1 kg ball 490 m up has m (φ(R + h) − φ(R)) = 4811.4169 ± 0.324 J and m g h = 4811.7870 ± 0.324 J, 0.3701 J apart: worked from G × M, each carries G's 67 parts per million and their ranges overlap. Worked from the Earth's measured G M, 6 parts in a billion at 3σ, each range is below 10⁻⁴ J, the two disagree, and with the bound g h² / R = 0.37008 J declared they agree. Built for the heights from 0 to 490 m, g = 9.819218 ± 0.00142 m/s² holds G M / (R + h)² at every one of them.

5. **A preset sets the uniform field beside Newton's law (2026-10-06, the user's question).** [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON), in its own module `simulation/presets/tier5_surface.py`, drops two 1 kg balls side by side from 490 m: one in a uniform field built by `gravity.surface_field` from the Earth's mass and radius, 9.819218 ± 0.00142 m/s², the other pulled by Newton's law from an Earth body of 5.972 × 10²⁴ kg centred 6371 km below the ground. Each ball is registered to one field. The uniform ball's event is validated at the calculator's 9.99021 ± 0.0029 s; Newton's ball, with no calculator, lands at the radial fall's 9.990465 s, in the same window, and at 10 s it is 2.5 cm above the uniform ball, inside the calculator's ± 0.071 m. Under gravitation the World steps every body from its nominal values (A5.6), so its ranges for both balls, 10⁻⁷ m or less, hold its integration error alone; the uniform ball's calculator carries g's range.
6. **Measured constants at three standard uncertainties (2026-10-06, the owner's decision).** G and the planets' G M carried one standard uncertainty as their range, which holds the true value about two times in three. The project's convention for a measured figure (A0.40, `docs/DATA.md`) is three: G's range is now 3 × 0.00015 × 10⁻¹¹, the Earth's G M's 3 × 8 × 10⁵ m³/s², the Moon's 3 × 10⁵ m³/s² (A5.2). Every gravitational range widens with them; numbers quoted above from runs before this change carry the narrower ranges until regenerated.

7. **The World's error, carried from its inputs (2026-10-06, the owner's rigour).** Under gravitation the World declared one estimate, the half-step comparison (A5.6), and stepped every body from its nominal values, so G's range, 67 parts per million, stayed out of every body's range. The World now carries how far the run of its inputs' true values can be from its own (`sensitivity.py`, `slopes.py`, `enclosure.py`; *The World's error, derived*): a first-order column for each input wider than 2⁻⁴⁰ of itself (A5.23), a second-order column for each pair and a third-order remainder bounded over every place the run can be in (A5.24), and every rounding, carried in a parallelepiped that turns with the motion (A5.25); the scene hands it G, each planet's G M, g and the named forces (A5.26). The first version carried the first order alone, its second-order remainder bounded by the slopes' spread over the box and added afresh at each step; the closed-form circle of `tests/test_tier5_gravitation.py` came back declared to ± 1.29 m after one orbit and failed its bound of 0.5 m. Carrying the second order by nested dual numbers left a third-order remainder and brought one orbit to ± 1.4 × 10⁻⁴ m on x. Three orbits then reached ± 6.58 m: the slopes worked over the whole box overstated their spread up to eightfold, and the rest fed itself through it. The spread is now the mean value bound by the Hessian over the box, where it leads, and three orbits declare x to ± 0.0128 m and the energy to 0.74 %; that test's energy bound, 3 × 10⁻³ J, was set before the World carried G's range, and is now 1 % of the energy. Verlet's second kick took its slopes at the stored places and counted their rounding twice, a rule that holds to first order; it now takes them over the places widened by the rounding, a bound. Every part is checked against runs in 50-digit arithmetic (`tests/test_tier5_world_error.py`). The truncation stays an estimate, and it falls 4 parts in 10⁴ short on the circle: with every input exact the circle lies outside its range, a strict expected failure. Every preset stepped by the World under G's range now declares wider ranges, and their explainers quote the narrower ones until regenerated. In [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) Newton's ball carries G's range, ± 0.033 m at 10 s, and the uniform ball g's, ± 0.071 m, which widens its window to 9.98 to 10.00 s; the ball under the pull at the ground alone stays 6.3 cm above the calculator's whole range at G's middle, and its own range, G's carried on its own, reaches into it.

8. **Dual numbers carry sines and cosines (2026-10-06, Tier 10's Lagrangians).** Every Lagrangian with an angle in it, a pendulum's L = ½ m ℓ² θ̇² + m g ℓ cos θ, is differentiated by nested dual numbers at Tier 10, and the duals knew only arithmetic and the square root. `calculus.sin` and `calculus.cos` apply d sin u = cos u du and d cos u = −sin u du at every level of a nested dual, as `calculus.sqrt` does for roots, and at the bottom call Tier 1's series (A1.8) on the angle less its whole turns, taken with π's own range so that the reduced range holds the exact remainder: sin 20 = 0.912945 from 20 − 6π, past Tier 1's limit of 8 rad (A1.9). For f(x) = sin x cos x at 0.7, f′ = cos 1.4 = 0.169967 and f″ = −2 sin 1.4 = −1.970899, each exact within its range (`test_dual_numbers_carry_sines_and_cosines_at_two_levels_of_nesting`). A nested dual asks for the sine of one bottom value many times, so each is kept once per value and radius. The exponential and the logarithm of a dual wait for Tier 9's proven `exp` and `log` of a quantity; Tier 5 cannot import a later tier, so Tier 10 applies their chain rule itself.

9. **The planet does not turn, its bound named (2026-10-06, the plans' decision 9).** A5.27's planet was a fixed sphere, and nothing said what that leaves out. The Earth turns at 7.292115 × 10⁻⁵ rad/s (IERS Conventions 2010, table 1.2, a parameter of GRS80), the Moon once a sidereal month, 2.6616995 × 10⁻⁶ rad/s. Seen from the turning ground, a body gains a centrifugal pull of Ω² times its distance from the axis, at most Ω² r: 0.0339 m/s² at the Earth's ground, 1.23 × 10⁻⁵ m/s² at the Moon's. It gains a Coriolis pull of 2 Ω times the part of its velocity across the axis, at most 2 Ω |v|: 1.458 × 10⁻⁴ m/s² for each m/s on the Earth. A5.27 now says the planet does not turn and names that bound; `Scene.turning_left_out` gives it for a body as it is now, the Readings carry it, and `tools/run_preset.py` prints it beside each body. The ranges are unchanged: they are the model's, and the turning is outside the model, named beside it. Measured g already folds in the centrifugal part, which is why the standard 9.80665 m/s² is less than G M / R² = 9.82022 m/s² (see *The uniform field, derived from Newton's law*). Tier 10 lets the planet turn (`docs/plans/tier10.md`), and Foucault's pendulum and the eastward fall are its measures.

10. **Each kind of field read in its own unit (2026-10-06, Tier 11a's charges).** `Environment.field_at` summed the reading of every acting field into one vector in m/s², and `potential_at` summed every potential in J/kg. Tier 11a's electric interaction is a field of the same environment, read per coulomb: E in V/m, φ in volts. Beside gravitation the sum would add a newton per kilogram to a newton per coulomb, which the dimensions refuse. Each field now names what a test body reads of it, `Field.reads`: "gravitational" for every field of this tier, "electric" for Tier 11a's interaction. `field_at` and `potential_at` take the kind to read and sum the fields of that kind alone (A5.12). Two 1 kg bodies of 1 μC, 1 m apart, read at (0.5, 1) m: g = −9.55 × 10⁻¹¹ m/s² along y, E = 1.29 × 10⁴ V/m along y, each in its own unit (`tests/test_tier11a_coulomb.py`). The forces a field gives are newtons whatever its kind, so `Environment.forces` and the laws are unchanged.

11. **Instantaneous action is gravitation's assumption (2026-10-07, Tier 11c).** A5.1 read "Forces act instantly at a distance". Tier 11c relaxes it for electromagnetism: a change of a charge or a current is felt only when light could have carried it (A11.34), and the retarded field and the Yee grid hold that. Gravitation keeps it, so A5.1 is now titled "Gravitation acts instantly at a distance", and its statement says where its size is read: `readings.propagation` gives each scene's crossing ratio, light's time across the bodies over the time in which they move, with the post-Newtonian sizes (v/c)² and G M/(r c²) beside it, labelled estimates (A11.52). The Earth and Sun read 1.41 × 10⁻⁴, 4.94 × 10⁻⁹ and 1.97 × 10⁻⁸. The check on A5.1's lines (`gravity.acceleration`, `integrators.mutual_gravitation`) is unchanged: a pull of finite speed is a what if, worked in `engine/tier11c_fields_that_move/propagation.delayed_binary`, and GW170817 puts gravity's speed within a few parts in 10¹⁵ of c (D11c.9).

12. The truncation estimate, Richardson's table to its second column (2026-10-07, Chapter 8's report). The author of the book's Chapter 8 found forward Euler's declared place outside the closed-form 10 m circle from the first step. A script printing, each step at 100 steps a period, the closed form, the World's place and its range showed it outside at all 100 steps for forward Euler and at 90 for symplectic Euler. At the first step, on y, the range was 8.5 × 10⁻⁵ m, all of it G's carried range, and the miss 4.1 × 10⁻⁴ m. The cause was in the estimate. The World took the two-run Richardson estimate, (a − b) 2ᵖ/(2ᵖ − 1), axis by axis. Its factor is right: measured by length, the miss over the estimate tends to 1 as the step shrinks, 1.13, 1.016 and 1.0016 at half a period for 100, 1000 and 10 000 steps. Two things it leaves out made the range miss. The term D h^q, the next power, is a part in ωh of the error for either Euler, 13 % at 100 steps. And taken axis by axis, an axis where the leading term C hᵖ vanishes declares nothing: on y at Euler's first step both runs reach v h, while the truth lies r θ³/6 short. The World now carries a second shadow at a quarter of the step and takes the table to its second column, with the second column's length as the margin on every axis (What each step leaves out, derived there). At 25 to 200 steps a period every integrator's range now holds the circle at every step, symplectic Euler's and Verlet's the ellipses of eccentricity 0.5 and 0.8, and Verlet's circle with every input exact, until now a strict expected failure, holds at 100 and 200 steps. Forward Euler still escapes its range once its run has left the orbit, on an ellipse stepped coarsely or on the circle after enough turns, and A5.6 names that limit with its numbers (corrected at review: the first statement put the limit at half a radian a step, and the circle at 0.13 rad a step escapes in its ninth period). The tests that failed before the fix: `test_every_integrators_declared_place_holds_the_circle_at_every_step`, `test_every_integrators_declared_place_holds_the_ellipse_at_every_step`, `test_with_every_input_exact_the_estimate_alone_holds_the_circle_at_every_step` and the scene's `test_explicit_eulers_reading_holds_the_closed_form_orbit_at_every_step`. Every preset stepped by the World under gravitation now declares a different range, wider under either Euler and within a part in 10⁴ of the former under Verlet, and explainers quote the former ranges until regenerated. The same axis-by-axis two-run estimate is used by later tiers (`simulation/charges.py`, its Boris step, and `simulation/lagrangian_systems.py`, A10.10); each is left to its own tier's re-opening.

13. **A planet may turn (2026-10-07, Tier 10's Foucault pendulum).** A5.27 kept the planet still and named its turning's largest effects as the limit of every ground preset. Foucault's pendulum is the turning itself, so `Scene.set_planet(planet, turning=True, latitude=φ)` now turns the planet at its sidereal rate, the Earth's 7.292115 × 10⁻⁵ rad/s (IERS 2010), with the origin at latitude φ, refused outside −π/2 to π/2 (A5.30). The scene's frame stays inertial (A2.10). The turning reaches the systems Tier 10 names in the ground's turning coordinates, `"foucault pendulum"` and `"eastward fall"`, which take the scene's planet, rate and latitude and are refused on a still planet; their Coriolis and centrifugal terms come from L (A10.12). A body of the World under a turning planet's pull is refused at the step, because its step holds neither term, and the refusal names A5.30 on the line of the check. A5.27's statement now reads "The planet does not turn unless A5.30 turns it", and the bound it names stands beside every run on a still planet, which stays the default; on a turning planet a body of the World is refused at the step (A5.30). Released 3 m east at the Panthéon's 48.8462° N, the scene's pendulum swings back after 16.41 s south of its line by the plane's turn, Ω sin φ_a t (1 − 3a²/(8L²)) = 9.00 × 10⁻⁴ rad, φ_a the plumb line's latitude (`tests/test_simulation_systems.py::test_a_turning_planet_turns_foucaults_plane_and_refuses_a_body_of_the_world`).

14. **The tides, from Tier 5's pulls (2026-10-07, the reviewer's correction).** *Deliberately left out* named tides as needing a body with a shape. A reviewer found that wrong: Newton's equilibrium tide needs the difference of two pulls and the Earth's own gravity, both Tier 5's. `engine/tier5_gravitation/tides.py` forms the tidal acceleration from `gravity.acceleration` (A5.41) and the equilibrium range from the tidal potential (A5.42), and *The tides* tells it; the line in *Deliberately left out* now names the tides' dynamics, which stay out.
