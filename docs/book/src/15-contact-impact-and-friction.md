# Contact, impact and friction

Place an oak block on an oak plank and slowly elevate one end. At 10° the block remains motionless; at 20° it still holds; just past 23.14° it breaks free and accelerates uniformly down the incline ({{ref:fig:tilt}}). Smooth ordinary differential equations of the form m 𝐪̈ = 𝐅(𝐪, 𝐪̇) cannot capture this behaviour. At 10° the tangential component of gravity m g sin θ is strictly non-zero, yet the block does not move: the plank supplies a tangential reaction matching m g sin θ identically up to a threshold, and a normal reaction preventing interpenetration without ever pulling the block down. Neither force is a single-valued function of position and velocity. Both are *set-valued* reactions governed by unilateral inequalities and convex subdifferentials.

The same structural break appears in concentrated form during impacts. When two hard bodies collide, normal and tangential contact impulses exchange finite momentum across sub-millisecond intervals, introducing velocity discontinuities and forcing non-smooth formulations of restitution. Treating dry friction, unilateral boundaries, oblique impacts, and elastic indentation together reveals both the geometric elegance of non-smooth mechanics—complementarity problems, convex cones, and separating hyperplanes—and its fundamental paradoxes, where the rigid-body idealization itself collapses unless regularized by finite material elasticity.

::: figure tilt
{{svg:ch15.tilting_plane}}
Oak block on an oak plane whose inclination increases steadily at 0.1°/s from 20°. Left: critical geometry at θ = 23.14°, where the vertical equilibrium reaction touches the boundary of the friction cone of half-angle φ = arctan(1/2.34). Right: sliding displacement versus inclination, remaining strictly zero throughout the sticking regime and growing quadratically after release.
:::

## Dry friction and convex subdifferentials {#sec:amontons-coulomb}

### Amontons's and Coulomb's empirical laws

In December 1699, Guillaume Amontons{{index:Amontons, Guillaume}} reported to the Académie Royale des Sciences measurements of sliding resistance between lubricated copper, iron, lead, and wood pressed by a calibrated wooden spring strut.[@amontons1699; @hutchings2021amontons]{{chronology:amontons1699-friction}} Against contemporary intuition—and promptly verified by Philippe de La Hire on wooden blocks whose apparent face areas stood in ratio 1 : 8—the tangential force required to sustain sliding scaled linearly with the normal load (roughly one third for his greased pairs) and proved independent of apparent contact area.

::: forms Amontons, Académie minutes for December 1699 (Hutchings's translation)
The resistance caused by friction "only increases or decreases" with the normal load, "and not according to whether the bodies that slide are more or less extended."[@hutchings2021amontons]
::: modern
F = μ N, independent of the macroscopic contact area A_app.
:::

Nearly a century later, Charles-Augustin Coulomb{{index:Coulomb, Charles-Augustin}} brought military-engineering precision to the problem at the Rochefort naval dockyard in his prize-winning *Théorie des machines simples* (1781, published 1785).[@coulomb1785machines]{{chronology:coulomb1785-friction}} Using an 8-pied oak bed, a loaded oak sled (face area 3 square pieds), a 1-pied guaiac pulley, and dead weights in livres poids de marc (1 pied = 0.3248 m, 1 livre = 0.4895 kg, cancelling in force ratios, {{ref:fig:apparatus}}), Coulomb separated static breakaway friction from kinetic sliding friction.

::: figure apparatus
{{svg:ch15.coulomb_apparatus}}
Elevation of Coulomb's Rochefort tribometer redrawn from Chapter 1 of *Théorie des machines simples*: fixed oak bed (8 pieds × 16 pouces × 3 pouces), oak sled with 3 square pieds contact face, 1-pied guaiac pulley, and dead-weight scale P. Unspecified sled height is shown dashed.
:::

For dry oak sliding along the grain on oak, Coulomb measured a kinetic friction ratio near 1/9.5 ≈ 0.105.[@coulomb1785machines, art. 44] For static breakaway, however, Article 9 uncovered a striking time-dependent aging phenomenon across loads spanning thirtyfold from 74 to 2474 livres.

::: forms Théorie des machines simples (1785), Article 9: dry oak on oak after rest
Unloaded sled (74 livres): 30 livres breakaway after 1 min or 10 min. Loaded to 874 livres: 406 livres after 1 min or 1 h. Loaded to 2474 livres: 586 livres after 0.5 s, rising to 1106 livres after 2 s, and plateauing at 1116 livres after 1 min or 2 h.[@coulomb1785machines, art. 9]
::: modern
Propagating a ±1 livre least-count uncertainty via σ(μ) = μ √((1/F)² + (1/N)²) reduces Coulomb's Article 9 trials to:

| normal load N (livres) | rest duration | pull F (livres) | μ_s = F/N | σ(μ_s) | arctan μ_s |
|---|---|---|---|---|---|
| 74 | 1 min, 10 min | 30 | 0.405 | 0.015 | 22.1° |
| 874 | 1 min, 1 h | 406 | 0.4645 | 0.0013 | 24.9° |
| 2474 | 0.5 s | 586 | 0.2369 | 0.0004 | 13.3° |
| 2474 | 2 s | 1106 | 0.4470 | 0.0004 | 24.1° |
| 2474 | 1 min, 2 h | 1116 | 0.4511 | 0.0004 | 24.3° |

In Article 19, Coulomb summarized seasoned oak on oak as μ_s = 1/2.34 = 0.427, whereas dry iron on iron or copper showed no measurable rest-time aging.[@coulomb1785machines, art. 19, exper. 20–23]
:::

::: figure repose
{{svg:ch15.coulomb_repose}}
Coulomb's dry oak breakaway ratio μ_s = F/N versus rest duration on a logarithmic time axis (dots with 1-livre least-count bars), compared with the kinetic sliding band 1/9.5 to 1/9. Static resistance climbs rapidly from near the kinetic band within two seconds and saturates thereafter.
:::

Assembling Coulomb's findings gives *Coulomb's law of friction*{{index:Coulomb's law of friction}} for normal compression N ≥ 0, tangential friction force 𝐟_t, and tangential slip velocity 𝐯_t:

|𝐟_t| ≤ μ_s N   (𝐯_t = 0),   𝐟_t = −μ_k N 𝐯_t/|𝐯_t|   (𝐯_t ≠ 0),  {#eq:coulomb}

defining the {{define:coefficient of static friction}} μ_s and the kinetic coefficient μ_k ≤ μ_s. On a plane tilted by θ, balancing N = m g cos θ and F = m g sin θ yields the sticking criterion

tan θ ≤ μ_s,  {#eq:repose}

defining the *angle of repose*{{index:angle of repose}} φ = arctan μ_s (23.139° for Coulomb's μ_s = 1/2.34). Geometrically, the total contact reaction 𝐑 = N 𝐧 + 𝐟_t must lie inside the {{define:cone of friction}} K_μ = {(N, 𝐟_t) : |𝐟_t| ≤ μ_s N}, a closed convex circular cone of half-angle φ about the surface normal 𝐧.

### Variational formulation: maximal monotone subdifferentials

When μ_s = μ_k = μ, equation {{num:eq:coulomb}} is not an ad-hoc conditional branch; it is an exact differential inclusion derived from convex analysis. Define the scalar, convex, positively homogeneous degree-1 Rayleigh dissipation potential

R(𝐯_t) = μ N |𝐯_t|.

Although R is not differentiable at the origin 𝐯_t = 0, its *convex subdifferential* at any point 𝐯_t ∈ ℝ² is the closed convex set of subgradients

∂R(𝐯_t) = {𝛏 ∈ ℝ² : R(𝐰) − R(𝐯_t) ≥ 𝛏 · (𝐰 − 𝐯_t)   for all 𝐰 ∈ ℝ²}.

::: proof Equivalence of Coulomb friction and the subdifferential inclusion
1. At 𝐯_t = 0: the inequality μ N |𝐰| ≥ 𝛏 · 𝐰 holds for every 𝐰 ∈ ℝ² if and only if |𝛏| ≤ μ N (by Cauchy–Schwarz, setting 𝐰 = 𝛏). Thus ∂R(0) = B̄_{μ N}(0), the closed static friction disc.
2. At 𝐯_t ≠ 0: R is Fréchet-differentiable with unique gradient ∇R(𝐯_t) = μ N 𝐯_t/|𝐯_t|, so ∂R(𝐯_t) is the singleton {μ N 𝐯_t/|𝐯_t|}.
3. Therefore, the single convex variational inclusion
   −𝐟_t ∈ ∂R(𝐯_t)
   is algebraically identical to equation {{num:eq:coulomb}} across both sticking and sliding regimes.
4. Equivalently, by Fenchel–Legendre duality, letting I_C(−𝐟_t) be the indicator function of the closed disc C = B̄_{μ N}(0) (0 on C, +∞ outside), the dual inclusion reads 𝐯_t ∈ N_C(−𝐟_t) (the normal cone to C): whenever −𝐟_t lies strictly inside C, N_C = {0} forcing 𝐯_t = 0 (stick); whenever 𝐯_t ≠ 0, −𝐟_t must lie on the boundary |𝐟_t| = μ N maximizing the dissipative power −𝐟_t · 𝐯_t over all admissible forces in C (Hill's principle of maximum plastic dissipation).
:::

Viewing friction as a maximal monotone operator immediately guarantees existence and uniqueness of acceleration for a particle on a prescribed moving track, and illuminates why naive smooth regularizations μ N 𝐯_t/√(|𝐯_t|² + ε²) replace true static sticking by slow viscous creep.

### Velocity independence and the microscopic origin of Amontons's law

To verify that kinetic friction μ_k N is independent of sliding speed, Coulomb timed an accelerated oak sled across a 4-pied track using a half-second pendulum.[@coulomb1785machines, chap. 2] Under constant net acceleration a, traversal of distance s takes t(s) = √(2 s/a), so the ratio of the second half-course duration t₂ − t₁ to the first half-course duration t₁ is a pure geometric invariant independent of load, driving weight, or μ_k:

(t₂ − t₁)/t₁ = √2 − 1 ≈ 0.4142.  {#eq:sled-ratio}

Coulomb recorded "about 42 to 100" (0.42), confirming speed-independent sliding resistance ({{ref:fig:sled}}).

::: figure sled
{{svg:ch15.sled_run}}
Acceleration of Coulomb's 874-livre oak sled driven by a 120-livre hanging weight against dry sliding friction μ_k = 1/9.5 (line) versus uniform acceleration ½ a t² with a = 0.2766 m/s² (rings). Traversal of the second 2 pieds takes 0.4142 of the first 2 pieds, matching √2 − 1.
:::

::: sim
`worlds/book/COULOMB_TILTING_PLANE.scene` (36.223 kg oak block on a bed tilting at 0.1°/s, degree-1 homogeneous Rayleigh function handled event-by-event under A19.10, Δt = 0.01 s) holds strictly stationary through θ = 23.139° and releases at 23.140° (theory: 23.1395°; centrifugal hinge correction 1.6 × 10⁻⁵ deg). `worlds/book/COULOMB_SLED.scene` (874-livre sled, 120-livre hanging weight, μ_k = 1/9.5, Δt = 0.005 s) crosses 2 pieds at 2.167 292 s and 4 pieds at 3.065 017 s (closed form: 2.167 294 s and 3.065 017 s; ratio 0.414 213 vs √2 − 1 = 0.414 214). Both reduced by `tools/book_figures/part2_contact_runs.py`.
:::

The microscopic explanation of Amontons's area-independence waited until Frank Bowden and David Tabor's adhesion theory of asperities (1950).[@bowden1950, chap. 1] Real machined surfaces touch only at microscopic peaks (*asperities*), which deform plastically under the softer material's indentation hardness H until the *true* real contact area A_real = N/H supports the load. The tangential force required to shear these cold-welded junctions of shear strength τ_s is then

F = τ_s A_real = (τ_s/H) N,

rendering μ = τ_s/H a material ratio wholly independent of the nominal face area A_app. Viscoplastic creep of loaded oak asperities under sustained contact likewise increases A_real logarithmically in time, producing the rapid 0.5–2 s aging curve Coulomb measured in {{ref:fig:repose}}.

## Restitution, viscoelastic impact, and Stronge's energy paradox {#sec:restitution}

### Zeno accumulation and linear viscoelastic contact

Drop a sphere from height h₀ onto an immovable floor characterized by Newton's kinematic restitution ratio e = −v_{out}/v_{in} ∈ (0, 1) ({{ref:ch:9}}). Successive rebound heights form a geometric progression h_n = e^{2n} h₀, while consecutive flight times τ_n = 2 e^n t₀ (with initial drop time t₀ = √(2 h₀/g)) sum to a finite *Zeno accumulation time* after infinitely many bounces:

T = t₀ + 2 e t₀ Σ_{k=0}^∞ e^k = t₀ (1 + e)/(1 − e).  {#eq:bounce-time}

For Newton's glass sphere (e = 15/16) dropped from h₀ = 0.5 m (t₀ = 0.3191 s), the geometric model arrests completely at T = 9.89 s after infinitely many impacts—a mathematical artefact of assuming speed-independent e down to atomic amplitudes.

Where does a constant velocity-independent e arise dynamically? Model normal contact by a linear Kelvin–Voigt viscoelastic element—a Hookean spring k in parallel with a linear dashpot c acting solely during indentation x > 0:

m ẍ + c ẋ + k x = 0   (x > 0).

Setting ω = √(k/m) and damping ratio ζ = c/(2√(k m)) ∈ [0, 1), the ball exits when x returns to zero at half the damped period t_c = π/(ω √(1 − ζ²)), emerging with a restitution ratio strictly independent of impact velocity:

e = exp(−π ζ/√(1 − ζ²)).  {#eq:dashpot-e}

::: proof Exact restitution ratio of a Kelvin–Voigt contact
1. With ω_d = ω √(1 − ζ²), the trajectory starting at x(0) = 0, ẋ(0) = v₀ is x(t) = (v₀/ω_d) e^{−ζ ω t} sin(ω_d t).
2. Unilateral separation occurs at the first positive root x(t_c) = 0, namely t_c = π/ω_d.
3. Differentiating gives ẋ(t) = (v₀/ω_d) e^{−ζ ω t}[ω_d cos(ω_d t) − ζ ω sin(ω_d t)], so ẋ(t_c) = −v₀ e^{−π ζ ω/ω_d}.
4. Hence e = −ẋ(t_c)/v₀ = exp(−π ζ/√(1 − ζ²)), independent of v₀. (Strictly speaking, the total force k x + c ẋ actually vanishes slightly before x = 0 because the dashpot pulls during retraction, introducing a small O(ζ²) tensile artefact unless the dashpot is clamped to non-negative compression.)
:::

Inverting equation {{num:eq:dashpot-e}} for glass (e = 15/16) fixes ζ = 0.020 539 ({{ref:fig:bounce}}).

::: figure bounce
{{svg:ch15.bounce}}
Five successive bounces of a 1-inch glass sphere dropped from 0.5 m onto a Kelvin–Voigt floor tuned to e = 15/16 (k = 2 × 10⁵ N/m, ζ = 0.020 539), compared against the geometric apex envelope h_n = 0.5 m × (15/16)^{2n} (rings).
:::

::: sim
`worlds/book/GLASS_BALL_BOUNCES.scene` implements the floor with smooth ramp overlap (√(h² + s²) − h)/2 (s = 1 μm), k = 2 × 10⁵ N/m, and c = 2.6906 kg/s, run in emitted C99 RK4 at Δt = 5 μs (~200 steps per 1.03 ms contact). Across five bounces, apex height ratios are 0.878 70 – 0.878 77 (against e² = 0.878 91), speed ratios are 0.937 53 – 0.937 66 (against e = 0.9375), and contact durations are 1.0298 – 1.0300 ms (against π/ω_d = 1.0291 ms; the 10⁻⁴ shift comes from gravitational sag m g/k = 1.05 μm shifting equilibrium beneath h = 0).
:::

### Three laws of restitution: Newton, Poisson, and Stronge

When a rigid body strikes a rough surface obliquely, tangential friction acts throughout the blow. Gaston Darboux{{index:Darboux, Gaston}} (1880) replaced physical time t during an infinitesimal impact by the monotonically increasing cumulative normal impulse P(t) = ∫_0^t N(τ) dτ, splitting the collision at the instant of maximum compression (v_n(P_c) = 0) into a *compression phase* [0, P_c] and a *restitution phase* [P_c, P_f].[@darboux1880, 141–146]

::: forms Darboux, "Étude géométrique sur les percussions et le choc des corps" (1880)
Following Siméon-Denis Poisson, Darboux defined elastic restitution by the impulse ratio P_f − P_c = e P_c (half the total impulse during compression for e = 1), and integrated Coulomb's law over the impulse clock as dJ = −μ sgn(v_t) dP while sliding persists.[@darboux1880, 143, 146]
::: modern
Three distinct definitions of the restitution coefficient e ∈ [0, 1] exist in rigid-body impact mechanics:
- *Newton's kinematic law*: v_n(P_f) = −e_N v_n(0);
- *Poisson's kinetic (impulse) law*: P_f − P_c = e_P P_c;
- *Stronge's energetic law* (1990): W_{rest} = −e_*² W_{comp}, where W_{comp} = ∫_0^{P_c} v_n dP < 0 is the work absorbed by normal compression and W_{rest} = ∫_{P_c}^{P_f} v_n dP ≥ 0 is the elastic work released during restitution.
:::

For collinear or central impacts (where normal and tangential motions decouple), all three laws are identical: e_N = e_P = e_*. For an *eccentric* rough impact—a tilted slender rod striking a rough table at one end—normal and tangential contact velocities couple through the off-diagonal inverse mass matrix (Delassus matrix). In 1984 Thomas Kane demonstrated a devastating pathology: if slip reverses direction during a rough eccentric impact, applying Newton's kinematic law (and in certain eccentric geometries even Poisson's impulse law) with e ≤ 1 can *increase total kinetic energy* (ΔK > 0), violating the second law of thermodynamics.

Why does Stronge's energetic law resolve the paradox completely? During an impact with Coulomb friction, the change in kinetic energy equals the sum of tangential frictional work W_t ≤ 0 and normal work W_n = W_{comp} + W_{rest}. By Stronge's definition, W_n = (1 − e_*²) W_{comp} ≤ 0 identically for every e_* ∈ [0, 1], regardless of how many times tangential slip sticks or reverses during the blow. Consequently,

ΔK = W_t + (1 − e_*²) W_{comp} ≤ 0

is unconditionally guaranteed for every rough eccentric rigid-body impact.

::: example slanted-ball Darboux impulse-clock analysis of an oblique sphere impact
A uniform glass sphere of mass m, radius r, and moment of inertia I = (2/5) m r² strikes a rough horizontal floor at 2 m/s and 45° with zero initial spin (u = w = √2 = 1.4142 m/s), e = 15/16, and sliding friction μ.

Because the sphere's centre lies directly on the contact normal, normal and tangential equations decouple: P_f/m = (1 + e) w = 2.7400 m/s. A tangential frictional impulse J opposing the slip velocity s = u − r ω decelerates the centre by J/m and accelerates forward spin by J r/I = (5/2) J/(m r), reducing the slip velocity at rate

ds/dJ = −(1/m + r²/I) = −7/(2 m).

Complete rolling (s = 0) therefore requires the critical tangential impulse J_s/m = (2/7) u = 0.4041 m/s, which is achievable before separation if and only if μ P_f ≥ J_s, i.e.,

μ ≥ (2/7) u / ((1 + e) w) = 0.1475.

- If μ ≥ 0.1475 (stick–roll capture): slip halts during the blow; the sphere leaves rolling with u′ = ω′ r = (5/7) u = 1.0102 m/s and vertical speed e w = 1.3258 m/s (rebound angle 37.3° from vertical).
- If μ < 0.1475 (gross slip throughout): J = μ P_f = μ (1 + e) m w, so u′ = u − μ(1 + e) w; at μ = 0.10, u′ = 1.1402 m/s and the rebound angle is 40.7°.
:::

## Bilateral constraints, unilateral complementarity, and Painlevé's paradox {#sec:constraints}

### D'Alembert–Lagrange virtual work and bilateral manifolds

A bilateral holonomic {{define:constraint}} restricts a mechanical system with configuration 𝐪 ∈ ℝⁿ and symmetric positive-definite mass matrix M(𝐪) to a smooth submanifold Σ = {𝐪 ∈ ℝⁿ : g_a(𝐪) = 0, a = 1, …, m} (with linearly independent gradients ∇g_a). In his *Traité de dynamique* (1743), d'Alembert{{index:Alembert, Jean le Rond d'}} reduced constrained dynamics to statics by splitting impressed forces into effective accelerations and *lost motions* in equilibrium with the constraints;[@alembert1743, pt. 2, chap. 1] Lagrange formalized this in 1788 as the principle of virtual work: an ideal constraint force 𝐐 does zero work on every virtual displacement δ𝐪 tangent to Σ (i.e., satisfying ∇g_a · δ𝐪 = 0 for all a).[@lagrange1788]

By orthogonal decomposition of ℝⁿ into the tangent space T_𝐪 Σ = ker(Dg) and its orthogonal complement (the normal bundle N_𝐪 Σ = im(Dgᵀ)), an ideal constraint force lies strictly in the span of the constraint gradients:

𝐐 = Σ_{a=1}^m λ_a ∇g_a(𝐪)   (for one constraint, 𝐐 = λ ∇g),  {#eq:multiplier}

where the scalars λ_a are the {{define:Lagrange multiplier}}s.

::: proof Orthogonal decomposition of ideal constraint forces
For a single smooth constraint g(𝐪) = 0 with ∇g ≠ 0, suppose 𝐐 · δ𝐪 = 0 whenever ∇g · δ𝐪 = 0. Set λ = (𝐐 · ∇g)/|∇g|² and 𝐑 = 𝐐 − λ ∇g. Then ∇g · 𝐑 = 0, so 𝐑 is itself an admissible virtual displacement. By hypothesis 𝐐 · 𝐑 = 0, whence |𝐑|² = (𝐐 − λ ∇g) · 𝐑 = 0, forcing 𝐑 = 0 and 𝐐 = λ ∇g. The multi-constraint generalization follows by projecting onto im(Dgᵀ) via Gram–Schmidt.
:::

Differentiating g(𝐪(t)) = 0 twice in time—Dg 𝐪̇ = 0 and Dg 𝐪̈ + 𝐪̇ᵀ (D²g) 𝐪̇ = 0—and substituting 𝐪̈ = M⁻¹(𝐅 + Dgᵀ 𝛌) determines the multiplier vector uniquely at every instant through the symmetric positive-definite *Delassus matrix* A = Dg M⁻¹ Dgᵀ:

(Dg M⁻¹ Dgᵀ) 𝛌 = −Dg M⁻¹ 𝐅 − 𝐪̇ᵀ (D²g) 𝐪̇.

For a simple pendulum of length l, eliminating the constraint via polar angle θ or retaining Cartesian (x, y) with g = √(x² + y²) − l = 0 and solving the Delassus equation for λ yields identical orbits.

::: sim
`worlds/book/PENDULUM_ON_A_JOINT.scene` evolves two 1 kg, 1 m pendulums released at 60° side by side: one reduced to polar angle θ, the other kept in Cartesian (x, y) with `constraint rod distance(Bob, Pivot) - length = 0 m` solved via Lagrange multipliers and manifold projection (decision I1, Δt = 0.002 s). Both yield period 2.151 754 s against the elliptic integral 4 K(sin 30°)√(l/g) = 2.151 754 3 s; angles agree to 9 × 10⁻⁷ rad, rod length stays at 1 m to 1 × 10⁻¹³ m, and energy stays constant to 7 × 10⁻⁸ J.
:::

### Unilateral constraints and Signorini–Fichera complementarity

Floors, walls, and impenetrable bodies impose *inequality* boundaries g(𝐪) ≥ 0: the surface pushes to block interpenetration (λ ≥ 0) yet can never pull to prevent lift-off, and exerts zero force whenever a strict gap exists. Together, these three relations form the *Signorini–Fichera complementarity conditions* for a {{define:unilateral constraint}}:

g(𝐪) ≥ 0,   λ ≥ 0,   λ g(𝐪) = 0.  {#eq:unilateral}

Whenever contact is active (g = 0 and ġ = 0), persistence of contact requires the normal acceleration g̈ = A λ + b (where A = ∇gᵀ M⁻¹ ∇g > 0 is the inverse effective mass and b is the free acceleration without contact) to satisfy the acceleration-level *Linear Complementarity Problem (LCP)*:

g̈ = A λ + b ≥ 0,   λ ≥ 0,   λ g̈ = 0.

Because the frictionless Delassus matrix A is symmetric positive definite (even for m simultaneous contacts.), this LCP is strictly equivalent to minimizing the strictly convex quadratic functional ½ 𝛌ᵀ A 𝛌 + 𝐛ᵀ 𝛌 over the positive orthant 𝛌 ≥ 0—a classic theorem of convex optimization guaranteeing existence and uniqueness of the frictionless contact forces 𝛌 at every instant.

A sliding ladder illustrates the exact free-boundary detachment instant where λ(t) drops continuously to zero.

::: proof Detachment of a sliding ladder at two thirds its initial height
A straight rigid ladder of length 2l, mass m, centre of mass at its midpoint, and centroidal radius of gyration k (I = m k²) is released from rest at inclination θ₀ against a frictionless wall (x ≥ 0) and frictionless floor (y ≥ 0).

1. While both ends remain in contact, the midpoint sits at (x_G, y_G) = (l cos θ, l sin θ) with speed l |θ̇| and horizontal speed v_x = −l sin θ θ̇ = l sin θ |θ̇|.
2. Energy conservation (both smooth reactions do zero work) yields
   ½ m (l² + k²) θ̇² = m g l (sin θ₀ − sin θ)   ⇒   θ̇² = [2 g l/(l² + k²)] (sin θ₀ − sin θ).
3. The wall reaction N_w = m ẍ_G = m dv_x/dt is the sole horizontal force; thus N_w ≥ 0 while v_x increases, and N_w crosses zero precisely where v_x² attains its maximum.
4. Writing s = sin θ, we have v_x² = [2 g l³/(l² + k²)] s² (sin θ₀ − s). Maximizing s²(sin θ₀ − s) gives 2 s sin θ₀ − 3 s² = 0, i.e., s = (2/3) sin θ₀.
5. Since the top height is 2 l sin θ, detachment occurs at exactly two thirds of the initial height—remarkably independent of mass distribution k!
:::

::: figure ladder
{{svg:ch15.ladder}}
A 3 m ladder released from rest at 60° against a smooth wall and floor. Left: snapshots every 0.08 s before (blue) and after (pink) wall detachment at exactly two thirds the initial height (dashed). Right: normal wall reaction N_w(t) vanishing smoothly at t = 0.6291 s and top height y_{top}(t).
:::

::: sim
`worlds/book/LADDER_LEAVES_THE_WALL.scene` models a 3 m ladder (three 5 kg masses) with active-set unilateral multipliers and bisection event detection (Δt = 0.5 ms). Detachment occurs at t = 0.629 09 s and height 1.732 051 m (θ = 35.264 39°, closed form 35.264°); post-detachment horizontal speed locks at 1.304 189 m/s (closed form 1.304 190 m/s), with wall/floor gaps held within 3 × 10⁻¹⁰ m.
:::

### Painlevé's 1895 paradox: failure of the Delassus LCP under friction

Add dry Coulomb friction to a unilateral rigid-body constraint, and the frictionless guarantee of existence and uniqueness shatters completely. Paul Painlevé{{index:Painlevé, Paul}} uncovered this breakdown in 1895 with a single uniform rod of length 2l, mass m, and centroidal moment I = m l²/3 sliding on its lower tip A to the left (ẋ_A < 0) across a rough horizontal floor (μ > 0) while leaning to the right at angle θ.[@painleve1895]

With normal reaction N ≥ 0 upward and kinetic friction μ N rightward at A (offset −l (cos θ, sin θ) from G), the Newton–Euler equations read

m ẍ_G = μ N,   m ÿ_G = N − m g,   (m l²/3) θ̈ = N l (μ sin θ − cos θ).

Differentiating y_A = y_G − l sin θ twice gives ÿ_A = ÿ_G − l cos θ θ̈ + l sin θ θ̇². Eliminating ÿ_G and θ̈ yields the scalar friction-modified Delassus relation:

ÿ_A = (N/m) (1 + 3 cos² θ − 3 μ sin θ cos θ) − g + l ω² sin θ = (p/m) N + b,  {#eq:painleve}

where p(θ, μ) = 1 + 3 cos² θ − 3 μ sin θ cos θ is the effective normal inverse mass (now rendered *asymmetric* by rotational coupling through friction.) and b = l ω² sin θ − g is the free normal acceleration.

Notice that the floor's upward push and rightward friction exert opposing torques about G; when μ is sufficiently large, the clockwise frictional torque overwhelms the counterclockwise normal torque so violently that *pushing up harder on tip A accelerates tip A downward into the floor* (p < 0)! Minimizing the threshold μ > (1 + 3 cos² θ)/(3 sin θ cos θ) = (tan² θ + 4)/(3 tan θ) over θ ∈ (0, π/2) yields the exact Painlevé critical friction

μ_c = 4/3   at tan θ = 2   (θ = 63.43°).

Whenever (θ, μ) lies in the Painlevé region p < 0 ({{ref:fig:painleve}}), the complementarity conditions N ≥ 0, ÿ_A ≥ 0, N ÿ_A = 0 suffer catastrophic breakdown:

- *Non-existence (b < 0, e.g. slow spin ω = 0)*: lift-off (N = 0) yields ÿ_A = b < 0 (penetration into the floor), while sustained contact (ÿ_A = 0) demands N = −m b/p < 0 (an inadmissible adhesive pull). No finite normal force solves the rigid-body equations.
- *Non-uniqueness (b > 0, rapid spin)*: both free lift-off (N = 0, ÿ_A = b > 0) and sustained sliding (N = −m b/p > 0, ÿ_A = 0) satisfy every rigid-body equation and complementarity constraint simultaneously.

::: figure painleve
{{svg:ch15.painleve}}
Painlevé instability boundary μ = (tan² θ + 4)/(3 tan θ) for a uniform slender rod sliding away from its centre of mass. Above the curve (p < 0), the friction-coupled Delassus scalar turns negative, destroying existence (b < 0) or uniqueness (b > 0) of rigid-body accelerations; the minimum lies at μ_c = 4/3, θ = 63.43°.
:::

How does nature resolve Painlevé's paradox? Regularizing the rigid floor by a stiff elastic contact of compliance 1/k (N = k max(0, −y_A)) introduces a fast boundary-layer timescale τ_k ~ √(m/k) ≪ 1.[@cheesman2021painleve] On the fast timescale inside the non-existence regime (b < 0, p < 0), penetration obeys m ÿ_A ≈ −k |p| y_A—exponentially growing *self-locking (jamming)*! The normal force spikes to O(√k) in duration O(1/√k), delivering a finite tangential impulse that instantaneously arrests the sliding velocity ẋ_A → 0 (converting slip to stick or liftoff): a phenomenon known as *impact without collision* (or tangential impact). As k → ∞, smooth compliant trajectories converge to a measure differential inclusion with a Dirac-delta impulse at the onset of Painlevé jamming.

::: sim
No current `.scene` file models rigid Painlevé jamming directly because degree-1 Rayleigh dissipation in the base compiler requires velocity isotropy (A19.10) and cannot read a unilateral multiplier N; compliant contact regularization with smoothed friction implements the finite-k fast-slow dynamics directly.
:::

## Convex geometry and Hertzian elastodynamic contact {#sec:touch}

Resolving stiff or compliant contact between arbitrary three-dimensional solids requires two mathematical tools: a geometric algorithm determining whether two shapes intersect (and their minimum penetration depth), and an elastic constitutive law mapping indentation depth δ to normal force F(δ).

### Separating hyperplanes and Minkowski differences

A subset C ⊂ ℝⁿ is a {{define:convex set|convex}} set if (1 − t) 𝐱 + t 𝐲 ∈ C for all 𝐱, 𝐲 ∈ C and t ∈ [0, 1]. The foundation of collision detection is the geometric Hahn–Banach theorem for disjoint closed convex sets.[@boyd2004convex, §2.5.1]

::: proof The separating hyperplane theorem
Let C, D ⊂ ℝⁿ be non-empty, closed, disjoint convex sets with D compact. Then there exist a non-zero vector 𝐚 ∈ ℝⁿ and scalar b ∈ ℝ such that 𝐚 · 𝐱 > b for all 𝐱 ∈ D and 𝐚 · 𝐲 < b for all 𝐲 ∈ C.

1. Because D is compact and C is closed, the continuous distance function (𝐱, 𝐲) ↦ |𝐱 − 𝐲| attains a strictly positive global minimum at some pair (𝐝, 𝐜) ∈ D × C. Set 𝐚 = 𝐝 − 𝐜 ≠ 0.
2. Suppose some 𝐱 ∈ D satisfied 𝐚 · (𝐱 − 𝐝) < 0. By convexity, 𝐝(t) = 𝐝 + t(𝐱 − 𝐝) ∈ D for t ∈ [0, 1], and f(t) = |𝐝(t) − 𝐜|² = |𝐚 + t(𝐱 − 𝐝)|² has derivative f′(0) = 2 𝐚 · (𝐱 − 𝐝) < 0, yielding a point in D strictly closer to 𝐜 than 𝐝—contradicting step 1. Thus 𝐚 · 𝐱 ≥ 𝐚 · 𝐝 on D.
3. By identical reasoning on C, 𝐚 · 𝐲 ≤ 𝐚 · 𝐜 on C.
4. Setting b = ½ 𝐚 · (𝐜 + 𝐝) gives 𝐚 · 𝐱 − b ≥ ½|𝐚|² > 0 on D and 𝐚 · 𝐲 − b ≤ −½|𝐚|² < 0 on C.
:::

For convex polygons (and polyhedra), the infinite search over directions 𝐚 reduces to a finite test via the *Minkowski difference* E = D − C = {𝐱 − 𝐲 : 𝐱 ∈ D, 𝐲 ∈ C}: two sets are disjoint if and only if 0 ∉ E.

::: proof The Separating Axis Theorem (SAT) for convex polygons
1. E = D − C is convex (convex combinations of differences are differences of convex combinations) and is itself a convex polygon whose edges are parallel to edges of D or C.
2. Every convex polygon is the intersection of the closed half-planes bounded by its supporting edge lines: E = {𝐳 : 𝐦_k · 𝐳 ≥ h_k for all edges k}.
3. If C ∩ D = ∅, then 0 ∉ E, so at least one edge inequality fails at 𝐳 = 0, giving an edge normal 𝐦 of C or D with h > 0 such that 𝐦 · (𝐱 − 𝐲) ≥ h > 0 for all 𝐱 ∈ D, 𝐲 ∈ C.
4. Hence the scalar intervals 𝐦 · D and 𝐦 · C are disjoint along at least one edge normal of C or D.
:::

In ℝ², checking the edge normals of both polygons suffices ({{ref:fig:sat}}); in ℝ³, the boundary faces of the Minkowski difference polytope D − C are either faces of D, negated faces of C, or parallelograms spanned by one edge of D and one edge of C—yielding the exact finite SAT candidate set (face normals of both bodies plus all pairwise edge cross-products, fifteen axes for two boxes).[@gottschalk1996obbtree, §5] When shapes overlap (0 ∈ E), the minimum penetration vector corresponds to the face of ∂E closest to the origin.

::: figure sat
{{svg:ch15.separating_axis}}
Separating axis test for a disjoint square and triangle in ℝ². Projecting both polygons onto all five distinct edge normals reveals strictly positive gaps along the square normal (1, 0) (gap 0.900) and one triangle normal (0.974, 0.225) (gap 0.697), certifying non-intersection.
:::

### Hertz's nonlinear elastic contact and the rigid-body limit

In January 1881, at age twenty-three, Heinrich Hertz{{index:Hertz, Heinrich}} solved the three-dimensional linear elastostatic boundary-value problem for two curved elastic solids pressed together by normal load F (published 1882).[@hertz1882]{{chronology:hertz1882}} For two spheres of radii R₁, R₂, Young's moduli E₁, E₂, and Poisson's ratios ν₁, ν₂, define the reduced radius and reduced modulus

1/R_r = 1/R₁ + 1/R₂,   1/E_r = (1 − ν₁²)/E₁ + (1 − ν₂²)/E₂.

Matching surface displacements across an elliptical (here circular) contact patch of radius a under a semi-ellipsoidal pressure profile p(r) = p₀ √(1 − r²/a²) yields Hertz's exact laws:[@johnson1985contact, §§4.2, 11.1]

a = (3 F R_r/(4 E_r))^{1/3},   δ = a²/R_r,   F(δ) = (4/3) E_r √R_r δ^{3/2}.

Unlike a linear spring, Hertzian stiffness dF/dδ ∝ √δ vanishes at first touch and hardens nonlinearly as the contact patch expands. Integrating F(δ) gives the conservative elastic potential energy

V(δ) = (8/15) E_r √R_r δ^{5/2}.  {#eq:hertz-energy}

Equating initial relative kinetic energy ½ m_r v² (with reduced mass m_r = m₁ m₂/(m₁ + m₂)) to V(δ_m) determines the maximum indentation δ_m and exact impact duration T:

δ_m = (15 m_r v²/(16 E_r √R_r))^{2/5},  {#eq:hertz-approach}

T = 2.9433 δ_m/v = 2.8683 (m_r²/(R_r E_r² v))^{1/5}.  {#eq:hertz-time}

::: proof Exact Euler Beta-function integral for Hertzian contact duration
1. Conservation of energy ½ m_r (dδ/dt)² + (8/15) E_r √R_r δ^{5/2} = ½ m_r v² reduces via equation {{num:eq:hertz-approach}} to (dδ/dt)² = v² [1 − (δ/δ_m)^{5/2}].
2. By symmetry of compression and restitution, T = 2 (δ_m/v) ∫_0^1 dx/√(1 − x^{5/2}).
3. Setting y = x^{5/2} (dx = (2/5) y^{−3/5} dy) transforms the quadrature into Euler's Beta function:
   T = (4/5)(δ_m/v) ∫_0^1 y^{−3/5} (1 − y)^{−1/2} dy = (4/5)(δ_m/v) B(2/5, 1/2) = (4/5)(δ_m/v) Γ(2/5) Γ(1/2)/Γ(9/10).
4. Evaluating Γ(2/5) = 2.218 16, Γ(1/2) = √π = 1.772 45, and Γ(9/10) = 1.068 63 gives 4/5 × 3.679 11 = 2.943 29 δ_m/v.
:::

::: forms Hertz, "Ueber die Berührung fester elastischer Körper" (1882; English trans. 1896)
For two steel spheres of radius 25 mm colliding at 10 mm/s, Hertz computed contact radius a_m = 0.13 mm and impact duration T = 0.00038 s; scaled to Earth-sized steel spheres at the same 10 mm/s speed (T ∝ R), contact lasts "nearly 27 hours."[@hertz1882, 171; @hertz1896miscellaneous, 162]
::: modern
With standard handbook steel constants (E = 2.0 × 10¹¹ Pa, ν = 0.3, ρ = 7850 kg/m³ ⇒ E_r = 1.0989 × 10¹¹ Pa, m_r = 0.2569 kg), equations {{num:eq:hertz-approach}}–{{num:eq:hertz-time}} give δ_m = 1.309 μm, a = 0.128 mm, and T = 385.3 μs (within 1.4% of Hertz's unstated steel constants, {{ref:fig:hertz}}).
:::

::: figure hertz
{{svg:ch15.hertz}}
Hertzian elastic impact of two 25 mm steel spheres at approach speeds 0.01, 0.1, and 1.0 m/s. Left: normalized contact force F/F_max versus normalized time t/T collapses onto one universal curve across two decades of speed. Right: contact duration T ∝ v^{−1/5} on log–log axes against handbook theory (solid), Hertz's empirical steel formula (dashed), and his 0.00038 s benchmark (ring).
:::

::: sim
`worlds/book/HERTZ_STEEL_BALLS.scene` evolves three steel-sphere pairs in centre-of-mass and gap coordinates with smooth ramp overlap (s = 10⁻¹⁰ m) and Hertz potential V = (8/15) E_r √R_r δ^{5/2} via emitted C99 Störmer–Verlet at Δt = 20 ns:

| approach speed v | T (run) | T (eq. {{num:eq:hertz-time}}) | δ_m (run) | peak force F_max |
|---|---|---|---|---|
| 0.01 m/s | 385.259 μs | 385.259 μs | 1.308 95 μm | 24.5 N |
| 0.10 m/s | 243.082 μs | 243.082 μs | 8.258 90 μm | 389 N |
| 1.00 m/s | 153.375 μs | 153.375 μs | 52.110 2 μm | 6162 N |

Duration matches equation {{num:eq:hertz-time}} to 1 part in 10⁸, and energy restitution equals 1 to 2 parts in 10¹⁰.
:::

### From discrete contact forces to the Cauchy stress tensor {#sec:cauchy-stress}

Hertz's analysis replaced point contact by a continuous pressure distribution p(r) over a small patch; inside any continuous solid or fluid, neighbouring material elements transmit both normal pressures and tangential shear tractions across every internal cut plane. In 1822 Augustin-Louis Cauchy proved that the surface traction vector 𝐭(𝐱, 𝐧) (force per unit area acting on the material behind a plane with outward unit normal 𝐧) is a *linear* function of 𝐧 determined completely by nine components of a symmetric second-rank tensor—the *Cauchy stress tensor* 𝛔(𝐱).

::: proof Cauchy's tetrahedron theorem and symmetry of the stress tensor
1. *Linearity in the normal 𝐧 (Cauchy's tetrahedron).* Cut an infinitesimal right tetrahedron of side scale h out of a continuous body, bounded by three coordinate faces perpendicular to −𝐞₁, −𝐞₂, −𝐞₃ of areas dA₁, dA₂, dA₃ and an oblique face of area dA with outward unit normal 𝐧 = (n₁, n₂, n₃). Elementary projection geometry gives dA_j = n_j dA (j = 1, 2, 3), while the tetrahedron volume scales as dV = ⅓ h dA. Let 𝐭^{(j)} = −𝐭(−𝐞_j) = (σ_{1j}, σ_{2j}, σ_{3j}) be the traction vector on the j-th coordinate plane. Balancing linear momentum on the tetrahedron (body force density 𝐛, acceleration 𝐚) gives

   𝐭(𝐧) dA − ∑_{j=1}^3 𝐭^{(j)} dA_j + ρ (𝐛 − 𝐚) dV = 0.

   Divide every term by dA and take the limit h → 0: the volume term ρ (𝐛 − 𝐚) (h / 3) vanishes as O(h), leaving the exact linear traction law

   t_i(𝐧) = ∑_{j=1}^3 σ_{ij} n_j   (𝐭 = 𝛔 𝐧).  {#eq:cauchy-traction}

2. *Symmetry σ_{ij} = σ_{ji} from local angular momentum balance.* Isolate an infinitesimal axis-aligned cube of side h and volume h³ centred at 𝐱. The shear stress σ_{yx} acting on the +x and −x faces (area h², lever arm ±h/2) exerts a couple +h³ σ_{yx} about the z axis, while the shear stress σ_{xy} acting on the +y and −y faces exerts an opposing couple −h³ σ_{xy}. Because the rotational inertia of the cube scales as I ~ ρ h⁵, angular momentum balance reads

   (σ_{yx} − σ_{xy}) h³ + O(h⁴) = I α_z = O(h⁵).

   Dividing by h³ and sending h → 0 forces σ_{yx} = σ_{xy}, and repeating about the x and y axes establishes σ_{ij} = σ_{ji} identically—reducing the nine stress components to six independent fields! Applying Gauss's divergence theorem to ∫_{∂Ω} σ_{ij} n_j dA = ∫_Ω (∂σ_{ij}/∂x_j) dV immediately turns Newton's second law into Cauchy's universal continuum equation of motion ρ a_i = ∂σ_{ij}/∂x_j + ρ b_i—governing both the viscous fluids of Chapter 16 (σ_{ij} = −p δ_{ij} + 2 μ S_{ij}) and the elastic solids of Chapter 31 (σ_{ij} = λ (∇·𝐮) δ_{ij} + 2 μ ε_{ij}).
:::

Hertz's elastostatic derivation rests on a sharp separation of timescales: the impact duration T must greatly exceed the transit time τ_w = 2 R/c_s required for longitudinal elastic waves (speed c_s = √(E/ρ) ≈ 5960 m/s in steel[@crc-sound]) to equilibrate stresses across the sphere. Remarkably, the dimensionless ratio

T / τ_w ∼ (c_s / v)^{1/5}

is completely independent of sphere radius R! For steel at v = 0.01 m/s, τ_w = 8.4 μs while T = 385 μs (T/τ_w ≈ 46), validating Hertz's quasi-static theory (with only a tiny fraction of energy lost to post-impact elastic ringing). Conversely, taking the formal limit E_r → ∞ at fixed density sends c_s → ∞, T ∝ E_r^{−2/5} → 0, and δ_m → 0 while preserving finite momentum transfer. The rigid body is literally this singular limit of infinite acoustic wave speed—a limit that cleanly preserves total impulse yet discards internal elastic dynamics, leaving restitution e as an external constitutive parameter and opening the door to Painlevé's non-existence whenever dry friction meets rigid geometry. Handling dozens or thousands of such unilateral constraints simultaneously requires systematic matrix complementarity solvers, the subject of Interlude C.

## Problems

::: problem repose-angles computational
★ Compute the angles of repose arctan μ_s for Coulomb's Article 9 oak trials at 0.5 s, 2 s, and 2 h of rest, and the constant-speed sliding inclination for μ_k = 1/9.5.
::: shows
arctan(586/2474) = 13.3°, arctan(1106/2474) = 24.1°, arctan(1116/2474) = 24.3°; steady sliding occurs at arctan(1/9.5) = 6.0°.
:::

::: problem sled-viscous derivation
★★ Replace Coulomb's constant sliding friction on a sled pulled from rest by constant weight P with linear viscous drag F = β v. Solve for x(t) explicitly and prove that the half-course time ratio (t₂ − t₁)/t₁ strictly exceeds √2 − 1 for every positive driving weight, approaching 1 in the heavily damped limit L ≫ M P/β².
::: shows
With v_T = P/β and τ = M/β, x(t) = v_T[t − τ(1 − e^{−t/τ})]. Because acceleration decreases strictly with speed, the sled covers the second half more slowly relative to the first than under uniform acceleration, so (t₂ − t₁)/t₁ ∈ (√2 − 1, 1), tending to 1 once v(t) saturates at v_T well before L/2.
:::

::: problem stronge-paradox derivation
★★★ Consider a planar rigid slender rod of mass m, length 2l, and centroidal inertia I = m l²/3 falling without rotation (v_x = 0, v_y = −v₀ < 0, ω = 0) at inclination θ onto a rough horizontal floor (friction μ). Form the 2 × 2 contact Delassus matrix relating normal and tangential contact velocity increments (Δv_n, Δv_t) to contact impulses (P, J). Assuming continuous sliding during the blow (J = −μ P) with Newton's kinematic restitution e_N = 1, show that for suitable (θ, μ) the post-impact kinetic energy K_f strictly exceeds the initial energy K₀ = ½ m v₀², whereas Stronge's energetic law e_* = 1 guarantees K_f ≤ K₀ identically.
::: shows
The contact inverse mass matrix has diagonal entries W_{nn} = (1 + 3 cos² θ)/m, W_{tt} = (1 + 3 sin² θ)/m, and off-diagonal coupling W_{nt} = −(3 sin θ cos θ)/m. During unidirectional slip with dJ = −μ dP, dv_n/dP = W_{nn} − μ W_{nt} = [1 + 3 cos² θ + 3 μ sin θ cos θ]/m; if slip reverses mid-impact (crossing s = 0 during restitution when μ exceeds the reversal threshold), dv_n/dP jumps *downward* during restitution, forcing Newton's v_n(P_f) = −v_n(0) to deliver a larger restitution impulse P_r > P_c whose positive normal work ∫_{P_c}^{P_f} v_n dP exceeds |W_{comp}| + |W_t| and injects net kinetic energy. Under Stronge's law W_{rest} = −e_*² W_{comp}, ΔK = W_t + (1 − e_*²) W_{comp} ≤ 0 holds unconditionally.
:::

::: problem bounce-total computational
★ For a glass sphere (e = 15/16) dropped from h₀ = 0.5 m under g = 9.81 m/s², evaluate the Zeno accumulation time T, determine the bounce index n at which apex height first drops below 1 mm, and calculate what fraction of T remains for all infinitely many subsequent bounces.
::: shows
T = 0.3191 × 31 = 9.89 s. Solving (15/16)^{2n} × 0.5 < 0.001 yields n ≥ 49. The first 49 flights consume 9.46 s, leaving only 0.43 s (4.3% of T) for all remaining bounces.
:::

::: problem ladder-mass derivation
★★ Generalize the sliding-ladder proof to an asymmetric ladder whose centre of mass sits at distance c ≠ l from the foot (still with total length 2l and centroidal inertia m k²). Derive the equation determining the wall-detachment angle θ_* and show that the universal two-thirds rule sin θ_* = (2/3) sin θ₀ holds if and only if c = l.
::: shows
The centre of mass traces ((2l − c) cos θ, c sin θ), so energy conservation gives θ̇² = 2 g c (sin θ₀ − sin θ)/[(2l − c)² sin² θ + c² cos² θ + k²]. Maximizing v_x² = (2l − c)² sin² θ θ̇² requires differentiating s²(sin θ₀ − s)/[c² + k² + 4l(l − c) s²]; the denominator loses s-dependence if and only if l − c = 0.
:::

::: problem painleve-check computational
★★ Evaluate the Painlevé scalar p(θ, μ) of equation {{num:eq:painleve}} for a uniform rod at θ = 60° sliding with μ = 1.5. Determine the complete set of rigid-body complementarity solutions for (a) ω = 0 and (b) ω = √(2 g/(l sin 60°)).
::: shows
p = 1 + 3(1/4) − 3(1.5)(√3/2)(1/2) = 1.75 − 1.9486 = −0.1986 < 0. (a) At ω = 0, b = −g < 0: zero rigid-body solutions (Painlevé jamming). (b) At l ω² sin 60° = 2 g, b = +g > 0: two solutions coexist—lift-off (N = 0, ÿ_A = g) and sliding (N = −m g/p = 5.036 m g, ÿ_A = 0).
:::

::: problem sat-triangles derivation
★ Prove that two convex polygons with mutually parallel pairs of edges require testing half as many SAT axes, and construct two disjoint triangles in ℝ² separated by exactly one of their six edge normals.
::: shows
Antiparallel normals yield identical interval projections up to reflection. Two slender acute triangles positioned in a near-parallel scissors overlap with vertices almost grazing opposite long hypotenuses overlap along five normals and separate solely along the shared nearly-touching edge normal.
:::

::: problem hertz-scaling estimate
★★★ Using Hertz's impact law {{num:eq:hertz-time}}, show that the quasi-static validity ratio T/τ_w = c_s T/(2 R) depends exclusively on the dimensionless Mach number M = v/c_s and Poisson's ratio ν, independent of radius R. Evaluate the speed v at which T/τ_w drops to 10 for steel spheres (c_s = 5960 m/s, ν = 0.3).
::: shows
Substituting m_r = (2/3)π ρ R³, R_r = R/2, and E_r = ρ c_s²/[2(1 − ν²)] into equation {{num:eq:hertz-time}} cancels R identically, giving T/τ_w = C(ν) (c_s/v)^{1/5} with C(0.3) ≈ 2.8683 × [(8/9) π² (1 − ν²)²]^{1/5} ≈ 4.65 (at v = 0.01 m/s, (5960/0.01)^{1/5} = 14.3 gives ~46 after exact factor 2R). Scaling from T/τ_w = 46 at 0.01 m/s gives T/τ_w = 10 at v = 0.01 × (4.6)⁵ ≈ 20.6 m/s—well above typical laboratory bounce speeds, yet exceeded in ballistic impacts where elastodynamic stress waves dominate.
:::

## Notes and references

- Guillaume Amontons (1699) [@amontons1699] and Ian M. Hutchings's archival analysis of Amontons and La Hire [@hutchings2021amontons].
- Charles-Augustin Coulomb, *Théorie des machines simples* (1785; Bachelier, 1821), Chapters 1–2 [@coulomb1785machines].
- F. P. Bowden and D. Tabor, *The Friction and Lubrication of Solids* (Oxford, 1950), Chapter 1 [@bowden1950].
- Gaston Darboux, "Étude géométrique sur les percussions et le choc des corps" (1880) [@darboux1880]; W. J. Stronge, *Impact Mechanics* (Cambridge, 2000) on energetic restitution and Kane's paradox.
- Paul Painlevé, "Sur les lois du frottement de glissement," *C. R. Acad. Sci.* 121 (1895) [@painleve1895], and Noah Cheesman, S. John Hogan, and Kristian Uldall Kristiansen, "The geometry of the Painlevé paradox" (2021) [@cheesman2021painleve].
- Heinrich Hertz, "Ueber die Berührung fester elastischer Körper" (1882; English trans. 1896) [@hertz1882; @hertz1896miscellaneous], and K. L. Johnson, *Contact Mechanics* (Cambridge, 1985), Chapters 4 and 11 [@johnson1985contact].
- Stephen Boyd and Lieven Vandenberghe, *Convex Optimization* (Cambridge, 2004), §2.5.1 [@boyd2004convex], and S. Gottschalk, M. C. Lin, and D. Manocha, "OBBTree" (1996) [@gottschalk1996obbtree].
