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

It is an estimate (A5.6). Checked against the closed form at every step for two periods, it holds the circle at 25, 50, 100 and 200 steps a period for each integrator with G's range, and at 100 and 200 with every input exact; it holds the ellipses of eccentricity 0.5 and 0.8 under symplectic Euler and Verlet at the same step counts. Forward Euler on the ellipses shows where it stops: the expansion holds while a step turns the body through a small angle. At 25 steps a period on the ellipse of eccentricity 0.5, a step turns the body 0.87 rad at periapsis; at 200 steps a period on the ellipse of eccentricity 0.8, 0.47 rad. In both, forward Euler's run leaves the orbit at periapsis and is thrown out: after 183 steps of the second it is 92 m from the centre of an orbit whose far end is 18 m out, 91 m from the truth, and its range there is 74 m. At 50, 100 and 200 steps on the first ellipse and 400 on the second, the range holds the truth at every step of two periods. A small turn a step is not enough: what the expansion needs is a run whose error is small beside the orbit, and forward Euler's spiral grows its error at every step size. On the 10 m circle at 50 steps a period, 0.13 rad a step, the run is 23 m from the centre after one period; at the start of the ninth period, 40 m from the centre, it is 35 m from the truth on y with a range of 33 m. On the ellipse of eccentricity 0.8 at 300 steps a period, 0.31 rad a step, it escapes in the second period, and on one of eccentricity 0.9 at 1000 steps, 0.27 rad a step, in the first, each by a few per cent of its range once the run is thrown out to several times the orbit's size. Forward Euler's estimate grows with its spiral until the ranges cannot say where the body is, and then the engine refuses to state the energy (A0.11). The World says from which step its estimate has lost its premise: When the estimate fails, below.

### When the estimate fails

The table rests on one premise: the expansion x_h − x = C hᵖ + D h^q + E hʳ + ... holds at the step in use, its coefficients fixed and its terms shrinking. Worked through the table for either Euler, with p, q, r = 1, 2, 3, each power leaves this in the columns:

  T₁(h) − x = −½ D h² − ¾ E h³,   T₂ − x = ⅛ E h³,   T₁(h) − T₂ = −½ D h² − ⅞ E h³.

The declared range holds the truth while the remainder ⅛ E h³ is covered by the margin |½ D h² + ⅞ E h³|. For Verlet, with 2, 4 and 6, the same working gives T₂ − x = E h⁶/64 and the margin |¼ D h⁴ + 21 E h⁶/64|. When the run leaves the orbit, the pull it feels differs from the pull at the true place by as much as the pull itself, the coefficients grow with the error, and each higher term grows faster than the one before. The remainder catches up with the margin, and the range misses: at step 183 of the ellipse of eccentricity 0.8 at 200 steps a period, the truth lies 1.02 margins from T₂.

A fourth run reads the remainder. The World carries a shadow at h/8 beside those at h/2 and h/4 (re-opening 14). With d its place, or velocity, the table gains a column: T₁(h/4) from c and d, T₂(h/2) from T₁(h/2) and T₁(h/4), and

  T₃ = T₂(h/2) + (T₂(h/2) − T₂(h))/(2ʳ − 1) = x + O(hˢ),

E hʳ taken out. So T₂ − T₃ = T₂ − x to O(hˢ): the remainder the margin is to cover, estimated. The World reads, on each body's place and on its velocity, the share

  σ = |T₂ − T₃| / |T₁(h) − T₂|,

and from the first step at which σ passes ½ on any of them it says that its ranges are no longer trustworthy, until the estimate starts again (`World._remainder_share`, `World.estimate_left`, A5.6). The velocities' ranges are declared by the same table and escape by the same mechanism, earlier: on the ellipses forward Euler's declared velocity leaves the closed form 6 to 266 steps before its place does. The sandbox flags A5.6 in the Assumptions panel at that moment, and `tools/run_preset.py` prints the reading. A third column within 2⁻⁴⁰ of the vector's length is the runs' rounding and is left unread (A5.23's share): Verlet's place lies there on the circle and on the ellipse of eccentricity 0.5.

Why a half. The third column is an estimate of the remainder, and it falls short where the expansion breaks. At the place's miss on each ellipse below, the truth lies 1.02, 1.13 and 1.02 margins from T₂ while σ on the place reads 0.564, 0.545 and 0.511: short by factors of 1.81, 2.07 and 2.00. A limit of ½ covers a factor of 2 and no more. The ellipse of eccentricity 0.8 at 300 steps sits at the edge, a little past it, and the ellipse of 0.9 on it; a run whose third column falls short by more than 2 can miss with its place's share under ½. On the circle at 50 steps the factor at the miss is 3.1 (truth 1.73 margins out, σ 0.557): the flag there holds because it rose 362 steps earlier, when σ reached 1.22. The limit is a stated choice, read from these runs; a lower one rises on more runs whose range holds.

Shown on the runs (`tests/test_tier5_world_error.py`, one 1 kg body about 10¹² kg, its start and step carrying G's range; a range misses where its place or its velocity leaves the closed form):

| Run, forward Euler | Velocity range first misses | Place range first misses | σ first passes ½: velocity, place | Largest σ: velocity, place |
|---|---|---|---|---|
| 10 m circle, 50 steps a period, nine periods | holds to step 402 | step 402 | step 40, 53 | 1.59, 1.22 |
| ellipse e = 0.8, 300 steps a period, two periods | step 226 | step 296 | step 189, 275 | 0.89, 0.55 |
| ellipse e = 0.9, 1000 steps a period | step 698 | step 964 | step 585, 938 | 0.77, 0.51 |
| ellipse e = 0.8, 200 steps a period | step 130 | step 183 | step 99, 155 | 0.82, 0.56 |
| ellipse e = 0.5, 25 steps a period | step 12 | step 18 | step 7, 13 | 0.90, 0.65 |
| 10 m circle, 100 steps a period | holds | holds | stays down | 0.38, 0.30 |
| ellipse e = 0.5, 400 steps a period | holds | holds | step 372, stays down | 0.82, 0.45 |
| 10 m circle, 200 steps a period, two periods | holds | holds | step 389, stays down | 0.53, 0.44 |

The flag rises before every miss in the table. Under symplectic Euler the largest σ is 0.072 on the circle and 0.028 on the ellipse of eccentricity 0.5, under Verlet 0.005; their ranges hold, and the flag stays down.

Two other readings were tried and part the runs less well. The second column over the first, |T₁(h) − T₂| / |a − T₁(h)|, is 0.44 on the circle's place at 100 steps after one period, whose range holds, and 0.30 at the place's miss on the ellipse of eccentricity 0.8 at 200 steps. The observed order, log₂(|a − b| / |b − c|), falls 0.37 to 0.49 below p on the places of forward Euler's runs that hold and 0.51 to 0.53 below it at the misses on the ellipses, and symplectic Euler's circle at 25 steps holds while its observed order moves 0.92 below p and 1.5 above it.

What the check can miss, and where it rises early:

- Runs that hold. The velocity's share passes ½ on two forward-Euler runs whose place and velocity hold the closed form at every step: the ellipse of eccentricity 0.5 at 400 steps, at step 372 (largest 0.82), and the circle at 200 steps a period, at step 389 of two periods (largest 0.53). Forward Euler's satellite of `SATELLITE_EULER` (the Earth's mass, a 7136.57 km circle, 60 s steps, 100 a period) raises the flag on its velocity at step 147, t = 8820 s, while its ranges, by then 10⁸ m and 6 × 10⁴ m/s wide, hold the circle's place and velocity for all 300 steps. Symplectic Euler on the ellipse of eccentricity 0.8 at 200 steps raises it at step 152 and holds for two periods. These are false flags in the sense that the range still holds: the flag says the premise failed, and a range that still holds then holds by the width of its margin.
- Thin margins. On the ellipses the flag leads the first miss by 31 to 113 steps, and by 5 at 25 steps a period, and the runs that hold reach 0.45 on the place against ½. The factor by which the third column falls short reaches 2.07, past what ½ covers.
- A fourth estimate. The check is an estimate built the same way, and it is blind where all four runs fail in the same step. On a close pass that one step carries every run past the centre, their differences stay small beside one another, and the share can stay under ½ for the rest of the run: under Verlet the ellipse of eccentricity 0.95 at 200 steps a period misses at step 196 with σ at most 0.34, and the ellipse of 0.9 at 50 steps misses at step 49 with σ at most 0.38. The step's turn, below, reads these steps before they are taken (A5.31). Proving the truncation, each step's local error bounded over the box, removes the need for either.

It costs a quarter to a third of a step: one body on the circle at 200 steps a period took 21.1 ms a step where it took 16.0 under forward Euler, 19.1 where 14.0 under symplectic Euler and 22.3 where 18.3 under Verlet, on the machine that measured it.

### The step's turn

The table's four runs share one premise, and a check made from the same runs cannot see it fail when they all fail together. Under Verlet on the ellipse of eccentricity 0.95 at 200 steps a period, the body starts at periapsis, 0.5 m from the 10¹² kg mass, at 16.13 m/s. The period is 24.32 s and the step 0.1216 s, so the first step carries the body 1.96 m, four periapsis distances: it turns the body through 3.92 rad. Each of the four runs passes the centre within its first few steps and is thrown out, and the range misses at step 196 while σ never passes 0.34.

The premise is the expansion x_h − x = C hᵖ + D h^q + E hʳ + ..., a power series in h. A power series converges inside a disc and diverges outside it. The coefficients come from the motion's own Taylor series in time, so the disc's radius is set by the motion: x(t) is analytic in t out to the nearest time, real or complex, at which the body meets the mass that pulls it (Cauchy–Hadamard; for Kepler's motion, Sundman's analysis of the collision singularities). Call that distance in time ρ, the radius. A step longer than ρ sits outside the disc, and no table of runs at h, h/2, h/4 and h/8 can read a series that does not converge there.

On Kepler's ellipse, with a its semi-major axis and n = √(G M/a³) its mean motion, the distance r = a(1 − e cos E) vanishes where cos E = 1/e, at E = 2πk ± iη with η = arcosh(1/e). Kepler's equation n t = E − e sin E takes these to the complex times of collision, and from a state at E₀

  ρ = min over k and the sign of |(E − e sin E) − (E₀ − e sin E₀)| / n.

On a hyperbola, r = a(e cosh H − 1) vanishes at H = ± i ψ, ψ = arccos(1/e), and n t = e sinh H − H. At periapsis of the ellipse of eccentricity 0.95, η = 0.3230, and with ω = √(G M/r³) the local frequency, ω ρ = 0.965. There ω = 23.1 /s, so ρ = 0.0418 s, and the step of 0.1216 s is 2.9 radii long.

The World reads the rate at which the pull changes, κ, from the slopes J = ∂a/∂x of the accelerations, which any law gives (`integrators.pull_rate`):

  κ = max( √(|J|_F / 2),  the largest over the bodies of |(J v)ᵢ| / |aᵢ| ),

with |J|_F the root of the sum of the squares of J's entries. Under one point mass, J = (G M/r³)(3 r̂ r̂ − I), with eigenvalues 2, −1 and −1 times G M/r³, so |J|_F is at least 2 G M/r³ in any number of axes and the first term is at least ω. J v = (G M/r³)(3 (r̂·v) r̂ − v), of length (G M/r³)|v|√(1 + 3 cos²α), α the angle between v and r̂; over |a| = G M/r² the second term is (|v|/r)√(1 + 3 cos²α), at least |v|/r. The first term is the frequency of the motion about the mass; the second the rate at which the line to the mass turns and shortens. Both are read in any frame: J v carries the velocity of each body relative to the others.

`tools/turn_radius.py` finds the least κ ρ over every Kepler orbit and every place on it, κ taken at its smallest reading: on ellipses of eccentricity 10⁻⁴ to 0.99999, 8000 places each, and hyperbolas of 1.00001 to 10⁴:

| Orbit | Least κ ρ | ω ρ at periapsis |
|---|---|---|
| ellipse e = 0.1 | 2.45 | 2.34 |
| ellipse e = 0.5 | 1.28 | 1.28 |
| ellipse e = 0.8 | 0.923 | 1.04 |
| ellipse e = 0.95 | 0.796 | 0.965 |
| ellipse e = 0.99999 | 0.759 | 0.943 |
| hyperbola e = 2 | 1.19 | 0.685 |
| hyperbola e = 10⁴ | 1.000 | 0.010 |

The least, 0.759, comes on the near-radial ellipse as the body falls back toward the mass. So for every state of one body about one point mass,

  ρ ≥ 0.759 / κ.

The frequency alone would not do: on a fast hyperbolic pass ω ρ falls toward 0 (0.010 at e = 10⁴), while the crossing term keeps κ ρ at 1.

How far inside the disc a step must stay follows from Cauchy's estimate. The step's error is analytic in h for |h| < ρ; on a circle of radius ρ′ < ρ it is bounded by some M, so its coefficient of hᵏ is at most M/ρ′ᵏ and its k-th term at most M λᵏ, λ = h/ρ′. With λ ≤ ½ the bound on each term is at most half the bound on the one before, and the bounds on all the terms past any one add up to no more than that one's (½ + ¼ + ... = 1). That is the factor of 2 the share's limit of ½ covers. The step must stay within half the radius,

  h ≤ ρ/2,  so  h κ ≤ 0.759/2 = 0.38,

and the World checks the step's turn h κ against TURN_LIMIT = 0.38 at the start of every step, from the nominal run's state (A5.31). The shadows' later steps start inside the step, at most h from its start, where the radius is at least ρ − h ≥ h: each of their steps, h/2 or shorter, stays within half of it. From the first step whose turn passes 0.38, the World says its ranges are no longer trustworthy, as it does for the share, and names which check rose (`World.left_by`). The Assumptions panel flags A5.31 beside A5.6.

What it proves and what it leaves. The turn check catches every step that reaches past half the radius of the motion's series about the run's state, for one body about one point mass under Newton's law in Euclidean space. Within that half, the series converges and its terms shrink, and the share σ reads whether the run itself has left the orbit; that reading stays an estimate. Under several masses the rate sums their slopes, and their radius is the assumption's own: that the nearest mass sets it. A pull from no point mass (a constant force, another exponent, another metric) is read by the same rate, with no radius derived.

Shown on the runs (`tools/trust_sweep.py`; the body of the table above, one period each, eccentricities 0, 0.25, 0.5, 0.7, 0.8, 0.9 and 0.95 at 25, 50, 100, 200, 400, 1000 and 2000 steps a period, 49 runs under each integrator):

| Integrator | Ranges that miss | Flag at or before the miss | Raised by the turn, by σ | Runs that hold | Flagged while holding: by the turn, by σ |
|---|---|---|---|---|---|
| forward Euler | 33 | 33 | 22, 11 | 16 | 0, 4 |
| symplectic Euler | 8 | 8 | 8, 0 | 41 | 14, 4 |
| velocity Verlet | 13 | 13 | 13, 0 | 36 | 9, 1 |

No range misses before the flag. Seven runs miss at their first step, where the flag also rises: forward Euler on e = 0.9 at 25 steps and on e = 0.95 at 25, 50 and 100, symplectic Euler on e = 0.9 at 25 and on e = 0.95 at 25 and 50. Their first turn is 7.8 to 31 rad, and the step is flagged at the moment it is taken, before its ranges are read. Every miss under symplectic Euler and Verlet comes on a run whose first turn passes the limit; the closest is Verlet on e = 0.95 at 2000 steps, its turn 0.392 against 0.38, which misses at step 1980. Under forward Euler eleven misses come with the turn under the limit, each after σ has risen: the run's spiral, read by the share.

The cost is 32 false flags among the 93 runs that hold, 23 by the turn and 9 by the share. Symplectic Euler and Verlet hold many coarse ellipses through one period with their first turn past 0.38: the ellipse of eccentricity 0.5 at 50 steps (turn 0.44 under Verlet, 0.50 under symplectic Euler), of 0.8 at 200 (0.47, 0.53), of 0.95 at 400 under symplectic Euler (2.44). The flag says these ranges rest on a series read outside its disc; they hold by the width of their margins. The circle, at every step count, and the ellipses up to eccentricity 0.25 at 50 steps a period or more, stay unflagged under symplectic Euler and Verlet. The check costs one evaluation of the law's slopes a step, a dual number on each coordinate.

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

## Force or potential: what the choice changes

Tier 2 took the force as the cause: a law gives it, and the acceleration follows. Tier 5 can also take the potential energy as the fundamental thing, a number at each arrangement of the bodies, and derive the force from it as its negative gradient, F = −∇U. Each field of the environment is written one way or the other (A5.12), and the choice shows only when the metric is not Euclidean (A5.14).

**What each formulation guarantees.** A force that is a gradient does no work round a closed loop, so the kinetic energy it gives is what the potential energy loses: energy is kept. A force along the line between two bodies has no torque about either, so angular momentum is kept. Noether's theorem says why the two go together in ordinary space: energy is kept because the law does not change with time, angular momentum because space looks the same turned any way, and momentum because it looks the same moved anywhere. Euclidean space has all three symmetries, and its gravitation, G m₁ m₂ / r² along the line and −∇ of −G m₁ m₂ / r at once, keeps all three quantities.

**In taxicab space they part.** The distance |Δx| + |Δy| changes when the scene is turned (a 10 m rod reads 10 m along an axis, 14.1 m on a diagonal), so taxicab space has no rotational symmetry, and no law in it can keep both energy and angular momentum.

- *The potential formulation*, U = −G M m / (|Δx| + |Δy|): the places of equal potential are diamonds, and −∇U is at right angles to their sides, along (±1, ±1), off the line to the planet. Energy is kept; angular momentum is not. TAXICAB_ORBIT_BY_POTENTIAL measures it: over 73 s the energy holds −1.430 J within its range, and the angular momentum swings between 21.5 and 35.0 kg m²/s from its start of 25.83.
- *The force formulation*, G M m / r² along the line, r by taxi: along the line, so angular momentum is kept, 25.83464 kg m²/s at every step; but its strength depends on the direction (on a diagonal it is 1/(2√2) of its strength on an axis at the same straight distance), so round a loop it does work, and it is the gradient of no energy. TAXICAB_ORBIT_BY_FORCE measures it: the energy reading moves from −1.430 to −0.481 J and the moon climbs out to 74 m.

**How the simulation shows it.** The engine's environment says which laws each field promises from its formulation and the metric (A5.13); the scene checks each law's total at every step against its total when the present stretch began (A5.16), and the Environment panel's Laws table shows *kept*, *changes, as the environment allows*, or BROKEN in red where a promised law fails: the flag that the run and the environment disagree. Where the potential has a corner (the taxicab distance on an axis) its gradient has no value; the pull is shown as undefined and the step refused (A5.17). A law may also be watched, from the Run menu or the boxes above the Laws table: then a setting under which the environment does not promise it, or the first step that breaks it, pops up a warning at once, and the run pauses at that step (A5.22).

**A universe where gravitation falls as 1/r³.** Under 1/r² a body launched a little below the circular speed swings in and out on an ellipse. In [Inverse-cube gravity: the orbit spirals in](preset:INVERSE_CUBE_SPIRAL) a body launched at 99% of the circular speed 1 m from a 10¹⁰ kg body does not come back out: it spirals in, down to 0.723 m in 6 s, and would reach the centre at 8.68 s, while every conservation law is kept. Under 1/r³ the pull and the turning's need, L²/(m r³), fall alike with r, so once the balance is lost neither wins it back: no orbit near a circle is stable.

**A universe whose masses may be negative.** Bend A2.2, Tier 2's rule that a mass is surely positive, so that one mass of either sign resists a push, feels a pull and makes one (Bondi 1957). In [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY) a body of −10¹⁰ kg and one of +10¹⁰ kg start at rest 1 m apart. The positive mass is pushed away, G |m| / r² = 0.66743 m/s², and the negative mass, its inertia negative, moves against the push on it at the same rate, toward the positive one. The two keep 1 m apart and reach 6.6743 m/s by 10 s, while momentum, Σ m v = 0, and energy, the kinetic part ½ m₋ v² + ½ m₊ v² = 0, are kept. The negative mass falls toward a positive one at exactly the pull there, as every mass does, so ALPHA-g's antihydrogen, (0.75 ± 0.21) g, cannot tell it from ours; it excludes antigravity, a negative gravitational mass with positive inertia, at 8.5σ.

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
20. [A circular orbit in components](preset:ORBIT_IN_COMPONENTS): the place, velocity and acceleration of a circular orbit turning together, with x(t) and y(t) beside the path

### Newton's world: the scenes of Kepler's time and after

Each of these presets sets the figures of its time and of ours beside the law of the universe the scene runs in (`simulation/presets/tier5_newton.py`, the data in `simulation/datasets/third_law.py` and `moons.py`, each figure with its source and uncertainty, `docs/DATA.md`).

- [Kepler's Mars: the ellipse against the equant](preset:MARS_ELLIPSE_AND_EQUANT): Tycho's twelve oppositions of Mars, as Kepler tabled them in the Astronomia nova, scatter 3.24′ about the ellipse, in a sine that Tycho's solar theory put there; Ptolemy's equant lies 1.5′ to 8.6′ off the ellipse at the twelve, agrees with each alone, and is rejected by their pattern (11.9 standard errors with the solar error out), while Newton's law run from 1580 keeps the ellipse to 0.2′.
- [Kepler's third law, the six planets](preset:KEPLER_THIRD_LAW): the six planets circle the Sun from JPL's elements, and Kepler's 1619 periods (Harmonices mundi, Book V) keep T ∝ a^(3/2) to 0.32%, while JPL's show Jupiter's own mass in the law at 22.8 standard deviations.
- [The third law of an inverse-cube universe](preset:THIRD_LAW_INVERSE_CUBE): under a pull falling as 1 / r³ two moons' periods grow as the square of their distance, a fourth power law that Kepler's table rejects by hundreds of standard deviations.
- [Jupiter's moons keep the third law](preset:GALILEAN_MOONS): the four observers of Newton's table found Io, Europa and Ganymede where the third law puts them from their periods, within six tenths of a standard deviation, and the moons weigh Jupiter at 1/1047 of the Sun, where Newton, from Pound's 8′ 16″, found 1/1067.
- [Rømer times light by Io's eclipses](preset:ROEMER_LIGHT_TIME): from August to 9 November 1676 the Earth drew 1.0 to 1.3 au farther from Jupiter, 8.4 to 10.9 minutes of light at today's c, around the 10 minutes Rømer predicted and saw; his 22 minutes across the Earth's orbit is 16.63 today.
- [Why the turning Earth is flattened](preset:EARTH_FLATTENED): a body skimming the equator reads the centrifugal ratio m = 1/288.9 from its period, and Clairaut's f = (3 J2 + m)/2 gives the measured 1/298.26 where Huygens's Earth, all pull from the centre, gives 1/578 and Newton's uniform Earth 1/231.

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
| A negative and a positive mass of 10¹⁰ kg, 1 m apart, run away together at 0.667 m/s², momentum and energy kept | an alternate universe: A2.2 bent; Bondi 1957 | `NEGATIVE_MASS_RUNAWAY` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check it. The registries in `engine/tier5_gravitation/assumptions.py` and `simulation/assumptions.py` (`TIER5_ASSUMPTIONS`) are authoritative. A5.1 is the spec's Foundational Assumptions Registry entry that first holds here. The assumptions of Tiers 0 to 4 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A5.1** | Forces act instantly at a distance | A body's gravitational pull on another depends on where the other is at the same moment, however far apart they are: the force has no speed and no delay. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.integrators.mutual_gravitation` |
| **A5.2** | G is a measured constant | Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range CODATA's standard uncertainty: a measurement's range, carried into every gravitational force and energy. | `tier5_gravitation.units` |
| **A5.3** | Gravitation is G m1 m2 over r squared | Two bodies attract each other along the line between them with a force of size G m1 m2 / r^2, equal and opposite: the first force that depends on where another body is. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.gravity.force` |
| **A5.4** | A force is the negative gradient of its potential | A force that comes from a potential energy U is -grad U; the engine derives it exactly, by differentiating U forward in its own interval arithmetic, with no difference quotient and no step to choose. | `tier5_gravitation.potential.force_from`, `tier5_gravitation.gravity.potential_energy` |
| **A5.5** | Three integrators, one of them known bad | A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; or by velocity Verlet, second order and exact under a constant acceleration. | `tier5_gravitation.integrators.World`, `tier5_gravitation.integrators.World._advance` |
| **A5.6** | Truncation proven where it can be, estimated where it cannot | Under a uniform field a step's truncation is known exactly and declared in the ranges. Under forces that depend on position it is estimated: shadow runs at half and a quarter of the step are carried beside the full-step run, and Richardson's table takes out the error's first two powers of h, h^p and h^q (1 and 2 for either Euler, 2 and 4 for Verlet, whose expansion is even). The run's error is declared as the table's estimate on each axis, with the second column's length, the term a two-run estimate leaves out, on every axis as the margin for the rest. It holds the closed-form circle and ellipse at every step where the expansion holds, while the run's error is small beside the orbit. It is an estimate: once forward Euler's run has left the orbit, its error as large as the orbit itself, its range may miss, at any step size given time. On an ellipse of eccentricity 0.8 at 200 steps a period (0.47 rad a step at periapsis) it is 91 m from the truth with a range of 74 m after 183 steps; on the 10 m circle at 50 steps a period (0.13 rad a step) it is 35 m from the truth on y with a range of 33 m at the start of the ninth period. The World checks the premise the estimate rests on: a fourth run, at an eighth of the step, takes the table to its third column, whose difference from the second estimates the remainder the margin is to cover. Once that remainder passes half the margin on any body's place or velocity, the World says its ranges are no longer trustworthy from that step until the estimate starts again, and the sandbox flags A5.6 at that moment. The check is an estimate too: it rose before each escape above, on the velocity, whose range escapes first (at step 40 of the circle's 402, 189 before the velocity's miss at 226 on e = 0.8 at 300 steps, 585 before 698 on e = 0.9 at 1000 steps); it stays down on the circle at 100 steps under each integrator and on e = 0.5 at 400 under symplectic Euler and Verlet; it rises on forward-Euler runs whose range holds (e = 0.5 at 400 steps at step 372, the circle at 200 steps at 389, the satellite of SATELLITE_EULER at 8820 s); and a limit of a half covers the third column falling short by a factor of 2, where the escapes reach 2.07. It is blind where all four runs fail in one step, as on a close pass; the step's turn flags those steps (A5.31). Beside it the World declares how far the run its inputs' true values make can be from its own, proven (A5.23 to A5.25). | `tier5_gravitation.integrators.World._proven_truncation`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World._declared`, `tier5_gravitation.integrators.World._remainder_share`, `tier5_gravitation.integrators.World.step`, `simulation.scene.Scene.estimate_trust`, `simulation.readings.world_estimate`, `tier5_gravitation.integrators.World.restart`, `tier5_gravitation.integrators.World.applied_accelerations` |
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
| **A5.31** | A step stays within half the radius of its expansion in powers of h | The error's expansion in powers of the step (A5.6) is a power series that converges out to the radius ρ, the distance in time, real or complex, to the nearest collision with the mass that pulls. On Kepler's orbits of every eccentricity, at every place, ρ ≥ 0.759/κ, κ the pull rate max(√(\|J\|_F/2), \|J v\|/\|a\|) (`tools/turn_radius.py`). Cauchy's estimate bounds each power's term by half the bound on the one before when h ≤ ρ/2, so the World checks the step's turn h κ against 0.38 at the start of every step and, once it passes, says its ranges are no longer trustworthy from that step. On 147 runs of one period (e 0 to 0.95, 25 to 2000 steps a period, every integrator) no range misses before the flag, and 32 of the 93 runs that hold are flagged, 23 by the turn. Derived for one point mass under Newton's law in Euclidean space; under several masses the nearest is assumed to set the radius. | `tier5_gravitation.integrators.pull_rate`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World.step`, `simulation.scene.Scene.estimate_trust`, `simulation.readings.world_estimate` |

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

A run's cost on this machine: a step of two bodies under gravitation, with its half-step shadow, took about 0.75 ms before the World carried its inputs' ranges; one body's step took 3 to 4.5 ms, and three bodies' about 15 ms. The shadow at a quarter of the step (re-opening 12) adds a quarter to a half: on the machine that measured it, one body's step went from 8.9 ms to 11 to 13 ms. The shadow at an eighth (re-opening 14) adds a quarter to a third again: one body on the circle at 200 steps a period went from 16.0 to 21.1 ms a step under forward Euler, 14.0 to 19.1 under symplectic Euler and 18.3 to 22.3 under Verlet.

### Measured data

Two presets set Newton's law beside what was measured (`simulation/datasets/planets.py`, `density.py`; A0.40).

Kepler's third law. [Mercury's ellipse](preset:MERCURY_ELLIPSE) sets the power of the semimajor axis a planet's period goes as beside the eight planets. NASA's fact sheets give each planet's semimajor axis and sidereal period (D. R. Williams, NSSDCA, retrieved 2026-10-06), from Mercury's 57.909 × 10⁶ km and 87.969 days to Neptune's 4514.953 × 10⁶ km and 60 189.018 days; the comparison page's "Orbital Period" is the tropical period, measured from equinox to equinox, 0.6 percent short of Neptune's sidereal one, and is not used. The power b of T = c a^b fitted in logarithms is 1.4990 ± 0.0006, its σ from the scatter about a power law with a free power, six degrees of freedom; the scatter holds the planets' own masses, Jupiter's shortening its period by 5 parts in 10⁴, and the sheets' rounding. A pull as 1/rⁿ gives a circular orbit a period as r^((n+1)/2): Newton's inverse square, n = 2, gives 3/2 and agrees at 1.6σ; a pull as the inverse cube gives 2 and disagrees at 835σ.

Cavendish's density of the Earth. [Two balls pull each other as they fall](preset:BALLS_PULL_AS_THEY_FALL) sets the engine's G beside Cavendish's torsion balance. Cavendish found the Earth's mean density "5.48 times greater than that of water", and judged that his extreme results "do not differ from the mean by more than ,38" (Phil. Trans. 88, 1798, pp. 521 to 522): his own statement of his precision, read as a bound, σ = 0.38/√3 = 0.219. Newton's law with CODATA's G, the Earth's measured G M and its mean radius gives 3 G M / (4π G R³) over water's density. Cavendish's paper prints no temperature for water. The room's thermometer reads from 53.1 degrees (experiment VIII, 23 September) to 62.5 degrees (the lamp experiment, p. 492), on a scale the paper leaves unprinted and which is read as Fahrenheit, and the summer readings are unprinted, so the range is water between 0 and 40 degrees Celsius, the span of Tanaka and others' formula (*Metrologia* 38, 301 to 309, 2001; its coefficients are read in the chempy package's implementation, the paper's own table and uncertainty unread). The formula gives 992.22 to 999.97 kg/m³ over that span, so the prediction is 5.535 ± 0.022 (5.513 to 5.557): it agrees, 0.25σ from the nominal values and 0.15σ from the nearest value the range allows. Maskelyne's 4½ from the hill Schehallien, which Cavendish reports in the same pages, has no printed uncertainty and decides nothing. Baily's correction of Cavendish's arithmetic, 5.448, is unread here.

Kater's seconds pendulum. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) sets the Earth's pull beside a pendulum. Kater's twelve sets of experiments in Portland Place, London (Phil. Trans. 108, 33 to 102, 1818; `simulation/datasets/seconds_pendulum.py`; the text read in the Royal Society's OCR at jimclifford.ca) give the length of the seconds pendulum, in vacuo and at the level of the sea, as 39.13860 inches on Shuckburgh's scale, 39.13717 on General Roy's and 39.13842 on Bird's, at latitude 51° 31' 8.4" north. His estimate of the sources of error, "about 0,0003 of an inch", bounds how far each of the twelve runs lies from their mean (the largest distance in his table is 0.00028 inch); it bounds no error of the mean and is not read as one. The mean's standard uncertainty is the scatter of the twelve printed runs (docs/DATA.md, repeated readings): their standard deviation is 0.000155 inch, and the mean's, s/√12 with the runs read as independent, is 0.0000446 inch, 1.134 μm. Systematic errors are not in it; the three scales' spread enters the prediction's range. The latitude, 51° 31' 8.4", is converted to 51.519° in code. L = g/π² turns Newton's pull into a length. G M/R² for a sphere at rest gives 0.994997 m; the range, widened as decision 9 asks by the flattening (the polar and equatorial radii of GRS80) and the turning's Ω²a, runs from 0.98934 m to 1.00066 m, and Kater's 0.99412 m lies inside, so the verdict is agrees, though at the nominal values the two stand 773σ apart. The figure Tier 9's register names, 39.13929 inches, is not in the pages read (`docs/sources/TO_READ.md`).

Newton's moon test. [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE) sets the probe's first minute beside the fall Newton printed (`simulation/datasets/moon_test.py`; A0.40). Book III, Proposition IV of the Principia (Motte, 1729 and the 1846 edition; the text read on Wikisource's validated transcription of the 1846 page 392, whose fractions of a line are entered as printed) takes the Moon at 60 semi-diameters, 27 d 7 h 43 min round, the Earth's circumference 123 249 600 Paris feet, and finds the Moon's fall in a minute "nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line 4/9", and a body's fall in a second at the ground "15 Paris feet, 1 inch, 1 line 7/9" by Huygens's pendulum, "3 Paris feet, and 8 lines 1/2" long. In the royal foot of the law of 19 frimaire an VIII (4500/13853 m) the two falls are 4.90292 m and 4.90367 m, and the pendulum 0.99369 m; π² L / 2 for that pendulum is 4.90368 m, 0.006 mm above the surface fall. The probe's fall from rest in 60 s under the Earth's pull is between 4.85514 m and 4.85580 m, nominally 4.85547 m (the growing pull and G's range): the row reads undecided, since Newton prints no uncertainty. The 0.97 percent between the nominal fall and Newton's is the distance: Newton's 60 semi-diameters are 382 319 km by his circumference, and there the law gives 4.90848 m, 0.11 percent above his figure.

## Deliberately left out

- A step that adapts to the motion. Every scene keeps one step for its whole run, so a fall that speeds up a hundredfold, as the probe's from the Moon's distance does near the Earth, outruns its step; that preset stops at the geostationary radius.
- RK4, which the spec allows for checking two-body orbits. Velocity Verlet with the closed forms of Kepler's laws does that check here, and keeps energy, which RK4 does not.
- Orientation, spin and torque: Tier 6.
- The speed of gravity: forces act instantly at any distance (A5.1). A finite speed would need a tier beyond the spec's thirteen.
- Tides, oblate planets and the precession of Mercury's perihelion: each needs a body with a shape, or general relativity (Tier 13).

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

14. The estimate's own check (2026-10-07). The World's estimate (A5.6) was known to miss once forward Euler's run had left the orbit, and nothing said so while a run went on: on the 10 m circle at 50 steps a period the declared place missed at step 402, on the ellipse of eccentricity 0.8 at 300 steps at 296, and on one of 0.9 at 1000 steps at 964. The World now carries a shadow at an eighth of the step, takes Richardson's table to its third column, and reads the remainder the margin is to cover as a share of that margin; from the first step at which it passes ½ on any body's place or velocity, the World's ranges are no longer trustworthy until the estimate starts again (When the estimate fails, derived there). The flag rises at steps 40, 189 and 585 of those runs, before the velocity's range misses (at 226 and 698 on the ellipses) and the place's. It stays down on the circle at 100 steps a period under every integrator and on the ellipse of eccentricity 0.5 at 400 under symplectic Euler and Verlet, and rises on two forward-Euler runs whose range holds, named there (corrected at review: the first statement read the places alone, and the velocity's range missed at steps 130 and 226 before that flag). The Scene keeps the moment (`Scene.estimate_trust`), `readings.world_estimate` reads it, the Assumptions panel flags A5.6 there and `tools/run_preset.py` prints it: `SATELLITE_EULER` is flagged from t = 8820 s, its ranges holding. The tests written first: `test_the_flag_rises_on_forward_eulers_escapes_before_the_range_misses` and `test_the_flag_stays_down_on_the_circle_where_the_range_holds`. The declared ranges are unchanged. The same check is open for the later tiers' estimates (`simulation/charges.py`, `simulation/lagrangian_systems.py`).

15. The step's turn (2026-10-08, the flag's second review). The reviewer's sweep found the share σ (re-opening 14) blind on close passes: under Verlet the ellipse of eccentricity 0.95 at 200 steps a period missed at step 196 with σ at most 0.34, and the ellipse of 0.9 at 50 steps at step 49 with σ at most 0.38; in both the first step turned the body 3.9 and 5.5 rad, and all four runs were thrown out together. The World now reads the step's turn h κ at the start of every step, κ the pull rate from the slopes of the accelerations, and flags the step once it passes 0.38, half the least radius of Kepler's motion in units of κ (The step's turn, derived there; A5.31). Lowering σ's limit to 0.3, the other course, leaves the series' divergence unread. The tests written first: `test_the_turn_flags_the_close_passes_the_remainder_does_not_see` (the flag stayed down on both Verlet runs) and the slow sweep `test_the_flag_rises_at_or_before_every_miss_on_the_ellipses`. The declared ranges are unchanged; the flag now rises on 23 more runs that hold, all named by their turn.
