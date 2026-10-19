# Tier 13a: continuum mechanics, sub-tier 0 (diffusion)

Code: `engine/tier13a_continuum/diffusion.py`, assumptions `A13a.0.1` to `A13a.0.5` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_diffusion.py`.

Failure that opened the tier: tier 12's walkers have no field. A drop's profile read from N
independent walkers is a histogram, and a bin's count is binomial, so its relative noise is
about 1 / sqrt(N p) for a bin holding the fraction p. At N = 10⁴ walkers the worst bin of the
dye's profile, at the test's time of 1000 s, is off by 12 %. The test asserting 1 % is kept as
an expected failure, `test_the_walkers_cannot_give_the_profile_to_one_percent`.

## The trigger, and the field as the abstraction

Tier 12 follows each grain. A drop of dye spreading in water is the case where that stops being the right thing to do. Which fluorescein molecule is where is of no interest; the concentration at a place and time is. Read as a histogram of N walkers, a bin holding the fraction p of them has a count that is binomial, so its relative noise is about 1 / √(N p). At N = 10⁴ the worst bin of the profile, at 1000 s, is off by 12 % with the test's seed and 9.7 % in the preset's run. The walkers cannot give the profile to one percent: the noise falls only as the square root of N, so that bin, holding p ≈ 0.01, would need N p of order 10⁴, about 10⁶ walkers, for its noise alone to reach one percent. The field is the right abstraction: a concentration c(x, t) on a grid, which carries no molecule's identity and reaches one percent with a few hundred places. The preset [the dye spreads](preset:DYE_SPREADS) runs the walkers beside the same drop; its numbers are in its explainer.

## The dye that is not followed

Adolf Fick (1855) wrote the flux of a dissolved substance down a gradient of its
concentration c as J = -D ∂c/∂x. With the conservation of the dye, ∂c/∂t + ∂J/∂x = 0, this gives

    ∂c/∂t = D ∂²c/∂x².                                              (A13a.0.2)

For a point release of mass M at x = 0 at t = 0, in an unbounded line, the solution is

    c(x, t) = M exp(-x² / (4 D t)) / sqrt(4 π D t),

a Gaussian of variance 2 D t. The engine's `gaussian` is this function. Its check is the
equation itself: `test_the_closed_form_solves_the_diffusion_equation` compares the time
derivative with D times the second space derivative by central differences.

The field is held at grid places x_i = (i - (n-1)/2) dx. The dye is a list of concentrations, and
no molecule is followed. Each end of the grid is a no-flux boundary: its ghost place mirrors the
neighbour, so the sum Σ c_i dx is conserved (A13a.0.1). The closed form is the unbounded line,
so the grid must reach well beyond the spread. Here the half-width is 6 mm, 6.5 spreads at 1000 s.

## Two schemes, one number

Write r = D dt / dx², the diffusion number. Both schemes depend on nothing else.

Explicit (FTCS). c_i' = c_i + r (c_{i+1} - 2 c_i + c_{i-1}). For the mode of wavenumber k
the amplification factor is g = 1 - 4 r sin²(k dx / 2). It stays within [-1, 1] only when
r ≤ 1/2, that is dt ≤ dx² / (2 D) (A13a.0.3). Above the bound the highest mode, where sin² = 1,
has g < -1 and grows without limit. The engine refuses such a step on the line that checks it.
On a square grid in d dimensions the same factor gives r ≤ 1/(2d), 1/4 in the plane; the grid
here has one axis.
The truncation error is O(dt) + O(dx²).

Crank–Nicolson. The average of the explicit and the implicit scheme,
(I - (r/2) L) c' = (I + (r/2) L) c, with L the no-flux second difference. The factor becomes
g = (1 - 2 r s)/(1 + 2 r s), s = sin²(k dx / 2), whose modulus is at most 1 for every r > 0
(A13a.0.4). Bounded is not positive: g < 0 for 2 r s > 1, and above r = 1 the scheme has no
maximum principle. One step at r = 5 from a single spike leaves −0.40 at its centre. The left matrix is tridiagonal, with -r/2 off the diagonal, 1 + r inside, and
1 + r/2 at the two ends, where the mirrored ghost halves the neighbour's coefficient. It is
solved by Thomas's algorithm, whose pivots stay positive. The truncation error is O(dt²) +
O(dx²), so at a fixed r, with dt tied to dx², it is second order in dx.

Both schemes run at r = 0.425 here: dx = 2 × 10⁻⁵ m (20 µm) and dt = 0.4 s, under the
explicit bound dx²/(2D) = 0.471 s.

## The order, measured

Errors are the largest difference from the closed form, in units of the exact peak
(`peak_relative_error`). The order is log₂(E(dx)/E(dx/2)) (A13a.0.5), with dt quartered at
each halving so that r stays fixed. The test runs to T = 100 s:

| scheme          | E(dx), of peak | E(dx/2), of peak | order |
|-----------------|----------------|------------------|-------|
| explicit        | 7.30 × 10⁻⁴    | 1.82 × 10⁻⁴      | 2.001 |
| Crank–Nicolson  | 4.70 × 10⁻⁴    | 1.18 × 10⁻⁴      | 1.998 |

At the tier's time of T = 1000 s, with dx = 20 µm, the errors are 8.9 × 10⁻⁵ (explicit) and
5.8 × 10⁻⁵ (Crank–Nicolson) of the peak height 432.7 m⁻¹. Both are far inside the 1 % the
walkers could not reach.

## Data

D = 4.25 × 10⁻¹⁰ m²/s for fluorescein in water at 25 °C, from Culbertson, Jacobson and
Ramsey, Talanta 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6. The paper's
uncertainty on this value is not yet recorded in `docs/DATA.md`; the tests use its
central value alone; the 1 % bound is on the scheme's error, and D enters only through the closed form.

## Literature

- Fick (1855), "Ueber Diffusion", Annalen der Physik und Chemie 170: the flux law.
- Strang and Hancock, MIT 18.085 and 18.303, finite-difference methods for diffusion: the
  explicit and implicit schemes, their stability and their order, as the spec names them.
- Culbertson, Jacobson and Ramsey (2002), above: the measured D.

## Not yet done

The sandbox draws the grid's c(x) beside the walkers, in the Systems view. For DYE_SPREADS the
window is 20 mm centred on the origin, 1000 places of 20 µm, from −9.99 to 9.99 mm. For
DYE_IN_A_STREAM it is the window from −2.5 to 17.5 mm, 1000 places, and the stream stops at its
15 s span. The Readings' Dye grid page lets the user change the stream's current: a speed typed in
m/s, set from the scene's present moment. A speed past the Courant bound (A13a.1.1) is refused,
shown in red with its assumption, and the grid stays as it was. The profile against the Gaussian at
250, 500 and 1000 s is in the explainer's numbers and in the tests. The uncertainty of D is not yet
recorded in `docs/DATA.md`. The pressure projection is 13a.2, in its own section at the end.

## 13a.1: advection by a current

Code: `engine/tier13a_continuum/advection.py`, assumptions `A13a.1.1` to `A13a.1.3` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_advection.py` and
`tests/test_tier13a_stream.py`. The preset is [DYE_IN_A_STREAM](preset:DYE_IN_A_STREAM).

### The trigger

A river carries dye downstream. The diffusion of 13a.0 spreads a drop and cannot move its centre:
the drop released at x0 = -2.5 mm stays centred there, whatever the time. With a current of
u = 1 mm/s for T = 3 s the centre must reach x0 + uT = 0.5 mm, within one place of 20 µm, with the mass
kept to 10⁻¹². The speed is illustrative: no source for a stream's speed is recorded yet.

### The current's domain of dependence: the Courant condition

The exact solution is c(x, t) = c0(x - ut): the value at place x_i after a step dt is the value
that was at x_i - u dt before it. For u > 0, the first-order upwind step reads only place i and
its upstream neighbour i - 1, so its stencil contains that departure point only when u dt ≤ dx.
That is the Courant number C = |u| dt / dx at most one (A13a.1.1). At C = 1 the departure point is
the upstream place itself and the step is an exact shift, which the tests check. Above one the
departure point lies beyond the stencil, and the highest mode is amplified by |1 - 2C| > 1.

### The scheme, in flux form

The face between places i and i + 1 carries the flux taken from its upstream side, F = u c_i for
u > 0, and each place changes by its two faces,

    c_i' = c_i - C (c_i - c_{i-1}),   C = u dt / dx,   u > 0.

The flux form telescopes on the periodic grid, so the sum of c_i dx is conserved to rounding: the
seam between the ends is crossed by the same flux that crosses every other face (A13a.1.2). The
centre moves exactly by C dx per step, and the measured centre error is 5 × 10⁻¹⁵ of a place.

### The numerical diffusion, from the modified equation

Expand c_i^(n+1) in Taylor series about (x_i, t_n) and keep the leading terms. The scheme is
equivalent to

    c_t + u c_x = (u dx / 2)(1 - C) c_xx + O(dx²),

the modified equation of the upwind step (Warming and Hyett, 1974). Its artificial diffusion is
D_num = u dx (1 - C) / 2: zero at C = 1, and at C = 1/2 with dx = 20 µm, 5.0 × 10⁻⁹ m²/s, which is
11.8 times fluorescein's D = 4.25 × 10⁻¹⁰ m²/s. A Gaussian's variance then grows at 2 (D + D_num).

### Measured agreement

| case | measured | estimate |
|---|---|---|
| centre error, trigger (C = 1/2, T = 3 s) | 5 × 10⁻¹⁵ of a place | 0 (the flux form) |
| mass error, trigger | 0 | 0 |
| D_eff from the variance, upwind alone, C = 1/2 | 5.000 × 10⁻⁹ m²/s | D_num = 5.000 × 10⁻⁹ m²/s (4 × 10⁻¹⁶ relative) |
| variance growth, split step, C = 1 | 2.55 × 10⁻⁹ m² | 2Dt = 2.55 × 10⁻⁹ m² |
| variance growth, split step, C = 1/2 | 3.255 × 10⁻⁸ m² | 2 (D + D_num) t = 3.255 × 10⁻⁸ m² |

The test asserts the upwind rate within 5 %, and the runs agree to rounding. The agreement is an
identity of the step. For u > 0 the step is c_i' = (1 - C) c_i + C c_{i-1}: each place's dye stays
with weight 1 - C and moves one place downstream with weight C. Read as a distribution of the dye
over places, one step adds a two-point displacement, 0 with weight 1 - C and dx with weight C. Its
weights sum to one, so the mass is kept; its mean is C dx = u dt, so the centre moves at u; its
variance is C dx² - (C dx)² = C (1 - C) dx². On a periodic grid with the dye off the seam the
variances of the steps add, so the variance grows at C (1 - C) dx² / dt = 2 D_num per unit time,
with D_num = u dx (1 - C) / 2 for every profile and every C in [0, 1], to every order.

### Operator splitting (labelled)

`split_step` applies one upwind advection step, then one Crank–Nicolson diffusion step at the
diffusion number of 13a.0 (A13a.1.3). Lie splitting of the exact flows of A = -u d/dx and
B = D d²/dx² has the local error (dt²/2) [A, B], that is (dt/2) [A, B] per unit time, a global error of
order dt. For constant coefficients the two operators commute, [A, B] = 0, so in the continuum this
error vanishes; what remains is the sub-steps' own truncation, first order from the upwind step. The
splitting error becomes a real term once u or D depends on place or time, which a later sub-tier must
show.

### The walkers in the stream

The walkers take the same current as the grid: each interval moves them by u times the interval,
added to the still-water walk of 13a.0 (A13a.1.1). Their centre is at ut to the sampling noise, and
their mean square about it is 2Dt. The walkers need no splitting, since both effects act in one move.

### The grid's start

The walkers start from a point, which a grid cannot hold: its narrowest profile is one place
wide. Both presets start the grid from the closed form of a point release of 1 kg/m² at the
origin, 50 s before the grid's first tick, a Gaussian of spread √(2 D 50 s) = 0.206 mm, ten
places of 20 µm. The grid at its time t is then the closed form at t + 50 s, and the presets
compare the growth of its variance, 2Dt, with the walkers' mean square, which starts at zero.

### Literature

- Courant, Friedrichs and Lewy (1928), "Über die partiellen Differenzengleichungen der
  mathematischen Physik", Mathematische Annalen 100, 32-74: the bound from the domain of dependence.
- Warming and Hyett (1974), "The modified equation approach to the stability and accuracy
  analysis of finite-difference methods", Journal of Computational Physics 14, 159-179: the
  modified equation and the numerical diffusion.
- Strang (1968), "On the construction and comparison of difference schemes", SIAM Journal on
  Numerical Analysis 5, 506-517: operator splitting.
- Strang and Hancock, MIT 18.085 and 18.303, finite-difference methods for advection: upwind
  differences, the CFL condition and splitting, as the spec names them.

### Not yet done

The sandbox's Dye grid page sets the drift's speed (A13a.1.1), and the grid's profile is drawn
beside the walkers. The speed is illustrative and has no source in `docs/DATA.md`. Higher-order advection schemes are not begun.

## 13a.2: the pressure projection

Code: `engine/tier13a_continuum/projection.py`, assumption `A13a.2.1` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_projection.py`. The velocity
is a `VelocityField` of two float grids, as the Yee grid of 11c holds its fields; `at(i, j)` reads
a place as a `Vector` of `Quantity`s with one binary64 rounding as the radius. The inner loops stay
on floats, because a dimensioned number per place would cost every sweep.

### The trigger

The Taylor–Green vortex u = sin x cos y, v = −cos x sin y is divergence-free. Carry it one step by
itself: each component is advected by the velocity with the upwind step of 13a.1, on the periodic
32 × 32 grid of h = 2π/32, with dt = h/2 (Courant number one half at the peak speed). The grid's
divergence is 2.8 × 10⁻¹⁵ s⁻¹ at the start, which is rounding, and 0.190 s⁻¹ after the step.

### Why self-advection breaks ∇·u = 0

For a velocity carried by itself the convective term is (u·∇)u. Its divergence is

    ∂ᵢ(uⱼ ∂ⱼ uᵢ) = (∂ᵢ uⱼ)(∂ⱼ uᵢ) + u·∇(∇·u).

With A the matrix of the gradient, A_ij = ∂_j u_i, the first term is tr(A²). So

    ∂_t (∇·u) = −tr(A²) − u·∇(∇·u),

and the second term vanishes where the divergence vanishes, the first does not. For the vortex
tr(A²) = 2 cos²x cos²y − 2 sin²x sin²y, of magnitude up to 2. One step of length dt therefore
creates a divergence of about dt max|tr(A²)| = 0.196 s⁻¹ at this dt. The measured 0.190 s⁻¹ agrees
with that estimate to 3 %. The divergence comes from the convective term itself, and the upwind scheme
adds little to it. The pressure must cancel it.

### The Helmholtz–Hodge decomposition

On the periodic box every field w splits into a gradient and a divergence-free part,

    w = ∇p + w_d,   ∇·w_d = 0,   ∇²p = ∇·w,

and the two parts are orthogonal, since ∫ ∇p · w_d = −∫ p ∇·w_d = 0 on the periodic box. The
projection is P w = w − ∇p = w_d. The decomposition is named for Helmholtz (1858) and Hodge (1941),
neither opened for this note (see the literature below).

For the Navier–Stokes equation of constant density, ∂_t u + (u·∇)u = −∇p + ν∇²u, taking the
divergence of the convective term gives ∇²p = tr(A²) for a field that stays divergence-free. So
the projection of 13a.2 is the pressure's Poisson equation, solved for the step's own divergence.

### The discrete operators, and why the Laplacian has stride two

Let D be the central divergence and G the central gradient, each with the places of spacing h:

    (Du)ᵢⱼ = (uᵢ₊₁ⱼ − uᵢ₋₁ⱼ + vᵢⱼ₊₁ − vᵢⱼ₋₁) / 2h,     (Gp)ₓ = (pᵢ₊₁ⱼ − pᵢ₋₁ⱼ) / 2h.

Their composition L = DG is

    (Lp)ᵢⱼ = (pᵢ₊₂ⱼ + pᵢ₋₂ⱼ + pᵢⱼ₊₂ + pᵢⱼ₋₂ − 4 pᵢⱼ) / 4h².

It couples a place to the places two steps away, so it is a stride-two five-point stencil. Its
places fall into four parity classes, each an independent periodic grid of n/2 places of spacing 2h.
This is not a choice of the code. Because the same central differences define D and G, the
projected field's divergence is D(u* − Gp) = Du* − Lp exactly, and the solver is a solver for L.
A compact five-point Laplacian with spacing h would not cancel the divergence, since D and G would
then disagree at the size of their truncation error, of order h² for smooth p (an estimate; no
run in this section measures it).

Two facts about L follow. The central differences are skew-adjoint on the periodic grid, D = −Gᵀ,
so L = −GᵀG is negative semidefinite. Its null space is the null space of G: the grids constant on each of the four parity classes (n even),
the checkerboards among them; each leaves Gp unchanged. The
right-hand side is compatible: summed over a parity class, the central divergence telescopes to
zero, so Du* lies in the range of L.

### Gauss–Seidel, its rate, and the stopping rule

The solver sweeps the grid, setting

    pᵢⱼ ← (pᵢ₊₂ⱼ + pᵢ₋₂ⱼ + pᵢⱼ₊₂ + pᵢⱼ₋₂ − 4h² bᵢⱼ) / 4,   with b = Du*,

 and stops when the largest magnitude of b − Lp is at or below 10⁻¹² s⁻¹. It refuses to
return after 20 000 sweeps (A13a.2.1).

The rate. A parity class is an (n/2)-place periodic five-point Laplacian. Its Jacobi iteration
matrix has eigenvalues (cos θ_x + cos θ_y) / 2, and the largest of these that is not the constant
is ρ_J = (1 + cos(4π/n)) / 2. For a matrix of this consistently ordered kind, Gauss–Seidel's
asymptotic factor per sweep is ρ_J² (Varga, cited below; the relation is taken from the reference's
general theory and not checked against its text). For n = 32, ρ_J = 0.96194 and ρ_GS = 0.92533.

The stopping rule bounds the divergence directly, and the solution's error needs its own bound.
The divergence left after the projection is exactly the residual, D(u* − Gp) = b − Lp, so stopping at the residual tolerance
bounds the divergence by 10⁻¹² s⁻¹. The pressure error has its own bound. With r the residual,
‖e‖₂ ≤ ‖r‖₂ / λ₁, where λ₁ = sin²(2π/n) / h² is the least nonzero eigenvalue of −L, and
‖r‖₂ ≤ n · 10⁻¹². For n = 32, λ₁ = 0.987 and the pressure is within 3.2 × 10⁻¹¹ of a solution, modulo
the null space, which the velocity does not feel. The error in the corrected velocity is not bounded
here.

### Measured

| quantity | value |
|---|---|
| max \|∇·u\| of the Taylor–Green vortex at the start | 2.8 × 10⁻¹⁵ s⁻¹ |
| after one upwind self-advection step, C = 1/2 | 0.190 s⁻¹ |
| continuum estimate dt max \|tr A²\| | 0.196 s⁻¹ |
| after the projection | 9.4 × 10⁻¹³ s⁻¹ |
| Gauss–Seidel sweeps to the 10⁻¹² tolerance | 288 |
| asymptotic estimate of sweeps from 0.190 s⁻¹ at ρ_GS | 335 |
| pressure error bound, 2-norm | 3.2 × 10⁻¹¹ |
| time for one projection, pure Python, this machine | 0.2 s |

The sweep count is below the asymptotic estimate. That estimate is the slowest mode's rate applied
to the start's largest residual, so it is a guide and not a bound proved here.

### Literature

- Chorin (1968), "Numerical solution of the Navier–Stokes equations", Mathematics of Computation 22
  (104), 745–762, doi 10.1090/S0025-5718-1968-0242392-2: the projection method. Title, authors,
  volume, issue and pages confirmed through Crossref; the paper's text not opened.
- Varga (2000), Matrix Iterative Analysis, second edition, Springer, doi 10.1007/978-3-642-05156-2:
  Gauss–Seidel and the rate ρ_J². The book's metadata is confirmed through Crossref; its chapter on
  successive overrelaxation (doi 10.1007/978-3-642-05156-2_4) is listed but its text is not opened, so
  the relation used above is unverified against the text.
- Helmholtz (1858) and Hodge (1941), the decomposition: named from memory; unverified, as its text is not opened.
- Strang and Hancock, MIT 18.085 and 18.303, as the spec names them, for the discretization; the
  lecture is not yet identified, so the reference is unverified at the lecture level.

### Not yet done

The Taylor–Green decay e^{−2νt} under viscosity (optional, still to do). The lid-driven cavity at
Re = 100 against Ghia, Ghia and Shin (1982), with its data in `docs/DATA.md`. The presets, the
explainers and the sandbox's view of the velocity field. The velocity's dimension in the presets is
still to be decided: the Taylor–Green vortex is dimensionless, a physical flow is in m/s.

## 13a.2.2: the walled cavity

Code: `engine/tier13a_continuum/cavity.py`, assumption `A13a.2.2` in `engine/tier13a_continuum/assumptions.py`,
tests `tests/test_tier13a_cavity.py`. The periodic path of 13a.2.1 is unchanged.

### The trigger

The lid of a square box moves at U = 1 along y = L = 1, the other three walls stand still, with no slip. The
periodic grid cannot hold a wall, so this sub-tier needs its own boundary rule. The reference is Ghia, Ghia and
Shin (1982), Table I, Re = 100 (`docs/DATA.md`, the minimum flagged UNVERIFIED).

### The scheme

Staggered (MAC) grid: u on the vertical faces, v on the horizontal, pressure at the cell centres. The walls' normal
velocity is zero on the face, so no fluid crosses a wall. No slip is by ghost rows: the tangential ghost is the
negative of its neighbour at a fixed wall and 2U minus the neighbour at the lid. Advection is first-order upwind,
diffusion explicit, the pressure from Chorin's projection: the predictor u* is corrected by the gradient of
phi = dt p, with lap phi = div u*. The Poisson operator is the cell-centred five-point Laplacian with the mirrored
ghost, which is the Neumann condition at a wall, so its right side has zero sum over the cells and the system is
consistent.

### The steady criterion

The largest rate of change of a face velocity, |u^{n+1} - u^n| / dt, is at or below 1e-3 per second. The Poisson
residual is held to 1e-6 per second. The time step is 0.9 / (2U/h + 4 nu/h²), the explicit bound for upwind and
diffusion together.

### Measured

| N | steady at t (s) | steps | wall time | min u on x = 1/2 | y of the min | against Ghia (-0.21090, y 0.4531) |
|---|---|---|---|---|---|---|
| 16 | 7.12 | 334 | 1.9 s | -0.17535 | 0.4925 | 16.9 % low, y +0.039 |
| 24 | 7.63 | 602 | 9.9 s | -0.18677 | 0.4851 | 11.4 % low, y +0.032 |
| 32 | 7.94 | 926 | 28.4 s | -0.19274 | 0.4802 | 8.6 % low, y +0.027 |

The u at the face column x = 1/2 is read at the cell centres; the minimum is the vertex of the parabola through the
three centres about the least value.

### The grid's error and Richardson's extrapolation

First-order upwind adds the numerical viscosity |u| h / 2 in each direction to the physical nu = 1/Re = 0.01
(labelled estimate; the modified equation of 13a.1 applied to the momentum). At the lid's speed and N = 24 that is
1/48, about 0.021, an effective Reynolds number of 33; at the centreline minimum, |u| is about 0.2 and the added
viscosity about 0.004. So the effective Re lies between about 33 near the lid and 70 in the core, and one grid's
minimum carries an error of order h.

With f(h) = f0 + C h^p through the three grids (h = 1/16, 1/24, 1/32), the ratio of the differences,
(f16 − f24) / (f24 − f32) = 0.011414 / 0.005971 = 1.912, fixes p, and p fixes f0 (`cavity.richardson`):

| quantity | value |
|---|---|
| observed order p | 0.872 |
| limit f0 at the observed order | −0.21369 |
| limit at order one, from N = 24 and 32 | −0.21066 |
| labelled error estimate of the limit, the spread of the two | 0.0030 |
| Ghia, Table I (UNVERIFIED) | −0.21090 |
| gap, limit minus Ghia | −0.0028, within one estimate |
| the error of the N = 32 minimum against the limit | 0.0210, 9.8 % |

The observed order is near the scheme's one, below it because the coarsest grid is not yet in the asymptotic range
(the vortex centre still moves, y of the minimum 0.492, 0.485, 0.480). The estimate of the limit's error is a
labelled estimate and not a proved range: three grids determine p and f0 exactly, and nothing in them measures the
next term of the expansion.

The test runs the three grids (about 46 s) and asserts p between 0.5 and 1.5 and the limit within three estimates of
Ghia's value (the 3σ rule of `docs/DATA.md`, the estimate standing in for a standard uncertainty). The earlier
single-grid bound, within 25 % at N = 24, said only that the scheme is first order at a coarse grid; it is replaced.

Two caveats rest on the reference. Ghia's −0.21090 is from memory of Table I, unverified, and the comparison rests
on it. And it is u at the table's place y = 0.4531, which need not be the minimum of the profile: the table's places near the
minimum are 0.05 to 0.17 apart (from memory as well), so the profile's true minimum can lie a little below the
tabulated value. Read at y = 0.4531 by the same parabola (`cavity.centreline_value`), the runs give −0.17302,
−0.18464 and −0.19117, with observed order 0.67 and limit −0.2218; that order, further from one, shows the
place-wise reading is less settled on these grids than the minimum, and it is not used for the comparison.

### Literature

- Harlow, F. H. and Welch, J. E. (1965), "Numerical calculation of time-dependent viscous incompressible flow of fluid
  with free surface", Physics of Fluids 8, 2182-2189: the MAC staggered grid.
- Chorin, A. J. (1968), Mathematics of Computation 22, 745-762: the projection (also cited in 13a.2.1).
- Ghia, Ghia and Shin (1982), Journal of Computational Physics 48, 387-411 (Crossref confirmed): the reference.
- The lecture and section references of the spec's Literature Map were not checked in this sprint; they are to be
  added when the spec is next read in full.

### Not yet done

The preset and the sandbox page (next sprint). The Ghia minimum is unverified until Table I is read; the gap is for
`docs/sources/TO_READ.md`. Higher-order advection is not begun; a second-order scheme, or a fourth grid (N = 48, about 4 minutes), would test
the extrapolation.

## The flows in the Scene (13a.2, 13a.2.2)

`add_flow` (simulation/flow_grid.py) holds the periodic projection and the walled cavity as Scene systems, stepped by
the engine's own steps: `projection.project(projection.advect_self(...))` and `cavity.step`. A Scene step agrees with
the engine's step to 1e-12 (tests/test_tier13a_flow_scene.py). Each flow's velocity at every place is read as a
Vector, and the arrows are drawn by viz/flow_view.py beside the other systems. The vortex has no viscous term
(A13a.2.1), so Re is refused for it; the cavity refuses a step past its explicit bound (A13a.2.2).

[The Taylor–Green vortex, projected](preset:TAYLOR_GREEN_PROJECTED) reads the divergence before and after each
projection from its run: 0.19 s⁻¹ before, 9.4 × 10⁻¹³ s⁻¹ after, at every tick. [The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY)
runs on 24 by 24 places to the steady criterion at 7.63 s. Its centreline's least u is −0.18678 at y = 0.4850, 0.0241 above
Ghia's −0.21090 (UNVERIFIED: the table was recorded from memory and the paper not opened). The three-grid Richardson limit
of the record, −0.21369 at observed order 0.872, is the comparison the notes above make; the first-order error of one grid
is the 0.0241.

## 13a.3: Poiseuille flow in a channel (re-opening of 13a)

Code: `engine/tier13a_continuum/channel.py`, assumptions A13a.3.1 to A13a.3.4 in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_channel.py` and
`tests/test_tier13a_channel_presets.py`, the Scene kind in `simulation/flow_grid.py`, presets `CHANNEL_POISEUILLE`,
`_COARSE` and `_FINE` (`simulation/presets/tier13a_channel.py`), the record `POISEUILLE_HAGEN`
(`simulation/datasets/poiseuille.py`, no figure held).

Failure that opened it: the walled cavity of 13a.2.2 has no inflow or outflow. With no lid, a driven pressure drop has
nowhere to enter or leave, so no steady channel flow can be stated. The re-opening (commit 0e353bd5) adds the open ends
to the walled grid: the inflow carries the prescribed profile, the outflow holds the pressure at zero (a Dirichlet ghost),
and the body force G acts as the pressure gradient's per-unit-mass equivalent (A13a.3.2).

The steady state is the discrete parabola of the one-dimensional scheme (A13a.3.3). Its deviation from the continuum
parabola G y (H − y)/(2 ν) is exactly (h/H)² of the centre speed at every row, a uniform offset G h²/(8 ν): the interior equation holds the continuum parabola exactly, and the wall ghost u₋₁ = −u₀ misses the parabola's value at y = −h/2 by G h²/(4 ν), which the offset splits. Its flux excess, 3/2 (h/H)² from the offset and 1/2 (h/H)² from the midpoint sum, is exactly
2 (h/H)². Both are measured at 4 to 64 places to 1e-12 and pinned by the test. Measured on the presets (ν = 0.5 m²/s,
G = 1 m/s², H = 1 m, read at t = 1.5 s):

| Preset | Places across | Steps to 1.5 s | Centre speed (m/s) | Deviation at every row (m/s) | Flux in = out (m²/s) | Flux excess |
|---|---|---|---|---|---|---|
| CHANNEL_POISEUILLE_COARSE | 4 | 96 | 0.25 | 0.015625 (6.25 %) | 0.1875 | 12.5 % |
| CHANNEL_POISEUILLE | 8 | 384 | 0.25 | 0.003906 (1.56 %) | 0.171875 | 3.1 % |
| CHANNEL_POISEUILLE_FINE | 16 | 1536 | 0.25 | 0.000977 (0.39 %) | 0.16797 | 0.78 % |

The continuum flux is G H³/(12 ν) = 0.166667 m²/s. The inflow and outflow fluxes agree to 1e-7 of the flux on every grid.
The steady criterion (a largest face-velocity rate of change at or below 1e-5 m/s²) is first met at 0.36 s on 8 places,
0.50 s on 4, and 0.34 s on 16. The discrete scheme converges to Poiseuille's parabola at second order: halving h cuts
the difference by four, the observed order 2.

Literature: Chorin, A. J. (1968), "Numerical solution of the Navier–Stokes equations", Math. Comp. 22, 745–762 (the
projection, A13a.2 and A13a.3); Harlow, F. H. and Welch, J. E. (1965), "Numerical calculation of time-dependent viscous
incompressible flow", Phys. Fluids 8, 2182 (the staggered grid, A13a.2.2). Historical: Hagen (1839), Poggendorffs
Annalen 46, 423–442, and Poiseuille (1846), Mémoires présentés par divers savants 9, 433–543, the experiments on fine
tubes; Sutera and Skalak (1993), Annual Review of Fluid Mechanics 25, 1–20, the history of the law (DOI
10.1146/annurev.fl.25.010193.000245). The primary texts were not read: the Wikisource page of Hagen returned a 404 and
the JSTOR page of Sutera and Skalak an error, both on 2026-10-19. Their tables of flow against pressure and radius are
in `docs/sources/TO_READ.md`; until they are read, the historical apparatus is not a preset and no figure of theirs
enters a comparison. The Hagen–Poiseuille law itself (Q = π a⁴ Δp/(8 μ L)) is the closed form both experiments are read against; it is a
model, and it is not checked here.

The presets of this tier that the sections above do not link, each a world to run: [Poiseuille flow in a channel with an inflow and an outflow](preset:CHANNEL_POISEUILLE); [The channel on 4 places across](preset:CHANNEL_POISEUILLE_COARSE); [The channel on 16 places across](preset:CHANNEL_POISEUILLE_FINE).
