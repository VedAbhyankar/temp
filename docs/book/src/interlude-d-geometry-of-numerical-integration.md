# Geometry of numerical integration

::: sim
Every number in this interlude is worked out as the book is built by the functions of `tools/book_figures/intd.py`, on the pendulum of the catalogue in `physics/analytical/catalog.py` stepped by `physics/analytical/integrators.py`, the modified Hamiltonian of `bands.verlet_shadow`, and Newton's polygon stepped by Tier 5's `World`.

{{session}}
>>> import math
>>> from book_figures import intd
>>> from book_figures.ch0_marks import number
{{/session}}
:::

Störmer–Verlet held the energy of a pendulum let go at 60° within {{eval:number(100 * intd.worst("verlet", intd.STEP), 2)}} per cent of |H₀| for 100 s, at a step of 0.05 s, and a band of that kind can be proved directly only for a force proportional to the displacement, where the step keeps a quadratic form at every step. A pendulum's force is a sine, and no quadratic form is kept. The way forward is to turn the question about error round. The usual question asks how far the computed motion lies from the true one, and for the chaotic double pendulum the answer after a few seconds is as far as two motions of that pendulum can lie. The turned question asks of which nearby system the computed states are the exact history. If that system is Hamiltonian, its energy is kept by the computation step after step, and the true energy H, which differs from it by a small amount at every point of phase space, can only move in a band about it. Asking the question this way round is {{define:backward error analysis}}. The argument below follows its logic: a step that keeps one conserved quantity exactly, found in the first proposition of the *Principia*; a step that is the exact flow of a nearby system, found for the linear oscillator; the nearby system constructed for any force, shown to be Hamiltonian, and bounded in time; and the ways it is lost.

## Newton's polygon {#sec:newton}

The oldest step that keeps a conserved quantity exactly stands at the head of Book I, Section II of the *Principia*. Newton's{{index:Newton, Isaac!Proposition I}} Proposition I proves Kepler's law of areas for a body pulled toward a fixed centre by any force, and proves it by stepping. In Andrew Motte's translation of 1729:

> For suppose the time to be divided into equal parts, and in the first part of that time, let the body by its innate force describe the right line *AB*. In the second part of that time, the same would, (by law 1.) if not hinder'd, proceed directly to *c*, along the line *Bc* equal to *AB*; so that by the radii *AS*, *BS*, *cS* drawn to the centre, the equal areas *ASB*, *BSc*, would be described. But when the body is arrived at *B*, suppose that a centripetal force act at once with a great impulse, and turning aside the body from the right line *Bc*, compells it afterwards to continue its motion along the right line *BC*. Draw *cC* parallel to *BS* meeting *BC* in *C*; and at the end of the second part of the time, the body (by Cor. 1. of the laws) will be found in *C*, in the same plane with the triangle *ASB*. Joyn *SC*, and, because *SB* and *Cc* are parallel, the triangle *SBC* will be equal to the triangle *SBc*, and therefore also to the triangle *SAB*.[@newton1729, Book I, Prop. I, 57–58]

The same is done at *C*, *D*, *E*, and every triangle has the area of the first; then Newton lets "the number of those triangles be augmented, and their breadth diminished *in infinitum*", and the polygon becomes the orbit while the equal areas in equal times survive the limit.[@newton1729, Book I, Prop. I, 58] {{ref:fig:polygon}} draws the polygon from a run.

::: figure polygon
{{svg:intd.newton_polygon}}
Newton's polygon, stepped. A body starts at *A*, 10 m from a fixed mass at *S*, moving across the radius at 0.8 of the speed of a circular orbit there, and is stepped every {{eval:number(intd.polygon()[2], 3)}} s by drifts along straight sides and kicks toward *S* at each vertex. The dashed line from *B* toward *c* is where the body would have gone with no kick at *B*. The six shaded triangles from *S* and the eight that follow them in the run have the same area, {{eval:number(intd.polygon()[1][0], 6)}} m², to {{eval:number(intd.area_spread()[2], 1)}} of itself, the rounding of the arithmetic.
:::

In the vocabulary of the chapter on the long run the construction is a sequence of drifts and kicks. Write $x_k$ for the body's place at the k-th vertex, measured from *S*, and $v_{k+½}$ for its velocity along the side that leaves that vertex, so that a drift over the time h is

x_{k+1} = x_k + h v_{k+½},  {#eq:drift}

and the kick at the next vertex changes the velocity by an impulse along the radius,

v_{k+3/2} = v_{k+½} + h a(x_{k+1}),  with a(x_{k+1}) parallel to x_{k+1}.  {#eq:kick}

Newton's triangle *SAB* has the area ½ |x_k × (x_{k+1} − x_k)| = ½ h |x_k × v_{k+½}|. The vector L_k = x_k × v_{k+½} is the specific angular momentum, twice the areal velocity read at the vertex with the side velocity.

::: proof Newton's polygon preserves angular momentum identically
1. Drift step: x_{k+1} = x_k + h v_{k+½} leaves the velocity unchanged, so

   x_{k+1} × v_{k+½} = (x_k + h v_{k+½}) × v_{k+½} = x_k × v_{k+½} + h (v_{k+½} × v_{k+½}) = x_k × v_{k+½}.

2. Kick step: v_{k+3/2} = v_{k+½} + h a(x_{k+1}) leaves the position unchanged, and because the force is central, a(x_{k+1}) = f(|x_{k+1}|) x_{k+1} is parallel to x_{k+1}. Therefore

   x_{k+1} × v_{k+3/2} = x_{k+1} × v_{k+½} + h f(|x_{k+1}|) (x_{k+1} × x_{k+1}) = x_{k+1} × v_{k+½}.

3. Composing drift and kick shows L_{k+1} = L_k identically for every step h > 0 and every central radial law f(r), without passing to the limit h → 0.
:::

Newton's geometry says the same thing: the triangle *SBc* has the base *SB* and the height of *c* above it, and *C* lies on the line through *c* parallel to *SB*, at the same height.

Term by term, Newton's equal triangles are the modern angular momentum, and his impulses "at once" are the kicks of a symplectic step. What was reinterpreted is the role of the step. For Newton the polygon was a device of proof, to be refined until it vanished into the curve; a computation stops before the limit and keeps the polygon. What the modern form adds is that the exactness belongs to the polygon itself: at a finite step, with the polygon far from the orbit, the angular momentum is kept to the last digit of the arithmetic, and the error of the step goes elsewhere, into the energy and into the timing of the motion. The angular momentum is kept because each kick points along the radius. The energy has no such reason to be kept, and the rest of this interlude finds what the step keeps in its place.

## The equation a step solves {#sec:modified}

A one-step method is a map $Φ_h$ of phase space to itself, z ↦ $z_1$, with z = (q, p). The exact motion is the flow $φ_t$ of Hamilton's equations ż = f(z), with f = (∂H/∂p, −∂H/∂q). A {{define:modified equation}} of the method is a differential equation

ż = f(z) + h f_1(z) + h² f_2(z) + h³ f_3(z) + …,  {#eq:modified}

whose exact flow over the time h agrees with one step of the method to any chosen order in h. Its coefficients are found one at a time, by expanding both the step and the flow in powers of h and matching them; the next section does this for Verlet's step. Before the series, one case in which the modified equation can be written in closed form shows what it means.

For the linear oscillator, H = p²/(2m) + ½ k q² with ω² = k/m and x = ω h, one Verlet step is as the matrix [[a, b], [c, a]] acting on (q, p), with a = 1 − x²/2, b = h/m and c = −k h (1 − x²/4), and showed that its determinant a² − b c is 1. For x < 2 the number a lies between −1 and 1, and we can write a = cos θ with θ between 0 and π; then b c = a² − 1 = −sin² θ. Now take the linear system ż = A z with

A = (θ/(h sin θ)) [[0, b], [c, 0]].  {#eq:modified-matrix}

Its square is A² = (θ²/(h² sin² θ)) b c I = −(θ/h)² I, so A acts as a rotation of rate ω̃ = θ/h, and its flow over the time h is the series exp(h A) = Σ (h A)ⁿ/n!, whose even terms sum to cos(ω̃ h) I and odd terms to (sin(ω̃ h)/ω̃) A. With ω̃ h = θ this is cos θ I + (sin θ/ω̃)(θ/(h sin θ)) [[0, b], [c, 0]] = [[a, b], [c, a]], one Verlet step exactly. The step is the exact flow, over one step, of a linear oscillator whose frequency is fixed by cos(ω̃ h) = 1 − x²/2 = 1 − 2 sin²(ω̃ h/2), that is,

ω̃ = (2/h) arcsin(ω h/2) = ω (1 + (ω h)²/24 + …),  {#eq:modified-frequency}

and whose energy is the quadratic form that A keeps, proportional to b p² − c q²: its H̃. The modified equation of this case is a whole oscillator, and two errors of the step can be read off it. The energy H differs from the kept H̃ by a term of order h², bounded at every step, the band of the step's energy error. The frequency differs from ω by a share of order h², and that error is kept too, so the phase of the computed oscillator runs ahead of the true one by an amount that grows in proportion to the time. At the pendulum's small-swing frequency, {{eval:number(intd.ground_omega(), 4)}} rad/s, and a step of 0.05 s, x = {{eval:number(intd.linear_shadow()[0], 4)}} and ω̃/ω − 1 = {{eval:number(intd.linear_shadow()[2], 4)}}, against x²/24 = {{eval:number(intd.linear_shadow()[3], 4)}}; in 100 s the computed oscillator gains {{eval:number(intd.linear_phase(), 2)}} rad of phase on the true one, while its energy stays in its band. A symplectic step trades an error that would grow in the energy for one that grows in the phase, as the Earth's perihelion shows in a long run.

Ronald Ruth{{index:Ruth, Ronald D.}}, at the Lawrence Berkeley Laboratory, built explicit symplectic steps of second and third order in 1983 for following particles round accelerators for many turns, and put the point in one sentence about iterating a symplectic map: "This is possible since the map is the solution of some physical Hamiltonian problem which, in some sense, is close to the original problem. For other integration methods this is not the case and iterations must be terminated at some point."[@ruth1983canonical, 2669] {{chronology:ruth1983-canonical}} In Beijing, Feng Kang{{index:Feng Kang}} set out in 1984 a program of difference schemes that keep the symplectic structure of Hamiltonian systems.[@feng1985difference] {{chronology:feng1984-symplectic}} Ruth's "in some sense" is made precise by the series {{ref:eq:modified}}, constructed in the next section.

## The series of a nonlinear step {#sec:series}

Take one degree of freedom, H = p²/(2m) + V(q), with a force −V′(q) of any form, and Verlet's step: a half kick, a drift, a half kick,

p_{½} = p − (h/2) V′(q),  q_1 = q + (h/m) p_{½},  p_1 = p_{½} − (h/2) V′(q_1).  {#eq:verlet}

We expand the step in powers of h. The place needs nothing further: $q_1$ = q + h p/m − h² V′/(2m), exactly, with V′ and its derivatives taken at q. For the momentum, Taylor's theorem with Lagrange's remainder gives V′($q_1$) = V′ + V″ ($q_1$ − q) + ½ V‴ ($q_1$ − q)² + O(h³), and with $q_1$ − q = h p/m − h² V′/(2m),

p_1 = p − h V′ − (h²/(2m)) V″ p + (h³/(4m)) V″ V′ − (h³/(4m²)) V‴ p² + O(h⁴).  {#eq:verlet-series}

The exact flow is expanded the same way. Along it the first derivatives are p/m for q and −V′ for p; differentiating along the motion with the chain rule, the second derivatives are −V′/m and −V″ p/m, and the third −V″ p/m² and −V‴ p²/m² + V″ V′/m. Then

q(h) = q + h p/m − h² V′/(2m) − h³ V″ p/(6m²) + O(h⁴),  p(h) = p − h V′ − h² V″ p/(2m) + (h³/6)(V″ V′/m − V‴ p²/m²) + O(h⁴).  {#eq:flow-series}

The step and the flow agree in the terms of order h and h². The method's local error therefore begins at h³, and the coefficient $f_1$ of {{ref:eq:modified}} is zero. The difference at order h³ is

q_1 − q(h) = h³ V″ p/(6m²),  p_1 − p(h) = h³ (V″ V′/(12m) − V‴ p²/(12m²)),  {#eq:difference}

the momentum's coefficient being (1/4 − 1/6) = 1/12 of each term. The flow of ż = f + h² $f_2$ over the time h is the flow of f plus h · h² $f_2$ + O(h⁴), since the extra term acts for a time h and its effect on the rest enters only at higher order; so $f_2$ is the vector {{ref:eq:difference}} divided by h³. Is it a Hamiltonian field? Try

H_2 = V″ p²/(12m²) − V′²/(24m).  {#eq:h2}

Then ∂$H_2$/∂p = V″ p/(6m²), the first component of $f_2$, and −∂$H_2$/∂q = −V‴ p²/(12m²) + V′ V″/(12m), the second. To order h², one Verlet step is the exact flow over the time h of the Hamiltonian

H̃ = H + h² H_2,  {#eq:shadow}

the {{define:modified Hamiltonian}} of the step. With several degrees of freedom, H = ½ pᵀ M⁻¹ p + V(q) with a constant mass matrix M, the same computation with vectors gives $H_2$ = (1/12) V″(v, v) − (1/24) F · M⁻¹ F, with v = M⁻¹ p the velocity, F = −∇V the force and V″(v, v) the second derivative of V along v.

Two checks. For the linear oscillator V = ½ k q², and H̃ = (p²/(2m))(1 + x²/6) + ½ k q² (1 − x²/12); the ratio of its two coefficients, (k/m)(1 − x²/12)/(1 + x²/6) = ω²(1 − x²/4 + O(x⁴)), is the ratio in the exact invariant of the linear step, so the series and the closed form agree to the order the series is carried. For the pendulum, a bob of 1 kg on a rod of 1 m, the coordinate is the angle, the mass is m ℓ² and V = −m g ℓ cos q. At the release from 60°, where p = 0, h² $H_2$ = −h² V′²/(24 m ℓ²) = {{eval:number(intd.release_correction()[0], 3)}} J at a step of 0.05 s, a share {{eval:number(abs(intd.release_correction()[1]), 2)}} of |H₀|: the step's own energy lies that far from the pendulum's.

One more property fixes the series' shape. Verlet's step is its own reverse: the step of −h applied to (q₁, p₁) undoes the half kick, the drift and the half kick in turn and returns (q, p), so Φ_{−h} = Φ_h⁻¹. A method with this property is a {{define:symmetric method}}, and its modified equation holds only even powers of h.

::: proof Time-reversibility eliminates all odd powers in the modified equation
1. Let $f̃_h = f + h f_1 + h² f_2 + h³ f_3 + ⋯$ denote the formal modified vector field whose time-h flow matches Φ_h to every order in h.
2. Reversing time along a single autonomous vector field inverts its flow: the flow of $f̃_h$ over time −h is Φ_h⁻¹.
3. By symmetry of the method, Φ_h⁻¹ = Φ_{−h}. On the other hand, by definition of the modified equation evaluated at step −h, Φ_{−h} is the flow of $f̃_{−h}$ over time −h.
4. Matching Taylor expansions of the time-(−h) flows determines the formal vector field uniquely order by order, forcing $f̃_{−h}(z) = f̃_h(z)$ identically.
5. Comparing coefficients of hʲ yields (−1)ʲ f_j(z) = f_j(z), so f_{2k−1}(z) = 0 for every k ≥ 1. In particular, for Störmer–Verlet the local error after H + h² H₂ begins at order h⁵.
:::

::: example verlet-bch-oscillator Poisson-bracket structure of H₂ and the linear oscillator check
For a separable Hamiltonian H = T(p) + V(q) with T = ½ pᵀ M⁻¹ p, the symmetric Strang splitting Φ_h = exp((h/2) L_V) ∘ exp(h L_T) ∘ exp((h/2) L_V) is governed by the Baker–Campbell–Hausdorff formula for Lie derivatives L_F = {·, F}:

H̃ = T + V + h² (1/12 {T, {T, V}} − 1/24 {V, {V, T}}) + O(h⁴).

Evaluating the nested Poisson brackets gives {T, V} = −v · ∇V, {T, {T, V}} = vᵀ (∇²V) v = V″(v, v), and {V, {V, T}} = |∇V|²_{M⁻¹} = F · M⁻¹ F, reproducing {{num:eq:h2}} in arbitrary dimension n. For the 1D harmonic oscillator V = ½ k q², this gives H̃ = (p²/(2m))(1 + x²/6) + ½ k q² (1 − x²/12), whose coefficient ratio ω² (1 − x²/12)/(1 + x²/6) = ω² (1 − x²/4 + O(x⁴)) matches the exact invariant b p² − c q² of {{num:eq:modified-matrix}} through O(h²).
:::

::: sim
`bands.verlet_shadow(system, phase, dt, mass)` in `physics/analytical/bands.py` returns H̃ = H + h² $H_2$ and h² $H_2$, with V″(v, v) read from the Jacobian of the phase field by dual numbers and F from `integrators.forces`. It checks the mass matrix constant and H separable, as the step does (A10.9), and states the remainder, of order h⁴, as estimated (A10.10). `tests/test_tier10_shadow.py` halves the step on the 60° pendulum.
:::

## Why the correction is a Hamiltonian {#sec:hamiltonian}

That f₂ came out as the Hamiltonian vector field of a scalar function H₂ is not an accident of algebra; it is forced by the geometric invariant shared by every Hamiltonian flow and every symplectic integrator. On 2n-dimensional phase space with coordinates z = (q, p) and canonical matrix

J = [[0, I_n], [−I_n, 0]],  Jᵀ = −J,  J² = −I_{2n},

Hamilton's equations read ż = J ∇H(z). A smooth map Ψ : ℝ²ⁿ → ℝ²ⁿ is {{define:symplectic}} when its Jacobian DΨ preserves the canonical 2-form ω = Σ_{i=1}^n dp_i ∧ dq_i, equivalently

(DΨ(z))ᵀ J⁻¹ DΨ(z) = J⁻¹  (or equivalently (DΨ(z))ᵀ J DΨ(z) = J).  {#eq:symplectic-cond}

In one degree of freedom (n = 1), condition {{num:eq:symplectic-cond}} reduces to det(DΨ) = 1, exact preservation of oriented phase-space area.

::: proof Exact Hamiltonian flows and Störmer–Verlet are symplectic in n degrees of freedom
1. Exact flow: differentiate M(t) = (Dφ_t)ᵀ J⁻¹ Dφ_t along the variational equation (d/dt) Dφ_t = J S(t) Dφ_t, where S(t) = D²H(φ_t(z)) is the symmetric Hessian of H:

   dM/dt = (Dφ_t)ᵀ (S Jᵀ J⁻¹ + J⁻¹ J S) Dφ_t = (Dφ_t)ᵀ (−S + S) Dφ_t = 0,

   using Jᵀ = −J and J⁻¹ = −J. Since M(0) = J⁻¹, (Dφ_t)ᵀ J⁻¹ Dφ_t = J⁻¹ for all t.
2. Störmer–Verlet: each half-kick K_{h/2}(q, p) = (q, p − (h/2) ∇V(q)) has block Jacobian [[I, 0], [−(h/2) D²V, I]], and direct block multiplication confirms its transpose times J⁻¹ times itself equals J⁻¹ because D²V is symmetric. Each drift D_h(q, p) = (q + h M⁻¹ p, p) has Jacobian [[I, h M⁻¹], [0, I]], which satisfies {{num:eq:symplectic-cond}} because M⁻¹ is symmetric.
3. Because symplectic matrices form a group under multiplication, the composition Φ_h = K_{h/2} ∘ D_h ∘ K_{h/2} preserves ω identically for every step h and every dimension n.
:::

Now we show that any symplectic one-step method admits a Hamiltonian modified equation to every order in h.

::: proof Every truncation of a symplectic method's modified equation is Hamiltonian
1. Assume inductively that the modified equation is Hamiltonian up to order h^{r−1}, with scalar Hamiltonian K_r, so that the step Φ_h differs from the time-h flow φ_h of K_r by h^{r+1} f_r(z) + O(h^{r+2}).
2. Write J_φ = Dφ_h. Since φ_h is Hamiltonian, J_φᵀ J⁻¹ J_φ = J⁻¹ (in 1 DOF, det J_φ = 1), and J_φ = I + O(h).
3. Differentiate Φ_h = φ_h + h^{r+1} f_r + O(h^{r+2}) to obtain DΦ_h = J_φ + h^{r+1} Df_r + O(h^{r+2}). In one degree of freedom,

   det(J_φ (I + h^{r+1} J_φ⁻¹ Df_r)) = 1 · (1 + h^{r+1} tr(Df_r) + O(h^{r+2})).  {#eq:det}

   Because det(DΦ_h) = 1 identically in h, tr(Df_r) = ∂f_{r,q}/∂q + ∂f_{r,p}/∂p = 0.
4. In general dimension 2n, substituting DΦ_h into (DΦ_h)ᵀ J⁻¹ DΦ_h = J⁻¹ and extracting the coefficient of h^{r+1} gives

   (Df_r)ᵀ J⁻¹ + J⁻¹ Df_r = 0,

   which states that the matrix A(z) = J⁻¹ Df_r(z) is symmetric (Aᵀ = −(Df_r)ᵀ J⁻¹ = J⁻¹ Df_r = A).
5. Define the scalar function along rays from the origin (Poincaré's homotopy formula):

   H_r(z) = ∫₀¹ (J⁻¹ f_r(t z)) · z dt  (in 1 DOF: H_r(q, p) = ∫₀¹ (p f_{r,q}(tq, tp) − q f_{r,p}(tq, tp)) dt).  {#eq:poincare-lemma}

6. Differentiating under the integral sign with respect to z_i and using symmetry of A(tz) = J⁻¹ Df_r(tz) yields

   ∂H_r/∂z_i = ∫₀¹ [ (J⁻¹ f_r(tz))_i + t Σ_j A_{ji}(tz) z_j ] dt = ∫₀¹ (d/dt)[ t (J⁻¹ f_r(tz))_i ] dt = (J⁻¹ f_r(z))_i.

   Multiplying by J gives f_r(z) = J ∇H_r(z) on any star-shaped domain, completing the induction.
:::

What if H(q, p) is not separable — for instance, a charged particle in a magnetic field H = (p − e A(q))²/(2m), or a constrained pendulum chain whose mass matrix M(q) depends on q? Explicit kick-drift splitting no longer applies. The implicit midpoint rule

z₁ − z₀ = h J ∇H((z₀ + z₁)/2)  {#eq:implicit-midpoint}

remains symplectic for arbitrary smooth Hamiltonians, separable or non-separable.

::: proof Symplecticity of the implicit midpoint rule via the Cayley transform
1. Differentiate {{num:eq:implicit-midpoint}} with respect to z₀, letting S = D²H((z₀ + z₁)/2) be the symmetric Hessian at the midpoint:

   DΦ_h − I = (h/2) J S (I + DΦ_h)  ⇒  (I − (h/2) J S) DΦ_h = I + (h/2) J S.

2. For small enough h, I − (h/2) J S is invertible and DΦ_h = (I − (h/2) J S)⁻¹ (I + (h/2) J S).
3. Set B = (h/2) J S. Using Jᵀ = −J, J⁻¹ = −J and Sᵀ = S, observe that Bᵀ J⁻¹ = −(h/2) S Jᵀ J⁻¹ = −(h/2) S = −J⁻¹ B, so (I ± B)ᵀ J⁻¹ = J⁻¹ (I ∓ B).
4. Compute directly:

   (DΦ_h)ᵀ J⁻¹ DΦ_h = (I + B)ᵀ (I − B)⁻ᵀ J⁻¹ (I − B)⁻¹ (I + B) = (I + B)ᵀ J⁻¹ (I + B)⁻¹ (I − B)⁻¹ (I + B) = J⁻¹ (I − B) (I − B)⁻¹ = J⁻¹,

   because (I − B) and (I + B) commute. Thus the implicit midpoint rule is exactly symplectic and symmetric (Φ_{−h} = Φ_h⁻¹) for every smooth Hamiltonian H(q, p).
:::

::: example implicit-midpoint-nonseparable Non-separable Hamiltonians and magnetic motion
Consider the double pendulum or a relativistic bead on a rotating hoop, where M(q) varies with angle and p appears coupled to q. Störmer–Verlet is undefined because the kinetic energy cannot be drifted independently of the coordinates. Solving {{num:eq:implicit-midpoint}} by Newton's method at each step (and certifying uniqueness via Krawczyk's interval operator) produces an exactly symplectic, time-reversible map whose modified Hamiltonian H̃ = H + h² H₂ + O(h⁴) bounds the energy over hundreds of thousands of periods.
:::

A step that does not keep area has no such function. How far RK4 is from keeping it can be found exactly for the linear oscillator. There the motion is ż = A z with a constant matrix A whose eigenvalues are ±iω, and the four stages of an RK4 step combine into the matrix R(hA), with R(s) = 1 + s + s²/2 + s³/6 + s⁴/24 the first five terms of the exponential series. The eigenvalues of R(hA) are R(±iωh), two complex conjugates, and its determinant is their product, |R(ix)|² with x = ωh:

|R(ix)|² = (1 − x²/2 + x⁴/24)² + (x − x³/6)² = 1 − x⁶/72 + x⁸/576.  {#eq:rk4-area}

The terms in x² and x⁴ cancel, and the first that survives is −x⁶/72: each step loses a share of area of order h⁶, and by {{ref:eq:det}}, with r = 5, the divergence of RK4's modified equation begins at order h⁵. On the pendulum, one RK4 step from the release at 0.05 s multiplies area by {{eval:f"{intd.area_ratios()['rk4']:.12f}"}}, and one Verlet step by {{eval:f"{intd.area_ratios()['verlet']:.12f}"}}, the last to every digit of the arithmetic. Halving RK4's step divides the share of area it loses by {{eval:number(intd.rk4_orders()[0], 3)}}, near 2⁶ = 64, the order of {{ref:eq:rk4-area}} for a force that is not linear. Nothing RK4 keeps plays the part of H̃, and its energy drifts: in the same run the share (H − H₀)/|H₀| is {{eval:number(intd.rk4_end()[0], 3)}} at 50 s and {{eval:number(intd.rk4_end()[1], 3)}} at 100 s, twice as far in twice the time, with one sign. Halving the step divides the departure at 100 s by {{eval:number(intd.rk4_orders()[1], 3)}}, near 2⁵ = 32: a loss of order h⁶ in each of t/h steps adds to a drift of order t h⁵.

## How long the shadow lasts {#sec:how-long}

The modified Hamiltonian is kept by its own flow exactly and by the step to the order of the series' remainder. The remainder can be summed over a run to prove polynomial-time near-conservation of energy directly.

::: proof Polynomial-time energy confinement from truncated backward error analysis
1. Let K_r be the modified Hamiltonian truncated after its $h^{r−1}$ term, and suppose the computed orbit {z_k} remains in a compact set Z on which one step differs from the exact time-h flow φ_h of K_r by at most $C h^{r+1}$, and K_r is Lipschitz with constant L on Z.
2. Because K_r is conserved along its own flow, K_r(φ_h(z_k)) = K_r(z_k). Hence at each step

   |K_r(z_{k+1}) − K_r(z_k)| = |K_r(Φ_h(z_k)) − K_r(φ_h(z_k))| ≤ L C h^{r+1}.  {#eq:one-step}

3. Summing the triangle inequality over n steps with n h = t gives

   |K_r(z_n) − K_r(z_0)| ≤ n L C h^{r+1} = L C t h^r.  {#eq:drift-bound}

4. On Z the difference K_r − H = h² H₂ + h⁴ H₄ + ⋯ is bounded in magnitude by D h² for some constant D. Applying the triangle inequality twice yields

   |H(z_n) − H(z_0)| ≤ |H(z_n) − K_r(z_n)| + |K_r(z_n) − K_r(z_0)| + |K_r(z_0) − H(z_0)| ≤ 2 D h² + L C t h^r.  {#eq:energy-bound}
:::

For Verlet, r can be taken as 4 with the single correction of {{ref:eq:shadow}}, since the remainder after it is of order h⁵ in one step. The energy then stays in a band of order h² for every time t up to about h⁻², and the shadow itself departs by at most L C t h⁴. If the force has derivatives of every order, more terms of the series can be computed, r taken larger, and the band shown to hold for times longer than any fixed power of 1/h. The series does not converge in general: its coefficients grow like factorials. Giancarlo Benettin and Antonio Giorgilli, and then Ernst Hairer and Christian Lubich, showed that for a force analytic in a neighbourhood of the motion the series can be cut at an order near c/h, where the remainder is smallest, and that the energy is then kept within a band of order h² for times as long as $e^{c/h}$.[@benettin1994hamiltonian; @hairer1997lifespan; @hairer2006geometric, chap. IX] {{chronology:benettin1994-exponential}} The proof of that sharper statement needs bounds on every coefficient of the series from Cauchy's estimates for analytic functions, which this book has not developed; the argument of {{ref:eq:drift-bound}} is the part of it the book uses, and it is proved here in full.

The pendulum shows each of these orders ({{ref:fig:shadow}}). At 0.05 s the energy's largest departure over 100 s is {{eval:number(intd.worst("verlet", intd.STEP), 3)}} of |H₀|; the modified Hamiltonian's is {{eval:number(intd.worst("verlet", intd.STEP, which=2), 3)}}, {{eval:f"{intd.worst('verlet', intd.STEP) / intd.worst('verlet', intd.STEP, which=2):.0f}"}} times smaller. Halving the step divides the first by {{eval:number(intd.ratios()[0], 4)}} and the second by {{eval:number(intd.ratios()[1], 4)}}: orders two and four. The shadow's departure in the first 10 s is {{eval:number(intd.first_and_last()[0], 4)}} and in the last 10 s {{eval:number(intd.first_and_last()[1], 4)}}. The two differ by {{eval:number(abs(intd.first_and_last()[1] - intd.first_and_last()[0]) / intd.first_and_last()[0], 1)}} of themselves: over two thousand steps no growth in proportion to the time shows, though {{ref:eq:drift-bound}} would allow one of order t h⁴.

::: figure shadow
{{svg:intd.shadow_figure}}
The 1 m pendulum let go at 60°, stepped by Verlet every 0.05 s, over its first 10 s. Left: the energy's departure from its start as a share of |H₀|, a swing between zero and {{eval:number(-intd.worst("verlet", intd.STEP, end=10.0), 3)}} twice in each period of the pendulum, when the bob passes the bottom. Right, on a scale a hundred times finer: the departure of H̃ = H + h² $H_2$, the quantity the step keeps to order h⁴.
:::

The argument used nothing about the motion's regularity. It holds as written for the chaotic double pendulum, where the computed trajectory leaves the true one within seconds: both stay near one surface of constant energy, and the computation describes, for a long time, a motion that a nearby Hamiltonian system makes exactly.

::: figure order
{{svg:intd.order_figure}}
The largest departure over 100 s, as a share of |H₀|, at steps of 0.1, 0.05, 0.025 and 0.0125 s, on logarithmic scales. Blue: the pendulum's energy under Verlet, falling by a factor near four at each halving. Green: the modified Hamiltonian H + h² $H_2$ under the same runs, falling by a factor near sixteen. Amber: the energy under the fourth-order composition of the next section, also falling by sixteen.
:::

::: sim
[Three integrators, one pendulum](preset:HAMILTONIAN_KEPT) is Chapter 16's run of this pendulum; the runs here repeat its Verlet system at four steps in `intd.run`, with `bands.verlet_shadow` read after every step. The implicit midpoint rule, symplectic for any H, keeps the double pendulum's H in a band of order h² over 10⁵ steps (`tests/test_tier10_implicit.py`), the case of a nonseparable H that Verlet refuses (A10.9).
:::

## A step of fourth order from three of second {#sec:composition}

The modified Hamiltonian is also a tool for building steps. Compose three Verlet steps of lengths $w_1$ h, $w_0$ h and $w_1$ h. Each is the flow, over its own time, of the Hamiltonian H + (w h)² $H_2$ + O(h⁴), with w its own weight. Write the step of weight w as the flow of H over the time w h, perturbed by the term (w h)² $H_2$ acting for the time w h: its effect on the state is (w h)³ times the field of $H_2$, plus terms of order h⁴. Compose the three. The three flows of H join into the flow of H over the time (2 $w_1$ + $w_0$) h, since a flow over two times in succession is the flow over their sum. The three perturbations add, each carried to the end of the step by flows of H over times of order h, which change them only at order h⁴. The composed step is therefore the flow over the time h of

H + h² (2w_1³ + w_0³) H_2 + O(h³)  when 2w_1 + w_0 = 1.  {#eq:composed}

The composition is symmetric, being a palindrome of symmetric steps, so the term of order h³ is zero by the argument of {{ref:sec:series}}, and if also

2w_1³ + w_0³ = 0,  {#eq:order-four}

the error of the modified Hamiltonian begins at h⁴: the step is of order four. The two conditions give $w_0$ = −∛2 $w_1$ and $w_1$ = 1/(2 − ∛2) = {{eval:number(intd.yoshida_weights()[0], 5)}}, $w_0$ = {{eval:number(intd.yoshida_weights()[1], 5)}}. The middle step runs backward in time, by more than one whole step. Haruo Yoshida{{index:Yoshida, Haruo}} published this construction in 1990, with its extension to every even order by repeating it.[@yoshida1990construction] {{chronology:yoshida1990-composition}} Ruth's third-order map of 1983 had already taken a backward substep: among its weights are −1/24 for a kick and −2/3 for a drift.[@ruth1983canonical, 2671] Each piece of the composition keeps area, so the whole does, and it has a modified Hamiltonian of its own.

On the pendulum at 0.05 s the composed step keeps the energy within {{eval:number(intd.worst("yoshida", intd.STEP), 3)}} of |H₀| over 100 s, and halving the step divides that by {{eval:number(intd.ratios()[2], 4)}}, the order four of {{ref:fig:order}}. It costs three force evaluations a step. At the same cost, Verlet at a third of the step keeps the energy within {{eval:number(intd.equal_cost()[0], 3)}}, {{eval:number(intd.equal_cost()[0] / intd.equal_cost()[1], 2)}} times wider.

::: sim
No engine function holds the composition: `intd.yoshida` calls `integrators.stormer_verlet` three times with the weights above, and each call checks A10.9 as the scene's steps do. `stormer_verlet` takes a step of negative length as it takes any other, being a map of phase space with no direction of time.
:::

## Where the shadow is lost {#sec:lost}

Three conditions carried the argument: a fixed step, a step that keeps area, and a step small enough for the series to describe it. Remove any one, and the band goes.

A step too long for the series. For the linear oscillator {{ref:eq:modified-frequency}} has a real ω̃ only for ω h < 2; past it, a = 1 − x²/2 lies below −1, the step's matrix has a real eigenvalue of size above 1, and every start off the line of the other eigenvector grows without bound. For the 1 m pendulum's small swings the limit is a step of {{eval:number(intd.stability_limit(), 3)}} s.

A step changed with the state. Let the step at each stride be h (1 + ½ cos q), longer where the bob hangs low and shorter where it is high, a rule of the kind that an integrator choosing its own step from an error estimate follows. Each stride is a Verlet step and keeps area, but each is the flow of a different modified Hamiltonian, H + $h_k^2$ $H_2$, and no single function is kept from one stride to the next. The energy drifts ({{ref:fig:drift}}): at h = 0.05 s it stands {{eval:number(intd.varying_mid(), 3)}} of |H₀| above its start after 50 s and {{eval:number(intd.varying()[0], 3)}} after 100 s, and at 0.025 s, {{eval:number(intd.varying_mid(intd.STEP / 2), 3)}} and {{eval:number(intd.varying()[1], 3)}}. Halving the step divides the drift at 100 s by {{eval:number(intd.varying()[0] / intd.varying()[1], 2)}} in these two runs; its law in the step is measured here, and is left underived. A variable step can be made to keep the band by changing the time variable itself, so that the variable step in t becomes a fixed step of a new Hamiltonian system in a new time; the construction is stated here without its proof.[@hairer2006geometric, chap. VIII]

::: figure drift
{{svg:intd.drift_figure}}
The pendulum's energy over 100 s under Verlet, as a share of |H₀|. Blue: a fixed step of 0.05 s, in its band. Amber: a step of 0.05 (1 + ½ cos q) s, set by the state at each stride, which drifts upward.
:::

A step that does not keep area. RK4, of order four, keeps the energy better than Verlet at first and loses it in proportion to the time, as {{ref:sec:hamiltonian}} measured; its modified equation has a divergence, and the step has nothing in place of H̃ to keep.

::: sim
`bands.band` refuses a linear oscillator's band at ω h ≥ 2, naming A10.10: asked for the pendulum's small-swing ω at a step of 0.7 s it raises "{{refusal:intd.bands.band(intd.ground_omega(), 0.7)}}". `integrators.area_ratio` of `integrators.step_jacobian` gives the area factors above (A10.7); the scene reads every hundredth step's Jacobian in the proven arithmetic and names RK4 and forward Euler as keeping no area. The varying step is `intd.run(..., varying=True)`; the scene's integrators take a fixed step, in equal substeps of the scene's clock. For any compiled `.scene` world, `python3 tools/world.py phase <file>` writes a mandatory `phase.svg` energy-drift and phase-portrait diagnostic confirming visually whether a chosen symplectic integrator (Störmer–Verlet, implicit midpoint, or Yoshida-4) holds energy inside its bounded shadow-Hamiltonian band.
:::

## What a step keeps {#sec:conclusion}

A step that keeps area is the exact flow, to any order the series is carried, of a Hamiltonian H̃ that lies within a distance of order h² of H for Verlet, and the computed energy is held in a band about H̃'s constant value for times longer than any fixed power of 1/h when the force is smooth, and, by the theorem stated above without its proof, exponentially long when the force is analytic. What the step gives up is the phase: the computed motion runs on a nearby system's clock, and its error in time grows in proportion to the time. Newton's polygon kept one conserved quantity exactly because each kick pointed along the radius; a symplectic step keeps a nearby energy because each of its pieces is a Hamiltonian flow. Both properties are structural, set by the form of the step, and both are lost by a step whose length follows the state or whose pieces are not flows.

The scheme carries the name of Carl Störmer{{index:Störmer, Carl}}, who used higher-order variants of it in 1907 to compute the paths of charged particles in the Earth's magnetic field.[@hairer2003geometric, §1.3] The force on a moving charge depends on its velocity, and its Hamiltonian, (p − e A)²/(2m) with A the vector potential, mixes places and momenta in one term, so that the split into a kick that depends on the place alone and a drift that depends on the momentum alone is no longer at hand. Ruth closed his note with that Hamiltonian as an open case: a map of second order was probably possible, and one of higher order might be difficult to write explicitly.[@ruth1983canonical, 2671] The fields that exert such forces, and the motion of charges in them, come next.

## Problems

::: problem polygon-energy derivation
The polygon of {{ref:fig:polygon}} is the step $q_1$ = q + h p/m, $p_1$ = p − h V′($q_1$), written here for one degree of freedom. Expand it to order h², match it to the exact flow as in {{ref:sec:series}}, and find the first term of its modified Hamiltonian. How wide is the band of its energy?
::: shows
The step gives $q_1$ = q + h p/m and $p_1$ = p − h V′ − h² V″ p/m + O(h³); against the flow, the differences at order h² are h² V′/(2m) in the place and −h² V″ p/(2m) in the momentum, the field of $H_1$ = p V′/(2m), so H̃ = H + (h/(2m)) p V′(q) + O(h²). The step is not symmetric, its series holds a term of order h, and the energy's band is of order h, one order wider than Verlet's.
:::

::: problem rk4-area conceptual
RK4 is of order four and Verlet of order two, yet over long runs Verlet keeps the energy and RK4 does not. Explain from {{ref:eq:det}} and {{ref:eq:rk4-area}} which property of a step decides this, and why the order of its local error does not.
::: shows
That a step whose Jacobian has determinant 1 has a modified equation that is Hamiltonian at every order, so a nearby H̃ is kept with no drift; RK4's determinant differs from 1 at order h⁶, its modified field has a divergence at order h⁵, and the loss adds step by step into a drift in proportion to the time, however small each step's error.
:::

::: problem sixth-order derivation
The fourth-order step of {{ref:sec:composition}} is symmetric, and its modified Hamiltonian is H + h⁴ $H_4$ + O(h⁶). Compose three such steps of lengths $v_1$ h, $v_0$ h and $v_1$ h, and find the weights that make the composition of order six.
::: shows
The argument of {{ref:eq:composed}} with the fifth powers in place of the cubes: 2 $v_1$ + $v_0$ = 1 and 2 $v_1^5$ + $v_0^5$ = 0, so $v_1$ = 1/(2 − ⁵√2) = {{eval:number(intd.yoshida6_weights()[0], 5)}} and $v_0$ = {{eval:number(intd.yoshida6_weights()[1], 5)}}; nine Verlet steps in all, Yoshida's construction carried one order further.
:::

::: problem phase-radian estimate
From {{ref:eq:modified-frequency}}, estimate how long the small-swing pendulum, stepped by Verlet at 0.05 s, takes to lead the true motion by one radian of phase, and how long at 0.0125 s.
::: shows
The time 1/(ω̃ − ω) ≈ 24/(ω³h²): {{eval:number(intd.radian_time(intd.STEP), 3)}} s at 0.05 s and {{eval:number(intd.radian_time(intd.STEP / 4), 3)}} s at 0.0125 s, sixteen times longer, while the energy's band narrows by the same sixteen.
:::

::: problem varying-step computational
With `intd.run("verlet", h, varying=True)`, run the pendulum with the step set by the state at h = 0.0125 s and compare the drift at 100 s with the two runs of {{ref:sec:lost}}. Then make the step depend on the time instead, h (1 + ½ cos t), and say whether the band returns.
::: shows
The factor by which the drift falls at a further halving, read from the run, set beside the {{eval:number(intd.varying()[0] / intd.varying()[1], 2)}} of the first halving; and, for the step set by the time, the departure read the same way, with the reason the argument of {{ref:eq:drift-bound}} does not apply as it stands: each stride is still the flow of its own modified Hamiltonian, H + h_k² H₂, and the bound must be rebuilt by summing the changes (h_{k+1}² − h_k²) H₂ from stride to stride, which the run then tests.
:::

::: problem explicit-euler-area derivation
For the harmonic oscillator H = p²/(2m) + ½ k q² with ω² = k/m, write the step matrices of explicit Euler (q₁ = q + h p/m, p₁ = p − h k q) and symplectic Euler (q₁ = q + h p/m, p₁ = p − h k q₁). Compute both determinants explicitly and show that explicit Euler multiplies energy by 1 + ω² h² at every step while symplectic Euler preserves the modified quadratic form H̃ = H − ½ ω² h q p identically.
::: shows
Explicit Euler has matrix [[1, h/m], [−k h, 1]], determinant 1 + ω² h² > 1, and H(z₁) = (1 + ω² h²) H(z₀), blowing up exponentially for every h > 0. Symplectic Euler has matrix [[1, h/m], [−k h, 1 − ω² h²]], determinant 1, and direct substitution confirms H̃(z₁) = H̃(z₀) identically for ω h < 2.
:::

::: problem trapezoidal-vs-midpoint derivation
Compare the implicit midpoint rule {{num:eq:implicit-midpoint}} with the implicit trapezoidal rule z₁ − z₀ = (h/2) (J ∇H(z₀) + J ∇H(z₁)) on a nonlinear Hamiltonian in 1 DOF. Show that the trapezoidal rule is not symplectic (DΦ_h^T J⁻¹ DΦ_h ≠ J⁻¹ when S(z₀) ≠ S(z₁)), yet is conjugate to the midpoint rule via the half-step map Ψ = I + (h/2) J ∇H.
::: shows
Differentiating gives (I − (h/2) J S₁) DΦ_trap = I + (h/2) J S₀; when S₀ ≠ S₁ the matrices fail to commute, so det DΦ_trap = det(I + (h/2) J S₀) / det(I − (h/2) J S₁) ≠ 1 in general. Writing y = z₀ + (h/2) J ∇H(z₀) shows that Φ_trap = Ψ⁻¹ ∘ Φ_mid ∘ Ψ, explaining why trapezoidal orbits inherit bounded energy on a deformed symplectic form despite det DΦ_trap ≠ 1.
:::

## Further reading

- I. Newton, *The Mathematical Principles of Natural Philosophy*, trans. A. Motte (1729), Book I, Section II, Proposition I: the polygon of equal triangles.
- R. D. Ruth, "A Canonical Integration Technique", *IEEE Transactions on Nuclear Science* 30 (1983), 2669–2671: symplectic maps of second and third order built from generating functions, in three pages.
- H. Yoshida, "Construction of Higher Order Symplectic Integrators", *Physics Letters A* 150 (1990), 262–268.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), chapters II, V and IX: composition methods, symmetric methods, and backward error analysis with its exponential estimates.
- E. Hairer, C. Lubich and G. Wanner, "Geometric Numerical Integration Illustrated by the Störmer–Verlet Method", *Acta Numerica* 12 (2003), 399–450: the history of the scheme and its long-time behaviour in fifty pages.
