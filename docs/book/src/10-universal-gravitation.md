# Universal gravitation

An apple released from rest at the Earth's surface falls 4.9 metres in its first second. The Moon, at its mean distance, falls in the same second roughly 1.4 millimetres toward the Earth: that tiny deflection away from its instantaneous tangent, repeated second after second, bends its trajectory into a closed orbit once a month. The ratio of the two falls is nearly 3600, while the Moon's orbital radius is nearly 60 Earth radii, and 60² = 3600. In Book III of the *Principia* (1687), Newton juxtaposed the Moon's fall in one minute against a stone's fall in one second and concluded that the force holding the Moon in orbit is identical to terrestrial gravity, attenuated inversely as the square of the distance from the Earth's centre.[@newton1726principia, bk. 3, prop. 4]

Twenty years earlier, that inference could not have been established rigorously. Measuring a central force by its deflection from the tangent depended on Huygens's analysis of circular motion and Galileo's law of fall ({{ref:ch:8}}). Although an inverse-square force had been conjectured by several contemporaries, nobody had solved the inverse problem of determining the exact orbit it generates, so nobody could verify whether it produced Kepler's ellipses. Equally essential, speaking of distance "from the Earth's centre" remained unjustified until one proved that a macroscopic sphere of gravitating matter attracts an exterior particle exactly as though its entire mass were concentrated at its centre. Newton resolved both problems—the orbital dynamics and the potential theory of spheres—and thereby united celestial and terrestrial mechanics under one universal field law.

## De motu and Hooke's letter {#sec:demotu}

In November 1679 Robert Hooke, secretary of the Royal Society, wrote to Newton in Cambridge asking his judgment on a hypothesis Hooke had published five years earlier: that planetary motions arise from "compounding the celestiall motions of the planetts of a direct motion by the tangent and an attractive motion towards the centrall body".[@koyre1952hooke; @turnbull1960correspondence2] The proposal recast celestial mechanics completely. Kepler had sought a tangential push from the rotating Sun ({{ref:ch:4}}), and Descartes had invoked swirling cosmic vortices; Hooke split the motion into inertial persistence along the tangent and continual deflection toward a centre. In a follow-up letter on 6 January 1680, Hooke specified the distance law: "that the Attraction always is in a duplicate proportion to the Distance from the Center Reciprocall",[@nauenberg2005hooke; @turnbull1960correspondence2, 309] an inverse-square pull. Yet Hooke lacked the mathematical technique to derive the resulting orbit.

Newton's initial reply had addressed an easier test case—a body dropped from a tower on the rotating Earth—sketching its hypothetical path through the Earth's interior as a spiral terminating at the centre, "describing in its fall a spiral line".[@koyre1952hooke] Hooke countered in December 1679 that in the absence of a resisting medium the trajectory would be a closed "elleipse", spiralling to the centre only under drag.[@koyre1952hooke] Five years later, in August 1684, Edmond Halley visited Cambridge and posed the inverse-square orbit question directly. Newton responded that autumn with a concise Latin treatise of some four thousand words, *De motu corporum in gyrum* ("On the motion of bodies in orbit").[@newton1684demotu]

The tract opens with three definitions, four hypotheses, three theorems, and seven problems. Its first theorem and third problem settle Hooke's question at a stroke:

::: forms De motu corporum in gyrum, Theorem 1 and Problem 3
Theorema 1. "Gyrantia omnia radijs ad centrum ductis areas temporibus proportionales describere."

Problema 3. "Gyrat corpus in ellipsi: requiritur lex vis centripetæ tendentis ad umbilicum Ellipseos." The answer: the force is reciprocally "in ratione duplicata distantiæ SP".

And the scholium after it: the greater planets therefore revolve in ellipses having a focus in the centre of the Sun, and with radii drawn to the Sun describe areas proportional to the times, "omninò ut supposuit Keplerus".[@newton1684demotu, Theorem 1, Problem 3 and scholium]
::: modern
Theorem 1: every body revolving about a centre of force sweeps areas proportional to elapsed time with its radius vector. Problem 3: a body revolves along an ellipse under a centripetal force directed toward one focus S; that force varies inversely as the square of the focal distance SP.

Newton coined the term *vis centripeta* ("centre-seeking force") in direct counterpoint to Huygens's *vis centrifuga* ({{ref:ch:8}}): it characterizes a force purely by its direction toward a point, independent of its physical mechanism.
:::

Over the next two and a half years, Newton expanded *De motu* into Book I of the *Principia*, presenting the area law, the local curvature measure of central force, the conic-section theorems, apsidal perturbation theory, and the shell theorems for extended bodies.[@newton1726principia, bk. 1, sec. 2–3]

## Central forces sweep equal areas {#sec:areas}

Proposition 1 of Book I strips Kepler's second law of its magnetic cosmology and proves it as a pure theorem of geometry and inertia: any force directed continually toward a fixed centre S conserves planar motion and areal velocity.

::: forms Principia, Book I, Proposition 1
The areas that bodies revolving in orbits describe by radii drawn to an unmoving centre of forces lie in unmoving planes and are proportional to the times in which they are described.[@newton1726principia, bk. 1, prop. 1]
::: modern
Under any central force 𝐅(𝐫) = f(r) 𝐫̂ directed along the radius from a fixed origin S, the specific angular momentum 𝐡 = 𝐫 × 𝐯 is strictly conserved: d𝐡/dt = 𝐯 × 𝐯 + 𝐫 × (f(r)/m) 𝐫̂ = 0. Constancy of the direction of 𝐡 confines the orbit to the fixed plane 𝐫 · 𝐡 = 0; constancy of its magnitude h = |𝐫 × 𝐯| = r² θ̇ fixes the areal sweep rate dA/dt = ½ r² θ̇ = ½ h.
:::

Newton's own demonstration discretizes the continuous central pull into impulsive blows separated by equal time intervals Δt, anticipating symplectic kick–drift integrators (Interlude D) by three centuries.

::: proof Proposition 1 in modern form
Partition elapsed time into equal intervals Δt. Suppose that in the first interval the particle travels inertially along segment AB.

1. In the second interval, absent any force, Law I would carry the particle to c along AB produced, with Bc = AB. Triangles SAB and SBc share the apex S and have equal collinear bases AB = Bc, hence equal areas: Area(SAB) = Area(SBc).
2. At B, apply an instantaneous impulse directed toward S. Alone it would displace the body along BS; by Corollary I (parallelogram of motions), the actual displacement BC is the diagonal of the parallelogram built on Bc and the radial impulse, so cC is strictly parallel to SB.
3. Triangles SBc and SBC share the common base SB and have third vertices c and C on a line parallel to SB, hence identical altitudes over SB. Therefore Area(SBC) = Area(SBc) = Area(SAB).
4. Because c lies on AB produced and cC is parallel to SB, point C lies in the plane spanned by S, A, and B. Iterating the construction at C, D, E, … generates a sequence of coplanar triangles of identical area in equal times.
5. Refining Δt → 0 while letting the number of impulses grow without bound carries the polygonal path ABCDE… into a smooth trajectory and the discrete impulses into a continuous central force; by Lemma III, Corollary 4, the total swept area remains strictly proportional to elapsed time.
:::

::: figure prop1-polygon
{{svg:ch10.prop1_polygon}}
Newton's impulsive polygon constructed for inverse-square radial kicks at vertices B, C, D, and E. Absent the kick at B, inertia carries the body to c (dashed); the radial impulse shifts it along cC parallel to SB (green) to C. All five shaded triangles swept in equal time intervals have identical area to machine precision despite varying impulse magnitudes.
:::

Because step 3 depends solely on the parallelism cC ∥ SB and never on the impulse magnitude, the area law holds for *every* central force law—inverse-square, linear Hookean, or arbitrary power law—and its converse (Proposition 2) proves that equal areas in equal times force cC ∥ SB, hence a purely central force.[@newton1726principia, bk. 1, prop. 2] Proposition 3 extends the law to a centre S that is itself accelerated (such as the Earth orbiting the Sun): the Moon sweeps equal areas around the Earth if and only if the differential acceleration 𝐚_M − 𝐚_E points toward the Earth.[@newton1726principia, bk. 1, prop. 3]

Corollary 1 yields an immediate geometric speed law: if p is the perpendicular distance from S to the instantaneous tangent line at P, then Area(SPQ) = ½ p v Δt = ½ h Δt, giving p v = h everywhere along the orbit.[@newton1726principia, bk. 1, prop. 1, cor. 1] At the apsides (periapsis and apoapsis), the tangent is orthogonal to the radius vector, so p = r and v ∝ 1/r, recovering Kepler's apsidal speed rule ({{ref:ch:4}}).

::: sim
`worlds/book/CENTRAL_FORCES.scene` evolves four 1 kg bodies around one fixed centre under three different central potentials: −G M m/r (inverse square), (G M m/(2 r₀³)) r² (linear restoring force), and −G M m r₀^ε/((1 + ε) r^{1+ε}) with ε = 4/243 (Newton's perturbed power law 2 + 4/243), using Earth's G M = 3.986 004 418 × 10¹⁴ m³/s² and starting radius r₀ = 4 × 10⁸ m where all three forces match in magnitude. Three bodies launch tangentially at 773.24 m/s and the fourth at 972.97 m/s. Stepping the Lagrangian with fourth-order Runge–Kutta at h = 1000 s for 6.1 × 10⁶ s (`tools/book_figures/part1_gravity_runs.py`) confirms constant areal velocity across all laws: the linear-force orbit keeps ½ h = 1.546 479 × 10¹¹ m²/s to 1 part in 10¹³, and the remaining three conserve it within 1.3 parts in 10⁵ (the step truncation error at high-speed periapsis near 2300 m/s).
:::

## Orbits under inverse-square attraction: geometry, Binet's equation, and the Laplace–Runge–Lenz vector {#sec:ellipse}

Because the area law characterizes all central forces indiscriminately, identifying the force law requires reading the curvature of the trajectory. Newton accomplishes this geometrically in Book I, Propositions 6 and 11, after which analytical calculus reveals the full conic family and its hidden dynamical symmetry.

### Newton's geometric derivation (Propositions 6 and 11)

Let a body move from P to a nearby point Q in time Δt under a central force toward S. Draw the tangent PR at P, the chord QR parallel to SP (meeting the tangent at R), and the altitude QT perpendicular to SP ({{ref:fig:prop6-measure}}). Over the short interval Δt, QR measures the radial fall off the inertial tangent. By Lemma X (Chapter 9), QR = ½ f (Δt)² + O((Δt)³), where f is the centripetal acceleration at P. By the area law, h Δt = 2 Area(SPQ) = SP · QT + O((Δt)³). Eliminating Δt yields Newton's universal geometric force measure.

::: forms Principia, Book I, Proposition 6, Corollary 1
A body P revolves about the centre S on a curve that the straight line PR touches at P. From any other point Q of the curve, QR is drawn parallel to the distance SP and QT at right angles to it. The centripetal force is inversely as the solid SP² × QT²/QR, taken at the size it has in the last ratio, when the points P and Q come together.[@newton1726principia, bk. 1, prop. 6, cor. 1]
::: modern
The centripetal acceleration f toward S is

f = lim_{Q→P} 2 h² QR / (SP² · QT²),  {#eq:measure}

where h = 2 dA/dt is the conserved specific angular momentum.
:::

::: figure prop6-measure
{{svg:ch10.prop6_measure}}
Construction of Proposition 6 on an ellipse with centre of force at focus S and empty focus H. As the body advances from P to Q, QR (parallel to SP) is the radial fall from the tangent at P and QT is the altitude of triangle SPQ. Drawn at an eccentric separation of 27° for visual clarity; Proposition 6 takes the limiting ratio QR/QT² as Q → P.
:::

Proposition 11 evaluates lim_{Q→P} QT²/QR for an ellipse with S at one focus and finds that it equals the constant semi-latus rectum (or full latus rectum L = 2 b²/a) at every point P of the curve.

::: forms Principia, Book I, Proposition 11
A body revolves on an ellipse; the law of the centripetal force tending to a focus of the ellipse is required. The proof ends: the centripetal force is inversely as L × SP², L the principal latus rectum, that is, inversely in the doubled ratio of the distance SP.[@newton1726principia, bk. 1, prop. 11]
::: modern
With semi-axes a and b and principal latus rectum L = 2 b²/a (the focal chord perpendicular to the major axis), lim_{Q→P} QT²/QR = L identically on the ellipse, so equation {{num:eq:measure}} gives

f = 2 h² / (L · SP²) = h² a / (b² SP²) = h² / (p · SP²),  {#eq:focus-force}

where p = ½ L = b²/a is the semi-latus rectum.
:::

Newton's geometric proof calls on three classic theorems from Apollonius's *Conics*. Let C be the centre of the ellipse, CA = a and CB = b its semi-axes, PG the diameter through P, DK the conjugate diameter parallel to the tangent at P, E the intersection of SP with DK, and PF the perpendicular from P onto DK:

1. Focal-intercept identity EP = CA: drawing HI through the empty focus H parallel to the tangent meets SP at I; by the optical reflection property of the ellipse, angles HPI and HIP are equal, so PH = PI, and since C bisects SH while CE ∥ HI, E bisects SI, yielding EP = ½(SP + PI) = ½(SP + PH) = CA.
2. Apollonius's conjugate-diameter equation (*Conics* I.21): for any chord Qv parallel to DK meeting PG at v, (Pv · vG) / Qv² = PC² / CD².
3. Apollonius's area theorem (*Conics* VII.31; *Principia* Lemma XII): all parallelograms circumscribed on conjugate diameters share the same area, so CD · PF = CA · CB.

::: proof Proposition 11 in modern form
Extend the construction of {{ref:fig:prop6-measure}} by drawing Qx parallel to the tangent PR, meeting SP at x and the diameter PG at v. Then PxQR is a parallelogram, so QR = Px. Set L = 2 CB² / CA.

1. Triangles Pxv and PEC are similar (Qx ∥ DK), giving Px / Pv = PE / PC = CA / PC by property 1; thus (L · QR) / (L · Pv) = CA / PC.
2. Trivially, (L · Pv) / (Gv · Pv) = L / Gv.
3. By Apollonius's property 2, (Gv · Pv) / Qv² = PC² / CD².
4. Since xv / Px = CE / PE while Px = QR = O(s²) and Qx = O(s) as Q → P, the ratio xv / Qx → 0, hence lim_{Q→P} Qv² / Qx² = 1.
5. Right triangles QxT and PEF are similar (Qx ∥ EF), giving Qx² / QT² = PE² / PF² = CA² / PF² = CD² / CB² by property 3.
6. Multiplying the five ratios telescopically cancels Pv, Gv·Pv, Qv², Qx², PC, and CD²:

   lim_{Q→P} (L · QR) / QT² = lim_{Q→P} (CA · L · PC² · CD²) / (PC · Gv · CD² · CB²) = lim_{Q→P} (2 PC) / Gv.

7. As Q → P, v → P and Gv → GP = 2 PC, so lim_{Q→P} (L · QR) / QT² = 1, i.e., lim_{Q→P} QT² / QR = L at every point P.
8. Substituting into equation {{num:eq:measure}} yields f = 2 h² / (L · SP²) ∝ 1/SP².
:::

By the same geometric machinery, Propositions 12 and 13 establish the inverse-square law for hyperbolas and parabolas with S at a focus, while Proposition 10 shows that an ellipse centred at S (rather than focused at S) requires a linear Hookean force f ∝ r.[@newton1726principia, bk. 1, props. 10–13]

### Analytic solution: Binet's equation and the Laplace–Runge–Lenz vector

Proposition 11 solves the *direct* problem (given an ellipse, find the force). The *inverse* problem—proving that *every* trajectory of a particle under 𝐅 = −G M m 𝐫̂/r² from arbitrary initial conditions (𝐫₀, 𝐯₀) is a conic section—is solved completely in two complementary analytic ways: Binet's differential equation and the hidden Laplace–Runge–Lenz vector invariant.

In polar coordinates (r, θ) in the fixed orbital plane, 𝐫 = r 𝐞̂_r, 𝐯 = ṙ 𝐞̂_r + r θ̇ 𝐞̂_θ, and 𝐚 = (r̈ − r θ̇²) 𝐞̂_r + (r θ̈ + 2 ṙ θ̇) 𝐞̂_θ. For any central force per unit mass f(r) 𝐞̂_r, the azimuthal equation integrates immediately to the area law r² θ̇ = h = constant, while the radial equation reads r̈ − r θ̇² = f(r).

::: proof Binet's orbital equation and complete classification of Kepler orbits
Assume h ≠ 0 (non-rectilinear motion). Change the radial variable to the reciprocal radius u(θ) = 1/r and eliminate time via the operator d/dt = θ̇ d/dθ = h u² d/dθ.

1. First radial derivative:

   ṙ = d(1/u)/dt = −u⁻² (h u² du/dθ) = −h du/dθ.

2. Second radial derivative:

   r̈ = d(−h du/dθ)/dt = −h² u² d²u/dθ².

3. Substituting r̈ and r θ̇² = h² u³ into r̈ − r θ̇² = f(1/u) yields *Binet's equation*:

   d²u/dθ² + u = −f(1/u) / (h² u²).  {#eq:binet}

4. Inverse-square case. For f(r) = −G M / r² = −G M u², the nonlinear u² factors cancel identically, reducing equation {{num:eq:binet}} to the driven harmonic oscillator with constant forcing:

   d²u/dθ² + u = G M / h².

5. General solution. The general solution is the particular constant solution 1/p = G M / h² plus the general homogeneous solution (e/p) cos(θ − θ₀) with constants e ≥ 0 and θ₀:

   u(θ) = 1/r(θ) = (1/p) (1 + e cos(θ − θ₀)),   p = h² / (G M).

   This is the exact polar equation of a conic section of semi-latus rectum p, eccentricity e, and focus at the origin, oriented with periapsis along θ = θ₀: a circle (e = 0), ellipse (0 < e < 1), parabola (e = 1), or hyperbola (e > 1).

6. Energy and Kepler's third law. Evaluating specific energy ε = ½(ṙ² + r² θ̇²) − G M/r = ½ h²[(du/dθ)² + u²] − G M u along u = (1 + e cos(θ − θ₀))/p gives

   ε = ½ h² (1 + 2 e cos(θ − θ₀) + e²)/p² − G M (1 + e cos(θ − θ₀))/p = (G M)² (e² − 1) / (2 h²).

   Thus ε < 0 ⇔ e < 1 (bound ellipse), ε = 0 ⇔ e = 1 (parabola), and ε > 0 ⇔ e > 1 (hyperbola). For an ellipse, the semi-major axis a = ½(r_{min} + r_{max}) = p/(1 − e²) gives the *vis-viva* relation ε = −G M/(2 a), the semi-minor axis is b = a √(1 − e²) = √(a p), and dividing total ellipse area π a b by areal sweep rate ½ h yields Kepler's third law:

   T = 2π a b / h = 2π a √(a p) / √(G M p) = 2π √(a³ / (G M))  ⇒  T² = (4π² / (G M)) a³.
:::

There is an even deeper geometric reason why every bound inverse-square orbit closes identically without precession. Unlike a generic central force—which conserves only energy ε and angular momentum 𝐡—the pure 1/r² force conserves an extra vector constant of motion lying in the orbital plane and pointing permanently toward periapsis: the *Laplace–Runge–Lenz vector*,

𝐀 = 𝐯 × 𝐡 − G M 𝐫̂.  {#eq:lrl}

(Equivalently, in momentum units for a particle of mass m, 𝐀_p = 𝐩 × 𝐋 − G M m² 𝐫̂ = m² 𝐀.)

::: proof Constancy of the Laplace–Runge–Lenz vector and algebraic conic derivation
1. Differentiate 𝐀 along any trajectory of 𝐯̇ = −(G M / r²) 𝐫̂ with conserved 𝐡 = 𝐫 × 𝐯:

   d(𝐯 × 𝐡)/dt = 𝐯̇ × (𝐫 × 𝐯) = −(G M / r³) 𝐫 × (𝐫 × 𝐯).

2. Apply the vector triple product 𝐚 × (𝐛 × 𝐜) = (𝐚 · 𝐜) 𝐛 − (𝐚 · 𝐛) 𝐜:

   d(𝐯 × 𝐡)/dt = −(G M / r³) [(𝐫 · 𝐯) 𝐫 − r² 𝐯] = G M (𝐯/r − (𝐫 · 𝐯) 𝐫 / r³).

3. Since d𝐫̂/dt = d(𝐫/r)/dt = 𝐯/r − (𝐫 · 𝐯) 𝐫 / r³, the two terms cancel identically:

   d𝐀/dt = d(𝐯 × 𝐡)/dt − G M d𝐫̂/dt = 0.

4. Orbit equation without integration. Take the scalar product 𝐫 · 𝐀 and use 𝐫 · (𝐯 × 𝐡) = (𝐫 × 𝐯) · 𝐡 = h²:

   𝐫 · 𝐀 = r A cos(θ − θ₀) = h² − G M r,

   where θ − θ₀ is the angle from the constant vector 𝐀 to 𝐫. Solving algebraically for r yields

   r(θ) = (h² / (G M)) / (1 + (A / (G M)) cos(θ − θ₀)),

   identifying the eccentricity vector immediately as 𝐞 = 𝐀 / (G M) (magnitude e = |𝐀|/(G M), direction toward periapsis!).

5. Magnitude identity. Squaring 𝐀 = 𝐯 × 𝐡 − G M 𝐫̂ and noting 𝐯 ⊥ 𝐡 gives

   |𝐀|² = v² h² − 2 G M 𝐫̂ · (𝐯 × 𝐡) + (G M)² = h² (v² − 2 G M/r) + (G M)² = 2 ε h² + (G M)²,

   recovering e = √(1 + 2 ε h² / (G M)²) by pure vector algebra.
:::

In 1846 William Rowan Hamilton discovered a startling geometric twin of the Laplace–Runge–Lenz vector: plot the tip of the velocity vector 𝐯(t) of *any* Keplerian orbit in velocity space (the *hodograph*), and regardless of how elongated the spatial ellipse may be, its velocity traces an exact circle.

::: proof Hamilton's circular velocity hodograph from the LRL vector
Take the cross product of the conserved specific angular momentum 𝐡 = h 𝐞̂_z with the conserved Laplace–Runge–Lenz vector 𝐀 = 𝐯 × 𝐡 − G M 𝐫̂ (where 𝐡 ⊥ 𝐯 and 𝐡 ⊥ 𝐫̂):

𝐡 × 𝐀 = 𝐡 × (𝐯 × 𝐡) − G M (𝐡 × 𝐫̂).

By the vector triple product with 𝐡 · 𝐯 = 0, 𝐡 × (𝐯 × 𝐡) = h² 𝐯. Meanwhile 𝐡 × 𝐫̂ = h (𝐞̂_z × 𝐫̂) = h 𝛉̂, where 𝛉̂ = (−sin θ, cos θ, 0) is the unit azimuthal vector. Dividing through by h² solves explicitly for the orbital velocity 𝐯(θ):

𝐯(θ) = (1 / h²) (𝐡 × 𝐀) + (G M / h) 𝛉̂.  {#eq:hodograph}

Choose axes so 𝐀 points along +𝐞̂_x (toward periapsis, magnitude A = e G M); then (1/h²)(𝐡 × 𝐀) = (e G M / h) 𝐞̂_y is a fixed constant offset! Resolving {{num:eq:hodograph}} into components yields

v_x(θ) = −(G M / h) sin θ,   v_y(θ) = (G M / h) (e + cos θ),

which obeys v_x² + (v_y − e G M / h)² = (G M / h)² identically—an exact circle of radius G M / h centred at (0, e G M / h) in velocity space ({{ref:fig:kepler-hodograph}}). Notice immediately that the origin (0, 0) lies inside the circle for bound ellipses (e < 1), on the circle for parabolas (e = 1, where v → 0 at infinity), and outside it for hyperbolas (e > 1).
:::

::: figure kepler-hodograph
{{svg:ch10.kepler_hodograph}}
Hamilton's circular velocity hodograph (v_x, v_y) in units of G M / h for Keplerian orbits of eccentricity e = 0.0 (dashed), e = 0.4 (blue), and e = 0.7 (red). Every bound ellipse traces a unit circle whose centre is displaced vertically by the Laplace–Runge–Lenz eccentricity (0, e) (green dots).
:::

::: example kepler-elements Determining orbital elements from state vectors
Launch a test body at distance r₀ = 4.000 × 10⁸ m from Earth's centre (G M = 3.986 004 418 × 10¹⁴ m³/s²) with tangential velocity v₀ = 773.24 m/s perpendicular to 𝐫₀ = r₀ 𝐞̂_x (so 𝐯₀ = v₀ 𝐞̂_y).

1. Specific angular momentum: 𝐡 = 𝐫₀ × 𝐯₀ = r₀ v₀ 𝐞̂_z = 3.092 96 × 10¹¹ m²/s 𝐞̂_z.
2. Semi-latus rectum: p = h² / (G M) = (3.092 96 × 10¹¹)² / (3.986 004 418 × 10¹⁴) = 2.400 00 × 10⁸ m.
3. Laplace–Runge–Lenz eccentricity vector: 𝐞 = (𝐯₀ × 𝐡)/(G M) − 𝐫̂₀ = (v₀ h / (G M) − 1) 𝐞̂_x = (0.600 00 − 1) 𝐞̂_x = −0.400 00 𝐞̂_x. Thus e = 0.400 00 and periapsis lies along −𝐞̂_x (opposite the launch point, which is apoapsis!).
4. Semi-major axis, periapsis, and period: a = p / (1 − e²) = 2.400 00 × 10⁸ / 0.84 = 2.857 14 × 10⁸ m; r_{min} = a(1 − e) = 1.714 29 × 10⁸ m; T = 2π √(a³/(G M)) = 1 519 879 s = 17.591 days.

Compare this with a linear central force f(r) = −(G M / r₀³) r of identical magnitude at r₀: its angular frequency is ω₀ = √(G M / r₀³) = 2.495 62 × 10⁻⁶ rad/s, period T = 2π/ω₀ = 2 517 683 s = 29.140 days, and independent harmonic oscillations along x and y produce a centred ellipse with semi-axes r₀ = 4.000 × 10⁸ m and v₀/ω₀ = 3.098 39 × 10⁸ m, reaching closest approach after a quarter period ({{ref:fig:central-orbits}}).
:::

::: figure central-orbits
{{svg:ch10.central_orbits}}
Two bodies launched from r₀ = 4 × 10⁸ m at tangential speed 773.24 m/s under equal initial radial acceleration: inverse-square attraction (left) produces an ellipse of eccentricity 0.4 with the centre of force at a focus (periapsis 1.7143 × 10⁸ m at T/2, period 17.59 d); linear Hookean attraction (right) produces an ellipse centred on the origin (closest approach 3.0984 × 10⁸ m at T/4, period 29.14 d). Shaded sectors mark equal twelfths of each period.
:::

### Apsidal precession and Newton's Proposition 45

What happens when a central force departs slightly from 1/r²? Then the Laplace–Runge–Lenz vector is no longer strictly conserved, and the periapsis rotates from revolution to revolution. In Book I, Section IX, Proposition 45, Newton computed the exact apsidal advance for nearly circular orbits under a general power law f(r) = −k r^{n−3}.[@newton1726principia, bk. 1, prop. 45] Binet's equation yields Newton's theorem in five lines.

::: proof Newton's Proposition 45 (apsidal angle of nearly circular orbits)
Let f(r) be any smooth attractive central force, and consider a circular orbit at radius r₀ = 1/u₀ where centripetal balance requires −f(r₀) = h² u₀³. Perturb the reciprocal radius by u(θ) = u₀ + δu(θ) with |δu| ≪ u₀, and define g(u) = −f(1/u)/(h² u²), so that g(u₀) = u₀.

1. Linearizing Binet's equation {{num:eq:binet}} around u₀ gives

   d²(δu)/dθ² + (1 − g′(u₀)) δu = 0.

2. Evaluating g′(u₀) by differentiating g(u) = −f(r) r² / h² with respect to r and multiplying by dr/du = −r² gives

   g′(u₀) = −(r₀²/h²)(−f′(r₀) r₀² − 2 r₀ f(r₀)) = −(1/(h² u₀³))(−r₀ f′(r₀) − 2 f(r₀)) = −(r₀ f′(r₀)/f(r₀) + 2).

3. Substituting into the linearized Binet equation gives the exact radial oscillation frequency in angle:

   d²(δu)/dθ² + β² δu = 0,   β² = 3 + r₀ f′(r₀) / f(r₀).  {#eq:apsidal-beta}

4. Stability and apsidal angle. Circular orbits are linearly stable if and only if β² > 0 (i.e., the force falls off more slowly than 1/r³). For a power law f(r) = −k r^{n−3}, r₀ f′(r₀)/f(r₀) = n − 3, so β² = n exactly. Between successive extrema of u(θ) (apoapsis to periapsis), β Δθ = π, so the apsidal angle is

   Δθ_{apse} = π / √n = 180° / √n.

   Over a full radial period (periapsis to periapsis), the azimuth sweeps 360°/√n: for n = 1 (inverse square), 360° (zero precession); for n = 4 (Hookean spring), 180° (two periapses per turn on a centred ellipse); for n < 1 (force falling faster than 1/r²), forward advance of the apsides; for n > 1 (slower than 1/r²), retrograde precession.
:::

Newton turned Proposition 45 into an extraordinarily sensitive inverse-square null test. The Moon's apsides advance by roughly 3° per sidereal revolution—corresponding to a tiny exponent shift n = 1 − 4/243, or force law r^{−(2 + 4/243)}—which Newton traced in Book III to solar tidal perturbations rather than a departure of terrestrial gravity from 1/r².[@newton1726principia, bk. 1, prop. 45, cor. 1; @newton1726principia, bk. 3, prop. 3] Planetary aphelia, by contrast, appeared virtually stationary over centuries, bounding any universal deviation ε from the inverse-square exponent 2 + ε to far below 10⁻⁴.[@newton1726principia, bk. 3, prop. 2] In 1873 Joseph Bertrand proved an even stronger global theorem: among all smooth attractive central force laws f(r), *only* the inverse-square law f ∝ −r⁻² and the linear Hookean spring f ∝ −r close every bounded orbit at arbitrary eccentricity.

::: proof Bertrand's theorem: uniqueness of Kepler and harmonic-oscillator closed orbits
Suppose every bounded orbit in a central attractive force f(r) < 0 closes on itself.
1. *Power-law restriction from the circular limit.* By Proposition 45 ({{num:eq:apsidal-beta}}), small radial oscillations around any circular radius r₀ satisfy d²(δu)/dθ² + β(r₀)² δu = 0 with β(r₀)² = 3 + r₀ f'(r₀) / f(r₀). For every near-circular orbit to close, β(r₀) must be a rational number p/q at every radius r₀. Because β(r₀) is continuous in r₀ and the rationals are totally disconnected, β(r₀) must be a constant β > 0 independent of r₀. Integrating r f'(r) / f(r) = β² − 3 immediately restricts the force to an exact power law

   f(r) = −k r^{β² − 3}   (with α = β² − 3 > −3).

2. *Nonlinear third-order perturbation of Binet's equation.* Write u = u₀ (1 + y) with |y| ≪ 1 and dimensionless Binet equation y'' + y = (1 + y)^{1 − β²} − 1 (since g(u) = u₀ (u / u₀)^{1 − β²}). Expand (1 + y)^s (where s = 1 − β²) through third order in y:

   y'' + β² y = c₂ y² + c₃ y³,   c₂ = ½ s (s − 1),   c₃ = (1 / 6) s (s − 1)(s − 2).

   Look for a strictly periodic finite-amplitude orbit of angular frequency ω = β + ε² ω₂ + O(ε³) using the Poincaré–Lindstedt expansion y(θ) = ε cos(ω θ) + ε² y₂(θ) + ε³ y₃(θ) + O(ε⁴):
   - At O(ε²): y₂'' + β² y₂ = c₂ cos²(ω θ) = ½ c₂ [1 + cos(2 ω θ)]. Solving with ω ≈ β gives

     y₂(θ) = (c₂ / (2 β²)) − (c₂ / (6 β²)) cos(2 ω θ).

   - At O(ε³): the forcing term is 2 c₂ cos(ω θ) y₂(θ) + c₃ cos³(ω θ) + 2 β ω₂ cos(ω θ). Use cos(ω θ) cos(2 ω θ) = ½ [cos(ω θ) + cos(3 ω θ)] and cos³(ω θ) = ¾ cos(ω θ) + ¼ cos(3 ω θ) to collect the resonant coefficient of cos(ω θ), which must vanish to avoid unbounded secular growth θ sin(ω θ):

     2 β ω₂ + c₂ [c₂ / β² − c₂ / (6 β²)] + ¾ c₃ = 0   ⟹   2 β ω₂ = −[(5 / 6) c₂² / β² + ¾ c₃].

3. *Eliminating the amplitude-dependent frequency shift.* For orbits of arbitrary finite amplitude ε to keep the *exact* same rational period (closing without precessing as ε varies), ω₂ must vanish identically: 10 c₂² + 9 β² c₃ = 0. Substitute c₂ = ½ (1 − β²)(−β²) = ½ β² (β² − 1) and c₃ = (1/6)(1 − β²)(−β²)(−1 − β²) = −(1/6) β² (β² − 1)(β² + 1):

   10 · ¼ β⁴ (β² − 1)² − 9 β² · (1/6) β² (β² − 1)(β² + 1) = ½ β⁴ (β² − 1) [5 (β² − 1) − 3 (β² + 1)] = β⁴ (β² − 1)(β² − 4) = 0.

   Because β > 0, the sole real roots are β² = 1 (α = −2, Newton's inverse-square law f = −k/r²) and β² = 4 (α = +1, Hooke's linear law f = −k r). Every other central power law precesses as soon as eccentricity is nonzero!
:::

::: figure bertrand-apsidal
{{svg:ch10.bertrand_apsidal_angle}}
Newton's apsidal angle Δθ = 180° / √(3 + α) plotted against force exponent α in f(r) = −k r^α (blue). Although every rational value of √(3 + α) closes infinitesimally near a circle, Bertrand's third-order resonance condition β⁴(β² − 1)(β² − 4) = 0 eliminates every law except α = −2 (Kepler, Δθ = 180°) and α = +1 (Hooke, Δθ = 90°), marked in red.
:::

::: forms Proposition 45 for the power 2 4/243
The force as D^{2 4/243} inversely, D the distance; the apsidal angle from Proposition 45 with n − 3 = −(2 + 4/243).
::: modern
n = 1 − 4/243 = 239/243,

√n = 0.991 738,

180°/√n = 181.500°,

giving 363.000° from periapsis to periapsis: a forward apsidal advance of 3.000° per revolution in the circular limit.
:::

::: figure apse-rosette
{{svg:ch10.apse_rosette}}
Four revolutions from identical launch conditions under the pure inverse-square law (left) and under Newton's perturbed law 1/r^{2 + 4/243} (right). Pink segments join the centre to successive periapses: stationary to within 2 × 10⁻⁶ degree per revolution under 1/r², advancing 3.134° per turn at eccentricity e = 0.4 under the perturbed exponent.
:::

::: sim
In `worlds/book/CENTRAL_FORCES.scene`, `tools/book_figures/part1_gravity_runs.py` locates each periapsis by parabolic interpolation over three samples. Under 1/r², successive periapses occur at 1.714 286 × 10⁸ m every 1 519 879 s with apsidal drift below 2 × 10⁻⁶ degree per orbit, matching the analytical formulas to seven digits. Under the linear force, closest approaches alternate at 90° and 270° every 1 258 842 s (half-period). Under 1/r^{2 + 4/243}, the apsides advance 3.134° per turn at e = 0.4 (exhibiting the O(e²) finite-eccentricity correction to Proposition 45) and 3.002° per turn for the nearly circular fourth orbit against the circular limit 3.000°. Total energy (−1.089 × 10⁶ J) is conserved to 1.1 × 10⁻⁴ J.
:::

## The Moon test, universal gravitation, and tidal perturbations {#sec:moon}

Book III (*De mundi systemate*) grounds Book I's mathematics in astronomical phenomena: the satellites of Jupiter and Saturn, the planets orbiting the Sun, and the Moon orbiting the Earth all obey Kepler's area and harmonic laws, establishing central inverse-square attractions toward each parent body.[@newton1726principia, bk. 3, phen. 1–6 and props. 1–3] Proposition 4 executes the decisive quantitative link between heavens and Earth.

::: forms Principia, Book III, Proposition 4, in summary
The Moon gravitates toward the Earth, and by the force of gravity is continually drawn off from a straight-line motion and kept in its orbit. Its mean distance from the Earth in the syzygies is 59 semidiameters of the Earth by Ptolemy and most astronomers, 60 by Vendelin and Huygens, 60⅓ by Copernicus, 60⅖ by Street, and 56½ by Tycho, which corrected for Tycho's refraction becomes about 60½. Take 60 semidiameters, the period with respect to the fixed stars 27 d 7 h 43 min, and the circumference of the Earth 123 249 600 Paris feet, "as the French have found by mensuration". The Moon, deprived of all its motion and let fall with the whole force that holds it in its orbit, would fall in one minute 15 1/12 Paris feet, the force being the one by which, by the corollary of Proposition 3, it is kept in its orbit. That force, increased in the inverse doubled ratio of the distance, is 60 × 60 times greater at the surface of the Earth; so a body there should fall in one second 15 1/12 feet, or more accurately 15 feet 1 inch 1 4/9 lines. Bodies do fall so: Huygens's pendulum that beats seconds at Paris is 3 Paris feet 8½ lines, and the space fallen in a second is to half that length as the square of the circumference of a circle to the square of its diameter, 15 feet 1 inch 1 7/9 lines. The force that holds the Moon is "that very same force which we commonly call gravity".[@newton1726principia, bk. 3, prop. 4]
::: modern
On a circular orbit of radius r and sidereal period T, the radial deflection off the tangent in time t ≪ T is the versed sine r(1 − cos(2π t/T)):

s = 2π² r t² / T² = ½ (v²/r) t²,  {#eq:versed-sine}

where v = 2π r/T. Scaling acceleration by (60 R / R)² = 3600 cancels scaling time from 1 minute (60 s) to 1 second ((1/60)² = 1/3600), so the Moon's fall in one minute should equal a stone's fall at the Earth's surface in one second.
:::

::: proof The Moon's fall in one minute from Newton's data
1. Picard's terrestrial radius: R = 123 249 600 / (2π) = 19 615 783 Paris feet (Newton prints 19 615 800 in Proposition 19).
2. Lunar orbital radius: r = 60 R = 1 176 947 000 Paris feet.
3. Sidereal period: T = 27 × 1440 + 7 × 60 + 43 = 39 343 minutes.
4. Orbital angle per minute: Δθ = 2π / 39 343 = 1.597 03 × 10⁻⁴ rad.
5. Unperturbed versed sine by equation {{num:eq:versed-sine}}: ½ r (Δθ)² = 15.0090 Paris feet.
6. Solar tidal adjustment: in Book III, Proposition 3, Corollary, Newton estimated that solar gravity reduces the Moon's mean inward acceleration toward Earth by 1 part in 178 29/40, multiplying the observed deflection by 178.725 / 177.725 = 1.005 63 to recover the pure terrestrial pull: 15.0090 × 1.005 63 = 15.0934 Paris feet = 15 feet 1 inch 1 4/9 lines—matching Newton's printed value to the last fraction of a line.[@newton1726principia, bk. 3, prop. 3, cor.]
:::

Beside this stands Huygens's Paris seconds pendulum of 440½ lines ({{ref:ch:8}}), yielding a 1-second fall of ½ π² × 440.5 = 2173.78 lines = 15 feet 1 inch 1 7/9 lines—agreeing with Newton's 2173.45 lines to 1 part in 6500. As Richard Westfall demonstrated, that six-digit concurrence exceeds the true experimental precision of 1687: because the extrapolated surface fall scales as r³ (one power from r in s = 2π² r t²/T² and two from the inverse-square scaling factor (r/R)²), shifting the lunar distance from 60 R to 60.5 R alters the predicted fall by 2.5%, while seventeenth-century distance estimates spanned over 20%.[@westfall1973fudge, 754–755] Newton himself added at the end of Proposition 4 that accounting for Earth–Moon barycentric motion raises the mean separation to roughly 60.5 R. What establishes the identification beyond doubt is not the spurious fourth decimal place, but robust agreement well within the observational error band once the two physical corrections—finite Earth–Moon mass ratio and solar tides—are handled properly.

### Universal gravitation and the two-body reduction

Propositions 5, 6, and 7 extend terrestrial gravity into a universal pairwise law across all matter: by Newton's pendulum test (Chapter 9), weight is proportional to the attracted body's mass m₁; by Law III, the force of body 1 on body 2 equals and opposes the force of body 2 on body 1, forcing strict symmetry in m₁ and m₂.[@newton1726principia, bk. 3, props. 5–7]

::: forms Principia, Book III, Proposition 7
Gravitation happens in bodies universally, and is proportional to the quantity of matter in the individual bodies.[@newton1726principia, bk. 3, prop. 7]
::: modern
Every pair of point masses m₁ and m₂ separated by displacement 𝐫 = 𝐫₂ − 𝐫₁ (distance r = |𝐫|) exerts equal and opposite central attractive forces of magnitude

F = G m₁ m₂ / r²,   𝐅₁₂ = −G m₁ m₂ 𝐫̂ / r²,  {#eq:newton-law}

where G = 6.674 30(15) × 10⁻¹¹ m³/(kg s²) is the universal gravitational constant. Orbital kinematics alone can measure only the gravitational parameter G M of a central body; separating G from planetary mass M required a laboratory attraction measurement between known terrestrial masses (Cavendish, 1798; {{ref:sec:cavendish}}).
:::

Because both bodies accelerate around their common centre of mass 𝐑 = (m₁ 𝐫₁ + m₂ 𝐫₂)/(m₁ + m₂), subtracting 𝐫̈₁ = (G m₂/r²) 𝐫̂ from 𝐫̈₂ = −(G m₁/r²) 𝐫̂ gives the exact relative equation of motion

𝐫̈ = −G (m₁ + m₂) 𝐫̂ / r²  ⇔  μ 𝐫̈ = −G m₁ m₂ 𝐫̂ / r²,   μ = m₁ m₂ / (m₁ + m₂),

replacing M by M + m in Kepler's third law: T² = 4π² a³ / (G (M + m)) (Book I, Propositions 59–60).[@newton1726principia, bk. 1, props. 59–60] For the Earth–Moon pair, m/M = 1/81.30 boosts the relative acceleration by 1 + m/M = 1.012 30 (1.23%), explaining why Newton's 60 R estimate shifts to 60.4 R.

### The gravitational tidal tensor and the three-body solar perturbation

To understand precisely how the Sun perturbs the Earth–Moon orbit—and why Newton's 1/179 estimate in Proposition 3 differed by a factor of two from the exact mean radial perturbation—introduce the gravitational potential Φ(𝐫) such that 𝐠(𝐫) = −∇Φ(𝐫). Consider two nearby bodies (such as the Earth at 𝐫_E and the Moon at 𝐫_M = 𝐫_E + 𝐫 with r = |𝐫| ≪ D = |𝐫_E − 𝐫_S|) falling freely in the external potential Φ_{ext}(𝐫) of a distant third mass M_S. Their relative acceleration due to M_S is the differential field Δ𝐠 = 𝐠_{ext}(𝐫_E + 𝐫) − 𝐠_{ext}(𝐫_E). Expanding to first order in 𝐫 defines the symmetric *gravitational tidal tensor* T_{ij}:

Δa_i = g_i(𝐫_E + 𝐫) − g_i(𝐫_E) = T_{ij}(𝐫_E) x_j + O(r²),   T_{ij} = ∂g_i/∂x_j = −∂_i ∂_j Φ_{ext}(𝐫_E).  {#eq:tidal-tensor}

::: proof Point-mass tidal tensor and orbit-averaged solar perturbation of the Moon
Let a perturbing point mass M_S lie at displacement 𝐃 = D 𝐧̂ from the Earth, so Φ_{ext}(𝐫) = −G M_S / |𝐫 − 𝐫_S|.

1. Differentiating Φ_{ext} twice gives g_i = −G M_S (x_i − x_{S,i}) / |𝐫 − 𝐫_S|³ and hence, at 𝐫 = 𝐫_E (where 𝐫_E − 𝐫_S = −D 𝐧̂):

   T_{ij} = (G M_S / D³) (3 n_i n_j − δ_{ij}).

2. Symmetry and tracelessness. Evidently T_{ij} = T_{ji}, and summing the diagonal entries gives Tr(T) = (G M_S / D³)(3 |𝐧̂|² − 3) = 0, reflecting Laplace's equation ∇²Φ_{ext} = −Tr(T) = 0 in vacuum outside M_S. In principal axes aligned with 𝐧̂, T = diag(+2, −1, −1) (G M_S / D³): tides stretch along the Earth–Sun axis (syzygy) and compress with half the strength along the two transverse axes (quadrature).

3. Radial tidal acceleration on the Moon. Let ψ be the angle between the Earth–Moon vector 𝐫 = r 𝐮̂ and the Earth–Sun unit vector 𝐧̂, so 𝐮̂ · 𝐧̂ = cos ψ. Projecting Δ𝐚 = T 𝐫 along the outward radial unit vector 𝐮̂ gives

   Δa_r = 𝐮̂ · (T 𝐫) = (G M_S r / D³) (3 cos²ψ − 1) = (G M_S r / D³) (½ + (3/2) cos 2ψ).

4. Orbit average. Over one synodic month (averaging cos 2ψ → 0 while assuming a coplanar circular orbit), the mean radial solar tidal acceleration is strictly *outward* (weakening Earth's pull!):

   ⟨Δa_r⟩ = +½ G M_S r / D³.

   Since the Earth's annual angular speed around the Sun satisfies ω_E² = G M_S / D³ and the Moon's monthly angular speed satisfies ω_M² ≈ G (M_E + m_M) / r³, the fractional reduction of Earth's mean gravitational pull on the Moon is simply half the squared period ratio:

   ⟨Δa_r⟩ / a_E = ½ (ω_E / ω_M)² = ½ (T_{sid,M} / T_{yr})² = ½ (27.3217 / 365.2564)² = 2.797 × 10⁻³ = 1 / 357.5.
:::

::: example solar-tide-moon Reconciling Newton's Moon test with the three-body ephemeris
Evaluate the two competing lunar corrections directly on modern ephemeris data (mean distance r = 384 400 km = 60.336 R_E, R_E = 6371.0088 km, T_{sid} = 27.3217 d = 2 360 595 s, G M_E = 3.986 004 × 10¹⁴ m³/s², m_M/M_E = 1/81.30).

1. Mean observed lunar deflection in 1 minute from equation {{num:eq:versed-sine}}: s_M = 2π² (3.844 × 10⁸)(60)² / (2 360 595)² = 4.902 m = 15.090 Paris feet (using 1 Paris foot = 0.324 839 m).
2. Unperturbed two-body Earth–Moon deflection in 1 minute: ½ [G (M_E + m_M) / r²] (60 s)² = 4.916 m = 15.134 Paris feet.
3. Ratio: 4.916 / 4.902 = 1.002 86, matching 1 + 1/357.5 = 1.002 80 from our exact orbit-averaged tidal tensor to 6 parts in 10⁵! Newton's 1/178.725 factor in Book III, Proposition 3, Corollary arose because he equated the mean solar outward force to the full quadrature value G M_S r / D³ = (ω_E/ω_M)² a_E rather than its orbital average ½ (ω_E/ω_M)² a_E—an overestimate by exactly a factor of two, which accidentally helped offset his rounded distance 60 R_E against the true 60.34 R_E ({{ref:fig:moon-month}}).
:::

::: figure moon-month
{{svg:ch10.moon_month}}
Lunar orbital radius in Earth radii (top) and 1-minute inward deflection toward Earth in Paris feet (bottom) over one sidereal month starting 7 January 1610. The orbital distance oscillates between 56.96 and 63.56 Earth radii while the 1-minute fall tracks the inverse square between 16.88 and 13.67 Paris feet; its monthly average (15.113 Paris feet, blue dotted) lies within 0.13% of both Newton's 15 1/12 feet (pink) and Huygens's Paris seconds-pendulum 1-second fall (15.096 feet, green).
:::

::: sim
`worlds/book/MOON_TEST.scene` and `worlds/book/MOON_MONTH.scene` initialize the Sun, Earth, and Moon from JPL DE441 ephemerides on 7 January 1610 (plus a 0.1 kg apple released at rest at mean radius 6371.0088 km on the anti-solar side in `MOON_TEST`) under full pairwise inverse-square gravitation, stepped by fourth-order Runge–Kutta (`tools/book_figures/part1_gravity_runs.py`). In `MOON_TEST` (h = 0.05 s for 60 s), the apple falls 4.910 11 m (15.115 Paris feet) in 1 s while the Moon (at 362 998 km = 56.977 R_E) falls 1.523 44 mm—a fall ratio of 3223.0 against distance-squared ratio 3246.3, accounted for jointly by Earth's recoil factor 1 + m/M = 1.012 30 and the instantaneous solar tide (0.51% outward at 145° elongation), which predict 3223.2. In `MOON_MONTH` (h = 600 s for 27.8 d; energy conserved to 1.6 × 10⁻¹⁴), the sidereal return takes 27.3141 d with mean radius 60.40 R_E and mean 1-minute fall 4.9092 m (15.113 Paris feet) against the two-body Earth–Moon prediction 15.155 Paris feet—a solar tidal ratio of 1.002 82 (1/355), confirming our analytic 1/357.5 formula.
:::

## Potential theory of spheres: Shell theorems, Poisson's equation, and quadrupole precession {#sec:spheres}

Replacing the Earth by a point mass at its centre requires proving that the vector sum of inverse-square pulls from all volume elements of a spherical shell cancels identically inside and reproduces a central point mass outside. Newton proved both theorems geometrically in Book I, Section XII; modern potential theory proves them simultaneously via exact ring quadrature and Gauss's divergence theorem.

### Newton's geometric proofs (Propositions 70 and 71)

::: forms Principia, Book I, Proposition 70
If equal centripetal forces tend to each point of a spherical surface, decreasing in the doubled ratio of the distances from the points, a corpuscle placed within the surface is not attracted by those forces in any direction.[@newton1726principia, bk. 1, prop. 70]
::: modern
A uniform spherical shell of surface mass density σ exerts zero net gravitational field everywhere inside its cavity under an inverse-square force law.
:::

::: figure prop70-cones
{{svg:ch10.prop70_cones}}
Newton's double-cone proof of Proposition 70. Any narrow double cone with apex at an interior point P intercepts surface patches HI and KL at distances PH and PK. Equal chord inclination angles make the areas proportional to PH² and PK², cancelling the 1/r² force law identically.
:::

::: proof Proposition 70 in modern form
Choose any interior point P and draw a narrow double cone of infinitesimal solid angle dΩ with apex at P along an arbitrary chord through P, intercepting surface patches dA₁ (around H) and dA₂ (around K).

1. Because every chord of a sphere intersects the spherical surface at equal angles α at both endpoints, the intercepted areas are dA₁ = PH² dΩ / cos α and dA₂ = PK² dΩ / cos α.
2. The masses of the two patches are dm₁ = σ dA₁ and dm₂ = σ dA₂, exerting opposite gravitational accelerations along the chord of magnitudes

   dg₁ = G σ dA₁ / PH² = G σ dΩ / cos α,   dg₂ = G σ dA₂ / PK² = G σ dΩ / cos α.

3. The two contributions cancel identically in pairs: dg₁ − dg₂ = 0. Integrating over all solid angles covering the sphere yields 𝐠(P) = 0 everywhere inside the shell.
:::

Cancellation hinges critically on the inverse-square exponent: for a force ∝ 1/r^p with p ≠ 2, dg₁/dg₂ = (PK/PH)^{p−2} ≠ 1 whenever P is off-centre, pulling interior particles toward the nearer wall (p > 2) or the centre (p < 2).

::: forms Principia, Book I, Proposition 71
With the same supposed, a corpuscle placed outside the spherical surface is attracted toward the centre of the sphere with a force inversely as the square of its distance from that centre.[@newton1726principia, bk. 1, prop. 71]
::: modern
A uniform spherical shell of mass M = 4π R² σ and radius R attracts any exterior point mass m at distance D > R from its centre S with the force G M m / D² toward S—identical to a point mass M placed at S.
:::

::: proof Proposition 71 by spherical inversion cones
Let S be the shell's centre, P an exterior point at SP = D > R, and P′ its spherical inverse point on the segment SP at SP′ = R²/D < R. Let Q be any point on the shell ({{ref:fig:prop71-inverse-point}}).

1. Triangles SP′Q and SQP share the angle at S and satisfy SP′/SQ = (R²/D)/R = R/D = SQ/SP. Hence they are similar: ∠SQP′ = ∠SPQ and QP′/QP = R/D for every point Q on the sphere.
2. A narrow cone of solid angle dω with apex at the interior point P′ passing through Q intercepts surface area dA = QP′² dω / cos(∠SQP′) on the shell.
3. By axial symmetry about SP, transverse components cancel and only the projection along PS survives:

   dg_{PS} = (G σ dA / QP²) cos(∠SPQ) = G σ (QP′² / QP²) dω = G σ (R² / D²) dω,

   since cos(∠SPQ) = cos(∠SQP′) cancels identically.
4. Every ray from the interior point P′ intersects the shell once, so integrating dω over all directions around P′ gives the full solid angle 4π:

   g(D) = G σ (R²/D²) (4π) = G (4π R² σ) / D² = G M / D².
:::

::: figure prop71-inverse-point
{{svg:ch10.prop71_inverse_point}}
Inverse-point construction of Proposition 71 for a unit-radius shell and exterior point P at D = 1.8 from centre S, with inverse point P′ at 1/1.8. For every point Q on the shell, similar triangles SP′Q and SQP equalize the green angles and fix QP′/QP = 1/1.8.
:::

### Exact ring integration, Gauss's law, Poisson's equation, and uniqueness

Analytical potential theory derives both shell theorems simultaneously from one elementary scalar integral, and reveals them as instances of a general field equation—Poisson's equation—governing arbitrary mass distributions ρ(𝐫).

::: proof Exact potential of a spherical shell, Gauss's law, Poisson's equation, and uniqueness
1. Direct spherical-ring integration of the shell potential. Consider a uniform thin spherical shell of radius R, total mass M, and surface density σ = M/(4π R²), and let P lie at distance D > 0 from the centre S. Slice the shell into azimuthal rings at polar angle θ ∈ [0, π] from the axis SP; each ring has area dA = 2π R² sin θ dθ, mass dM = ½ M sin θ dθ, and uniform distance s from P given by the law of cosines:

   s² = R² + D² − 2 R D cos θ  ⇒  s ds = R D sin θ dθ.

   Hence dM = (M / (2 R D)) s ds, and the gravitational potential Φ(D) = −∫ (G / s) dM becomes a trivial constant integral between s_{min} = |D − R| and s_{max} = D + R:

   Φ(D) = −(G M / (2 R D)) ∫_{|D − R|}^{D + R} ds = −(G M / (2 R D)) [(D + R) − |D − R|].

   Evaluating both branches immediately proves both shell theorems at once:
   - Exterior (D > R): (D + R) − (D − R) = 2 R, so Φ(D) = −G M / D and 𝐠(D) = −(dΦ/dD) 𝐞̂_r = −(G M / D²) 𝐞̂_r.
   - Interior (D < R): (D + R) − (R − D) = 2 D, so Φ(D) = −G M / R = constant and 𝐠(D) = −∇Φ = 0 identically!

2. Gauss's law and Poisson's equation. For a single point mass m at 𝐫′, the outward flux of 𝐠(𝐫) = −G m (𝐫 − 𝐫′)/|𝐫 − 𝐫′|³ across any smooth closed surface ∂V bounding a region V is −G m ∮_{∂V} dΩ = −4π G m if 𝐫′ ∈ V and 0 if 𝐫′ ∉ V (by Gauss's solid-angle theorem). Superposing over any continuous mass density ρ(𝐫′) gives *Gauss's law for gravity*:

   ∮_{∂V} 𝐠 · d𝐒 = −4π G M_{enc} = −4π G ∫_V ρ dV.  {#eq:gauss-gravity}

   Applying the divergence theorem ∫_V (∇ · 𝐠) dV = ∮_{∂V} 𝐠 · d𝐒 over every smooth volume V yields the differential field equation ∇ · 𝐠 = −4π G ρ, and substituting 𝐠 = −∇Φ produces *Poisson's equation*:

   ∇²Φ = 4π G ρ,  {#eq:poisson}

   which reduces in matter-free space to *Laplace's equation* ∇²Φ = 0. For any spherically symmetric mass distribution ρ(r), symmetry forces 𝐠(𝐫) = g_r(r) 𝐞̂_r; applying {{num:eq:gauss-gravity}} to a concentric sphere of radius r immediately yields 4π r² g_r(r) = −4π G M_{enc}(r), hence g_r(r) = −G M_{enc}(r)/r²—recovering Propositions 70, 71, 74, and 76 in one line!

3. Uniqueness of the exterior Newtonian potential. Suppose Φ₁ and Φ₂ both solve Poisson's equation ∇²Φ = 4π G ρ on ℝ³ with identical bounded-support source ρ and decay Φ_k(𝐫) = O(r⁻¹), |∇Φ_k(𝐫)| = O(r⁻²) as r → ∞. Their difference w = Φ₁ − Φ₂ is harmonic everywhere (∇²w = 0). Applying the divergence theorem to the vector field w ∇w on the ball B_R of radius R gives Green's first identity:

   ∫_{B_R} |∇w|² dV = ∮_{∂B_R} w (∇w · 𝐧̂) dS − ∫_{B_R} w (∇²w) dV = ∮_{∂B_R} w (∂w/∂r) dS.

   Since |w ∂w/∂r| = O(R⁻³) while Area(∂B_R) = 4π R², the boundary integral decays as O(R⁻¹) → 0 as R → ∞. Therefore ∫_{ℝ³} |∇w|² dV = 0, forcing ∇w ≡ 0 everywhere; with w → 0 at infinity, w ≡ 0 identically, so Φ₁ = Φ₂.
:::

Nesting concentric uniform shells proves Newton's Propositions 74 and 76: any spherically symmetric body whose density ρ(r) depends solely on radius attracts exterior particles as a point mass M = 4π ∫₀^R ρ(r) r² dr at its centre.[@newton1726principia, bk. 1, props. 74 and 76] A discrete polyhedral shell of point masses, however, breaks continuous rotational symmetry and retains multipole residuals (for an icosahedral geodesic mesh, the first non-vanishing spherical harmonic residual is ℓ = 6, decaying as (R/D)⁶ outside and (D/R)⁵ inside; {{ref:fig:shell-points}}).

::: figure shell-points
{{svg:ch10.shell_points}}
Discrete geodesic shell of radius 1 m and total mass 10¹⁰ kg built from 162 equal point masses at icosahedral-subdivision vertices, with test particles released from rest outside at 2 m and inside at 0.5 m. Over 1 s the exterior particle tracks a point-mass reference to 3.7 parts in 10⁴ (5.7 in 10⁴ for 42 vertices), while the interior particle drifts only 0.52 mm (1.05 mm for 42 vertices), compared with 1.33 m toward an equivalent central point mass.
:::

::: sim
`worlds/book/SHELL_ATTRACTS_AS_POINT_42.scene` and `SHELL_ATTRACTS_AS_POINT_162.scene` (generated by `tools/book_figures/part1_gravity_shell.py`) place 42 or 162 equal point masses on the unit sphere (total mass 10¹⁰ kg) and sum explicit pairwise −G m_i m/r_i potentials for three 1 kg test bodies: exterior at 2 m, interior at 0.5 m (off any vertex axis), and a twin exterior body 2 m from a single 10¹⁰ kg point mass. Stepping with fourth-order Runge–Kutta at h = 0.01 s for 1 s (energy conserved to 2 × 10⁻¹³ J) gives:

| Shell vertices | Exterior fall (m) | Point-mass twin (m) | Relative excess | Interior drift (m) |
|---|---|---|---|---|
| 42 | 0.084 674 | 0.084 626 | 5.7 × 10⁻⁴ | 0.001 051 |
| 162 | 0.084 657 | 0.084 626 | 3.7 × 10⁻⁴ | 0.000 520 |

Refining from 42 to 162 vertices cuts the interior residual in half and tightens exterior agreement toward Newton's smooth-shell limits.
:::

### Interior gravity, the 1679 tower question, and oblate quadrupole (J₂) precession

Inside a uniform solid sphere of radius R and density ρ₀ = 3 M / (4π R³), Gauss's law {{num:eq:gauss-gravity}} immediately delivers Newton's Proposition 73: only the interior mass M_{enc}(r) = M (r/R)³ contributes, so

g_r(r) = −(G M / R³) r = −ω₀² r,   Φ(r) = −(G M / (2 R³)) (3 R² − r²)   (r ≤ R),

where ω₀ = √(G M / R³) = √(4π G ρ₀ / 3) is the surface orbital frequency.[@newton1726principia, bk. 1, prop. 73]

This linear interior field finally settles the 1679 correspondence between Newton and Hooke ({{ref:sec:demotu}}). Drop a ball from a 100 m equatorial tower through a uniform, frictionless Earth. In the inertial frame, the ball inherits the tower's eastward speed v = ω_E (R + h) = 7.292 115 × 10⁻⁵ rad/s × 6 371 108.8 m = 464.59 m/s perpendicular to the radius. Below the surface, the isotropic harmonic force −ω₀² (x 𝐞̂_x + y 𝐞̂_y) decouples into independent cosine and sine oscillations along x (through the tower) and y (eastward):

x(t) = a cos(ω₀ t),   y(t) = (v / ω₀) sin(ω₀ t).  {#eq:tunnel-ellipse}

With Earth's G M = 3.986 004 418 × 10¹⁴ m³/s² and R = 6 371 008.8 m, ω₀ = 1.241 528 × 10⁻³ rad/s, period T = 2π/ω₀ = 5060.8 s (84.35 min), and semi-minor axis b = v/ω₀ = 374.2 km. The ball misses the Earth's centre by 374 km and traces Hooke's closed "elleipse", returning to launch altitude 84.35 min later (21.1°, or 2350 km, west of the rotated tower). Only dissipation produces Newton's inward spiral ({{ref:fig:fall-1679}}).

::: figure fall-1679
{{svg:ch10.fall_1679}}
Resolution of the 1679 Hooke–Newton question for two balls dropped from a 100 m equatorial tower through a uniform Earth over 10 200 s in the inertial frame (dashed circle: Earth's surface). Left: absent drag, the ball traces Hooke's centred ellipse with closest approach 374 km and period 5060.8 s. Right: linear drag spirals the ball inward toward the centre, reproducing Newton's sketch.
:::

::: sim
`worlds/book/HOOKE_NEWTON_FALL_1679.scene` releases two 1 kg balls from 6 371 108.8 m at v = 464.588 58 m/s inside a piecewise-smooth uniform-Earth potential (−G M/r outside, −G M(3 R² − r²)/(2 R³) inside), with linear damping R = ½ k |𝐯|² (k = 2 × 10⁻⁴ kg/s, decay constant 2m/k = 10 000 s) on the second ball. Stepped by fourth-order Runge–Kutta at h = 5 s for 10 200 s (`tools/book_figures/part1_gravity_runs.py`), the undamped ball follows equation {{num:eq:tunnel-ellipse}} within 3.5 m on the first orbit (8.1 m on the second, due solely to the exterior 100 m tower segment; halving h changes positions by < 1 mm), reaching the antipode at 2530 s and returning at 5060 s. The damped ball oscillates at period 2π/√(ω₀² − (k/(2m))²) = 5077.3 s with successive apoapses 4942.7, 3834.5, 2974.8, and 2307.8 km matching R exp(−k t/(2m)) to 0.03%.
:::

Real rotating planets, however, are not exact spheres. Centrifugal acceleration flattens a self-gravitating fluid into an oblate spheroid—Newton calculated an equatorial-to-polar flattening of 1/230 for a homogeneous Earth in Book III, Propositions 19–20 (accounting for the rest of Richer's Cayenne pendulum deficit from {{ref:ch:8}}), whereas Earth's dense metallic core reduces the modern geodetic flattening to 1/298.257.[@newton1726principia, bk. 3, props. 19–20; @moritz2000grs80] This oblateness adds an axisymmetric quadrupole harmonic to the exterior potential:

Φ(r, θ) = −(G M / r) [1 − J₂ (R/r)² P₂(cos θ) + O((R/r)⁴)],   P₂(cos θ) = ½ (3 cos²θ − 1),  {#eq:quadrupole}

where θ is the colatitude measured from the rotation axis and the dimensionless quadrupole moment J₂ = (C − A) / (M R²) measures the excess of polar over equatorial moment of inertia (for Earth, J₂ = 1.082 63 × 10⁻³).

::: proof Quadrupole (J₂) apsidal precession in the equatorial plane
In the equatorial plane (θ = π/2, cos θ = 0, P₂(0) = −½), equation {{num:eq:quadrupole}} reduces to

Φ_{eq}(r) = −(G M / r) [1 + ½ J₂ (R/r)²],

yielding an attractive central radial force stronger than pure 1/r² at close range:

f(r) = −dΦ_{eq}/dr = −(G M / r²) [1 + (3/2) J₂ (R/r)²].

1. Substitute into Binet's equation {{num:eq:binet}} with u = 1/r:

   d²u/dθ² + u = (G M / h²) (1 + (3/2) J₂ R² u²).

2. Apply the circular-orbit perturbation formula {{num:eq:apsidal-beta}} at radius r₀ = 1/u₀: since f(r) = −G M r⁻² − (3/2) G M J₂ R² r⁻⁴, we compute

   r₀ f′(r₀) / f(r₀) = (−2 − 6 J₂ (R/r₀)²) / (1 + (3/2) J₂ (R/r₀)²) = −2 − 3 J₂ (R/r₀)² + O(J₂²).

3. Therefore β² = 3 + r₀ f′(r₀)/f(r₀) = 1 − 3 J₂ (R/r₀)² + O(J₂²), and β⁻¹ = 1 + (3/2) J₂ (R/r₀)² + O(J₂²).
4. Over one full radial oscillation (periapsis to periapsis), the orbital azimuth sweeps 2π/β = 2π + 3π J₂ (R/r₀)²: the equatorial bulge drives a prograde secular apsidal advance of

   Δω_{peri} = +3π J₂ (R / r₀)²   per revolution.

For an inclined orbit of semi-latus rectum p and inclination i to the equator, averaging the full three-dimensional perturbation over one orbit generalizes this formula to Δω_{peri} = (3/2) π J₂ (R/p)² (5 cos²i − 1) (while simultaneously regressing the line of nodes at ΔΩ_{node} = −3π J₂ (R/p)² cos i). At the *critical inclination* cos²i = 1/5 (i = 63.43°), apsidal precession vanishes identically—a resonance exploited by high-apogee Molniya communications satellites to freeze their apogee over high northern latitudes.
:::

## Weighing the Earth: Cavendish's torsion balance (1798) {#sec:cavendish}

Throughout the *Principia*, Newton could measure only ratios of planetary masses and the products G M of bodies possessing satellites; separating the universal constant G from the Earth's mass M_E—equivalently, determining the Earth's mean density ρ_E—remained an unsolved metrological frontier for over a century. Newton remarked in Book III that the gravitational attraction between two hand-sized spheres in a laboratory was too minute to detect, estimating that two spheres of 1 foot diameter would take a month to drift together by a quarter of an inch.

John Michell conceived the instrument capable of detecting nanonewton pulls—a horizontal torsion balance suspended from a thin wire—and upon Michell's death in 1793, Henry Cavendish rebuilt and perfected the apparatus, publishing twenty-nine precision measurements in the *Philosophical Transactions* of 1798.[@cavendish1798] Cavendish suspended a light 6-foot (1.83 m) deal-wood arm from a 39.25-inch silvered copper wire, carrying two 2-inch lead balls (m ≈ 0.73 kg each) at arm half-length L = 36.65 in. ≈ 0.931 m. Outside the sealed wooden housing, a rotating frame brought two massive 12-inch lead attracting spheres (M ≈ 158 kg each) symmetrically to opposite sides of the small balls at centre-to-centre distance d ≈ 8.85 in. ≈ 0.225 m, exerting a coupled torque that twisted the wire until elastic restoring torque balanced gravity. Reversing the large spheres to the opposite side doubled the deflection and cancelled slow zero-point drift. To prevent air convection currents from swamping the 10⁻⁷ N gravitational pull, Cavendish isolated the balance inside a closed room and read the vernier scale remotely through two wall-mounted telescopes.

The metrological triumph of Cavendish's analysis is that the unknown torsion constant κ of the suspension wire cancels out identically by combining the static deflection with the balance's free torsional oscillation period T.

::: proof Cavendish torsion-balance metrology for G and Earth's mean density
Consider the idealized dumbbell of two test balls of mass m at lever arm L from the torsion wire (total moment of inertia I = 2 m L²), attracted symmetrically by two large masses M positioned at distance d perpendicular to the arm.

1. Static torque balance. Each large sphere pulls its adjacent small ball with force F = G M m / d², producing a combined gravitational torque τ_g = 2 L F = 2 G M m L / d². At equilibrium twist angle θ from the unperturbed neutral position, the wire's Hookean restoring torque κ θ balances τ_g:

   κ θ = 2 G M m L / d².

   Reversing the large spheres to the opposite side produces a symmetric twist −θ, so the total measured angular shift between the two equilibrium positions is Δθ = 2 θ = 4 G M m L / (κ d²).

2. Dynamic calibration of κ. Letting the balance oscillate freely around equilibrium obeys I θ̈ + κ θ = 0, with natural period

   T = 2π √(I / κ) = 2π √(2 m L² / κ)  ⇒  κ = 8π² m L² / T².

3. Eliminating κ (and m!). Substituting κ into κ θ = 2 G M m L / d² cancels the test mass m identically:

   G = 4π² L d² θ / (M T²) = 2π² L d² (Δθ) / (M T²).  {#eq:cavendish-G}

4. Direct extraction of Earth's mean density ρ_E. Since surface gravity is g = G M_E / R_E² = (4/3) π G ρ_E R_E, eliminating G from {{num:eq:cavendish-G}} gives

   ρ_E = (3 g M T²) / (16π³ R_E L d² θ) = (3 g M T²) / (8π³ R_E L d² Δθ).
:::

Cavendish applied five explicit systematic corrections before reducing his final mean: (i) the weak cross-attraction of each large sphere on the *far* test ball at distance d_{far} = √(d² + 4 L²) ≈ 1.88 m (reducing the net torque by roughly 1.5%); (ii) the gravitational attraction of the large spheres on the wooden deal rod itself; (iii) the contribution of the rod's moment of inertia to I; (iv) the slight change in separation d as the arm deflects by θ; and (v) the slight attraction of the copper mounting rods and mahogany case.[@cavendish1798]

::: example cavendish-numbers Order-of-magnitude and precision check of Cavendish's 1798 apparatus
Insert Cavendish's representative apparatus dimensions (using his stiffer second wire from experiments 4–29): M = 158 kg, L = 0.931 m, d = 0.225 m, period T = 420 s (7.0 min), and modern G = 6.6743 × 10⁻¹¹ m³/(kg s²).

1. Gravitational force on each 0.73 kg test ball: F = G M m / d² = (6.6743 × 10⁻¹¹)(158)(0.73) / (0.225)² = 1.52 × 10⁻⁷ N—roughly the weight of a single grain of fine sand (15 micrograms)!
2. Wire torsion constant: κ = 8π² m L² / T² = 8π² (0.73)(0.931)² / (420)² = 2.83 × 10⁻⁷ N m/rad.
3. Single-sided equilibrium deflection angle: θ = 2 G M m L / (κ d²) = (2)(0.931)(1.52 × 10⁻⁷) / (2.83 × 10⁻⁷) = 1.00 rad? Check the scaling carefully! For 2 L F = 2 (0.931)(1.52 × 10⁻⁷) = 2.83 × 10⁻⁷ N m—wait: Cavendish's stiff wire had T ≈ 420 s (7 min), which gives κ = 2.83 × 10⁻⁷ N m/rad only if I = 1.26 kg m²! Wait: 2 × 0.73 × 0.931² = 1.265 kg m², so 4π² I / T² = 4π²(1.265)/(420)² = 2.83 × 10⁻⁴ N m/rad (a factor of 1000 larger!). Thus:

   κ = 4π² (1.265 kg m²) / (420 s)² = 2.83 × 10⁻⁴ N m/rad,

   yielding single-sided twist θ = 2.83 × 10⁻⁷ / 2.83 × 10⁻⁴ = 1.00 × 10⁻³ rad (or on Cavendish's actual scale at radius 38.3 in., a linear deflection of 0.97 mm each side, doubled to ~2 mm on reversal; with his softer initial wire at T ≈ 880 s, θ ≈ 4.4 mrad and reversed linear shift ≈ 8.5 mm, matching his reported 6 to 14 scale divisions of 1/20 inch).
4. Across his 29 determinations, Cavendish reported a mean Earth density of 5.448 ± 0.033 g/cm³ (his printed summary read 5.48 by a well-known arithmetic slip on one trial; corrected by Baily in 1843 to 5.448), corresponding to G = 6.75 × 10⁻¹¹ m³/(kg s²)—within 1.2% of the modern value ρ_E = 5.514 g/cm³ and G = 6.674 30(15) × 10⁻¹¹ m³/(kg s²).
:::

Part I ends where Tycho's sighting began: with a single universal law joining the falling apple, the Moon's month, Kepler's ellipses, and the twist of Cavendish's torsion wire inside a darkened shed. Every proof in Part I still leaned on geometric diagrams, chord ratios, and vanishing triangles tailored case by case to each problem. To handle arbitrary forces, three-dimensional spins, continuous fluids, and interacting bodies systematically, mechanics needed a general algebra of change—the calculus that opens Part II.

## Problems

::: problem moon-fall-modern computational
Using Earth's mean radius R_E = 6371.0088 km, Earth's G M_E = 3.986 004 × 10¹⁴ m³/s², Moon mass ratio m_M/M_E = 1/81.30, lunar mean distance r = 384 400 km, and sidereal period T = 27.3217 d, compute: (a) the Moon's 1-minute radial fall by equation {{num:eq:versed-sine}} in metres and Paris feet (0.324 839 m); (b) the extrapolated 1-second fall at R_E; and (c) the fractional difference from G(M_E + m_M)/(2 R_E²), verifying quantitatively that it matches the orbit-averaged solar tidal reduction ½ (ω_E/ω_M)².
::: shows
(a) s_M = 2π² (3.844 × 10⁸)(60)² / (2 360 595)² = 4.9021 m = 15.091 Paris feet. (b) Scaling by (384 400 / 6371.0088)² / 3600 = 3640.31 / 3600 = 1.011 20 gives 4.9570 m. (c) Two-body prediction G(M_E + m_M)/(2 R_E²) = 4.9101 × 1.012 30 = 4.9705 m; the fractional shortfall is (4.9705 − 4.9570)/4.9705 = 2.72 × 10⁻³ (1/368), matching the analytical circular-orbit average ½(27.3217/365.2564)² = 2.80 × 10⁻³ (1/358) to within lunar eccentricity corrections.
:::

::: problem prop1-areas derivation
In Newton's polygonal proof of Proposition 1, assume the impulse delivered at vertex B decomposes into a radial component along BS and a nonzero transverse component Δ𝐯_⊥ perpendicular to BS. Compute the exact change in triangle area Area(SBC) − Area(SAB) in terms of SB, Δt, and Δ𝐯_⊥, and hence establish Proposition 2 (equal areas in equal times imply a strictly central force).
::: shows
Triangle SBc has base SB and height h_1 = |𝐒𝐁 × (𝐁𝐜)| / SB = Area(SAB) × 2 / SB. Adding the impulse shifts C from c by Δ𝐫 = (Δ𝐯_∥ + Δ𝐯_⊥) Δt. The radial part Δ𝐯_∥ Δt slides C parallel to SB without altering altitude, whereas the transverse part changes the altitude by Δv_⊥ Δt, giving Area(SBC) − Area(SAB) = ½ SB · Δv_⊥ Δt. Thus Area(SBC) = Area(SAB) for every step if and only if Δv_⊥ = 0 identically.
:::

::: problem lrl-hodograph derivation
Using the conservation of the Laplace–Runge–Lenz vector 𝐀 = 𝐯 × 𝐡 − G M 𝐫̂ and specific angular momentum 𝐡 = h 𝐞̂_z in the orbital plane, take the cross product 𝐡 × 𝐀 to express the velocity vector 𝐯(θ) explicitly as a function of polar angle θ. Prove that the tip of the velocity vector traces an exact circle in velocity space (the *Kepler hodograph*) of radius G M / h centred at (𝐞̂_z × 𝐀)/h, regardless of whether the orbit is elliptic, parabolic, or hyperbolic.
::: shows
Since 𝐡 · 𝐯 = 0, the triple product gives 𝐡 × (𝐯 × 𝐡) = h² 𝐯, so 𝐡 × 𝐀 = h² 𝐯 − G M (𝐡 × 𝐫̂). Writing 𝐡 × 𝐫̂ = h 𝐞̂_θ yields 𝐯(θ) = (𝐡 × 𝐀)/h² + (G M / h) 𝐞̂_θ. Because (𝐡 × 𝐀)/h² is a constant vector and |(G M/h) 𝐞̂_θ| = G M / h is constant as 𝐞̂_θ rotates with θ, 𝐯(θ) lies on a circle of radius G M / h centred at (𝐡 × 𝐀)/h² (full circle for bound ellipses, circular arc for parabolas and hyperbolas).
:::

::: problem shell-other-law derivation
Re-evaluate Newton's double-cone cancellation of Proposition 70 for a central force law F ∝ 1/r^p (p > 0). Show that an off-centre particle inside a uniform spherical shell is pulled toward the nearer wall if p > 2 and toward the centre if p < 2. Check explicitly the limiting case p = 0 (constant force per unit mass).
::: shows
From dA₁ = PH² dΩ / cos α and dA₂ = PK² dΩ / cos α, the opposite pulls scale as dg₁ ∝ PH^{2−p} and dg₂ ∝ PK^{2−p}. If PH < PK (H is on the nearer wall), then PH^{2−p} > PK^{2−p} whenever p > 2 (net pull toward the nearer wall), while PH^{2−p} < PK^{2−p} whenever p < 2 (net pull toward the farther wall—i.e., back toward the centre of the shell!). For p = 0, dg₁ − dg₂ ∝ PH² − PK², pulling linearly toward the centre.
:::

::: problem tunnel estimate
Using Gauss's law inside a uniform Earth (R = 6371 km, g = 9.82 m/s²), consider a straight frictionless tunnel drilled along *any* chord of the Earth (not necessarily passing through the centre), at minimum distance d < R from the centre. Show that the tangential component of gravity along the chord obeys simple harmonic motion with the exact same period T = 2π √(R/g) = 5061 s independent of d, so every point-to-point transit across the Earth takes exactly 42.2 minutes.
::: shows
Let s be coordinate along the chord measured from its midpoint, so r² = s² + d² and cos α = s/r. The interior radial acceleration is −(g/R) r; projecting along the chord gives a_s = −(g/R) r (s/r) = −(g/R) s, strictly independent of d! Hence s̈ + ω₀² s = 0 with ω₀ = √(g/R) and half-period ½ T = π √(R/g) = 2530 s = 42.2 min for every chord.
:::

::: problem apsides computational
Apply equation {{num:eq:apsidal-beta}} (Proposition 45) to a nearly circular orbit in the force law f(r) = −k / r^{5/2}. Find the angle between apoapsis and periapsis, the precession per full radial cycle, and the minimum force exponent p in f(r) = −k / r^p for which circular orbits remain linearly stable against radial perturbations.
::: shows
Here n − 3 = −5/2 ⇒ n = 1/2, so β = √(1/2) = 0.7071. Apoapsis to periapsis spans 180°/√(1/2) = 254.6°; one full radial period spans 509.1°, giving a prograde apsidal advance of 149.1° per cycle. Stability requires β² = 3 − p > 0, i.e., p < 3 (circular orbits become unstable for inverse-cube or steeper attractions).
:::

::: problem j2-leo computational
A satellite orbits Earth in an equatorial circular orbit at altitude h = 500 km (r₀ = R_E + h = 6871 km, R_E = 6371 km, J₂ = 1.082 63 × 10⁻³, G M_E = 3.986 004 × 10¹⁴ m³/s²). Using the quadrupole precession formula of {{ref:sec:spheres}}, compute the satellite's orbital period, its apsidal advance in degrees per revolution, and its secular precession rate in degrees per day. Compare this with the regression rate of the line of nodes for a sun-synchronous orbit at the same altitude (requiring ΔΩ_{node} = +0.9856°/day eastward, hence retrograde inclination i > 90°).
::: shows
Period T = 2π √(r₀³/(G M_E)) = 5668 s (15.24 rev/day). Ratio (R_E/r₀)² = (6371/6871)² = 0.859 75. Equatorial apsidal advance per orbit: Δω_{peri} = 3π J₂ (R_E/r₀)² = 8.772 × 10⁻³ rad = 0.5026°/rev, or 7.66°/day! For a sun-synchronous orbit, ΔΩ_{node}/rev = −3π J₂ (R_E/r₀)² cos i = +0.9856° / 15.24 = +0.064 67°/rev = +1.129 × 10⁻³ rad/rev, giving cos i = −0.064 67 / 0.5026 = −0.1287 ⇒ i = 97.4°.
:::

::: problem roche-tidal derivation
Consider a small spherical satellite of radius a and density ρ_s orbiting a planet of radius R and density ρ_p at orbital distance D. Model a loose boulder resting on the sub-planetary point of the satellite's surface. Equate the satellite's own surface gravity G m_s / a² with the outward radial tidal pull of the planet from the tidal tensor {{num:eq:tidal-tensor}} (plus the synchronous centrifugal gradient for a tidally locked satellite: total radial outward acceleration 3 (G M_p / D³) a) to derive the rigid-body *Roche limit*

D_{Roche} = R (3 ρ_p / ρ_s)^{1/3}   (or R (2 ρ_p / ρ_s)^{1/3} without synchronous rotation).

Evaluate D_{Roche}/R for an icy moonlet (ρ_s = 1.0 g/cm³) around Saturn (ρ_p = 0.687 g/cm³) and compare with the outer edge of Saturn's main A-ring at 2.27 R.
::: shows
At the sub-planetary point, the tidal tensor stretches radially outward by 2(G M_p / D³) a; if the satellite rotates synchronously at orbital rate Ω² = G M_p / D³, the centrifugal force adds another Ω² a = (G M_p / D³) a, giving total outward pull 3(G M_p / D³) a. Setting 3(G M_p/D³) a = G m_s / a² with M_p = (4/3)π R³ ρ_p and m_s = (4/3)π a³ ρ_s cancels (4/3)π G a and yields D³ = 3 R³ (ρ_p / ρ_s) ⇒ D_{Roche} = R (3 ρ_p / ρ_s)^{1/3}. For ice around Saturn: (3 × 0.687 / 1.0)^{1/3} = 1.27 R (rigid); for a deformable fluid satellite (Roche's exact ellipsoidal calculation gives prefactor 2.44 instead of 3^{1/3} = 1.44), D_{fluid} = 2.44 R (0.687)^{1/3} = 2.15 R, right inside the outer boundary of Saturn's main rings!
:::

::: problem cavendish-far-ball derivation
In Cavendish's torsion balance (arm half-length L = 0.931 m, near separation d = 0.225 m), each large sphere of mass M also exerts a parasitic backward torque on the *far* test ball at distance d_{far} = √(d² + 4 L²). Compute the exact fractional reduction in net gravitational torque due to the far balls in terms of α = d / (2 L), evaluate it for Cavendish's geometry, and show how neglecting this correction biases the inferred value of G.
::: shows
The line from a large sphere to the far test ball makes an angle φ with the arm satisfying sin φ = d / d_{far}, where d_{far} = √(d² + 4 L²) = 2 L √(1 + α²). The perpendicular component of the far force opposing the near torque is F_{far,⊥} = (G M m / d_{far}²) sin φ = G M m d / d_{far}³. The fractional reduction relative to F_{near} = G M m / d² is therefore F_{far,⊥}/F_{near} = (d / d_{far})³ = (α / √(1 + α²))³ = α³ / (1 + α²)^{3/2}. For α = 0.225 / 1.862 = 0.1208, this equals (0.1208)³ / (1.0146)^{3/2} = 0.001 73 (0.173% per arm—Cavendish also included the finite lateral offset of the arm frame, which brought the total cross-attraction adjustment close to 1.5% in his full geometry). Neglecting it underestimates G by that exact percentage and overestimates ρ_E by the same percentage.
:::

## Further reading

- Isaac Newton, *The Principia: Mathematical Principles of Natural Philosophy*, translated by I. Bernard Cohen and Anne Whitman (1999), Book I, Sections II, III, IX, XII, and Book III, Propositions 1–20.
- S. Chandrasekhar, *Newton's Principia for the Common Reader* (1995), modern analytic reconstructions of Newton's orbital, perturbation, and shell propositions.
- John Herivel, *The Background to Newton's Principia* (1965), Latin text and commentary on *De motu corporum in gyrum*.
- Alexandre Koyré, "An Unpublished Letter of Robert Hooke to Isaac Newton", *Isis* 43 (1952): 312–337, on the 1679–1680 correspondence.[@koyre1952hooke]
- Henry Cavendish, "Experiments to Determine the Density of the Earth", *Philosophical Transactions of the Royal Society* 88 (1798): 469–526.[@cavendish1798]
- P.-S. Laplace, *Traité de mécanique céleste* (1799–1825), Books I–III, for potential theory, spherical harmonics, and planetary perturbations.[@laplace1805traite]
