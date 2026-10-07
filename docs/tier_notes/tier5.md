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

Where the acceleration depends on position, the truncation has no simple bound through an orbit, and the engine estimates it. It carries a shadow of the bodies, stepped from the same start at half the step, and after each step declares the gap between the full-step run and the shadow, times 2ᵖ/(2ᵖ − 1) for an integrator of order p, as the full-step run's global error (Richardson's estimate). The estimate compounds through the forces as the error does. It is an estimate (A5.6): on a body circling a fixed mass it falls a hair short of the truncation it estimates, and the closed-form circle stays inside the declared range because the World declares, beside the estimate, how far its inputs' ranges and its own rounding can carry the run, a bound it proves (A5.23 to A5.25, the next section). Forward Euler's estimate grows with its spiral until the ranges cannot say where the body is, and then the engine refuses to state the energy (A0.11).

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
| Truncation | 0.0207 m | estimated by the half-step comparison (A5.6) |
| The declared range | 0.046 m | |

The first order is the shift along the track that the three inputs' ranges allow. Run from each of the eight corners of their ranges in 50-digit decimal arithmetic, the farthest corner lies at the declared F + Q + R to three digits. Along G alone, half the sum of the runs at G's two ends is ½ w to 1 part in 10⁸. With every input exact, the rest is the rounding alone: 1.2 × 10⁻¹³ m after 200 steps at 0.125 s, inside a bound of 3.3 × 10⁻¹² m (`tests/test_tier5_world_error.py`).

**Where the bound grows.** Three orbits at 400 steps each take the first order to 0.076 m along the track and the second to 2.9 × 10⁻⁴ m. The rest reaches 0.012 m on x and 0.034 m on y: 4.7 × 10⁻⁵ m after the first orbit, 1.8 × 10⁻³ m after the second. For two orbits the third order, E, feeds it; in the third the rest feeds itself through X, since a wider box widens the slopes' spread. Before the Hessian, X took the slopes evaluated over the whole box, which overstated the spread up to eightfold, and the rest reached 6.6 m (re-opening 7). The bound stays proven; over more orbits at ranges as wide as G's it grows loose. One body's step costs 3 to 4.5 ms on this machine.

**The truncation, estimated.** On y after one orbit at 200 steps, the half-step comparison estimates 0.020661 m, and the nominal run is 0.020663 m from the circle; at 100 steps it estimates 0.08253 m of a 0.08256 m miss, 4 parts in 10⁴ short. The estimate misses the truth by that much (A5.6). The circle stays inside the declared range because the inputs' 0.0254 m lie beside it; with every input exact, the same orbit lies outside its range at 100 and at 200 steps, a strict expected failure in `tests/test_tier5_world_error.py`. A proven truncation, each step's local error bounded over the box by its Taylor remainder, is the open step.

### Kepler's laws, from Newton's

For two bodies the motion has a closed form, and the presets check the simulation against it:

- A **circular orbit** of radius r about a mass M has speed v = √(GM/r) and period T = 2π √(r³/GM). A satellite 765 km up, r = 7136.57 km, moves at 7473.4 m/s and goes round in 6000 s.
- An **ellipse** keeps r v the same at its nearest and farthest points (the second law, equal areas in equal times) and has a period set by its semi-major axis a, T = 2π √(a³/GM) (the third law). Mercury at 46.0 million km and 58.98 km/s swings out to 69.8 million km at 38.9 km/s in 44 days.
- Its **energy** is −GMm/2a, and a body **escapes** when its energy is zero or more: from the Earth's surface, at √(2GM/R) = 11 186 m/s.
- For two bodies of comparable mass M is the total mass, and each body circles their centre of mass.
- A body falling straight in from rest at r₀ follows a degenerate ellipse: it reaches r after √(r₀³/2GM) [√(x(1 − x)) + arccos √x], with x = r/r₀.

For three or more bodies no such formula exists. That fact, the spec notes, is what makes numerical integration necessary.

### Kepler's third law, derived, and its range

Take two bodies, a star of mass M at x₁ and a planet of mass m at x₂, and nothing else. The second law for each, with the pull of the force law above, reads

  M ẍ₁ = G M m (x₂ − x₁) / r³,  m ẍ₂ = −G M m (x₂ − x₁) / r³,

r = |x₂ − x₁|. Divide each by its own mass and subtract: the separation r = x₂ − x₁ obeys

  r̈ = −G (M + m) r / r³,

the motion of one body about a fixed mass M + m. On a circle of radius a turned at the rate ω = 2π / T, the acceleration is ω² a toward the centre, so ω² a = G (M + m) / a², and

  T² = 4π² a³ / (G (M + m)).

For an ellipse the same holds with a its semi-major axis: the energy −G (M + m) μ / 2a, μ the reduced mass, fixes a, and the area swept per unit time, half the angular momentum per unit μ, fixes T (Newton, Principia, Book I, Prop. 15). Kepler's law, T² ∝ a³ with one constant for every planet, is this law with M + m read as M.

The range of the law, each idealization named with its limit:

- Two bodies alone. Every other planet pulls too; the largest, Jupiter, has m / M = 1.898 × 10²⁷ / 1.989 × 10³⁰ = 9.54 × 10⁻⁴ of the Sun's mass, and its pull on another planet is of that order beside the Sun's. The law with two bodies holds to about a part in a thousand of the force; the departures are the perturbations, which Tier 5's many-body sum computes and no formula gives.
- The planet's own mass. Between two planets the ratio of distances is a₁ / a₂ = (T₁ / T₂)^(2/3) ((M + m₁) / (M + m₂))^(1/3). Read with M alone it is off by (1 + m / M)^(1/3) − 1, at most 3.18 × 10⁻⁴ for Jupiter.
- Points, or spheres. A sphere whose density depends on the radius alone pulls outside itself as a point at its centre (Principia, Book I, Prop. 71). The Sun is round to a part in 10⁵, and its flattening's pull falls off as 1/r⁴.
- Forces at once (A5.1), and Newton's law of gravitation in place of Einstein's: Mercury's perihelion turns by 43″ a century more than the planets' pulls give, about 10⁻⁷ of the angle it turns through in a century (415 turns), a figure the book's Epilogue sets beside its measurement.

Kepler's distances, measured to a few parts in a thousand, see none of these; the next section sets them beside the law.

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

Four thought experiments (`simulation/presets/tier5_thought.py`), each explained from its run:

20. [Newton's cannon](preset:NEWTONS_CANNON): shots fired level from a mountain 100 km high at 3, 6, 7.9 and 11.2 km/s land, land farther, circle and leave
21. [A Trojan asteroid](preset:TROJAN_ASTEROID): Lagrange's equilateral triangle, kept for a Jupiter year; an asteroid set 90° ahead drifts
22. [A gravitational slingshot](preset:GRAVITATIONAL_SLINGSHOT): a probe gains 18.7 km/s from a moving planet, its speed in the planet's frame kept
23. [The Moon's path round the Sun](preset:MOON_AROUND_THE_SUN): the Sun pulls the Moon 2.19 times as hard as the Earth, and the path never loops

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
| Falling and orbiting as one motion: a shot lands, circles or escapes by its speed | a thought experiment: Newton's cannon | `NEWTONS_CANNON` |
| A special solution of three bodies: the equilateral triangle turns rigidly | a thought experiment: Lagrange's L4 | `TROJAN_ASTEROID` |
| One body's energy changes while the system's is kept | a thought experiment: the slingshot | `GRAVITATIONAL_SLINGSHOT` |
| A path round the Sun that never loops, since the Sun pulls harder than the Earth | a thought experiment: the Moon | `MOON_AROUND_THE_SUN` |
| Under 1/r³ no orbit near a circle is stable | an alternate universe: inverse-cube gravity | `INVERSE_CUBE_SPIRAL` |
| Kepler's third law against Kepler's and Boulliau's distances; Cavendish's density against G and G M | measured data, A0.40 | this lesson's Measured data |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check it. The registries in `engine/tier5_gravitation/assumptions.py` and `simulation/assumptions.py` (`TIER5_ASSUMPTIONS`) are authoritative. A5.1 is the spec's Foundational Assumptions Registry entry that first holds here. The assumptions of Tiers 0 to 4 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A5.1** | Forces act instantly at a distance | A body's gravitational pull on another depends on where the other is at the same moment, however far apart they are: the force has no speed and no delay. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.integrators.mutual_gravitation` |
| **A5.2** | G is a measured constant | Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range three of CODATA's standard uncertainties, the convention for a measurement (A0.40), and so for the planets' G M; the range is carried into every gravitational force and energy. | `tier5_gravitation.units` |
| **A5.3** | Gravitation is G m1 m2 over r squared | Two bodies attract each other along the line between them with a force of size G m1 m2 / r^2, equal and opposite: the first force that depends on where another body is. A scene's universe may bend the power of r to 3 or 4 (A0.43): the pull between bodies is then G m1 m2 / r^2 (1 m / r)^(n - 2), Newton's at 1 m. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.gravity.force`, `tier5_gravitation.fields.checked_power`, `tier5_gravitation.fields.Gravitation.pair_force` |
| **A5.4** | A force is the negative gradient of its potential | A force that comes from a potential energy U is -grad U; the engine derives it exactly, by differentiating U forward in its own interval arithmetic, with no difference quotient and no step to choose. | `tier5_gravitation.potential.force_from`, `tier5_gravitation.gravity.potential_energy` |
| **A5.5** | Three integrators, one of them known bad | A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; or by velocity Verlet, second order and exact under a constant acceleration. | `tier5_gravitation.integrators.World`, `tier5_gravitation.integrators.World._advance` |
| **A5.6** | Truncation proven where it can be, estimated where it cannot | Under a uniform field a step's truncation is known exactly and declared in the ranges. Under forces that depend on position it is estimated: a shadow run at half the step is carried beside the full-step run, and their gap, times 2^p / (2^p - 1) for an integrator of order p, is declared as the full-step run's global error. An estimate's range may miss the truth, and on the closed-form circle with every input exact it does, by 4 parts in 10^4 of Verlet's truncation. Beside it the World declares how far the run its inputs' true values make can be from its own, proven (A5.23 to A5.25). | `tier5_gravitation.integrators.World._proven_truncation`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World.restart`, `tier5_gravitation.integrators.World.applied_accelerations` |
| **A5.7** | An integrator is chosen before a run | Every body with a mass is stepped by the scene's integrator, chosen before a run: explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the engine's World stepping them together. | `simulation.scene.Scene.set_integrator`, `simulation.scene.Scene.step`, `simulation.scene.Scene.world`, `simulation.scene.Scene._own_world` |
| **A5.8** | Gravitation between bodies is a field of the environment | The bodies with a mass registered to it pull one another by Newton's gravitation, turned on or off at any moment; the scene's field and their named forces act beside it. Each pull is read as a force on the body, and the net force on it includes them. | `simulation.scene.Scene.set_gravitation`, `simulation.scene.Scene._law`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.net_force` |
| **A5.9** | Under gravitation there is no calculator | Bodies pulling one another have no closed-form motion: they are not checked against a calculator, their events are undetermined, and their ranges are the World's: its truncation estimated (A5.6), its inputs' ranges and its rounding proven (A5.23 to A5.25). The acceleration read for such a body is the one the World's next step applies, taken at the bodies' nominal places. | `simulation.scene.Scene._calculated`, `simulation.scene.Scene._validate`, `simulation.scene.Scene._calculator_roots`, `simulation.scene.Scene._run_ahead`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.reading`, `simulation.scene.Scene.calculator_state` |
| **A5.10** | The system's momentum and energy are read instead | Where nothing checks each body, the whole system's total momentum and mechanical energy, kinetic plus the field's and every pair's potential, are read after each step: diagnostics, and no step uses them. | `simulation.readings.system_energy`, `simulation.readings.system`, `simulation.readings.system_history`, `simulation.scene.Scene.total_momentum` |
| **A5.11** | Fields are properties of the environment, with members | An environment is space with its metric and the fields acting in it, each with the set of bodies registered to it. A body's net force is the sum, over the fields that are on and hold it, of each field's force on it; a field turned off, or a body taken out of its set, gives it none. | `tier5_gravitation.fields.Environment`, `tier5_gravitation.fields.Environment.forces`, `tier5_gravitation.fields.Environment.law`, `tier5_gravitation.fields.UniformField` |
| **A5.12** | A field is formulated as a force or as a potential | A field gives its force either as a law, the cause (the force formulation), or as the negative gradient of its potential energy, derived exactly by dual numbers (the potential formulation). Gravitation's force law points along the line between two bodies, its length and direction by the metric; its potential is -G m1 m2 / r, r by the metric. In Euclidean space the two agree. A field is read at any place as a test body of one kilogram registered to nothing would feel it: its potential phi, in J/kg, a scalar field, one number at each place; and its field g, in m/s^2, a vector field, -grad phi in the potential formulation, the law in the force formulation. A body's potential energy is U = m phi and its force F = m g = -grad U. Fields of another kind (Tier 11a's electric interaction, read per coulomb in volts and V/m) are read and summed apart, each kind in its own unit, so a sum never mixes a J/kg with a volt. | `tier5_gravitation.fields.Gravitation`, `tier5_gravitation.fields.Gravitation.pair_force`, `tier5_gravitation.fields.Field`, `tier5_gravitation.fields.Field.potential_at`, `tier5_gravitation.fields.Field.field_at`, `tier5_gravitation.fields.Environment._reading` |
| **A5.13** | The laws a field keeps follow from its formulation and the metric | Energy is kept where every acting field's force is the negative gradient of its energy; a force law whose curl where one of its members is has a range clear of zero is proven to be no such gradient (A5.19). Momentum is kept where no acting field pulls from outside; angular momentum where every pull is along the line between two bodies and nothing pulls from outside. A potential in a non-Euclidean metric keeps energy and breaks angular momentum; a force law there keeps angular momentum and breaks energy. Named forces besides the fields promise nothing. | `tier5_gravitation.fields.Environment.laws`, `tier5_gravitation.fields.Gravitation.conservative`, `tier5_gravitation.fields.Gravitation.central` |
| **A5.14** | The metric is the scene's, chosen before a run | A scene chooses the metric of its space before a run: Euclidean, manhattan or chebyshev, a metric other than Euclid's a bend of A1.3 (A0.43). Every distance a field or a collision measures is measured by it; vectors, the dot product, kinetic energy and work stay as they are. | `simulation.scene.Scene.set_metric`, `simulation.scene.Scene._touching` |
| **A5.15** | Fields are the environment's, with members, changed at any moment | The scene's uniform field and its gravitation are fields of its environment, each with the set of bodies registered to it and a formulation; a body with a mass is registered to every field when it is made, and may be taken out or put back. A field may be turned on or off, re-formulated or changed at any moment, by hand or scheduled for a moment ahead, as a force is: each member's calculator then starts a new stretch and the World is made afresh. A reset turns each scheduled field back as it began. | `simulation.scene.Scene.set_field_on`, `simulation.scene.Scene.remove_field`, `simulation.scene.Scene.set_formulation`, `simulation.scene.Scene.register`, `simulation.scene.Scene.unregister`, `simulation.scene.Scene._fields_changed`, `simulation.scene.Scene._law`, `simulation.scene.Scene._potential_energy`, `simulation.scene.Scene.set_gravity`, `simulation.scene.Scene.schedule_field`, `simulation.scene.Scene._apply_due_changes` |
| **A5.16** | The laws are checked, and a broken promise is flagged | After every step the system's energy, momentum and angular momentum are set beside their totals when the present stretch began: the start of the run, or the moment the environment last changed or a body was set by hand. A law whose total disagrees at any step, within the ranges, is not kept from that moment on, though the total come back. Each is set against what the environment promises: kept; changing, as the environment allows; or BROKEN, where a promised law fails, the flag that the run and the environment disagree. | `simulation.readings.laws`, `simulation.scene.Scene.laws`, `simulation.scene.Scene._check_laws`, `simulation.scene.Scene._laws_restart`, `simulation.scene.Scene._system_totals` |
| **A5.17** | A law undefined at a place is flagged, and the step refused | Where the environment's law has no value, as a potential's gradient has none where the metric has a kink (the taxicab distance wherever a component of the separation is zero), the pull is read as undefined, with the reason, and a step that needs it is refused with that reason, as a step that breaks a range is. | `simulation.scene.Scene.undefined_pulls`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.step` |
| **A5.18** | Vector calculus by dual numbers | A scalar field, a function giving one number at each place, has a gradient, the vector of its partial derivatives; a vector field has a divergence, the sum of each component's partial along its own axis, and a curl, dF_y/dx - dF_x/dy in two axes and a vector in three. The engine takes each partial by one dual number seeded along its axis, exact within its range, each rounding counted. Each seed has its own tag, a later seed's larger; a dual whose parts are duals of an earlier seed carries second derivatives, and a later seed takes an earlier one's dual as a constant, so derivatives along different seeds never mix. | `tier5_gravitation.calculus.Dual`, `tier5_gravitation.calculus.Dual._meets`, `tier5_gravitation.calculus.partial`, `tier5_gravitation.calculus.gradient`, `tier5_gravitation.calculus.divergence`, `tier5_gravitation.calculus.curl`, `tier5_gravitation.calculus.sqrt`, `tier5_gravitation.calculus.sin`, `tier5_gravitation.calculus.cos`, `tier5_gravitation.potential.force_from` |
| **A5.19** | A force law with a curl has no potential | A field that is -grad phi has no curl wherever phi is twice continuously differentiable, since its second derivatives are symmetric, d2phi/dxdy = d2phi/dydx. So a force law whose curl at some place has a range clear of zero is the negative gradient of no energy: its work round a small loop there is the curl times the loop's area (Stokes), and energy is not kept. On a region in which every loop can shrink to a point and the field's curl is zero at every place, the field is -grad of a potential. The taxicab potential fails the condition on the lines through each body parallel to the axes, where |dx| or |dy| has a kink and no slope (A5.17). The environment computes each force law's curl where its members are, and the laws it promises quote a curl that decides them. | `tier5_gravitation.fields.Field.curl_at`, `tier5_gravitation.fields.Environment.curl_found`, `tier5_gravitation.fields.Environment.laws`, `tier5_gravitation.calculus.curl` |
| **A5.20** | A flat scene is a plane through space | In two axes gravitation keeps the inverse square of three, G M / r^2: the bodies move in a plane through space, in the field of space. In three axes the field's divergence is zero at every place away from the masses, Gauss's law in empty space, div g = -4 pi G rho with rho = 0. In the plane the same inverse square spreads less, and its divergence in empty space is G M / r^3, positive; a world of two dimensions, where Gauss's law held in the plane, would pull with a force falling as 1 / r. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.fields.Gravitation.field_at` |
| **A5.21** | A uniform field stands in for a planet's pull near its surface | Near the surface of a sphere of mass M and radius R, Newton's potential is a constant plus g h to first order in h / R: phi(R + h) - phi(R) = g h - g h^2 / R + ..., with g = G M / R^2. For 0 <= h < R the series alternates with shrinking terms, so what g h leaves out is at most g h^2 / R. A uniform field built for the heights from 0 to H has g's range widened to hold G M / (R + h)^2 at every one of them, so a closed form with that g holds the Newtonian motion of a body that stays in that stretch. A rise in potential is worked with G once, G M (r2 - r1) / (r1 r2), so that its range carries G's share of the rise alone. G M / R^2 for the Earth's mass and mean radius is 9.820 m/s^2; the presets' 9.8 m/s^2 is the standard 9.80665 rounded, a convention near the fall measured at sea level at 45 degrees of latitude, which folds in the Earth's spin and flattening. | `tier5_gravitation.gravity.surface_gravity`, `tier5_gravitation.gravity.surface_field`, `tier5_gravitation.gravity.surface_truncation`, `tier5_gravitation.gravity.potential_rise`, `tier5_gravitation.fields.UniformField` |
| **A5.22** | A watched law warns at once | Any of the three conservation laws may be watched, at any moment. While one is, a setting under which the environment does not promise it (a uniform field for momentum, a non-Euclidean metric, bodies that stick) is a warning with the environment's reason, and so is the first step of a stretch at which the run does not keep it, with the moment. The sandbox pops each warning up once, pauses a run that breaks a watched law, and keeps the laws watched from scene to scene. | `simulation.scene.Scene.set_law_check`, `simulation.scene.Scene.law_checks`, `simulation.readings.law_warnings` |
| **A5.23** | A World carries its inputs' ranges to first order | Where the forces depend on position a World makes one run, from the middle of every range, and carries beside it the run's change along each input whose range is wider than 2^-40 of it: the start's places and velocities, G, a planet's G M, each mass, a field's g, a named force, the step. Each change is a column of first derivatives, carried through every step by the slopes of the pull, worked by dual numbers (A5.18). A narrower range, a decimal's gap, is carried in each step's rounding (A5.25). | `tier5_gravitation.sensitivity.significant`, `Sensitivity.__init__`, `_Step._kick_pushes`; `tier5_gravitation.integrators.World.seeded`, `stand_in` |
| **A5.24** | The second order carried, the third bounded over every place the run can be in | Beside the first order a World carries the second, a column for each pair of inputs, by nested dual numbers. What the two leave out, the remainder, is bounded at each kick by the curvatures' ranges over a box that holds every place the true run can be in, and by the slopes' spread over it, taken from the Hessian by the mean value theorem where that spread leads. The bound is proven where the pull has a slope at every place of the box. Where it has none, at a body's centre or a kink of the metric, the remainder is estimated from the slopes at the nominal places, and the World counts each such step. | `tier5_gravitation.sensitivity._Step.kick`, `_Step._kick_remainder`, `_Step.finish`, `_Pull.spread`; `tier5_gravitation.slopes._along`, `hessian` |
| **A5.25** | Every rounding counted, carried in a box that turns with the motion | The nominal step is worked in interval arithmetic from its point state, so its radius holds the step's rounding; the sensitivity's own float arithmetic rounds by at most gamma_n of the sizes it adds (Higham). These fresh deviations and the remainder gather in a parallelepiped whose columns turn with the motion and are made orthonormal again each step (Lohner's QR method), its inverse bounded while it stays near orthonormal. After each block of steps its columns are frozen, each times its width, and carried exactly from then on. The bound is proven. | `tier5_gravitation.enclosure.Enclosure.advance`, `Enclosure._freeze`, `sizes`; `tier5_gravitation.sensitivity._Step.__init__`; `tier5_gravitation.integrators.World._nominal_step` |
| **A5.26** | The scene's measured numbers are the World's inputs | The scene's law of motion names the numbers its accelerations are made of: every acting field's (G, a planet's G M), the uniform field's g and each named force. It takes from the World a stand-in for any of them, so that the World carries each one's range through the run (A5.23). | `simulation.scene.Scene._law`, `Scene._forces_on` |
| **A5.27** | A scene may stand on a planet, its real pull the background | No pull in nature is uniform. A scene may stand on the Earth or the Moon: a sphere of geocentric constant G M and mean radius R, fixed, its centre straight below the origin at depth R, so that y is the height above the ground beneath the origin. Its pull on a body with a mass registered to it is Newton's, G M / r^2 toward the centre, r by the scene's metric: 9.82022 m/s^2 at the Earth's ground, falling as the body rises and tilting toward the centre as it moves along. Its potential is zero at that ground, phi = G M (r - R) / (r R), and a body's potential energy m phi. G M is taken as measured, the Earth's to two parts in a billion (IERS 2010), far better than G times M; the sphere is a model, exact by choice. The planet does not turn. Its turning, at its sidereal rate Omega, 7.292115e-5 rad/s for the Earth (IERS 2010) and 2.6617e-6 rad/s for the Moon, would add to a body's acceleration at most Omega^2 r, the centrifugal pull at its distance r from the centre, 0.0339 m/s^2 at the Earth's ground, and 2 Omega |v|, the Coriolis pull, 1.458e-4 m/s^2 for each m/s of its speed. That bound is named beside every run on a planet and kept out of the ranges, which are the model's. | `tier5_gravitation.fields.PlanetField`, `tier5_gravitation.fields.PlanetField.potential_at`, `tier5_gravitation.fields.PlanetField.field_at`, `simulation.scene.Scene.set_planet`, `simulation.scene.Scene.field_potential`, `simulation.scene.Scene._g_on`, `simulation.scene.Scene.turning_left_out` |
| **A5.28** | A closed form follows a body in a planet's pull, its error bounded | A body in a planet's pull keeps its calculator: a closed form whose constant acceleration is the pull where the stretch began. What that leaves out is bounded each step by the pull's variation over a region holding every place the body can reach in the step (the span of its ranges at the step's two ends, widened on each axis by |a_i| dt^2), worked in the engine's arithmetic: the stretch's error in velocity grows by the variation times dt, in position by that error times dt and half the variation times dt^2, and every position, velocity and moment the calculator gives is widened by it. A body stepped by forward Euler, its weight taken where the step began, has its own ranges widened by the variation within the step. A moment where the error cannot be turned into a time, at a turning point, is undetermined. | `tier5_gravitation.fields.PlanetField.variation`, `simulation.scene.Scene._bound_planet_model`, `simulation.scene.Scene._root_widened`, `simulation.scene.Scene._calculated`, `simulation.scene.Phase` |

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

A run's cost on this machine: a step of two bodies under gravitation, with its half-step shadow, took about 0.75 ms before the World carried its inputs' ranges; one body's step now takes 3 to 4.5 ms, and three bodies' about 15 ms. Five bodies, as in [Newton's cannon](preset:NEWTONS_CANNON), take about 0.19 s a step, and the Sun, Jupiter and two asteroids of [A Trojan asteroid](preset:TROJAN_ASTEROID) about 0.11 s at first, more as their ranges grow: a Jupiter year of 434 steps takes some four minutes.

| Run | Measured | Exact or derived |
|---|---|---|
| Newton's cannon, 100 km up, dt = 0.5 s, Verlet | 3000 m/s shot lands in the window 156.25 ± 0.25 s; 6000 m/s shot in 224.75 ± 0.25 s, at 6370.7 km from the centre; 7900 m/s shot 6474.2 km from the centre at 225 s | Kepler: 467.0 km at 156.49 s; 1341.2 km at 224.69 s; circular speed 7848.3 m/s, escape 11 099.2 m/s |
| A Trojan, dt = 10 days, one Jupiter year | 60.05° ahead of Jupiter, ± 0.06°; 778.570 × 10⁹ m from the Sun and from Jupiter, the pair 778.570 × 10⁹ m apart; the asteroid set 90° ahead at 88.04°, 784.6 × 10⁹ m out | Lagrange's equilateral triangle, turning at 1.67796 × 10⁻⁸ rad/s |
| A slingshot, dt = 50 s, 140 000 s | the probe at (−16 497.8 ± 2.8, 21 687.8 ± 0.55) m/s, 27.25 km/s, 2.1 × 10⁹ m from the planet | the speed far from the planet 19 032 m/s before and after; 6.04 km/s in, 24.78 km/s out in the scene's frame |
| The Moon round the Sun, dt = 1 h, one synodic month | 370.9 × 10⁶ m from the Earth at new moon, 383.6 × 10⁶ m at the next full moon; the system's laws kept | the Sun's pull 2.19 times the Earth's at the start, and larger at new moon by 0.00326 m/s² |

### Measured data

Kepler's third law against the planets. Newton printed the planets' periods and their mean distances from the Sun, the Earth's taken as 100 000, as Kepler and as Boulliau had found them (Principia, 3rd ed., 1726, Book III, Phenomenon IV, in I. Bruce's translation; `tools/book_figures/ch07.py`, `NEWTON_TABLE`). The third law, with the Earth's distance as the unit, gives each planet's distance from its period alone, a = (T / T_E)^(2/3). Each figure, as parts per thousand off the law:

| Planet | Period (days) | Kepler's distance | Boulliau's | The law | Kepler off (‰) | Boulliau off (‰) |
|---|---|---|---|---|---|---|
| Mercury | 87.9692 | 38 806 | 38 585 | 38 709.9 | +2.48 | −3.23 |
| Venus | 224.6176 | 72 400 | 72 398 | 72 315.4 | +1.17 | +1.14 |
| the Earth | 365.2565 | 100 000 | 100 000 | 100 000 | 0, the unit | 0, the unit |
| Mars | 686.9785 | 152 350 | 152 350 | 152 369.1 | −0.13 | −0.13 |
| Jupiter | 4332.514 | 519 650 | 522 520 | 520 109.4 | −0.88 | +4.63 |
| Saturn | 10 759.275 | 951 000 | 954 198 | 953 798.6 | −2.93 | +0.42 |

Neither astronomer states an uncertainty. The two determinations of the same distance give one, by the scatter of repeated readings (`docs/DATA.md`, rule 2): for the four planets whose two figures differ, Mercury, Venus, Jupiter and Saturn, the differences of the logarithms, 5.71, 0.03, −5.51 and −3.36 parts per thousand, give σ = √(Σ d² / 2n) = 3.05 ‰ for one figure. Mars's two identical figures are left out of σ, since Boulliau may have taken Kepler's. With four degrees of freedom σ is itself uncertain by about a third, and it is labelled an estimate. The law's own range, the planets' masses and their pulls on one another, is under 0.4 ‰ (the section above). Against σ the figures lie at +0.81 and −1.06σ for Mercury, +0.38σ for Venus, −0.29 and +1.52σ for Jupiter, −0.96 and +0.14σ for Saturn: each within 3σ, so the law agrees with both astronomers' distances, a statistical verdict on an estimated σ. Newton's own column computed from the times, 38 710, 72 333, 152 369, 520 096 and 954 006, matches the law to 0.25 ‰ (the residual is his arithmetic and his rounding of the 2/3 power). Modern distances test the law far more finely: NASA's fact sheets give the inner planets' semimajor axes and sidereal periods, and their ratios meet the third law within 7 parts in 10⁵, Venus at 7 × 10⁻⁶ and Mars at 6.3 × 10⁻⁵ (D. R. Williams, Planetary Fact Sheets, NSSDCA, retrieved 2026-10-06). The sheets print no uncertainty; no verdict is drawn from them.

In the engine, [Mercury's ellipse](preset:MERCURY_ELLIPSE) runs Mercury round a Sun of 1.989 × 10³⁰ kg from its perihelion, 46.0 × 10⁹ m, at 58.98 km/s. Its start fixes the energy, and so the semi-major axis a = G M / (2 |E|) = 5.78903 × 10¹⁰ m and the period 2π √(a³ / G M) = 7.59575 × 10⁶ s, 87.914 days. The run crosses its starting line at aphelion in the window 3.798 × 10⁶ ± 3600 s and back at perihelion in 7.596 × 10⁶ ± 7200 s, which holds the period. NASA's 57.909 × 10⁹ m and 87.969 days differ from these by 3 × 10⁻⁴ and 6 × 10⁻⁴: the start's figures are rounded to three and four digits.

Cavendish weighs the Earth. In 1797 and 1798 Henry Cavendish hung two small lead balls from a torsion wire, brought two large ones near them, and timed the swing the pull set up, in an apparatus contrived by John Michell (H. Cavendish, "Experiments to determine the density of the earth", Phil. Trans. 88, 469–526, 1798). His 29 determinations of the Earth's mean density, in units of water's, are tabulated by S. M. Stigler (Ann. Statist. 5, 1055–1098, 1977) and held in the HistData package (`ch07.CAVENDISH_VALUES`). Their mean is 5.448, their standard deviation 0.221, and the mean's standard uncertainty 0.221 / √29 = 0.041, from the scatter of repeated readings (`docs/DATA.md`, rule 2). Cavendish printed 5.48: he averaged the third value, 4.88, as 5.88, and the mean of the 29 so read is 5.483 ± 0.038.

Newton's law, given G from CODATA 2018 and the Earth's G M from the IERS, predicts the mean density: ρ = M / (4/3 π R³) = 3 G M / (4π G R³), with R = 6 371 008.8 m. Divided by water's 1000 kg/m³ it is 5.51339 ± 0.00037, the range G's three standard uncertainties. Beside Cavendish's 29 it lies (5.51339 − 5.448) / 0.041 = 1.6σ away: agrees (`ch07.cavendish_numbers`, `simulation.data.compare`). Turned round, Cavendish's density gives G = 6.75 × 10⁻¹¹ m³ kg⁻¹ s⁻², 1.2% above CODATA's and within 1.6σ of it: the first measurement of the constant this tier carries in every pull. The Earth's mean radius is the sphere of its volume to 8 m in 6371 km, 1.3 × 10⁻⁶ of the radius, far inside the 0.75% of Cavendish's σ. [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL) runs the force Cavendish measured, between two ordinary balls.

The trigger, measured. A body with a shape turns under the difference of the pulls across it, which Tier 5 cannot hold. The Moon shows it: NASA's Moon Fact Sheet gives its sidereal rotation period, 655.720 h, and its revolution period about the Earth, 27.3217 days, which is 655.721 h. The Moon turns once per orbit and keeps one face to the Earth, locked by the torque of the Earth's pull on its elongated shape (D. R. Williams, Moon Fact Sheet, NSSDCA). The sheet prints no uncertainty, and the figures enter no comparison: a point mass has no rotation period to set beside them.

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
| Truncation | proven, or estimated by a half-step shadow | `World._proven_truncation`, `World._estimated_step` (engine) |
| The inputs' ranges, carried | d = Σ uᵢ eᵢ + ½ Σ wᵢⱼ eᵢ eⱼ + r: first and second order by dual numbers, the third bounded over the box | `tier5_gravitation.sensitivity.Sensitivity`, `slopes.slopes`, `slopes.curvature`, `slopes.hessian` (engine) |
| The rest, carried | a parallelepiped that turns with the motion, frozen block by block | `tier5_gravitation.enclosure.Enclosure` (engine) |
| The scene's inputs | each field's G or G M, g, the named forces, stood in for | `Scene._law`, `Scene._forces_on` (simulation) |
| The scene's integrator and gravitation | chosen before a run | `Scene.set_integrator`, `Scene.set_gravitation`, `Scene.world` (simulation); the toolbar (sandbox) |
| A pull as a force | read, drawn, summed into the net force | `Scene.pulls`, `Scene.net_force` (simulation); dashed arrows (sandbox) |
| The system's check | momentum and energy beside their start | `readings.system`, `readings.system_history` (simulation); the Readings and the Energy tab (sandbox) |

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11, whose recording ends with "Newton's Law of Universal Gravitation"; Lecture 14, "Escape Velocities - Bound and Unbound Orbits - Circular Orbits - Various Forms of Energy - Power"; Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits"; Lecture 23, "Doppler Effect - Binary Stars - Neutron Stars and Black Holes". The titles are quoted from the listing at archive.org/details/MIT8.01F99.
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": forward Euler's first-order error.
- MIT 18.085 Computational Science and Engineering I, Fall 2008, Gilbert Strang: the spec's source for discretization, the step and its error, which Tier 9 and Tier 13 carry to fields on a grid.
- I. Newton, Philosophiae Naturalis Principia Mathematica, 3rd ed. (London, 1726), translated and annotated by Ian Bruce (17centurymaths.com, book3s1.pdf): Book III, Phenomenon IV, the periods and Kepler's and Boulliau's distances, read at pp. 728–729. Book I, Props. 15 and 71 (the third law for ellipses; a sphere pulls as a point) are cited from the edition's table of contents; their text was not read here (docs/sources/TO_READ.md).
- H. Cavendish, "Experiments to determine the density of the earth", Philosophical Transactions 88 (1798), 469–526; the 29 values as tabulated by S. M. Stigler, "Do robust estimators deal with real data?", Annals of Statistics 5 (1977), 1055–1098, read through the HistData package's Cavendish data frame (Rdatasets, retrieved 2026-10-06). Cavendish's page was not read here (docs/sources/TO_READ.md).
- D. R. Williams, Planetary Fact Sheets, NASA Space Science Data Coordinated Archive (nssdc.gsfc.nasa.gov/planetary/factsheet/, retrieved 2026-10-06): the planets' semimajor axes and periods; the Moon's rotation and revolution periods.
- J.-L. Lagrange, "Essai sur le problème des trois corps" (1772): the equilateral solution of TROJAN_ASTEROID. I. Newton, A Treatise of the System of the World (London, 1728): the cannon on the mountain.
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

9. **The planet does not turn, its bound named (2026-10-06, the plans' decision 9).** A5.27's planet was a fixed sphere, and nothing said what that leaves out. The Earth turns at 7.292115 × 10⁻⁵ rad/s (IERS Conventions 2010, table 1.1), the Moon once a sidereal month, 2.6616995 × 10⁻⁶ rad/s. Seen from the turning ground, a body gains a centrifugal pull of Ω² times its distance from the axis, at most Ω² r: 0.0339 m/s² at the Earth's ground, 1.23 × 10⁻⁵ m/s² at the Moon's. It gains a Coriolis pull of 2 Ω times the part of its velocity across the axis, at most 2 Ω |v|: 1.458 × 10⁻⁴ m/s² for each m/s on the Earth. A5.27 now says the planet does not turn and names that bound; `Scene.turning_left_out` gives it for a body as it is now, the Readings carry it, and `tools/run_preset.py` prints it beside each body. The ranges are unchanged: they are the model's, and the turning is outside the model, named beside it. Measured g already folds in the centrifugal part, which is why the standard 9.80665 m/s² is less than G M / R² = 9.82022 m/s² (see *The uniform field, derived from Newton's law*). Tier 10 lets the planet turn (`docs/plans/tier10.md`), and Foucault's pendulum and the eastward fall are its measures.

10. **Each kind of field read in its own unit (2026-10-06, Tier 11a's charges).** `Environment.field_at` summed the reading of every acting field into one vector in m/s², and `potential_at` summed every potential in J/kg. Tier 11a's electric interaction is a field of the same environment, read per coulomb: E in V/m, φ in volts. Beside gravitation the sum would add a newton per kilogram to a newton per coulomb, which the dimensions refuse. Each field now names what a test body reads of it, `Field.reads`: "gravitational" for every field of this tier, "electric" for Tier 11a's interaction. `field_at` and `potential_at` take the kind to read and sum the fields of that kind alone (A5.12). Two 1 kg bodies of 1 μC, 1 m apart, read at (0.5, 1) m: g = −9.55 × 10⁻¹¹ m/s² along y, E = 1.29 × 10⁴ V/m along y, each in its own unit (`tests/test_tier11a_coulomb.py`). The forces a field gives are newtons whatever its kind, so `Environment.forces` and the laws are unchanged.
