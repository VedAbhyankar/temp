# Solving many contacts at once

Five steel balls 2 cm across hang in a row from threads 15 cm long, each ball touching the next. The first is drawn aside to 15 degrees and let fall, and it reaches the others at 0.316 84 m/s. The last ball flies off. The others are not quite at rest, and how far from rest depends on the balls ({{ref:fig:outcomes}}):

| balls | v₁ | v₂ | v₃ | v₄ | v₅ |
|---|---|---|---|---|---|
| 0.1 mm apart | 0 | 0 | 0 | 0 | 1 |
| touching, Hertz's law of elastic contact | −0.0711 | −0.0303 | −0.0145 | 0.1270 | 0.9888 |
| touching, linear springs at the contacts | −0.1323 | −0.0753 | −0.0310 | 0.2962 | 0.9424 |

Each velocity is given as a share of the striker's. All three outcomes keep the momentum and the kinetic energy the balls came in with, to eight figures, and every collision in them is elastic. The two laws of conservation are two equations, and five balls have five velocities; even three balls leave a whole circle of answers. With m = 1 and the striker's speed 1, three balls must satisfy

v₁ + v₂ + v₃ = 1,  v₁² + v₂² + v₃² = 1,

a plane cutting a sphere. One ball out, (0, 0, 1), lies on the circle; so does (−⅓, ⅔, ⅔), the answer that three touching rigid discs give when the impacts at their two contacts are solved together. Which point the balls reach is decided inside the contacts: by the law of force across each one, by the gaps between them, and by the order in which the contacts act. A rule for many contacts has to say what happens when several act at once, and a method has to find, at every step of a run, the forces at every contact together.

::: figure outcomes
{{svg:intc.cradle_outcomes}}
The velocities of the five balls after the blow, as a share of the striker's 0.316 84 m/s, from three runs of the cradle through the general solver: balls 0.1 mm apart with Hertz's law (grey), touching balls with Hertz's law (blue) and touching balls with linear springs (amber). Apart, one ball leaves; touching, the line breaks up, the more so for the linear law, and the first three balls swing back.
:::

## The conditions of contact {#sec:signorini}

Two surfaces a distance g apart, the *gap*, can press on each other with a push λ along their common normal. Three conditions hold at a contact without friction or adhesion:

g ≥ 0,  λ ≥ 0,  g λ = 0.  {#eq:signorini}

The surfaces do not pass into one another; the contact pushes and never pulls; and it pushes only while the gap is closed. They are called Signorini's conditions, after Antonio Signorini, who set out in a short note of 1933 and in a course of 1959 the problem of an elastic body resting on a rigid support whose region of contact is not known in advance.[@signorini1959questioni] Their graph is not a function ({{ref:fig:laws}}): at g = 0 the push may take any value from zero up, and for g > 0 it is zero. No law λ = F(g) holds at a rigid contact; the push is whatever keeps the gap from going negative.

A step of a run works with velocities. While two bodies touch, the gap stays zero as long as its rate does not go negative, so the conditions pass to the speed u at which the surfaces separate and to the *impulse* λ the contact gives over the step, the integral of its push:

u ≥ 0,  λ ≥ 0,  u λ = 0.  {#eq:velocity-signorini}

An impact adds Newton's law of restitution ({{ref:ch:15}}): a contact that closes at the speed u⁻ before the impulse separates afterwards at no less than −e u⁻, with e the coefficient of restitution, and the condition u ≥ 0 of {{ref:eq:velocity-signorini}} becomes u ≥ −e u⁻.

Friction adds a second impulse λₜ along the surfaces. Coulomb's law bounds it by the normal one,

|λₜ| ≤ μ λₙ,  {#eq:cone}

and asks that it oppose any sliding: if the contact slides at the speed vₜ ≠ 0, then λₜ = −μ λₙ vₜ/|vₜ|; if it sticks, vₜ = 0 and λₜ takes whatever value in the bound keeps it stuck. The pairs (λₜ, λₙ) allowed by {{ref:eq:cone}} fill a wedge in two dimensions and a cone in three, the friction cone. Coulomb's law is a second complementarity: either the contact sticks, or its friction stands on the edge of the cone.

::: figure laws
{{svg:intc.contact_laws}}
The laws of contact as graphs. Left: Signorini's conditions, the push against the gap, both non-negative and their product zero. Middle: the friction cone for μ = 0.3, the tangential and normal impulses a contact can give. Right: Coulomb's law, the friction over the push against the sliding speed, any value between −μ and +μ at rest.
:::

### Many contacts

Collect the velocities and the rates of turning of all the moving bodies into one column w, and their masses and moments of inertia into the diagonal matrix M, so that the kinetic energy is T = ½ wᵀ M w. The separation speed at each contact is a linear function of w: for m contacts,

u = J w,

with J a matrix of m rows, each row the normal of its contact carried to the bodies' velocities and spins. An impulse λⱼ at contact j acts on the bodies along the same row, so the impulses change the velocities by M⁻¹ Jᵀ λ. If w₀ are the velocities before the impulses, the separation speeds after them are

u = A λ + b,  A = J M⁻¹ Jᵀ,  b = J w₀.  {#eq:closing}

The entry Aᵢⱼ is the separation speed made at contact i by a unit impulse at contact j. The matrix is symmetric, since (J M⁻¹ Jᵀ)ᵀ = J M⁻¹ Jᵀ, and for every column x, xᵀ A x = (Jᵀ x)ᵀ M⁻¹ (Jᵀ x) ≥ 0: A is positive semidefinite, and positive definite when the rows of J are independent.

For contacts that do not rebound, e = 0, the conditions {{ref:eq:velocity-signorini}} at every contact at once read

λ ≥ 0,  A λ + b ≥ 0,  λ · (A λ + b) = 0,  {#eq:lcp}

the inequalities taken row by row. A problem of this form, a column sought that is non-negative, whose affine image is non-negative, and which is orthogonal to that image, is a {{define:linear complementarity problem}}. Contacts with restitution give the same problem with b + e u⁻ in place of b, so nothing below depends on e. Each contact is in one of two states, pushing at zero separation speed or separating with no push, and with m contacts there are 2ᵐ ways to assign the states; a solution is an assignment whose pushing contacts, solved as linear equations, give pushes that are non-negative and leave the other contacts separating.

The problem was named and studied as one problem by Richard Cottle and George Dantzig, who found it at the meeting point of linear programming, quadratic programming and games between two players.

::: forms Complementary Pivot Theory of Mathematical Programming, Section 1 (Stanford, April 1967)
"Given a real p-vector q and a real p x p matrix M, find vectors w and z which satisfy the conditions" (1) w = q + Mz, w ≥ 0, z ≥ 0, and (2) zᵀw = 0. Their Theorem 12: "The principal pivoting method terminates in a solution of (1), (2) if M has positive principal minors (and, in particular, if M is positive definite)."[@cottle1967complementary, §1, p. 1 and Theorem 12, p. 32]
::: modern
Their z is the column of impulses λ, their M the matrix A of {{ref:eq:closing}}, their q the speeds b, and their w the separation speeds u. Condition (2), with z and w non-negative, says that each product zᵢ wᵢ vanishes, which is the third condition of {{ref:eq:lcp}} contact by contact. Their method pivots between the states of the contacts, after Carlton Lemke's of 1965, and ends after finitely many pivots.[@lemke1965bimatrix]
:::

The problem has a meaning in terms of energy. The kinetic energy after the impulses is T(w₀ + M⁻¹ Jᵀ λ) = T₀ + λᵀ J w₀ + ½ λᵀ J M⁻¹ Jᵀ λ, so the impulses change it by

f(λ) = ½ λᵀ A λ + bᵀ λ.  {#eq:energy}

If A is positive semidefinite, λ solves {{ref:eq:lcp}} if and only if it makes f least among all λ ≥ 0.

::: proof The contacts leave the least kinetic energy they can
The gradient of f is A λ + b = u, the separation speeds, and {{ref:eq:lcp}} says that no change that keeps the impulses non-negative can lower f.

1. Suppose λ makes f least over λ ≥ 0. If some uᵢ < 0, a small increase t of λᵢ keeps λ ≥ 0 and changes f by uᵢ t + ½ Aᵢᵢ t², which is negative for t small: a contradiction, so u ≥ 0.
2. If λᵢ > 0 and uᵢ > 0, a small decrease of λᵢ lowers f in the same way, so λᵢ uᵢ = 0.
3. Conversely, suppose λ solves {{ref:eq:lcp}} and take any μ ≥ 0. Since f is a convex quadratic, it lies above its tangent plane: f(μ) ≥ f(λ) + u · (μ − λ) = f(λ) + u · μ − u · λ.
4. u · λ = 0 by {{ref:eq:lcp}}, and u · μ ≥ 0 since both are non-negative, so f(μ) ≥ f(λ).
:::

Of all the sets of impulses that push and never pull, the contacts take the one that leaves the least kinetic energy.

If A is positive definite, {{ref:eq:lcp}} has exactly one solution. If A is only positive semidefinite and a solution exists, the velocities after the impulses are the same for every solution.

::: proof A solution exists, and for a positive definite A it is unique
A positive definite quadratic grows without bound, so it has a least value on the closed set λ ≥ 0, and strict convexity makes that least point unique.

1. Let a > 0 be the smallest eigenvalue of A. Then f(λ) ≥ ½ a |λ|² − |b| |λ|, which exceeds f(0) = 0 for |λ| > 2|b|/a. The least value of f over λ ≥ 0 is therefore its least value over the closed and bounded set of λ ≥ 0 with |λ| ≤ 2|b|/a, which a continuous function attains.
2. If λ and λ′ both give the least value F, their midpoint is also non-negative, and f((λ + λ′)/2) = (f(λ) + f(λ′))/2 − ⅛ (λ − λ′)ᵀ A (λ − λ′) < F unless λ = λ′. So the solution is unique, and by the first proof it is the solution of {{ref:eq:lcp}}.
3. For a semidefinite A, write the velocities after as w = w₀ + M⁻¹ Jᵀ λ. T is strictly convex in w, so two solutions with different velocities would give their midpoint, also admissible, a lower energy than the least: the velocities after agree, though the impulses may not.
:::

The impulses can then differ. A table on four legs standing on a rigid floor has a semidefinite A: any shares of its weight among the legs with the right total and the right moments satisfy the rigid conditions, and only the elasticity of the legs and the floor decides them.

::: example box Two corners of one box
A box of mass m = 1 kg, width 0.4 m and height 0.2 m rests on a floor at two corners. Its moment of inertia about its centre is I = m (w² + h²)/12 = 0.016 67 kg m². Its corners stand at x = ∓d from the centre, d = 0.2 m. With the normal upward, a corner at x separates at the speed u = v_y + x ω, where v_y is the box's upward velocity and ω its rate of turning. An impulse λ at a corner adds λ/m to v_y and x λ/I to ω, so

A₁₁ = A₂₂ = 1/m + d²/I = 1 + 2.4 = 3.4 kg⁻¹,  A₁₂ = A₂₁ = 1/m − d²/I = −1.4 kg⁻¹.

The negative entry says that a push at the left corner, through the turning it gives, opens the right one. Over a step dt the Earth's pull g gives the box the downward velocity g dt, so b = (−g dt, −g dt). If both corners push, A λ = −b, and by symmetry λ₁ = λ₂ = g dt/(A₁₁ + A₁₂) = m g dt/2. Both are positive and both separation speeds are zero, so the assignment is the solution.

With g = 9.820 m/s² and dt = 1 ms, a corner gives 4.910 × 10⁻³ N s a step, half the weight's impulse, as the statics of a symmetric box requires.
:::

::: example discs Three touching discs struck at once
Take the three discs of the opening as rigid, with restitution 1 at both contacts, and solve the two contacts together. The discs have mass m and lie in a row, the first moving at v₀ into the other two, which touch it and each other. Contact 1 lies between discs 1 and 2, contact 2 between discs 2 and 3, each separating at u₁ = v₂ − v₁ and u₂ = v₃ − v₂. An impulse at contact j pushes the disc behind it back and the disc ahead forward, so

A = (1/m) [[2, −1], [−1, 2]].

Before the impulses, u⁻ = (−v₀, 0). With e = 1 at both, contact 1 must separate at no less than v₀ and contact 2 at no less than 0. If both push, u = (v₀, 0) exactly:

2λ₁ − λ₂ = 2 m v₀,  −λ₁ + 2λ₂ = 0,

so λ₁ = ⁴⁄₃ m v₀ and λ₂ = ⅔ m v₀, both positive. The velocities after are v₁ = v₀ − λ₁/m = −⅓ v₀, v₂ = (λ₁ − λ₂)/m = ⅔ v₀ and v₃ = λ₂/m = ⅔ v₀.

Newton's law of restitution, applied at every contact at once, sends two discs out together and the first one back. Momentum and energy are kept: −⅓ + ⅔ + ⅔ = 1 and ⅑ + ⁴⁄₉ + ⁴⁄₉ = 1. Applied to the contacts one after the other, the first contact first, the same law gives (0, 0, 1). The rigid theory, with restitution at each contact, does not choose between them.
:::

::: sim
`physics/constraints/rows.py` holds each row: `rate` is the separation speed J w, `inverse_effective_mass` the diagonal entry Aᵢᵢ, which Chapter 12 calls K. `physics/constraints/contact.py` makes a normal row at each point of a contact manifold (A8.1), and a friction row beside it where the pair of surfaces has friction. A contact's target is −e u⁻ (A7.6), unless the memory of {{ref:sec:warm}} is on and the contact persisted from the step before: then its target is zero and it takes no impact (A8.6). The world `worlds/book/CRADLE_RIGID_TOUCHING.scene` writes the three discs with `collisions contact` and restitution 1; run this session on the reference engine, it gives −0.333 332 ± 0.0024, 0.666 666 ± 0.016 and 0.666 666 ± 0.016 m/s after the first step, the answer of {{ref:ex:discs}} to the six figures the ten passes reach. The ranges are estimated (A7.9: several points solved one after another).
:::

## Passes over the contacts {#sec:pgs}

Trying the 2ᵐ assignments is hopeless for a pile of a hundred boxes, and pivoting by Lemke's method costs of the order of m³ operations at every step. An iteration finds the solution of {{ref:eq:lcp}} with far less work per step. Take the contacts in a fixed order and bring each in turn to its condition with the others held: at contact i, with uᵢ = (A λ + b)ᵢ its separation speed under the current impulses, change its impulse to

λᵢ ← max(λᵢ − uᵢ/Aᵢᵢ, 0),  {#eq:pgs}

and go on to the next contact with the new value. A sweep over all the contacts is a pass. Without the clamp at zero, {{ref:eq:pgs}} is the method of Gauss and Seidel for linear equations, each unknown solved from its own equation with the latest values of the others. With the clamp it is {{define:projected Gauss–Seidel}}, the projection being onto λᵢ ≥ 0.

The update minimizes the energy {{ref:eq:energy}} along one impulse. Along the axis of λᵢ,

f(λ + t eᵢ) = f(λ) + t uᵢ + ½ Aᵢᵢ t²,

a parabola in t, whose least value with λᵢ + t ≥ 0 lies at t = max(−uᵢ/Aᵢᵢ, −λᵢ): the update {{ref:eq:pgs}}. An update without the clamp lowers f by uᵢ²/(2Aᵢᵢ) = ½ Aᵢᵢ t². With the clamp, t = −λᵢ and uᵢ > Aᵢᵢ λᵢ, and f changes by −λᵢ uᵢ + ½ Aᵢᵢ λᵢ² < −½ Aᵢᵢ λᵢ² = −½ Aᵢᵢ t². Either way an update lowers f by at least ½ Aᵢᵢ t².

The same iteration is used in games and in engineering under other names. Erin Catto, writing for game engines in 2005, described it in these terms: "This is an iterative algorithm based on matrix splitting", with each impulse bounded and the bounds "handled by simple clamping, which is surprisingly effective".[@catto2005iterative, §7, §7.2] {{chronology:catto2005-pgs}} His later {{define:sequential impulses}} apply each change of impulse to the bodies' velocities as it is made, so that uᵢ is read from the velocities and never from the matrix; that is {{ref:eq:pgs}} computed without forming A.

::: figure box-passes
{{svg:intc.box_iterates}}
Projected Gauss–Seidel on the box of {{ref:ex:box}}, in the plane of the two corners' impulses in units of m g dt, from no impulse (pink), with the curves on which the energy f of {{ref:eq:energy}} is constant (grey). Each update moves along one axis to the least value of f on it; the iterates step toward the solution (½, ½) and close on it by the factor (A₁₂/A₁₁)² = 0.1696 a pass.
:::

If A is positive definite, projected Gauss–Seidel converges from any λ ≥ 0 to the solution of {{ref:eq:lcp}}.

::: proof The passes converge
An update lowers f by an amount that bounds the update's own size. Since f is bounded below, the updates die away, and a point where every update is zero solves the problem.

1. Write S for the map that makes one pass, λᵏ⁺¹ = S(λᵏ). S is continuous, being a composition of affine maps and maxima.
2. Each update lowers f by at least ½ a t², with a > 0 the smallest diagonal entry of A. The values f(λᵏ) fall, and since f is bounded below on λ ≥ 0, the sum over all updates of ½ a t² is at most f(λ⁰) − min f. So the updates tend to zero, and |S(λᵏ) − λᵏ| → 0.
3. The iterates stay in the set where f ≤ f(λ⁰), which is closed and bounded, so they have a limit point λ̄, and by the continuity of S, S(λ̄) = λ̄.
4. At a fixed point every update is zero: max(−uᵢ/Aᵢᵢ, −λ̄ᵢ) = 0 for each i. So uᵢ ≥ 0, and uᵢ = 0 wherever λ̄ᵢ > 0. That is {{ref:eq:lcp}}, whose solution is unique; every limit point of the bounded sequence is that solution, so the sequence converges to it.
:::

Catto gives the condition as he found it in the literature, with what practice adds: "According to Cottle [4], convergence is guaranteed if JB is positive definite."[@catto2005iterative, §7.2] His JB is the A of {{ref:eq:closing}}. Where A is only semidefinite, as for the table on four legs, the same argument shows that f(λᵏ) falls to its least value, and the velocities after, which the step uses, are unique.

The proof covers contacts without friction. A friction row is clamped by μ times the current normal impulse of its contact, a bound that moves as the normal rows change; the update is then no longer the minimization of one fixed function along an axis, and the argument fails. Stacks with friction are seen to settle, and nothing here proves that they must.

### How fast

Once the passes have found which contacts push, no clamp acts, and {{ref:eq:pgs}} is the method of Gauss and Seidel for the equations A λ = −b of the pushing contacts. Split A = D − L − U into its diagonal, its part below the diagonal with the sign changed and its part above with the sign changed. A pass is (D − L) λᵏ⁺¹ = U λᵏ − b, so the error eᵏ = λᵏ − λ* obeys

eᵏ⁺¹ = G eᵏ,  G = (D − L)⁻¹ U.  {#eq:gs-error}

After many passes the error shrinks by the spectral radius ρ(G), the largest size of an eigenvalue of G, at each pass, and a factor of ten takes ln 10/(−ln ρ) passes. For a column of boxes it can be found in closed form.

Take n boxes of mass m stacked in a column, each touching the one below at a single point under its centre, so that no box turns. Number the contacts from the floor, contact j under box j, and let box 0 be the floor. Then uⱼ = vⱼ − vⱼ₋₁, and the impulse λⱼ adds λⱼ/m to vⱼ and takes it from vⱼ₋₁. A is 1/m times the tridiagonal matrix with 1 as its first diagonal entry (the floor does not move), 2 as the others, and −1 beside the diagonal.

For the column of n boxes the spectral radius of Gauss–Seidel's map is ρ(G) = cos²(π/(2n)).

::: proof The rate of the passes on a column of n boxes
Jacobi's iteration, which updates every contact from the values of the pass before, has cosines for its eigenvectors, and for a tridiagonal matrix the eigenvalues of Gauss–Seidel's map are the squares of Jacobi's.

1. Jacobi's error map is D⁻¹(L + U). Its eigenvalues μ satisfy (L + U) x = μ D x, which row by row reads x₂ = μ x₁, (xⱼ₋₁ + xⱼ₊₁)/2 = μ xⱼ for 1 < j < n, and xₙ₋₁/2 = μ xₙ.
2. Try xⱼ = cos((j − 1)θ) with μ = cos θ. The first row holds, since x₂ = cos θ. The middle rows hold by cos((j − 2)θ) + cos(jθ) = 2 cos θ cos((j − 1)θ). The last row is the middle rule with xₙ₊₁ = cos(nθ) = 0, so θ = (2k − 1)π/(2n), k = 1, …, n: n distinct eigenvalues, the largest in size cos(π/(2n)).
3. An eigenvalue γ ≠ 0 of G satisfies det(γ (D − L) − U) = 0. Let S be the diagonal matrix with entries β, β², …, βⁿ. The product S X S⁻¹ keeps the determinant and the diagonal of X, multiplies the entry below the diagonal in each column by β and the entry above it by β⁻¹; a tridiagonal matrix has no others. With β = γ^{−1/2} it takes γ L to √γ L and U to √γ U.
4. So det(γ D − γ L − U) = det(γ D − √γ (L + U)) = γ^{n/2} det(√γ D − (L + U)), and γ is an eigenvalue of G when and only when √γ is an eigenvalue of Jacobi's map. The largest is cos²(π/(2n)).
:::

For large n, cos²(π/(2n)) ≈ 1 − π²/(4n²), and a factor of ten takes about (4 ln 10/π²) n² = 0.933 n² passes. A push at the top reaches the floor one contact per update, and the floor's reply must climb back. For three boxes ρ = 0.75; for ten, 0.9755.

Boxes that touch at two corners and can turn are slower. Their A is the column's matrix with each entry 1/m replaced by the 2 by 2 block of {{ref:ex:box}}, and its rates, found by iterating {{ref:eq:gs-error}} to convergence, are 0.821 for three boxes and 0.9826 for ten: 11.7 and 131 passes for each factor of ten. A corner's push also sets its box turning, which the other corner must undo.

A heavy box on a light one is worse still. For two boxes in a column, the lower of mass m₁ and the upper of mass m₂, Jacobi's eigenvalue satisfies μ² = (1/m₁)²/((1/m₁)(1/m₁ + 1/m₂)) = m₂/(m₁ + m₂), and by the rule just proved ρ(G) = m₂/(m₁ + m₂), the upper box's share of the mass. A box of 1 kg on one of 10 g gives ρ = 0.990, and each factor of ten takes 231 passes; the same boxes the other way up give ρ = 0.0099, and one pass all but solves the problem. Catto drew the same rule from his stacks: "heavy objects can support light objects, but not vice-versa".[@catto2005iterative, §9.2] The light box below must carry the heavy one's weight, and each pass passes on to it only its own share.

::: sim
`physics/constraints/constraint.py`, `_passes` and `_update`, make the passes: each row's change is (target − rate)/K, computed on nominal values (A8.8), and its total is clamped, a normal row at zero (A7.6) and a friction row at ±μ times its partner's current normal impulse (A8.1). A row that ends the passes sticking at its ceiling slides instead, and the passes are made again (A8.2). The number of passes is fixed, ten by default as in box2d-lite's sample (A7.7; the language's line `iterations`); no test of convergence stops them early or runs them longer. `_largest_residual` records, after each pass, the largest amount by which a row's speed misses its target, a row left with no push counting only if it still closes and a friction row at its bound not counting, and `Scene.constraint_log` returns the record step by step. The engine has no pivoting solver: the passes are its only method for the problem of {{ref:eq:lcp}}, and their ranges are estimates made afterwards (A8.8).
:::

## A memory {#sec:warm}

A step makes a fixed number of passes and stops, whether or not the residual is small. Three boxes of 1 kg, 0.4 m by 0.2 m, stand on a floor, solved at steps of 1 ms with ten passes a step, each step's passes started from no impulse (the world STACK_THREE_FROM_NOTHING). At the first step the floor's two corners take 0.011 51 and 0.012 97 N s, 0.831 of the stack's weight times the step, 3 m g dt = 0.029 46 N s. The corner taken second holds more than the first, as the box of {{ref:fig:box-passes}} showed, and unequal pushes at the two corners of a box are a torque on it. What the passes leave undone remains as a downward speed, and the next step begins from it with the weight's g dt added. The passes return a fixed share of what a larger closing speed needs, so the speed grows until the share returned each step equals the weight's impulse; from then on the speed stays, and the stack sinks at it. At 0.2 s the top box is moving down at 2.58 mm/s, and the residual after the tenth pass is still 1.9 × 10⁻³ m/s ({{ref:fig:sinking}}). Ten boxes with thirty passes a step sink faster: the top one at 21.4 mm/s after 30 ms.

The passes can start from any λ ≥ 0, and the proof of convergence holds from every start; only the error at the start changes. Starting each step's passes from the impulses each contact held at the end of the step before is {{define:warm starting}}. For a stack at rest the solution of one step is the solution of the next, and the error at the start of a step is the error left at the end of the last. Ten passes a step for s steps are then one iteration of 10 s passes spread over the steps, and by {{ref:eq:gs-error}} the error after them is of the order of ρ^{10 s} times the first. For three boxes after a hundred steps that factor is 0.821¹⁰⁰⁰ ≈ 10⁻⁸⁶, far below the rounding of the arithmetic. Catto gave the same reason in his own words: "by caching the constraint force multiplier λ, we can improve the solution over several time steps".[@catto2005iterative, §8] He showed "a stack of three boxes simulated without contact caching" and "a stack of ten boxes simulated with contact caching", the first unstable and the second standing.[@catto2005iterative, §9.1]

::: figure residuals
{{svg:intc.residuals_figure}}
The largest residual after each pass of one step, on a logarithmic scale, from the runs of the four stacks. From no impulse (amber), three boxes at their 200th step and ten at their 30th leave residuals of 10⁻³ to 10⁻² m/s however many passes they make. From the last step's impulses (blue), three boxes at their 1000th step begin at 1.3 × 10⁻⁸ m/s and end at 9.5 × 10⁻¹¹ m/s, and ten boxes at their 100th end at 9.3 × 10⁻¹⁰ m/s.
:::

With the memory, the three boxes at 1 s have a residual of 1.26 × 10⁻⁸ m/s after the first pass and 9.5 × 10⁻¹¹ m/s after the tenth; the floor's corners hold 0.014 734 and 0.014 726 N s, which sum to 3 m g dt; and the top box moves at 1.4 × 10⁻⁹ m/s. Ten boxes at their 100th step return 10 m g dt through the floor to five figures, with a residual of 9.3 × 10⁻¹⁰ m/s, and their residual falls by 0.973 a pass over the last passes, near the rate 0.9826 of the matrix of ten boxes on two corners.

The memory helps exactly as far as one step's solution resembles the next. An impact needs a large impulse in one step and none in the next, and a memory of it would be wrong; so a contact's impulse is carried forward only where the contact persists, made by the same corner against the same face, and only if it did not begin within the step.

::: figure sinking
{{svg:intc.sinking_figure}}
The top box's vertical velocity, in mm/s, over the first 0.2 s of the stack of three boxes solved with ten passes a step: from no impulse at each step (amber), it settles to a steady sinking of 2.58 mm/s; from the last step's impulses (blue), it stays at rest.
:::

::: sim
`physics/constraints/constraint.py`, `_solve_island`, applies each persisting row's remembered impulse before the passes (A8.6), after taking out what the step already applied of the last step's constraint forces. A row whose contact began within the step is no persistent row: its impulse, which carries the impact and its restitution, is never carried (`ContactConstraint.impulses`). The stacks are the worlds `STACK_THREE_FROM_NOTHING`, `STACK_THREE_REMEMBERED`, `STACK_TEN_FROM_NOTHING` and `STACK_TEN_REMEMBERED` in `worlds/book/`, written with `collisions contact`, `solver tier_8`, `iterations` and `warm_starting`; `tools/book_figures/intc_runs.py` ran them this session on the reference engine (15.2, 81.4, 14.0 and 60.8 s; a second run gave every logged figure to the last bit) and read their constraint logs. Without the memory the boxes' overlap is left as it is (A7.11), so the sinking accumulates in the places.
:::

## Events and steps {#sec:events}

A run with contacts can be advanced in two ways. An *event-driven* run integrates the smooth motion between impacts, finds the moment of the next impact, applies a law of impact there, and goes on. It keeps the moments of the impacts, and it treats each impact by the law of two bodies that {{ref:ch:15}} derived. Balls a little apart in a cradle are its case: each blow is between two balls, and with e = 1 between equal masses each blow passes the whole velocity on. The run of the cradle with balls 0.1 mm apart gives the last ball 0.316 835 m/s and the others nothing.

Two things stop it. Contacts that act at the same instant, as in the cradle of touching balls, need a rule for several at once, and {{ref:ex:discs}} showed that the rigid theory with Newton's law offers two. And contacts can come in infinite number in finite time.

::: example zeno A ball bouncing to rest
A ball leaves a rigid floor at the speed v, and the coefficient of restitution is e < 1. It returns after 2v/g and leaves at e v, returns after 2 e v/g, and so on. The flights take

T = (2v/g)(1 + e + e² + ⋯) = 2v/(g (1 − e)).

With v = 1 m/s, e = 0.8 and g = 9.82 m/s², T = 2/(9.82 × 0.2) s = 1.018 s.

The ball makes infinitely many impacts in 1.018 s and is then at rest on the floor. An event-driven run must find every impact, and it never reaches 1.018 s; resting contact, which a stack is made of, is the limit of such impacts.
:::

### Inside a contact

What touching balls do is decided by the law of force across each contact while it lasts. Two balls of steel press on each other by Hertz's law of 1882 ({{ref:ch:15}}): at the overlap x, the force is F = K x^{3/2}, with

K = (4/3) E* √R*,  E* = E/(2(1 − ν²)),  R* = R/2,

for two equal balls of radius R, Young's modulus E and Poisson's ratio ν.[@hertz1882, 168–171] For E = 210 GPa, ν = 0.30 and R = 1 cm, nominal values for carbon steel, E* = 1.154 × 10¹¹ Pa, R* = 5 mm and K = 1.088 × 10¹⁰ N/m³ᐟ².

::: example hertz-time How long two steel balls touch
The overlap x of two equal balls meeting head on moves as a body of the reduced mass m* = m/2 under the force K x^{3/2}. The energy of the relative motion is kept: ½ m* v² = ½ m* ẋ² + (2/5) K x^{5/2}, since (2/5) K x^{5/2} is the potential whose slope is K x^{3/2}. The overlap is greatest where ẋ = 0:

x_max = (5 m* v²/(4K))^{2/5}.

The blow lasts twice the time to reach x_max,

t = 2 ∫₀^{x_max} dx/√(v² − (4K/(5m*)) x^{5/2}) = (2 x_max/v) ∫₀¹ dy/√(1 − y^{5/2}),

with y = x/x_max. The last integral, worked by the substitution y = 1 − z² that removes the singularity at y = 1 and the midpoint rule, is 1.4716; it is also a value of Euler's Beta function, √π Γ(7/5)/Γ(9/10) = 1.4716. For balls of 2 cm in steel, m = 0.032 88 kg and m* = 0.016 44 kg; at v = 0.316 84 m/s,

x_max = (5 × 0.016 44 × 0.316 84²/(4 × 1.088 × 10¹⁰))^{2/5} m = 8.150 μm,  t = 2 × 1.4716 × 8.150 μm/0.316 84 m/s = 75.71 μs.

A blow between steel balls lasts a few tens of microseconds and presses them together by a few micrometres. A step that resolves the force inside a blow must be a small fraction of 75.7 μs.
:::

The cradle of touching balls, run with Hertz's law through the general solver, gives the outcome in the table that opens this interlude, and {{ref:fig:velocities}} shows how it arises. Ball 2 starts moving before ball 1 has stopped, ball 3 before ball 2 has given up its velocity, and the pulse that runs down the row spreads as it goes; when the contacts open, each ball has kept a little of what passed through it. Hutzler and his coauthors report the same pattern from an earlier computation of five balls with Hertz's law: "Herrmann and Seitz found that after the first collision, balls 1, 2, and 3 move backward, while balls 4 and 5 move forward with ball 4 carrying about 12% of the initial momentum of the incident ball."[@hutzler2004rocking, §I] In the run, balls 1 to 3 move backward and ball 4 carries 12.70 per cent.

::: figure velocities
{{svg:intc.cradle_velocities}}
The velocities of the five balls of the touching cradle through the blow, from the general solver's runs: Hertz's law (left, 0.4 ms) and linear springs of 10⁵ N/m (right, 6 ms). The pulse passes ball to ball and widens on the way; at the end ball 5 carries 0.9888 of the striker's speed with Hertz's law and 0.9424 with linear springs.
:::

How stiff the balls are does not change the outcome, so long as they touch.

If every contact presses with F = K xᵖ for one exponent p, balls that touch at the start leave with velocities that do not depend on K.

::: proof The outcome of touching balls does not depend on the stiffness
Changing K is the same as changing the units of length and time. The outcome is a set of velocities reached from given velocities, and such a change of units leaves it alone.

1. Let x(t) solve the equations m ẍ = Σ K xᵖ for given starting velocities and overlaps all zero, and let the stiffness become λK.
2. Try x̃(t) = a x(t/c). Its velocities are (a/c) ẋ(t/c) and its accelerations (a/c²) ẍ(t/c); the forces become λK aᵖ xᵖ. The equations hold if a/c² = λ aᵖ, and the starting velocities are the same if a/c = 1.
3. So a = c and c^{1−p} = λ, which has a solution c > 0 for every p ≠ 1; for p = 1, a pure change of time scale with a = 1 and c² = 1/λ keeps the equations, the overlaps zero and the velocities scaled by 1/c, which the linearity of the equations removes again by a = c.
4. The overlaps start at zero in both runs. Every velocity of x̃ at the time c t equals that of x at t, so the velocities after all contacts have opened are the same.
:::

The runs confirm it: Hertz's law at a hundred times the steel's K, and linear springs at 10⁷ N/m instead of 10⁵, give the five velocities of their first runs to the six figures printed. There is therefore no limit of stiff touching balls that is the rigid answer. What decides the outcome is the shape of the law, the exponent p: the linear law spreads the pulse more than Hertz's, and leaves ball 5 with 0.942 of the speed against 0.989.

A gap changes this. With a gap between neighbours, a stiffer contact is shorter and compresses less, and once the greatest compression of one blow is less than the gap, each blow ends before the next begins: the impacts are binary, and one ball leaves. A sweep of Hertz's law from a hundredth to a million times the steel's stiffness, with gaps of 2 μm, shows the change ({{ref:fig:gaps}}). When the compression of a blow is 26 times the gap, ball 5 leaves with 0.9932 of the striker's speed; at 4.1 times, 0.999 36; at 1.6 times, 0.999 99; below that the shortfall is lost in the runs' error of about 10⁻⁶. Hutzler and others, simulating their cradle, "tested removing the multiball collisions by introducing very small gaps", of about 0.1 mm.[@hutzler2004rocking, §VI] The rigid answer with binary impacts is the limit of stiff contacts at a fixed gap, and not of stiff contacts at none.

::: figure gaps
{{svg:intc.gap_sweep}}
What ball 5 lacks of the striker's speed, 1 − v₅/v₀, against the greatest compression of one blow over the gap, for Hertz's law stiffened from a hundredth to a million times the steel's at gaps of 2 μm, on logarithmic axes. Touching balls lack 0.0112 at any stiffness (dashed). As the blow's compression falls below the gap, the shortfall falls below the runs' error (hollow rings).
:::

### Stepping through contacts

A *time-stepping* run does not look for impacts. It advances the bodies by a step and solves the contacts of the step as a whole, impacts and resting contacts together, at the level of the velocities at the end of the step. The mathematics of such a run is Jean-Jacques Moreau's, set out at length in 1988: the velocity is allowed to jump, the impulses of the contacts are measures in time, and each step is a problem of complementarity for the velocities at its end.[@moreau1988unilateral] Michel Jean's method of non-smooth contact dynamics solves those problems, with Coulomb's friction, for collections of many bodies, granular materials and walls of stone blocks among them.[@jean1999nonsmooth] David Stewart and Jeffrey Trinkle wrote an implicit step of the same kind, with inelastic impacts and Coulomb's friction, that keeps the bodies from passing into one another;[@stewart1996implicit] Mihai Anitescu and Florian Potra wrote the step of many rigid bodies with friction as a linear complementarity problem that always has a solution.[@anitescu1997formulating]

The stepper and the event-driven run lose different things. The stepper passes through any number of impacts in a step, so the bouncing ball of {{ref:ex:zeno}} comes to rest and a stack stands; but it places each impact only to within a step, its error falls only as the first power of the step through an impact, and touching bodies get the rigid answer of {{ref:ex:discs}}, with Newton's law at all contacts at once. The event-driven run places each impact exactly and gives balls apart their binary blows, but it needs a rule for simultaneous impacts and cannot pass an accumulation of impacts. Neither knows what happens inside a contact; the cradle of touching balls needs the law of force, resolved in time.

Resolving it costs steps. The cradle of touching steel balls, stepped by Störmer–Verlet through the general solver, needs a step that is a small fraction of the 75.7 μs of a blow ({{ref:fig:steps}}). Halving the step from 2 μs to 62.5 ns reduces the error of ball 5's speed as the square of the step, the method's order (Interlude B): at 0.25 μs, the step of the runs above, ball 5's speed differs from the finest run's by 1.2 × 10⁻⁶ of the striker's, and since the finest run's own error is about a sixteenth of that, the error is about 1.3 × 10⁻⁶. The energy after the blow is that before to 5 × 10⁻⁹.

::: figure steps
{{svg:intc.step_errors}}
The errors of the touching Hertz cradle against the step, on logarithmic axes, from runs at 2 μs to 62.5 ns stepped by Störmer–Verlet: ball 5's speed against the run at the finest step (blue), and the energy after the blow against the energy before (amber). The dotted guide has slope 2.
:::

::: sim
The engine advances its rigid contacts by steps: each step moves the bodies, finds the contacts by their outlines, and solves every island of touching bodies by the passes of {{ref:sec:pgs}} at the level of the velocities, with Newton's law as the target −e u⁻ of each fresh contact (A7.6, A7.7). That is a stepper of the kind of Moreau's and Jean's, with three limits a run shows. Touching bodies take the rigid answer of {{ref:ex:discs}}: `CRADLE_RIGID_TOUCHING` gives (−⅓, ⅔, ⅔). Overlap left by a step stays unless a position correction is chosen (A7.11, A8.7: `projection`, or Baumgarte's `baumgarte` with its fraction 0.2 and slop 0.01 mm). And the ranges of the velocities are estimated and widen with every contact solved without a memory: `DOMINO_ROW_RIGID`, four dominoes as rigid boxes with friction, stops at 0.1005 s, after the first domino strikes the second, when the first domino's angle has a range wider than ±8 rad (A7.19). The general path has no rigid contact: its worlds write each contact as a potential of the overlap, Hertz's (2/5) K x^{5/2} or a linear spring's, and resolve the blow in time. The cradles of this section are `NEWTONS_CRADLE_HERTZ`, `NEWTONS_CRADLE_LINEAR` and `NEWTONS_CRADLE_GAPS`, five balls along a row whose coordinates are the striker's place and the four gaps, so that each contact is a function of one coordinate. Over a blow of 76 μs the threads, whose swing takes 0.78 s, and the planet's pull are left out, a labelled idealization of each world; the striker's speed is the one the pull gives a fall from 15° on 15 cm. The language has no unit with a half power, so Hertz's stiffness is written in N/m² and the potential as (2/5) K x² √(x · 1 m); the compiler forms the Lagrangian and emits its Störmer–Verlet step, which `tools/book_figures/emitted_runs.py` runs as C on doubles (0.1 to 0.3 s a run). Written with the balls' places as coordinates instead, the emitted step expands the square of each overlap into a polynomial whose terms cancel, and the force on balls 0.1 mm apart came out of the size of their weight: a gap of the emitter, listed in the outline.
:::

## The domino wave {#sec:dominoes}

A row of dominoes is many contacts acting in turn and at once: each domino strikes the next and then leans on it, and the leaning chain behind the front is a resting contact that pushes on the falling ones. Johannes van Leeuwen computed the speed of the front for dominoes that turn about their front feet without slipping and stay in contact once they strike, with Coulomb's friction between them, and found that it settles to a speed that depends on the ratios of the thickness d and the spacing s to the height h, and on μ. For d/h = 0.179 and s/h = 0.5 his asymptotic speeds, in units of √(g h), are 1.678 65 without friction and 1.447 71, 1.272 72 and 1.134 20 for μ = 0.1, 0.2 and 0.3.[@vanleeuwen2008domino, Table 1]

The world DOMINO_ROW sets up that row at the size of a common domino: thirty dominoes 48 mm tall, 8.592 mm thick and 24 mm apart, 8.5 g each, each turning about its front foot, the top corner of each pressing on the next one's back face through a spring with a damping on the rate of the overlap, near the critical, so that a domino that strikes stays leaning. The first is let go tipped by 0.25 rad, past the angle arctan(d/h) = 0.177 rad beyond which it falls. In the Earth's pull at the table, 9.8202 m/s², the unit of speed is √(g h) = 0.686 56 m/s.

::: figure dominoes
{{svg:intc.domino_row}}
The row of dominoes from the general solver's run with stiff contacts at 0.4, 0.7 and 1.0 s, each domino drawn at its computed angle about its front foot. Behind the front the fallen dominoes lean on each other at one angle; ahead of it they stand.
:::

The wave starts slowly and reaches its speed within a dozen dominoes ({{ref:fig:wave}}). Fitted over dominoes 16 to 27, clear of the start and of the row's end, the run with contacts of 2 × 10⁵ N/m gives 1.6785 √(g h), 1.152 m/s, within 1.6 × 10⁻⁴ of van Leeuwen's 1.678 65; the run at a tenth of that stiffness gives 1.6746, so the softness of the contacts accounts for the difference. With Coulomb's friction μ = 0.2 between the dominoes, written as a Rayleigh function of the sliding speed, the run gives 1.2713 against his 1.272 72, within the 0.004 that the contacts' softness accounts for at that stiffness. Friction slows the wave because the corner of each falling domino slides down the face it pushes, and the friction there takes energy and turns part of the push against the motion.

::: figure wave
{{svg:intc.domino_speeds}}
The speed of the wave from each domino to the next, over √(g h), from three runs of the row through the general solver, beside van Leeuwen's asymptotic speeds (dashed). Without friction (blue, the stiff contacts; grey, a tenth the stiffness, under the blue) the speed rises to 1.678; with friction 0.2 (amber), to 1.271.
:::

The leaning chain behind the front is a resting contact, and its angle has a closed form. If every domino leans at the same angle θ, the top corner of each touches the next one's back face, and that face, turned by θ about the next foot one pitch s + d further on, passes through the corner when the pitch times cos θ equals the thickness:

cos θ = d/(s + d) = 8.592/32.592 = 0.263 62,  θ = 1.3040 rad.

The fallen dominoes of the stiff run lean at 1.304 02 rad, the closed form to its five figures; those of the softer runs lean 9 × 10⁻⁵ rad further, by the compression of their contacts under the leaning row. Van Leeuwen compared his speeds with the measurements of MacLachlan and others, for the same d/h, and found that "Their values seem to correspond best with the friction coefficient μ = 0.3"; he had estimated μ = 0.2 for real dominoes from the angle at which one slides on a tilted table.[@vanleeuwen2008domino, §10] Ron Larham, timing waves of ordinary dominoes, found speeds between about 1 and 1.6 √(g H).[@larham2008validation]

::: sim
`worlds/book/DOMINO_ROW.scene`, `DOMINO_ROW_STIFF.scene` and `DOMINO_ROW_FRICTION.scene` are written by `tools/book_figures/intc_worlds.py`, since the language has no sum over a list of bodies. Each domino has one coordinate, its angle about its front foot, and two points that carry its mass, centre and moment of inertia exactly: its top corner with a quarter of the mass, and a point with three quarters a third of the way from the centre away from that corner. The foot that does not slip is a labelled idealization, van Leeuwen's own. Each top corner presses on the next domino's back face through the potential ½ k x² of the overlap x, softened over 1 μm, and a Rayleigh function ½ c ẋ² on its rate, with k = 2 × 10⁴ N/m and c = 15 kg/s (and k = 2 × 10⁵ N/m, c = 47.4 kg/s for the stiff row); each rear foot and top corner presses on the table. Friction is the Rayleigh function μ k x |vₜ|, |vₜ| softened below 0.1 mm/s. The Earth pulls every point from its centre. The emitted fourth-order Runge–Kutta step, at 20 μs (5 μs for the stiff row), ran each world for 1.4 s on doubles in 38 to 63 s this session, twice, the same to the last bit; `intc_runs.py` reads the moment each domino turns through 1 mrad and fits the speed. For curved rigid obstacles beyond flat planes and domino corners, `simulation/solvers/geometry.py` provides analytic CSG/SDF primitives and arbitrary triangulated STL mesh distance fields so contact normals and gap functions generalize cleanly to arbitrary obstacle shapes.
:::

Stiff penalty contacts and projected Gauss–Seidel passes let a machine step dozens of simultaneous collisions without dropping a constraint or losing repeatability to the last bit. Solids that bump and slide close the discrete side of Part II; Chapter 16 replaces individual bodies with a continuous medium—water and air—whose pressure and velocity live at every point of space at once.

## Problems

::: problem jacobi-column derivation
Jacobi's iteration updates every contact from the values of the pass before. Show that on the box of {{ref:ex:box}} it converges at the rate |A₁₂/A₁₁| a pass, and that on a column of three such boxes it diverges, although Gauss–Seidel converges there.
::: shows
The eigenvectors of the column's matrix are products of the column's cos((j − 1)θ) with the two modes of a box, (1, 1) and (1, −1); Jacobi's eigenvalue for the turning mode is 1 − (2d²/I)(1 − cos θ)/A₁₁, which at θ = 5π/6 lies below −1; the theorem of {{ref:sec:pgs}} needs only A positive definite.
:::

::: problem column-solution derivation
Prove that for a column of n boxes standing on single points, the solution of {{ref:eq:lcp}} is λⱼ = (n − j + 1) m g dt, and that every contact pushes.
::: shows
Each box above contact j adds m g dt; the equations of the pushing contacts give that λ, all positive, and every separation speed zero.
:::

::: problem table derivation
A table of mass m stands on four legs at the corners of a square on a rigid floor. Show that the matrix A of the four legs is singular, find every set of impulses that solves {{ref:eq:lcp}}, and show that the velocities after are the same for all of them.
::: shows
A has rank 3: the table has three degrees of freedom that the legs touch (rise and two tilts); the solutions are m g dt/4 at each leg plus any multiple of (1, −1, 1, −1) that keeps every impulse non-negative; the velocities after are zero for all.
:::

::: problem linear-three computational
Three equal balls touch in a row with linear springs of stiffness k between them, and the first strikes at v₀. Find the velocities after, by solving the linear motion while both springs are compressed and then the motion of the pair that remains, and check that they do not depend on k.
::: shows
While both springs are compressed the motion is a sum of the modes of frequencies 0, √(k/m) and √(3k/m); the first spring opens when its compression returns to zero; the answer depends on k only through the time scale √(m/k).
:::

::: problem lean estimate
Show that for a row of dominoes leaning on each other at one angle, cos θ = d/(s + d), and find the angle for dominoes as thick as they are far apart.
::: shows
The top corner lies on the next back face when (s + d) cos θ = d; for s = d, θ = 60°.
:::

::: problem zeno-time estimate
A ball dropped from 1 m onto a floor with e = 0.9 bounces to rest. How long does it take, and how many impacts does a stepper with steps of 1 ms resolve before the flights become shorter than a step?
::: shows
The fall takes √(2h/g) = 0.451 s and ends at v = 4.43 m/s; the ball leaves at e v = 3.99 m/s, so T = 0.451 s + 2 × 3.99/(9.82 × 0.1) s = 8.58 s; the flight after the n-th impact, 2 eⁿ v/g = 0.903 s × 0.9ⁿ, falls below 1 ms after about 65 impacts.
:::

## Further reading

- Erin Catto, "Iterative Dynamics with Temporal Coherence" (2005): the velocity-level problem, projected Gauss–Seidel with clamped impulses, and the caching of impulses between steps, with the stacking trials quoted above.[@catto2005iterative]
- Richard W. Cottle, Jong-Shi Pang and Richard E. Stone, *The Linear Complementarity Problem* (1992): the theory of the problem, pivoting methods and the convergence of projected iterations.
- J. M. J. van Leeuwen, "The Domino Effect": the row of dominoes with Coulomb's friction, its asymptotic speed, and the comparison with measurement.[@vanleeuwen2008domino]
- S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, "Rocking Newton's Cradle" (2004): the cradle with Hertz's law and dissipation, run and measured.[@hutzler2004rocking]
