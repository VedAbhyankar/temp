# Solving many contacts at once

::: sim
Every number in this interlude is read as the book is built by the functions of `tools/book_figures/intc.py`: from the constraint log of the presets' runs (`simulation/presets/tier8.py`, the impulses of each step and the largest residual after each pass, A8.8), and from the stack's minimal model, the matrix of its corners written out from the geometry with projected Gauss–Seidel run on it beside the run.

{{session}}
>>> import math
>>> from book_figures import intc
>>> from book_figures.ch0_marks import number
{{/session}}
:::

Three boxes of 1 kg, 0.4 m wide and 0.2 m high, stand one on another on a floor. Over a step of 1 ms the pull of the Earth gives each of them a downward velocity of g dt = {{eval:number(intc.g(), 4)}} mm/s, and the floor must return to the stack an impulse of 3 m g dt = {{eval:number(3 * intc.g() * 1e-3, 4)}} N s through the two corners of the lowest box. {{ref:ch:11}} found the impulses at the six corners of the stack by taking the corners one after another, ten times over, and at the first step the floor's two corners took {{eval:number(intc.normals("STACK_WITHOUT_MEMORY", 1)[0], 4)}} and {{eval:number(intc.normals("STACK_WITHOUT_MEMORY", 1)[1], 4)}} N s, a share {{eval:number(intc.share_of_weight("STACK_WITHOUT_MEMORY", 1), 3)}} of what the stack needed. {{ref:ch:12}} showed that remembering each corner's impulse from one step to the next lets the stack rest. Three questions remain, and this interlude answers them as mathematics: what problem the corners pose together, whether passes over the corners solve it and how fast, and why a memory turns a few passes a step into a solution. The order is logical. The problem is stated first ({{ref:sec:lcp}}), with the passage from a pressure and a force to points and impulses that it rests on ({{ref:sec:discrete}}), then the iteration with its proof of convergence ({{ref:sec:pgs}}, {{ref:sec:converge}}), its rate ({{ref:sec:rate}}), what a finite number of passes leaves ({{ref:sec:creep}}), and the memory ({{ref:sec:warm}}).

## The conditions of many contacts {#sec:lcp}

Collect the velocities and spins of the moving bodies into one column w, and their masses and moments of inertia into the diagonal matrix M, so that the kinetic energy is T = ½ wᵀ M w. A contact point gives one row of {{ref:eq:12/row}}: its closing speed u is a fixed linear function J w of the velocities, positive when the surfaces separate. With m points, J is a matrix of m rows and u = J w a column of m closing speeds. An impulse λ at the point acts along the row, so impulses λ, one at each point, change the velocities by M⁻¹ Jᵀ λ ({{ref:eq:12/row-impulse}}), and the closing speeds after them are

u = A λ + b,  with  A = J M⁻¹ Jᵀ  and  b = J w₀,  {#eq:closing}

where w₀ are the velocities before the impulses, gravity's step included. The square matrix A of order m holds, in its entry A_ij, the closing speed at point i made by a unit impulse at point j. It is symmetric, since (J M⁻¹ Jᵀ)ᵀ = J M⁻¹ Jᵀ, and for every column x, xᵀ A x = (Jᵀ x)ᵀ M⁻¹ (Jᵀ x) ≥ 0: A is positive semidefinite, and positive definite when the rows of J are independent.

A point at rest in contact asks three things of its impulse and its closing speed. The surfaces do not pass into one another, u_i ≥ 0. The contact can only push, λ_i ≥ 0. And it pushes only while it touches: if the surfaces separate, u_i > 0, the impulse is zero, which is the condition λ_i u_i = 0. For inelastic contacts (e = 0, the stack's) the conditions on all points together are

λ ≥ 0,  A λ + b ≥ 0,  λ · (A λ + b) = 0,  {#eq:lcp}

the inequalities read point by point. A problem of this form, a vector λ sought with λ and an affine function of it both nonnegative and orthogonal, is a {{define:linear complementarity problem}}. Each point is in one of two states: it pushes and closes at no speed, or it separates and does not push. With m points there are 2^m ways to assign the states, and a solution is an assignment for which the linear equations of the pushing points give pushes that are positive and separations that are positive.

The problem has a meaning in terms of energy. The kinetic energy after the impulses is T(w₀ + M⁻¹ Jᵀ λ) = T₀ + λᵀ J w₀ + ½ λᵀ J M⁻¹ Jᵀ λ, that is,

T_after − T_before = f(λ) = ½ λᵀ A λ + bᵀ λ.  {#eq:energy}

Proposition. If A is positive semidefinite, λ solves {{ref:eq:lcp}} if and only if it minimizes f over λ ≥ 0.

Proof. The gradient of f is A λ + b = u. Suppose λ minimizes f over λ ≥ 0. If some u_i < 0, a small increase of λ_i keeps λ ≥ 0 and changes f by u_i times the increase, plus a term of second order, which lowers f; so u ≥ 0. If λ_i > 0 and u_i > 0, a small decrease of λ_i lowers f in the same way; so λ_i u_i = 0. Conversely, suppose λ solves {{ref:eq:lcp}}, and take any μ ≥ 0. Since f is a convex quadratic, f(μ) ≥ f(λ) + u · (μ − λ) = f(λ) + u · μ − u · λ = f(λ) + u · μ ≥ f(λ), using u · λ = 0 and u, μ ≥ 0. ∎

Of all the sets of pushes that do not pull, the contacts choose the one that leaves the least kinetic energy. When A is positive definite, f grows as ½ a |λ|² − |b| |λ| with a > 0 the smallest eigenvalue of A, so the set where f is at most f(0) = 0 is closed and bounded, f has a minimum over λ ≥ 0, and a strictly convex function has one minimum: the impulses are unique. When A is only semidefinite, as for a table on four legs on a floor, the velocities after are still unique: two minimizing sets of impulses λ and λ′ give velocities w and w′, their midpoint is admissible, and T is strictly convex in w, so w ≠ w′ would give the midpoint a lower energy than the minimum. The impulses themselves may then differ, the four legs sharing the table's weight in any proportion that sums to it.

A box alone on the floor shows the problem in its smallest form. Its two corners lie at x = ∓0.2 m from its centre, and with the normal vertical a corner at x has the row u = v_y + x ω. Its moment of inertia is I = m (w² + h²)/12 = {{eval:number(intc.inertia(), 4)}} kg m², and

A₁₁ = A₂₂ = 1/m + d²/I,  A₁₂ = A₂₁ = 1/m − d²/I,  {#eq:one-box}

with d = 0.2 m: A₁₁ = {{eval:number(intc.one_box()[0], 2)}} kg⁻¹ and A₁₂ = {{eval:number(intc.one_box()[1], 2)}} kg⁻¹. The negative off-diagonal entry says that a push at the left corner, through the spin it gives, opens the right one. Falling at g dt, the box has b = −g dt at both corners. If both push, A λ = g dt (1, 1)ᵀ, and the symmetric solution, (A₁₁ + A₁₂) λ = g dt, gives λ = m g dt/2 at each corner, both positive: half the weight's impulse at each corner, as the statics of a symmetric box says.

::: sim
`engine/tier8_constraints/rows.py` holds each row: `rate` is J w, `inverse_effective_mass` the diagonal entry A_ii, which Chapter 12 calls K, and `coupling` an off-diagonal entry A_ij. `engine/tier8_constraints/contact.py` makes a normal row at each point of a manifold, A8.1.
:::

## Points for a pressure, an instant for a force {#sec:discrete}

The problem {{ref:eq:lcp}} is posed on a few points and at one instant of each step, and two continuous descriptions stand behind it. A box resting on a floor is pressed by a pressure p(x) spread over its face, and Newton's second law is stated for forces that act through time. Both continuous pictures are wanted: the pressure because a face presses along its length and a corner has no area, the force because the law of motion and every measurement of a resting load are stated for it. The passage from each to the discrete form is licensed by a theorem with a stated criterion, and in each the discrete form is also the truer picture at the smallest scale.

The pressure first. A rigid body's motion depends on the forces on it only through their sum and their moment about the centre of mass ({{ref:ch:10}}), so two distributions of pressure with the same total N = ∫ p dx and the same moment ∫ x p dx move a rigid box identically. Any distribution with p ≥ 0 over a face from x₁ to x₂ has its centre of pressure x_c = (∫ x p dx)/N between x₁ and x₂, and two pushes at the ends, λ₁ = N (x₂ − x_c)/(x₂ − x₁) and λ₂ = N (x_c − x₁)/(x₂ − x₁), have the same total and moment and are both nonnegative. Conversely two nonnegative pushes at the ends place their resultant inside the face. The corners therefore represent every pressure a face can exert, and nothing else; the criterion is that the body be rigid, and within it the error of the replacement is zero for the motion. What is lost is the distribution itself, which a rigid body has no use for. It returns in the semidefinite case of {{ref:sec:lcp}}: four legs of a table carry its weight in proportions that rigid mechanics leaves open, and only the deformation of the legs and the floor decides them. At the smallest scale the discrete picture is the true one: two surfaces touch at the tips of their asperities, over a real area of contact far below the apparent one, the fact on which the law of friction of {{ref:sec:12/forced}} rests.

The force next. Over a step from t to t + dt the second law integrates to the change of momentum, m Δv = ∫ F dt, exactly, whatever the force does within the step. The impulse λ of a point is that integral, and its mean force over the step is λ/dt: a resting box of 1 kg needs λ = m g dt = {{eval:number(intc.g() * 1e-3, 5)}} N s a step of 1 ms, a force of {{eval:number(intc.g(), 4)}} N. The momentum is kept exactly by the replacement. The error enters in the places, which move through the step with the velocity after the impulse; for a constant force that error is ½ (F/m) dt² a step, the error of the first-order step of {{ref:ch:8}}, and for a resting stack it does not grow, since the velocity after is zero. For an impact the impulse at an instant is the truer picture at the step's resolution, and the criterion is the duration of the contact against dt: a collision of hard bodies lasts a fraction of a millisecond, set by the speed of sound in them ({{ref:ch:14}}), and a step of 1 ms cannot resolve a force that rises and falls within it, while the impulse it delivers is the measured change of momentum.

## Passes over the points {#sec:pgs}

Enumerating 2^m assignments is out of the question for a pile of a hundred boxes. The iteration of {{ref:ch:11}} solves {{ref:eq:lcp}} without them. It takes the points in a fixed order and brings each in turn to its condition, with the others held: at point i, with u_i = (A λ + b)_i the closing speed under the current impulses, the impulse changes to

λ_i ← max(λ_i − u_i / A_ii, 0),  {#eq:pgs}

and the next point is taken with the new value. A sweep over all the points is a pass. Without the clamp at zero, {{ref:eq:pgs}} is the Gauss–Seidel method for linear equations, each unknown solved from its own equation with the latest values of the others; with the clamp it is {{define:projected Gauss–Seidel}}, the projection being onto λ_i ≥ 0. Catto's accumulated impulse of {{ref:ch:11}}, the total kept at zero or above and only its change applied, is {{ref:eq:pgs}} carried out on the velocities, each change of impulse applied to the bodies as it is made. Erin Catto{{index:Catto, Erin}}, at Crystal Dynamics in 2005, named it so: "We obtain the solution of equation (34) using the Projected Gauss-Seidel (PGS) algorithm. This is an iterative algorithm based on matrix splitting."[@catto2005iterative, §7] {{chronology:catto2005-pgs}}

The update has a meaning in terms of f. Along the axis of λ_i, f(λ + t eᵢ) = f(λ) + t u_i + ½ A_ii t², a parabola in t whose least value over λ_i + t ≥ 0 lies at t = max(−u_i/A_ii, −λ_i): the update {{ref:eq:pgs}}. Each step of a pass therefore minimizes the kinetic energy after the step along one point's impulse, the others held, and it lowers f by at least ½ A_ii t². Without the clamp the decrease is u_i²/(2A_ii) = ½ A_ii t² exactly; with it, t = −λ_i and u_i > A_ii λ_i, so the change of f is −λ_i u_i + ½ A_ii λ_i² < −½ A_ii λ_i².

For the single box of {{ref:eq:one-box}}, in units of m g dt: the first corner, from no impulse, takes 1/A₁₁ = {{eval:number(intc.one_box_passes()[0], 4)}}; the second then closes at −(1 − A₁₂ m · {{eval:number(intc.one_box_passes()[0], 4)}}) g dt and takes {{eval:number(intc.one_box_passes()[1], 4)}}; at the next pass the first takes {{eval:number(intc.one_box_passes()[2], 4)}}. The answer is 0.5 at each corner. The second corner overshoots and the first catches up, and the error at the end of each pass is the error of the pass before times (A₁₂/A₁₁)² = {{eval:number((intc.one_box()[1] / intc.one_box()[0]) ** 2, 4)}}. Ten passes leave a share {{eval:number((intc.one_box()[1] / intc.one_box()[0]) ** 20, 2)}} of the error. The order of the points is visible in the passes: the corner taken second always holds more than the first until the passes have converged.

## Why the passes converge {#sec:converge}

Theorem. If A is positive definite, projected Gauss–Seidel converges from any λ ≥ 0 to the solution of {{ref:eq:lcp}}.

Proof. Write S for the map that makes one pass, so λ^{k+1} = S(λ^k). S is continuous, since each update {{ref:eq:pgs}} is a composition of affine maps and a maximum. Each update lowers f by at least ½ a t² with a > 0 the smallest diagonal entry of A, so f(λ^k) decreases, and since f is bounded below on λ ≥ 0 ({{ref:sec:lcp}}), the sum over all updates of ½ a t² is at most f(λ⁰) − min f, which is finite. The updates therefore tend to zero, and |S(λ^k) − λ^k| → 0. The iterates stay in the closed and bounded set where f ≤ f(λ⁰), so they have a limit point λ̄, and by the continuity of S, S(λ̄) = λ̄. At a fixed point every update is zero: max(−u_i/A_ii, −λ̄_i) = 0, so u_i ≥ 0, and if λ̄_i > 0 then u_i = 0. That is {{ref:eq:lcp}}, whose solution is unique; every limit point of the bounded sequence is that solution, and the sequence converges to it. ∎

Catto states the condition as he found it in the literature, with what practice adds: "According to Cottle [4], convergence is guaranteed if JB is positive definite. In many typical simulations JB is only positive semi-definite. Nevertheless, we have seen good visual and numerical results in practice."[@catto2005iterative, §7.2, 16] His JB is the A of {{ref:eq:closing}}. In the semidefinite case the same argument shows that f(λ^k) decreases to its minimum, and the velocities after, which are unique, are what a step uses.

The proof covers the normal rows. A friction row is clamped by μ times the current normal impulse of its point ({{ref:ch:12}}), a bound that moves as the normal rows change. The update is then no longer the minimization of one fixed function along an axis, and the argument fails; the presets of {{ref:ch:12}} are seen to settle, and nothing above proves that they must.

## How fast {#sec:rate}

Once the passes have found which points push, no clamp acts, and {{ref:eq:pgs}} is Gauss–Seidel on the equations A λ = −b of the pushing points. Split A = D − L − U into its diagonal, its part below the diagonal with the sign changed, and its part above with the sign changed. A pass is (D − L) λ^{k+1} = U λ^k − b, and the error e^k = λ^k − λ* obeys

e^{k+1} = G e^k,  G = (D − L)⁻¹ U.  {#eq:gs-error}

After many passes the error shrinks each pass by the spectral radius ρ(G), the largest magnitude of an eigenvalue of G. For a column of boxes it can be found in closed form.

Take n boxes of mass m in a column, each touching the one below at a single point under its centre, so that no box turns. With box 0 the floor, the contact j has u_j = v_j − v_{j−1}, and the impulse λ_j at it adds λ_j/m to v_j and takes it from v_{j−1}. Then A is (1/m) times the tridiagonal matrix with 1 first on the diagonal (the floor does not move), 2 elsewhere on it, and −1 beside it.

Jacobi's iteration, every point updated from the values of the pass before, has the error map D⁻¹(L + U). Its eigenvalues μ satisfy (L + U) x = μ D x, which row by row reads x₂ = μ x₁, (x_{j−1} + x_{j+1})/2 = μ x_j for 1 < j < n, and x_{n−1}/2 = μ x_n. Try x_j = cos((j − 1)θ) with μ = cos θ. The first row holds since x₂ = cos θ; the middle rows hold by cos((j − 2)θ) + cos(jθ) = 2 cos θ cos((j − 1)θ); and the last row is the middle rule with x_{n+1} = cos(nθ) = 0. So θ = (2k − 1)π/(2n) for k = 1, …, n, n distinct eigenvalues, and the largest in magnitude is cos(π/(2n)).

Gauss–Seidel's eigenvalues follow from Jacobi's for a tridiagonal matrix. An eigenvalue γ ≠ 0 of G satisfies det(γ (D − L) − U) = 0. Let S be the diagonal matrix with entries β, β², …, βⁿ. The product S X S⁻¹ has the determinant of X and its diagonal, and multiplies the entry in row j + 1 and column j by β and the entry in row j and column j + 1 by β⁻¹; a tridiagonal matrix has no other entries. With β = γ^{−1/2} it takes γ L to √γ L and U to √γ U, so det(γ D − γ L − U) = det(γ D − √γ (L + U)) = γ^{n/2} det(√γ D − (L + U)), and γ is an eigenvalue of G when and only when √γ is an eigenvalue of Jacobi's map D⁻¹(L + U). For the column,

ρ(G) = cos²(π/(2n)) = 1 − sin²(π/(2n)) ≈ 1 − π²/(4n²).  {#eq:column-rate}

To divide the error by ten takes ln 10/(−ln ρ) passes, about (4 ln 10/π²) n² = {{eval:number(4 * math.log(10) / math.pi ** 2, 3)}} n². The count grows as the square of the height of the stack: a push applied at the top reaches the floor one contact per update, and its reply must climb back. For three boxes ρ = {{eval:number(intc.column_rate(3), 3)}}, and for ten {{eval:number(intc.column_rate(10), 4)}}, which needs {{eval:number(intc.passes_for_tenth(intc.column_rate(10)), 3)}} passes for each factor of ten.

Real boxes touch at two corners and can turn. The matrix is then the column's matrix with each entry 1/m replaced by the 2 by 2 block of {{ref:eq:one-box}}, and the computed rates are {{eval:number(intc.gs_rate(intc.column(3)), 3)}} for three boxes and {{eval:number(intc.gs_rate(intc.column(10)), 4)}} for ten, a little slower than the column's, since a corner's push also sets the box turning, which the other corner must undo.

::: figure passes
{{svg:intc.passes_figure}}
The largest residual, the closing speed that a pushing point still has after the pass, against the pass. From no impulse at the start of each step, the passes of three boxes (solid, at their 200th step) and ten (dashed, at their first) shrink the residual slowly, the ten-box stack by a factor {{eval:number(intc.late_rate("STACK_OF_TEN", 30), 4)}} a pass. Started from the impulses of the step before (lower curves), the residual begins lower by several powers of ten: {{eval:f"{intc.residuals('STACK_RESTS', 1000)[0]:.1e}"}} m/s at the first pass for three boxes after a second, against {{eval:f"{intc.residuals('STACK_WITHOUT_MEMORY', 200)[0]:.1e}"}} m/s from nothing.
:::

::: sim
`engine/tier8_constraints/constraint.py`, `_passes`, makes the passes and records the largest residual after each (`_largest_residual`, A8.8); `simulation.Scene.constraint_log` returns the record, step by step. In [A stack of ten boxes](preset:STACK_OF_TEN), 30 passes a step, the residual of the last five passes at the 30th step shrinks by {{eval:number(intc.late_rate("STACK_OF_TEN", 30), 4)}} a pass, against {{eval:number(intc.gs_rate(intc.column(10)), 4)}} for the matrix of ten upright boxes. In [Three stacked boxes, solved with no memory](preset:STACK_WITHOUT_MEMORY) the factor over the last five of ten passes at the 200th step is {{eval:number(intc.late_rate("STACK_WITHOUT_MEMORY", 200), 3)}}, still above the asymptotic {{eval:number(intc.gs_rate(intc.column(3)), 3)}} after ten passes.
:::

A heavy box on a light one converges slowly. For two boxes in a column, bottom mass m₁ and top mass m₂, Jacobi's eigenvalue satisfies μ² = (1/m₁)²/((1/m₁)(1/m₁ + 1/m₂)) = m₂/(m₁ + m₂), and by the tridiagonal relation ρ(G) = m₂/(m₁ + m₂), the top box's share of the mass. A box of 1 kg on one of 10 g gives ρ = {{eval:number(intc.gs_rate(intc.column(2, 1, [0.01, 1.0])), 4)}} and {{eval:number(intc.passes_for_tenth(intc.gs_rate(intc.column(2, 1, [0.01, 1.0]))), 3)}} passes for each factor of ten; the same boxes the other way up give ρ = {{eval:number(intc.gs_rate(intc.column(2, 1, [1.0, 0.01])), 4)}}, and one pass all but solves it. Catto found the same in his stacks, one box of a hundredth the density of the other: "With contact caching, the top box slides off the bottom box. Without contact caching, the top box sinks into the bottom box!", and drew the rule "heavy objects can support light objects, but not vice-versa."[@catto2005iterative, §9.2, 22–23] The formula gives the reason: the light box below must carry the heavy one's weight, and each pass passes on only the light box's share of it.

## What a finite number of passes leaves {#sec:creep}

A step makes a fixed number of passes, ten in the stacks of three, and stops whether or not the residual is small. Three things are given up.

The first is the size of the impulses. After ten passes from nothing at the first step, the floor returns a share {{eval:number(intc.share_of_weight("STACK_WITHOUT_MEMORY", 1), 3)}} of the stack's weight for the step; for ten boxes at 30 passes, {{eval:number(intc.share_of_weight("STACK_OF_TEN", 1, 10), 3)}}.

The second is symmetry. The corners are taken in an order, and until convergence the corner taken second holds more, as the single box showed. At the first step the pairs of corners take {{eval:", ".join(number(x, 4) for x in intc.normals("STACK_WITHOUT_MEMORY", 1))}} N s, floor up, each second corner more than its first. Unequal pushes at the two corners of a box are a torque on it, and the box begins to turn although nothing in the stack's physics asks it to.

The third is rest. What the impulses leave undone remains as a closing speed, and the next step begins from it. The boxes enter each step already moving down, gravity adds g dt more, and ten passes from nothing remove a fixed share of the total. The passes return a fixed share of what a larger closing speed needs, so the speed grows until, working on it, they return in each step the whole of the weight's impulse; from then on the speed stops changing, and the stack sinks at it. The minimal model of {{ref:sec:rate}}, three upright boxes at two corners with the step's pull and ten passes, run step by step, gives the top box a speed of {{eval:number(intc.model_steps(3, 10, 50, False)[1][-1] * 1e3, 4)}} mm/s after 50 steps. Without a memory the stack does not rest at any number of steps; it sinks at a constant speed and turns.

::: sim
In [Three stacked boxes, solved with no memory](preset:STACK_WITHOUT_MEMORY) the impulses of the first step are those of the minimal model to every printed digit, {{eval:", ".join(number(x, 4) for x in intc.model_steps(3, 10, 1, False)[0][0])}} N s from the model. The top box moves down at {{eval:number(-intc.top_speed("STACK_WITHOUT_MEMORY", 0.001) * 1e3, 4)}} mm/s after the first step, {{eval:number(-intc.top_speed("STACK_WITHOUT_MEMORY", 0.01) * 1e3, 4)}} mm/s at 10 ms, the model's speed, and {{eval:number(-intc.top_speed("STACK_WITHOUT_MEMORY", 0.2) * 1e3, 4)}} mm/s at 0.2 s, where its ranges can no longer place the outlines and the run stops. The overlap is left as it is (A7.11), so the sinking accumulates.
:::

## A memory {#sec:warm}

The passes can start from any λ ≥ 0, and the theorem of {{ref:sec:converge}} holds from every start; only the error at the start changes. Beginning each step's passes from the impulses each point held at the end of the step before is {{define:warm starting}}. For a stack at rest, the solution of one step is the solution of the next, and the error at the start of a step is the error left at the end of the last. Ten passes a step for s steps are then one iteration of 10 s passes, spread over the steps, and by {{ref:eq:gs-error}} the error after them is of order ρ^{10 s} of the first. For three boxes after a hundred steps that factor is {{eval:f"{intc.gs_rate(intc.column(3)) ** 1000:.0e}"}}, far below the rounding of the arithmetic. Catto put the condition in its own words: "The PGS algorithm is iterative by design. The convergence rate can be slow, depending on the eigenvalues of JB. However, by caching the constraint force multiplier λ, we can improve the solution over several time steps, especially if there is temporal coherence in our simulation."[@catto2005iterative, §8]

The condition is in the last clause. A memory helps exactly as much as the solution of one step resembles the solution of the next; an impact, which needs a large impulse in one step and none in the next, starts from nothing, and a memory of it would be wrong. A point is carried forward only where it persists, made by the same corner against the same face ({{ref:sec:12/memory}}).

The minimal model, warm started, leaves the top box at {{eval:f"{intc.model_steps(3, 10, 200, True)[1][-1]:.0e}"}} m/s after 200 steps. Catto's own trial, with ten passes a step at sixty steps a second, ran in the same direction: "Without contact caching, a stack of three boxes is unstable", and with it "a stack of ten boxes is stable", one that "teetered a bit when first formed, but stabilizes and becomes motionless within a few seconds."[@catto2005iterative, §9, 21–22]

::: sim
`engine/tier8_constraints/constraint.py`, `_solve_island`, applies each persisting point's remembered impulse before the passes (A8.6). In [Three stacked boxes rest](preset:STACK_RESTS) the largest residual after the first pass at 1 s is {{eval:f"{intc.residuals('STACK_RESTS', 1000)[0]:.2e}"}} m/s and after the tenth {{eval:f"{intc.residuals('STACK_RESTS', 1000)[-1]:.2e}"}} m/s; the floor's two corners hold {{eval:number(intc.normals("STACK_RESTS", 1000)[0], 5)}} and {{eval:number(intc.normals("STACK_RESTS", 1000)[1], 5)}} N s, which sum to 3 m g dt = {{eval:number(3 * intc.g() * 1e-3, 5)}} N s to the printed digits and differ by a share {{eval:number(abs(intc.normals("STACK_RESTS", 1000)[0] - intc.normals("STACK_RESTS", 1000)[1]) / (intc.normals("STACK_RESTS", 1000)[0] + intc.normals("STACK_RESTS", 1000)[1]), 1)}} of their sum. In [A stack of ten boxes](preset:STACK_OF_TEN), whose first step returned a share {{eval:number(intc.share_of_weight("STACK_OF_TEN", 1, 10), 3)}} of the weight, the floor returns {{eval:number(intc.share_of_weight("STACK_OF_TEN", 30, 10), 5)}} of it at the 30th step, and the residual after its last pass is {{eval:f"{intc.residuals('STACK_OF_TEN', 30)[-1]:.1e}"}} m/s.
:::

## What the passes give {#sec:conclusion}

Many contacts at once pose a linear complementarity problem, and its solution is the set of pushes, none pulling, that leaves the least kinetic energy. Passes over the points minimize that energy one point at a time and converge whenever the matrix of the points is positive definite, at a rate fixed by its eigenvalues: one minus a multiple of 1/n² for a column of n, and the top box's share of the mass for a heavy box on a light one. A fixed number of passes leaves a shortfall, an asymmetry and a steady sinking. A memory of the last step's impulses turns the passes of many steps into one long iteration, which rests a stack because a resting stack's solution does not change.

## Problems

1. A box of mass m rests on the floor at its two corners. Show from {{ref:eq:one-box}} that projected Gauss–Seidel from zero reduces the error by (A₁₂/A₁₁)² a pass, and find the ratio of width to height at which one pass solves it exactly. A complete answer computes A₁₂ = 0 and interprets the condition as d² = I/m.
2. Prove that for a column of n boxes the solution of {{ref:eq:lcp}} is λ_j = (n − j + 1) m g dt, and that all its points push.
3. Jacobi's iteration updates every point from the values of the pass before. Show that on the single box of {{ref:eq:one-box}} it converges, at the rate |A₁₂/A₁₁| a pass, and that on three such boxes in a column it diverges. A complete answer writes the eigenvectors of the column's matrix as products of the column's x_j = cos((j − 1)θ) with the two modes of a box, (1, 1) and (1, −1), finds Jacobi's eigenvalue 1 − (2 d²/I)(1 − cos θ)/A₁₁ for the turning mode, evaluates it at θ = 5π/6, and notes that the theorem of {{ref:sec:converge}} still gives convergence for Gauss–Seidel.
4. With `intc.model_steps`, find the steady sinking speed of three boxes for 5, 10, 20 and 40 passes a step from nothing, and compare its decrease with ρ^k for the rate of {{ref:sec:rate}}.
5. A table of mass m stands on four legs at the corners of a square on a rigid floor. Show that the matrix A of the four legs is singular, find the set of impulses that solve {{ref:eq:lcp}}, and show that the velocities after are the same for all of them.

## Further reading

Catto's paper of 2005 sets the velocity-level problem, projected Gauss–Seidel and the caching of impulses in the form used here, with the stacking trials quoted above.[@catto2005iterative] His slides of 2006 present the same method as sequential impulses, with the accumulated impulse and warm starting.[@catto2006sequential]
