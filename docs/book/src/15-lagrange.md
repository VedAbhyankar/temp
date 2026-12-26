# Lagrange

The chain of {{ref:ch:14}} moved along one line, and each of its masses had one coordinate and one equation of Newton's. Most systems are held by constraints that tie their coordinates together. Hang a second pendulum from the bob of the first: two bobs of 1 kg, two light rods of 1 m, the upper rod pinned at its top. Constraint forces, each found from the condition it keeps, can hold such a thing together. Each rod is a constraint, kept by a pull with no law of its own, found at each instant from the condition that the rod keeps its length. Newton's second law for the two bobs in a plane is four equations, one for each bob along each axis, and they hold six unknowns: the four components of the bobs' accelerations and the two pulls of the rods. The two conditions of the rods make the count even, and the motion can be found. Yet the motion has two numbers in it, the angle of each rod from the vertical. Four equations and two conditions have been written to find two angles, and the pulls that were found along the way are of no further use: they do no work, and each step that computes them must also correct the small stretch its own error has put into the rods. A third rod would add three unknowns and a condition, a chain of ten rods thirty.

The question of this chapter is whether the motion can be written in the two angles alone, with the rods' pulls never appearing, and whether one rule gives the motion of every system in whatever coordinates suit it. The answer is Lagrange's, and the chapter follows it in the logical order: the principle that removes the forces of constraint, the equations it gives, their meaning as a statement about whole paths, and their power in coordinates that move or turn, with the history entering where each idea did.

::: sim
{{session}}
>>> from book_figures import ch15
>>> from book_figures.ch0_marks import number
{{/session}}

Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch15.py` on `physics/analytical` and the presets' runs (`simulation/presets/tier10.py`), read through `simulation.run_cache`. The pull is the planet's at its surface, G M/R² = {{eval:number(ch15.ground_g(), 6)}} m/s², and the rods, wires and hoops of the chapter hang in it (A5.27).
:::

## Work the rods do not do {#sec:virtual}

The forces of constraint drop out of the motion because they do no work on any motion the constraints allow; for a single condition the force lies along the row of the condition, at right angles to every velocity the condition permits. Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}} made the observation into a principle of dynamics in his *Traité de dynamique* of 1743.[@alembert1743] Write Newton's second law for each body i of a system as Fᵢ + Rᵢ − mᵢ aᵢ = 0, where Fᵢ is the applied force, the planet's pull or a spring's, and Rᵢ the force of the constraints on it. A *virtual displacement* δxᵢ is a set of small displacements of the bodies, one for each, that the constraints allow at a fixed instant: the rods keep their lengths under it, and time is held still. The constraints' forces do no work on it, Σ Rᵢ · δxᵢ = 0, and so, for every virtual displacement,

Σ_i (F_i − m_i a_i) · δx_i = 0.  {#eq:dalembert}

This is *d'Alembert's principle*.{{index:d'Alembert's principle}} It holds the same information as Newton's second law with the constraints' forces eliminated, and it holds one equation for each independent way the system can move.

The system's places are fixed by a few numbers, its *generalized coordinates* q₁, …, qₙ: for the double pendulum, the two angles θ₁ and θ₂. Each body's place is a function of them, and of time if the constraints move, xᵢ = xᵢ(q, t). A virtual displacement is a change of the q at a fixed time, δxᵢ = Σₖ (∂xᵢ/∂qₖ) δqₖ, and the δqₖ are now free, since every change of the angles is allowed by rods that keep their lengths. Equation {{num:eq:dalembert}} becomes Σₖ [Σᵢ (Fᵢ − mᵢ aᵢ) · ∂xᵢ/∂qₖ] δqₖ = 0 for every choice of the δqₖ, so each bracket is zero:

Σ_i m_i a_i · ∂x_i/∂q_k = Σ_i F_i · ∂x_i/∂q_k = Q_k,  {#eq:generalized}

for each k. The right side, Qₖ, is the *generalized force* along qₖ, the work the applied forces do per unit change of qₖ. Where the applied forces come from a potential energy U(x), Qₖ = −∂U/∂qₖ.

The left side can be written through the kinetic energy T = ½ Σ mᵢ vᵢ · vᵢ, by two identities Lagrange proved. The velocity is vᵢ = Σₖ (∂xᵢ/∂qₖ) q̇ₖ + ∂xᵢ/∂t, which is linear in the rates q̇ₖ with coefficients that depend on the q and t alone. The first identity reads the coefficient off: ∂vᵢ/∂q̇ₖ = ∂xᵢ/∂qₖ. The second says that differentiating along the motion and differentiating with respect to a coordinate commute: d/dt (∂xᵢ/∂qₖ) = ∂vᵢ/∂qₖ, since both sides are Σⱼ (∂²xᵢ/∂qⱼ∂qₖ) q̇ⱼ + ∂²xᵢ/∂t∂qₖ and mixed partial derivatives of a smooth function are equal. Then, by the product rule,

aᵢ · ∂xᵢ/∂qₖ = d/dt (vᵢ · ∂xᵢ/∂qₖ) − vᵢ · d/dt (∂xᵢ/∂qₖ) = d/dt (vᵢ · ∂vᵢ/∂q̇ₖ) − vᵢ · ∂vᵢ/∂qₖ,

and vᵢ · ∂vᵢ/∂q̇ₖ is ∂(½ vᵢ · vᵢ)/∂q̇ₖ. Multiplied by mᵢ and summed over the bodies, the left side of equation {{num:eq:generalized}} is d/dt (∂T/∂q̇ₖ) − ∂T/∂qₖ. With Qₖ = −∂U/∂qₖ, and U independent of the rates, the whole collects into one function, the {{define:Lagrangian}} L = T − U:

d/dt (∂L/∂q̇ₖ) − ∂L/∂q_k = 0,  k = 1, …, n.  {#eq:euler-lagrange}

These are the *Euler-Lagrange equations*. Joseph-Louis Lagrange{{index:Lagrange, Joseph-Louis}} set them out in the *Méchanique analitique* of 1788, a treatise whose Avertissement announces its method: "On ne trouvera point de Figures dans cet Ouvrage. Les méthodes que j'y expose ne demandent ni constructions, ni raisonnemens géométriques ou méchaniques, mais seulement des opérations algébriques, assujetties à une marche régulière & uniforme".[@lagrange1788, Avertissement, vi] No figures are to be found in the work, the methods requiring no constructions and no geometrical or mechanical reasoning, only algebraic operations subject to a regular and uniform procedure. Lagrange wrote his kinetic energy as T and his potential as V, his coordinates as ξ, ψ, φ, and his rates as differentials, dξ/dt; the equations of his Second Part, Section IV, are equation {{num:eq:euler-lagrange}} in those letters.[@lagrange1788, Seconde partie, sect. IV] What carries over unchanged is the procedure: write T and V in any coordinates that fix the system, and differentiate. What the modern form adds is the name L for the difference T − V, which Lagrange did not use, and the reading of the equations as the stationary point of an integral of L, taken up in {{ref:sec:action}}.

For one free body in Cartesian coordinates, T = ½ m ẋ · ẋ and U = U(x), ∂L/∂ẋ = m ẋ and ∂L/∂x = −∇U, and equation {{num:eq:euler-lagrange}} is m ẍ = −∇U: Newton's second law. The Lagrangian holds nothing Newton's laws do not, for forces with a potential and constraints that do no work. It holds them in any coordinates, and it holds the constraints in the coordinates themselves.

::: sim
`LagrangianSystem` in `physics/analytical/lagrangian.py` takes the places xᵢ(q, t) and the masses, writes T from them, and takes U(q, t) from the potential given (A10.2). Every U of the chapter is the planet's pull on each mass at its place, `planet_pull` (A5.27). `tests/test_tier10_newton_limit.py` checks the limit of the last paragraph every step for two bodies in mutual gravitation: their accelerations from equation {{num:eq:euler-lagrange}} agree with Newton's within their ranges.
:::

## The double pendulum in two lines {#sec:double}

The double pendulum's places, with the upper pin at the origin and the angles measured from straight down, are x₁ = ℓ (sin θ₁, −cos θ₁) and x₂ = x₁ + ℓ (sin θ₂, −cos θ₂). From them T, and U from the planet's pull at each bob; equation {{num:eq:euler-lagrange}} does the rest. The rods' pulls never appear, and the constraint lives in the coordinates: no choice of the two angles can stretch a rod.

Near the bottom the motion is small, and the equations become linear. Expanded about the place of rest, T is ½ q̇ᵀ M q̇ with M the *mass matrix* of the coordinates, and U is ½ qᵀ K q with K the matrix of U's second derivatives; for the double pendulum with equal bobs m on equal rods ℓ, at the bottom,

M = m ℓ² [[2, 1], [1, 1]],   K = m g ℓ [[2, 0], [0, 1]].  {#eq:double-mk}

The equations are M q̈ = −K q. A motion in which every coordinate swings at one frequency, q = a cos ωt, is a *normal mode*, the same idea as the normal modes of {{ref:ch:14}}'s chain, and it needs (K − ω² M) a = 0, which has a solution a other than zero only where det(K − ω² M) = 0. Here that is 2(2 − λ)(1 − λ) − λ² = λ² − 4λ + 2 = 0 in λ = ω² ℓ/g, so λ = 2 ∓ √2, and ω² = (2 ∓ √2) g/ℓ. In the planet's pull at its surface the proven roots put the slow mode at {{eval:number(ch15.mode_frequency(0), 6)}} rad/s, with θ₂ = {{eval:number(ch15.mode_ratio(0), 6)}} θ₁, the rods swinging the same way with the lower farther out, and the fast mode at {{eval:number(ch15.mode_frequency(1), 6)}} rad/s, with θ₂ = {{eval:number(ch15.mode_ratio(1), 6)}} θ₁, the rods swinging against each other ({{ref:fig:modes}}). The closed forms are the uniform field's, √((2 ∓ √2) g/ℓ), and the planet's pull, which weakens over a rod's length by a share of order ℓ/R, {{eval:number(ch15.rod_share(), 2)}} for a rod of 1 m, moves the proven roots by no more than that.

::: figure modes
{{svg:ch15.modes_figure}}
A double pendulum swings in two normal modes, each at a frequency of its own, and any small swing is a sum of the two. Left: the slow mode, both rods to one side, the lower at √2 times the upper's angle. Right: the fast mode, the rods to opposite sides. The solid rods are one extreme of the swing and the dashed rods the other, half a period later; the amplitude is drawn at 12° of the upper rod, larger than a small swing, for the eye. The frequencies are the proven roots of det(K − ω² M) = 0 in the planet's pull.
:::

Turned upside down, the same pendulum has a place of rest with both rods straight up, and det(K − λM) = 0 there has two roots below zero, λ = {{eval:number(ch15.upside_down_roots()[1], 6)}} and {{eval:number(ch15.upside_down_roots()[0], 6)}} per s². A root below zero gives a motion that grows as e^{√(−λ) t} in place of swinging, so the upright pendulum falls whichever way it is nudged.

::: sim
`modes.normal_modes` in `physics/analytical/modes.py` finds each root of det(K − ω² M) = 0 in floats and proves it: the determinant, worked in quantities at the two ends of a narrow bracket, has surely opposite signs there (A10.8). M comes from the places as Σ m Jᵀ J, J = ∂x/∂q by one seed per coordinate (A10.2), and K from U by nested dual numbers ({{ref:sec:duals}}). A triple pendulum is three lines of places, and its roots are λ g/ℓ with λ³ − 9λ² + 18λ − 6 = 0 (`tests/test_tier10_modes.py`). [Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS) runs the pendulum at large swings, where the two modes no longer describe it.
:::

## Why minus {#sec:minus}

The Lagrangian is the kinetic energy less the potential energy, and the sign is no convention. Write L = T + U for a ball in the pull near the ground, U = m g y. Then ∂L/∂y = m g, ∂L/∂ẏ = m ẏ, and equation {{num:eq:euler-lagrange}} gives m ÿ = +m g: the ball falls up, at {{eval:number(ch15.ground_g(), 6)}} m/s². The minus sign is what makes the slope of the potential a force pointing downhill. A pendulum with L = T + U, let go 5° from the bottom, swings away from the bottom as an upright pendulum falls. The world of L = T + U is the world of a potential energy turned upside down, every valley a hilltop.

::: sim
`set_lagrangian_sign` keeps L = T + U as a flagged what-if, a system of sign −1 (A10.1); `tests/test_simulation_systems.py` runs the pendulum let go at 5° and finds it swinging away from the bottom.
:::

## One number for a whole path {#sec:action}

Equation {{num:eq:euler-lagrange}} has a second reading, older in its origins than Lagrange's treatise and more general. Take a system that is at $q_a$ at the time $t_a$ and at $q_b$ at $t_b$, and among all the paths q(t) between those two events, consider the integral

S[q] = ∫_{t_a}^{t_b} L(q, q̇, t) dt,  {#eq:action}

the {{define:action}} of the path. It is one number for each path: the integral of the difference of the kinetic and potential energies, step by step along it. The claim is that the path the system follows makes S *stationary*: a small change of the path changes S by nothing to first order.

Change the path by δq(t), a smooth function that vanishes at $t_a$ and $t_b$, so that the ends stay fixed. To first order the integrand changes by (∂L/∂q) δq + (∂L/∂q̇) δq̇, with δq̇ = d(δq)/dt. The second term is integrated by parts, ∫ (∂L/∂q̇) (d δq/dt) dt = [(∂L/∂q̇) δq] − ∫ (d/dt ∂L/∂q̇) δq dt, and the bracket is zero because δq vanishes at both ends. So

δS = ∫_{t_a}^{t_b} (∂L/∂q − d/dt ∂L/∂q̇) δq dt.  {#eq:variation}

If the path obeys equation {{num:eq:euler-lagrange}}, the integrand is zero and δS = 0. The converse needs a lemma, the *fundamental lemma of the calculus of variations*: if a continuous function f(t) has ∫ f η dt = 0 for every smooth η that vanishes at the ends, then f is zero everywhere. Suppose f(t₀) > 0 at some t₀ inside. By continuity f > f(t₀)/2 on some stretch (t₀ − h, t₀ + h). Choose η to be (t − t₀ + h)²(t₀ + h − t)² on that stretch and zero outside it: it is smooth enough, it vanishes at the ends, and it is positive on the stretch. Then ∫ f η dt > (f(t₀)/2) ∫ η dt > 0, a contradiction; the case f(t₀) < 0 is the same with the signs turned. So a path that makes S stationary for every δq obeys equation {{num:eq:euler-lagrange}}, and the two readings are one: the Euler-Lagrange equations are the condition that the action is stationary.

The principle can be measured. Take a 1 kg ball thrown straight up at 4.9 m/s, which returns in about a second, and take its true path over 1 s. Add a wiggle that vanishes at both ends, η(t) = ε sin(π t/τ) with τ = 1 s and ε = 10 cm. Expanding L to second order about the true path, the first-order change is zero, and what is left is

S(ε) − S(0) = ½ ∫ (M η̇² − K η²) dt,  {#eq:second-variation}

with M the mass and K the curvature of U along the path. In a uniform field K = 0 and the change is m π² ε²/(4τ) = {{eval:number(ch15.ball_closed_form(), 6)}} J s, above zero: the true path is a minimum of the action. The ball's action, computed on its path by Simpson's rule and then on the wiggled path, rises by {{eval:number(ch15.thrown_ball_wiggle()[0], 6)}} J s. The difference between the two, about {{eval:number(ch15.thrown_ball_wiggle()[0] - ch15.ball_closed_form(), 2)}} J s, is the planet's pull weakening with height, whose curvature U″ = −2 G M m/r³ adds −U″ ε² τ/4 to the change.

A pendulum shows that "least" is the wrong word. Take a 1 m pendulum at rest at the bottom, its true path q(t) = 0, and wiggle it by ε = 0.01 rad over a span τ. Here M = m ℓ² and K = m g ℓ, and equation {{num:eq:second-variation}} gives (m ℓ² ε² τ/4)(π²/τ² − ω²), with ω² = g/ℓ. It is above zero while τ is shorter than π/ω, half a period, and below zero past it ({{ref:fig:action}}). Over 0.5 s the action rises by {{eval:number(ch15.pendulum_wiggle(0.5), 6)}} J s; over 1.5 s it falls by {{eval:number(-ch15.pendulum_wiggle(1.5), 6)}} J s. Past half a period the true path is a saddle of the action: some changes raise it and this one lowers it. The principle is one of stationary action, and the action is least only for spans shorter than the time to the first point where neighbouring true paths from the same start meet again, which for the pendulum is half a period. Carl Jacobi{{index:Jacobi, Carl Gustav Jacob}} gave the condition in 1837.[@jacobi1837variations]

::: figure action
{{svg:ch15.action_figure}}
The action of the true path is least only over spans shorter than half a period. The curve is the change of the action of a 1 m pendulum at rest at the bottom, wiggled by 0.01 rad as ε sin(π t/τ), against the span τ of the wiggle, its action computed in the planet's pull; the dashed line is half a period, π/ω = {{eval:number(3.141592653589793 / ch15.pendulum_omega(), 5)}} s, where the change passes through zero. The dots are the two spans of the text, 0.5 s and 1.5 s.
:::

The history of the principle runs from a puzzle about light to a method for every problem of motion. Pierre-Louis Moreau de Maupertuis{{index:Maupertuis, Pierre-Louis Moreau de}} proposed in 1744 that nature makes some quantity of action least,[@maupertuis1744] and Leonhard Euler{{index:Euler, Leonhard}} in the same year showed, in his *Methodus inveniendi*, that a particle moving under central forces makes ∫ v ds stationary.[@euler1744methodus] Lagrange, at nineteen, wrote to Euler in 1755 with a method of varying the whole path at once, the δ of equation {{num:eq:variation}}, which Euler adopted and named the calculus of variations.[@lagrange1762essai] The stationary action of equation {{num:eq:action}}, with L = T − U and the ends fixed in time, is the form William Rowan Hamilton{{index:Hamilton, William Rowan}} gave in 1834, and the next chapter begins from it.[@hamilton1834general]

::: sim
`action` in `physics/analytical/action.py` integrates L along a path by Simpson's rule and gives Richardson's estimate of the remainder; `wiggled` adds ε sin(π (t − t₀)/τ) to one coordinate (`tests/test_tier10_section.py`). The ball's path is stepped by RK4 at four substeps a node, 200 nodes over the second.
:::

## The quickest descent {#sec:brachistochrone}

The first problem of the calculus of variations was set as a challenge. In June 1696 Johann Bernoulli{{index:Bernoulli, Johann}} asked the readers of the *Acta Eruditorum* for the curve along which a bead, sliding without friction under its weight, passes from a given point to a lower one not directly below it in the least time.[@bernoulli1696problema] The straight line is the shortest path, and the bead is slow on it at the start; a curve that drops steeply first gains speed early and covers its greater length faster. Solutions were printed in 1697, among them one by Newton, published without his name.[@newton1697epistola]

The time along a curve y(x), with y measured downward from the start and the bead let go from rest, is a sum of lengths over speeds. Energy gives the speed at depth y, v = √(2 g y), and the length of an element of the curve is ds = √(1 + y′²) dx, so

time = ∫ √(1 + y′²) / √(2 g y) dx.  {#eq:descent-time}

This is an integral of a function f(y, y′) along x, and the reasoning of {{ref:sec:action}} applies to it unchanged with x in the place of t: the curve that makes it stationary obeys d/dx (∂f/∂y′) = ∂f/∂y. Where f does not depend on x, the equation has a first integral. Differentiate f − y′ ∂f/∂y′ along x: its derivative is ∂f/∂y y′ + ∂f/∂y′ y″ − y″ ∂f/∂y′ − y′ d/dx (∂f/∂y′) = y′ (∂f/∂y − d/dx ∂f/∂y′), which is zero on the curve. So f − y′ ∂f/∂y′ is constant. For f = √(1 + y′²)/√y, with the constant 2g left out, f − y′ ∂f/∂y′ = 1/(√y √(1 + y′²)), and the curve obeys

y (1 + y′²) = 2R,  {#eq:cycloid-condition}

for a constant written 2R. The substitution y = R (1 − cos θ) gives y′² = (1 + cos θ)/(1 − cos θ) and dx = R (1 + cos θ) dθ, so x = R (θ + sin θ) up to a constant: a *cycloid*, the curve a point on the rim of a circle of radius R traces as the circle rolls along a line, here turned with its cusps upward.

The cycloid had already appeared in a problem of time. Christiaan Huygens{{index:Huygens, Christiaan}} proved in the *Horologium Oscillatorium* of 1673 that a bead sliding on an inverted cycloid reaches the bottom in the same time from every starting point, the *tautochrone*.[@huygens1673horologium, pt. 2, prop. 25] In Lagrange's method the proof is a choice of coordinate. Along the cycloid x = R (θ + sin θ), y = R (1 − cos θ) the arc length from the bottom is s = 4R sin(θ/2), and the height is y = s²/(8R). The kinetic energy is ½ m ṡ² and the potential m g s²/(8R), so equation {{num:eq:euler-lagrange}} in the coordinate s reads

s̈ = −(g/4R) s,  {#eq:tautochrone}

a linear oscillator at every amplitude, exactly. Its quarter period, π √(R/g), is the time to the bottom from anywhere: {{eval:number(ch15.tautochrone(), 6)}} s for R = 0.5 m. Released from rest a degree inside the cusp, a bead on that cycloid reaches the bottom at {{eval:number(ch15.arrival("Cycloid"), 6)}} s; released a third of the way down, at {{eval:number(ch15.arrival("Low on the cycloid"), 6)}} s. On the straight wire from the cusp, 1 m up, to the bottom, π/2 m along, a bead takes {{eval:number(ch15.arrival("Wire"), 6)}} s ({{ref:fig:race}}). The pendulum of {{ref:ch:13}}, whose period grows with its swing, keeps time only in the limit of small swings, and the cycloid keeps it at every swing: Huygens hung his clock pendulums between cycloidal cheeks to make the bob follow such a curve.

::: figure race
{{svg:ch15.race_figure}}
The quickest way down is a cycloid, longer than the straight wire and faster. Both curves run from the cusp of a cycloid of R = 0.5 m, 1 m up, to its bottom π/2 m along, in the planet's pull; the times of descent from rest are the runs'. A bead let go from rest anywhere else on the cycloid reaches the bottom in the same {{eval:number(ch15.tautochrone(), 4)}} s, Huygens's tautochrone.
:::

::: sim
[The quickest way down](preset:BRACHISTOCHRONE_RACE) runs three beads: two on the catalog's cycloid in θ by RK4, one from just inside the cusp and one from 60°, and one on the straight wire in its arc length. In θ the mass matrix 2 m R² (1 + cos θ) is zero at a cusp, so a release there is refused and the run starts a degree inside (A10.3).
:::

## Slopes without a step, twice {#sec:duals}

Equation {{num:eq:euler-lagrange}} asks for derivatives of L: ∂L/∂q, and the derivative along the motion of ∂L/∂q̇, which holds the second derivatives ∂²L/∂q̇∂q̇ (the mass matrix), ∂²L/∂q̇∂q and ∂²L/∂q̇∂t. A first derivative can be taken without a step by dual numbers, numbers a + b ε with ε² = 0, which carry a value and its slope exactly through every operation. Second derivatives need two such units. Take numbers a + b ε₁ + c ε₂ + d ε₁ε₂, with ε₁² = ε₂² = 0 and ε₁ε₂ = ε₂ε₁, which are dual numbers whose parts are themselves dual numbers. Seed x = 2 + ε₁ + ε₂ and compute x³:

(2 + ε₁ + ε₂)³ = 8 + 12 ε₁ + 12 ε₂ + 12 ε₁ε₂,

since every product with ε₁² or ε₂² vanishes, and the terms 3 · 2 · (ε₁ + ε₂)² leave 2 · 3 · 2 ε₁ε₂ = 12 ε₁ε₂. The coefficient of ε₁ is f′(2) = 3 · 2² = 12, and the coefficient of ε₁ε₂ is f″(2) = 6 · 2 = 12, both exact. In general a function evaluated at x + ε₁ + ε₂ returns f(x) + f′(x)(ε₁ + ε₂) + f″(x) ε₁ε₂, by the same expansion that proves the first-order rule: in the Taylor series of f about x, every term past the second holds a power of ε₁ + ε₂ above two, which is zero. Seeding the rate q̇ᵢ with ε₁ and q̇ⱼ with ε₂ and evaluating L once gives the entry Mᵢⱼ of the mass matrix; seeding q̇ᵢ and qⱼ gives ∂²L/∂q̇ᵢ∂qⱼ. The equations of motion are found from L at a state, with no formula for them written out and no step of finite size.

::: sim
`mathematics/numbers.py` carries the nested dual numbers (`seeded`, `slope`), with a range on each part in the proven arithmetic. The mass matrix is factored as L D Lᵀ with each pivot a range, and a pivot whose range reaches zero refuses the state (A10.3), as at the cycloid's cusp, where the bead has no mass along its coordinate. A Lagrangian can be typed in the sandbox, `scene.add_typed_system`, its text read by recursive descent and evaluated in the same numbers (`physics/analytical/typed.py`, A10.15).
:::

## Coordinates that move {#sec:hoop}

Lagrange's equations hold in coordinates whose relation to the bodies' places changes with time, since equation {{num:eq:generalized}} needed only that the virtual displacements be taken at a fixed time. A bead on a hoop of radius R, the hoop turned at a steady rate Ω about its upright diameter by a motor, has one coordinate, its angle θ from the bottom, and its place (R sin θ cos Ωt, −R cos θ, R sin θ sin Ωt) moves with t. Its speed squared is R² θ̇² along the hoop plus R² Ω² sin² θ across it, so

L = ½ m R² (θ̇² + Ω² sin² θ) + m g R cos θ.  {#eq:hoop}

The hoop's turning adds a term that grows as the bead moves away from the axis. A bead held still on the hoop has L = −$U_{eff}$ with $U_{eff}$ = −m g R cos θ − ½ m R² Ω² sin² θ, and its places of rest are where $U_{eff}$ has zero slope: sin θ (g/R − Ω² cos θ) = 0. The bottom, θ = 0, is always one. Once Ω² > g/R a second pair appears, at cos θ₀ = g/(R Ω²), and the bottom becomes a hilltop of $U_{eff}$ between two valleys ({{ref:fig:hoop}}). For R = 0.5 m the change comes at √(g/R) = {{eval:number(ch15.hoop_critical(), 6)}} rad/s. At Ω = 6 rad/s the equilibrium, proven, is at θ₀ = {{eval:number(ch15.hoop_angle(6.0), 6)}}°, and the bead swings about it at {{eval:number(ch15.hoop_swing(6.0), 6)}} rad/s, which is Ω sin θ₀ by a short calculation of $U_{eff}$″. A single place of rest that splits into two as a parameter passes a value is a *pitchfork*, after the shape its branches draw.

::: figure hoop
{{svg:ch15.hoop_figure}}
A turning hoop holds its bead at the bottom while it turns slowly and pushes it off the axis once it turns fast. The axes are the hoop's rate Ω and the bead's angle of rest from the bottom, for a hoop of 0.5 m in the planet's pull. The bottom is a stable rest up to √(g/R), solid, and unstable past it, dashed; the two branches cos θ₀ = g/(R Ω²) that grow from it are stable. The dots are the proven equilibria at 6 rad/s.
:::

The motor does work on the bead. The hoop's push on the bead is at right angles to the hoop, and the hoop moves, so the push has a part along the bead's motion; the bead's energy T + U is not kept. Something else is, and {{ref:ch:16}} finds it from the form of L.

::: sim
`catalog.bead_on_hoop` writes the places with the turn as a given function of time (A10.4); `modes.equilibrium` finds the rest by Newton's method and proves it by Krawczyk's test, which shows one zero of the slope inside a box and no other (A10.8). [A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP) runs a slow hoop at 4 rad/s and a fast one at 6 rad/s by the implicit midpoint rule.
:::

## Axes that turn {#sec:turning}

the chapter on force and mass rescued the first law in a turning frame by adding two forces that no body exerts, the centrifugal and the Coriolis force, and left their derivation to this chapter. Lagrange's equations give them without being told. Let y be a body's place in axes turning at the steady angular velocity Ω, and x = R(t) y its place in the axes fixed to the stars, R(t) the rotation. Differentiating, ẋ = R (ẏ + Ω × y), and since a rotation keeps lengths, the kinetic energy is

T = ½ m |ẏ|² + m ẏ · (Ω × y) + ½ m |Ω × y|².  {#eq:turning-T}

The Euler-Lagrange equations in the coordinates y, with U(y) the potential, give m ÿ = −∇U − 2 m Ω × ẏ − m Ω × (Ω × y): the middle term of T yields the Coriolis force, −2 m Ω × ẏ, and the last the centrifugal force, −m Ω × (Ω × y). Nothing about frames was put in; the turning of the axes is in the coordinates, and the two forces of the chapter on force and mass are what equation {{num:eq:euler-lagrange}} does with it. The momentum conjugate to y, p = ∂L/∂ẏ = m (ẏ + Ω × y), is the momentum in the fixed axes, read in the turning ones: a canonical momentum is not m ẏ. For a body at rest on the ground at the Panthéon's latitude the east part of p is m times the ground's own eastward speed, Ω R cos φ = {{eval:number(ch15.ground_speed(), 5)}} m/s, though the body does not move over the ground.

Léon Foucault{{index:Foucault, Léon}} showed the Earth's turning with a pendulum in 1851. In his note to the Académie of 3 February he describes a brass bob of {{eval:number(ch15.foucault_note("The cave pendulum's bob"), 2)}} kg on a steel wire of {{eval:number(ch15.foucault_note("The cave pendulum's wire"), 2)}} m in the cellar of his house ({{ref:fig:foucault}}), let go from rest by burning the thread that held it aside, and he states what he saw: the trace of the plane of swing moved to the observer's left, clockwise seen from above, and did not make a full turn in twenty-four hours. He repeated the experiment with a wire of {{eval:number(ch15.foucault_note("The Méridienne pendulum's wire"), 2)}} m in the meridian room of the Observatoire, and stated the law his theory gave, the plane's displacement equal to the Earth's angular motion in the same time multiplied by the sine of the latitude.[@foucault1851] {{chronology:foucault1851}} His note gives no rate in degrees an hour; its one measured statement is the bound, less than 15° an hour. The pendulum hung in the Panthéon in March of that year is given in later accounts as a bob of 28 kg on a wire of 67 m, figures the note itself does not hold.

::: figure foucault
{{svg:ch15.foucault_figure}}
Foucault's cellar pendulum as his note of 1851 describes it, and the turning of its plane. Left: the pivot, the steel wire and the brass bob, held aside by a thread that is burned so that the bob starts from rest with no sideways push. Right: the bob's line of swing seen from above, at the first swings (grey) and later (blue), turned clockwise, the sense the note gives. The turning is drawn larger than an hour's.
:::

In Lagrange's form the pendulum's places are named in the ground's axes, east and north of the point below the pivot, and read into the axes fixed to the stars before T is written. At the Panthéon's latitude, {{eval:number(ch15.latitude_degrees(), 6)}}°, the sine law gives Ω sin φ = {{eval:number(ch15.sine_law(), 6)}}° an hour. A bob let go from rest on the turning ground carries the ground's turning about the vertical with it, so it swings on a thin ellipse, whose own axis turns the other way by a share 3a²/(8L²) of the sine law, a correction George Airy{{index:Airy, George Biddell}} gave in 1851;[@airy1851pendulum] for a swing of a = 3 m on 67 m it is {{eval:number(100 * ch15.airy_share(), 2)}} per cent, and the plane turns at {{eval:number(ch15.airy_rate(), 6)}}° an hour. The run's {{eval:ch15.foucault_turns()}} turning points on the side the bob was let go from, fitted against their times, turn at {{eval:number(ch15.foucault_rate(), 5)}}° an hour, clockwise. A body dropped 20 m at the same latitude lands east of the plumb line by (2√2/3) Ω cos φ √(h³/g) = {{eval:number(ch15.eastward_drop(), 5)}} mm, the Coriolis force on its downward velocity.

::: sim
`physics/analytical/frames.py`, `on_turning_planet`, names a place on the ground of a turning planet and reads it into the inertial frame (A10.12); `set_planet("earth", turning=True, latitude=φ)` turns the planet (A5.30, a re-opening of Tier 5). The scene's Earth is a sphere, on which the plumb line leans from the radius by the centrifugal pull's share, 0.098° at the Panthéon; the scene stands at the geocentric latitude whose plumb line points to the stated 48.8462°, and the plane's turning reads the plumb line (`docs/notes/tier_notes/tier10.md`, "The plumb line's latitude"). [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON) runs 70 s at 0.02 s steps by RK4; the Panthéon's sizes are the figures usually given, untraced to a primary source, and the note's own figures are the record `FOUCAULT_1851` in `simulation/datasets/foucault_1851.py`.
:::

## Three bodies in turning axes {#sec:trojans}

Lagrange found in 1772 that three bodies attracting by Newton's law can keep the shape of an equilateral triangle, turning as a whole.[@lagrange1772trois] In the restricted problem, where the third body is too light to move the other two, the Sun and Jupiter go round their centre of mass in circles, and in axes turning with them the two stand still. The third body's U then has no t, and its places of rest are where $U_{eff}$ = U − ½ m Ω² |y|² has zero slope, the centrifugal term of equation {{num:eq:turning-T}} written as a potential. Five places solve it, and two of them, L4 and L5, stand at the corners of equilateral triangles on the line from the Sun to Jupiter, 60° ahead of Jupiter and 60° behind.

A body set at rest at L4 stays there, at {{eval:number(ch15.leads("At L4")[-1], 6)}}° ahead of Jupiter after {{eval:number(ch15.run_years(), 4)}} years of the run. One let go 20° ahead of L4 swings about it on a curve the shape of a tadpole, between {{eval:number(min(ch15.leads("Tadpole, from 80 degrees")), 5)}}° and {{eval:number(max(ch15.leads("Tadpole, from 80 degrees")), 5)}}°, lopsided toward Jupiter; one let go at L4's angle 2 % farther from the Sun falls behind, rounds the far side of the Sun on a horseshoe, and comes back ({{ref:fig:trojans}}).

::: figure trojans
{{svg:ch15.lagrange_figure}}
In axes turning with Jupiter, a body at L4 stays put, one let go near it swings on a tadpole about it, and one let go farther out wanders on a horseshoe. The lengths are in Jupiter's distance a from the Sun, the Sun at the centre and Jupiter on the right; the three paths are runs of the restricted problem over {{eval:number(ch15.run_years(), 4)}} years, with Jupiter's and the Sun's masses from the planetary ephemeris.
:::

The Trojan asteroids are the bodies of these clouds. The minor-planet catalogue held {{eval:ch15.trojan_count()}} numbered Trojans when it was read for this book: in the cloud ahead of Jupiter their mean lead is {{eval:number(ch15.trojans("The L4 cloud's mean lead over Jupiter, degrees")[0], 6)}}° ± {{eval:number(ch15.trojans("The L4 cloud's mean lead over Jupiter, degrees")[1], 3)}}°, the standard error of the mean. Set beside it, the point L4, 60°, lies {{eval:number(ch15.trojan_verdicts()[0][2], 3)}}σ away, and the run's tadpole, whose mean lead is {{eval:number(ch15.trojan_verdicts()[1][1], 5)}}°, {{eval:number(ch15.trojan_verdicts()[1][2], 2)}}σ. Both disagree, and the disagreement teaches: a tadpole is lopsided, so a cloud of bodies caught at random moments of their swings has its mean beyond 60°, by an amount the spread of their swings sets, and neither the point nor one body's swing gives it. The clouds' counts disagree with the restricted problem too. Its equations are unchanged under the reflection y → −y with t → −t, so it has as many places to hold a body behind Jupiter as ahead, while the catalogue holds {{eval:number(ch15.trojans("Numbered Trojans in the L4 cloud, over those in the L5 cloud")[0], 4)}} ± {{eval:number(ch15.trojans("Numbered Trojans in the L4 cloud, over those in the L5 cloud")[1], 2)}} times as many ahead as behind, {{eval:number(ch15.trojan_verdicts()[2][2], 3)}}σ from one: the model holds neither how the Trojans were captured nor how the surveys found them.

::: sim
[The Sun, Jupiter and the Trojans](preset:LAGRANGE_POINTS) names the third body's places in the turning axes (A10.12) and steps each run by RK4 at a two-hundredth of Jupiter's year; Krawczyk's test proves L4 at 60° from Jupiter within 10⁻⁹ degree (`tests/test_tier10_frames.py`). The catalogue's figures are the record `TROJANS` in `simulation/datasets/trojans.py`, from JPL's small-body database read on 2026-10-07, and `lagrange_evidence` sets the runs beside them.
:::

The bead on the turning hoop leaves the chapter its question. Its energy T + U is not kept, since the motor works on it, and yet something about its motion is kept: a run of the fast hoop for 5 s shows a combination of its energies holding steady to the run's own truncation. The Trojan at L4 keeps its place for centuries in axes where nothing is at rest. Lagrange's equations follow each motion; they do not say, from the form of L, which quantities a motion must keep, or why a step of one integrator keeps an orbit's energy for centuries while a step of another lets it drift. {{ref:ch:16}} rewrites the same mechanics in the coordinates and momenta together, and answers both.
