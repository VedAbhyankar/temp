# Tier 13a: continuum mechanics, sub-tier 0 (diffusion)

Code: `engine/tier13a_continuum/diffusion.py`, assumptions `A13a.0.1` to `A13a.0.5` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_diffusion.py`.

Failure that opened the tier: tier 12's walkers have no field. A drop's profile read from N
independent walkers is a histogram, and a bin's count is binomial, so its relative noise is
about 1 / sqrt(N p) for a bin holding the fraction p. At $N = 10^4$ walkers the worst bin of the
dye's profile, at the test's time of 1000 s, is off by 12 %. The test asserting 1 % is kept as
an expected failure, `test_the_walkers_cannot_give_the_profile_to_one_percent`.

## The trigger, and the field as the abstraction

Tier 12 follows each grain. A drop of dye spreading in water is the case where that stops being the right thing to do. Which fluorescein molecule is where is of no interest; the concentration at a place and time is. Read as a histogram of N walkers, a bin holding the fraction p of them has a count that is binomial, so its relative noise is about $1 / \sqrt{N p}$. At $N = 10^4$ the worst bin of the profile, at 1000 s, is off by 12 % with the test's seed and 9.7 % in the preset's run. The walkers cannot give the profile to one percent: the noise falls only as the square root of N, so that bin, holding $p \approx 0.01$, would need N p of order $10^4$, about $10^6$ walkers, for its noise alone to reach one percent. The field is the right abstraction: a concentration c(x, t) on a grid, which carries no molecule's identity and reaches one percent with a few hundred places. The preset [the dye spreads](preset:DYE_SPREADS) runs the walkers beside the same drop; its numbers are in its explainer.

## The dye that is not followed

Adolf Fick (1855) wrote the flux of a dissolved substance down a gradient of its
concentration c as $J = -D \partial c/\partial x$. With the conservation of the dye,

$$
\partial c/\partial t + \partial J/\partial x = 0,
$$

this gives


$$
\partial c/\partial t = D \partial^2c/\partial x^2.
$$ (A13a.0.2)


For a point release of mass M at $x = 0$ at $t = 0$, in an unbounded line, the solution is


$$
c(x, t) = M \exp(-x^2 / (4 D t)) / \sqrt{4 \pi D t},
$$


a Gaussian of variance 2 D t. The engine's `gaussian` is this function. Its check is the
equation itself: `test_the_closed_form_solves_the_diffusion_equation` compares the time
derivative with D times the second space derivative by central differences.

The field is held at grid places

$$
x_i = (i - (n-1)/2) \mathrm{dx}.
$$

The dye is a list of concentrations, and
no molecule is followed. Each end of the grid is a no-flux boundary: its ghost place mirrors the
neighbour, so the sum $\Sigma c_i \mathrm{dx}$ is conserved (A13a.0.1). The closed form is the unbounded line,
so the grid must reach well beyond the spread. Here the half-width is 6 mm, 6.5 spreads at 1000 s.

## Two schemes, one number

Write

$$
r = D \mathrm{dt} / \mathrm{dx}^2,
$$

the diffusion number. Both schemes depend on nothing else.

Explicit (FTCS). $c_i' = c_i + r$ (c_{i+1} - 2 $c_i$ + c_{i-1}). For the mode of wavenumber k
the amplification factor is

$$
g = 1 - 4 r \sin^2(k \mathrm{dx} / 2).
$$

It stays within [-1, 1] only when
$r \le 1/2$, that is $\mathrm{dt} \le \mathrm{dx}^2$ / (2 D) (A13a.0.3). Above the bound the highest mode, where $\sin^2 = 1$,
has g < -1 and grows without limit. The engine refuses such a step on the line that checks it.
On a square grid in d dimensions the same factor gives $r \le 1/(2d)$, 1/4 in the plane; the grid
here has one axis.
The truncation error is O(dt) + O(dx²).

Crank–Nicolson. The average of the explicit and the implicit scheme,

$$
(I - (r/2) L) c' = (I + (r/2) L) c,
$$

with L the no-flux second difference. The factor becomes
$g = (1 - 2 r s)/(1 + 2 r s)$, $s = \sin^2(k \mathrm{dx} / 2)$, whose modulus is at most 1 for every r > 0
(A13a.0.4). Bounded is not positive: g < 0 for 2 r s > 1, and above $r = 1$ the scheme has no
maximum principle. One step at $r = 5$ from a single spike leaves −0.40 at its centre. The left matrix is tridiagonal, with -r/2 off the diagonal, 1 + r inside, and
1 + r/2 at the two ends, where the mirrored ghost halves the neighbour's coefficient. It is
solved by Thomas's algorithm, whose pivots stay positive. The truncation error is O(dt²) +
O(dx²), so at a fixed r, with dt tied to dx², it is second order in dx.

Both schemes run at $r = 0.425$ here: $\mathrm{dx} = 2 \times 10^{-5}$ m (20 µm) and $\mathrm{dt} = 0.4$ s, under the
explicit bound $\mathrm{dx}^2/(2D) = 0.471$ s.

## The order, measured

Errors are the largest difference from the closed form, in units of the exact peak
(`peak_relative_error`). The order is $\log_2(E(\mathrm{dx})/E(\mathrm{dx}/2))$ (A13a.0.5), with dt quartered at
each halving so that r stays fixed. The test runs to $T = 100$ s:

| scheme          | E(dx), of peak | E(dx/2), of peak | order |
|-----------------|----------------|------------------|-------|
| explicit        | $7.30 \times 10^{-4}$    | $1.82 \times 10^{-4}$      | 2.001 |
| Crank–Nicolson  | $4.70 \times 10^{-4}$    | $1.18 \times 10^{-4}$      | 1.998 |

At the tier's time of $T = 1000$ s, with $\mathrm{dx} = 20$ µm, the errors are $8.9 \times 10^{-5}$ (explicit) and
$5.8 \times 10^{-5}$ (Crank–Nicolson) of the peak height 432.7 m⁻¹. Both are far inside the 1 % the
walkers could not reach.

## Data

$D = 4.25 \times 10^{-10}$ $m^2/s$ for fluorescein in water at 25 °C, from Culbertson, Jacobson and
Ramsey, Talanta 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6. The paper's
uncertainty on this value is not yet recorded in `docs/guides/data.md`; the tests use its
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
recorded in `docs/guides/data.md`. The pressure projection is 13a.2, in its own section at the end.

## 13a.1: advection by a current

Code: `engine/tier13a_continuum/advection.py`, assumptions `A13a.1.1` to `A13a.1.3` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_advection.py` and
`tests/test_tier13a_stream.py`. The preset is [DYE_IN_A_STREAM](preset:DYE_IN_A_STREAM).

### The trigger

A river carries dye downstream. The diffusion of 13a.0 spreads a drop and cannot move its centre:
the drop released at $x0 = -2.5$ mm stays centred there, whatever the time. With a current of
$u = 1$ mm/s for $T = 3$ s the centre must reach x0 + uT = 0.5 mm, within one place of 20 µm, with the mass
kept to $10^{-12}$. The speed is illustrative: no source for a stream's speed is recorded yet.

### The current's domain of dependence: the Courant condition

The exact solution is c(x, t) = c0(x - ut): the value at place $x_i$ after a step dt is the value
that was at $x_i$ - u dt before it. For u > 0, the first-order upwind step reads only place i and
its upstream neighbour i - 1, so its stencil contains that departure point only when $u \mathrm{dt} \le \mathrm{dx}$.
That is the Courant number $C = |u|$ dt / dx at most one (A13a.1.1). At $C = 1$ the departure point is
the upstream place itself and the step is an exact shift, which the tests check. Above one the
departure point lies beyond the stencil, and the highest mode is amplified by |1 - 2C| > 1.

### The scheme, in flux form

The face between places i and i + 1 carries the flux taken from its upstream side, $F = u c_i$ for
u > 0, and each place changes by its two faces,


$$
c_i' = c_i - C (c_i - c_{i-1}), C = u \mathrm{dt} / \mathrm{dx}, u > 0.
$$


The flux form telescopes on the periodic grid, so the sum of $c_i \mathrm{dx}$ is conserved to rounding: the
seam between the ends is crossed by the same flux that crosses every other face (A13a.1.2). The
centre moves exactly by C dx per step, and the measured centre error is $5 \times 10^{-15}$ of a place.

### The numerical diffusion, from the modified equation

Expand $c_i^{(n+1)}$ in Taylor series about ($x_i$, $t_n$) and keep the leading terms. The scheme is
equivalent to


$$
c_t + u c_x = (u \mathrm{dx} / 2)(1 - C) c_{\mathrm{xx}} + O(\mathrm{dx}^2),
$$


the modified equation of the upwind step (Warming and Hyett, 1974). Its artificial diffusion is
D_num = u dx (1 - C) / 2: zero at $C = 1$, and at $C = 1/2$ with $\mathrm{dx} = 20$ µm, $5.0 \times 10^{-9}$ $m^2/s$, which is
11.8 times fluorescein'$s D = 4.25 \times 10^{-10}$ $m^2/s$. A Gaussian's variance then grows at 2 (D + D_num).

### Measured agreement

| case | measured | estimate |
|---|---|---|
| centre error, trigger $(C = 1/2, T = 3 s)$ | $5 \times 10^{-15}$ of a place | 0 (the flux form) |
| mass error, trigger | 0 | 0 |
| D_eff from the variance, upwind alone, $C = 1/2$ | $5.000 \times 10^{-9}$ $m^2/s$ | D_num = $5.000 \times 10^{-9} m^2/s$ (4 × 10⁻¹⁶ relative) |
| variance growth, split step, $C = 1$ | $2.55 \times 10^{-9}$ m² | 2Dt = $2.55 \times 10^{-9}$ m² |
| variance growth, split step, $C = 1/2$ | $3.255 \times 10^{-8}$ m² | 2 (D + D_num) t = 3.255 × 10⁻⁸ m² |

The test asserts the upwind rate within 5 %, and the runs agree to rounding. The agreement is an
identity of the step. For u > 0 the step is $c_i' = (1 - C) c_i + C c$_{i-1}: each place's dye stays
with weight 1 - C and moves one place downstream with weight C. Read as a distribution of the dye
over places, one step adds a two-point displacement, 0 with weight 1 - C and dx with weight C. Its
weights sum to one, so the mass is kept; its mean is $C \mathrm{dx} = u \mathrm{dt}$, so the centre moves at u; its
variance is $C \mathrm{dx}^2 - (C \mathrm{dx})^2 = C$ (1 - C) dx². On a periodic grid with the dye off the seam the
variances of the steps add, so the variance grows at $C (1 - C) \mathrm{dx}^2 / \mathrm{dt} = 2$ D_num per unit time,
with D_num = u dx (1 - C) / 2 for every profile and every C in [0, 1], to every order.

### Operator splitting (labelled)

`split_step` applies one upwind advection step, then one Crank–Nicolson diffusion step at the
diffusion number of 13a.0 (A13a.1.3). Lie splitting of the exact flows of $A = -u d/\mathrm{dx}$ and
$B = D d^2/\mathrm{dx}^2$ has the local error (dt²/2) [A, B], that is (dt/2) [A, B] per unit time, a global error of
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
origin, 50 s before the grid's first tick, a Gaussian of spread $\sqrt{2 D 50 s} = 0.206$ mm, ten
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
beside the walkers. The speed is illustrative and has no source in `docs/guides/data.md`. Higher-order advection schemes are not begun.

## 13a.2: the pressure projection

Code: `engine/tier13a_continuum/projection.py`, assumption `A13a.2.1` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_projection.py`. The velocity
is a `VelocityField` of two float grids, as the Yee grid of 11c holds its fields; `at(i, j)` reads
a place as a `Vector` of `Quantity`s with one binary64 rounding as the radius. The inner loops stay
on floats, because a dimensioned number per place would cost every sweep.

### The trigger

The Taylor–Green vortex $u = \sin x \cos$ y, $v = -\cos x \sin$ y is divergence-free. Carry it one step by
itself: each component is advected by the velocity with the upwind step of 13a.1, on the periodic
$32 \times 32$ grid of $h = 2\pi/32$, with $\mathrm{dt} = h/2$ (Courant number one half at the peak speed). The grid's
divergence is $2.8 \times 10^{-15}$ s⁻¹ at the start, which is rounding, and 0.190 s⁻¹ after the step.

### Why self-advection breaks ∇·u = 0

For a velocity carried by itself the convective term is $(u\cdot\nabla)u$. Its divergence is


$$
\partial_i(u_j \partial_j u_i) = (\partial_i u_j)(\partial_j u_i) + u\cdot\nabla(\nabla\cdot u).
$$


With A the matrix of the gradient, A_ij = $\partial_j u_i$, the first term is tr(A²). So


$$
\partial_t (\nabla\cdot u) = -\mathrm{tr}(A^2) - u\cdot\nabla(\nabla\cdot u),
$$


and the second term vanishes where the divergence vanishes, the first does not. For the vortex
tr

$$
(A^2) = 2 \cos^2x \cos^2y - 2 \sin^2x \sin^2y,
$$

of magnitude up to 2. One step of length dt therefore
creates a divergence of about $\mathrm{dt} \max$|tr$(A^2)| = 0.196$ s⁻¹ at this dt. The measured 0.190 s⁻¹ agrees
with that estimate to 3 %. The divergence comes from the convective term itself, and the upwind scheme
adds little to it. The pressure must cancel it.

### The Helmholtz–Hodge decomposition

On the periodic box every field w splits into a gradient and a divergence-free part,


$$
w = \nabla p + w_d, \nabla\cdot w_d = 0, \nabla^2p = \nabla\cdot w,
$$


and the two parts are orthogonal, since $\int \nabla p \cdot w_d = -\int p \nabla\cdot w_d = 0$ on the periodic box. The
projection is $P w = w - \nabla p = w_d$. The decomposition is named for Helmholtz (1858) and Hodge (1941),
neither opened for this note (see the literature below).

For the Navier–Stokes equation of constant density,

$$
\partial_t u + (u\cdot\nabla)u = -\nabla p + \nu\nabla^2u,
$$

taking the
divergence of the convective term gives $\nabla^2p$ = tr(A²) for a field that stays divergence-free. So
the projection of 13a.2 is the pressure's Poisson equation, solved for the step's own divergence.

### The discrete operators, and why the Laplacian has stride two

Let D be the central divergence and G the central gradient, each with the places of spacing h:


$$
(\mathrm{Du})_{ij} = (u_{i+1j} - u_{i-1j} + v_{ij+1} - v_{ij-1}) / 2h, (\mathrm{Gp})_x = (p_{i+1j} - p_{i-1j}) / 2h.
$$


Their composition L = DG is


$$
(\mathrm{Lp})_{ij} = (p_{i+2j} + p_{i-2j} + p_{ij+2} + p_{ij-2} - 4 p_{ij}) / 4h^2.
$$


It couples a place to the places two steps away, so it is a stride-two five-point stencil. Its
places fall into four parity classes, each an independent periodic grid of n/2 places of spacing 2h.
This is not a choice of the code. Because the same central differences define D and G, the
projected field's divergence is D(u* − Gp) = Du* − Lp exactly, and the solver is a solver for L.
A compact five-point Laplacian with spacing h would not cancel the divergence, since D and G would
then disagree at the size of their truncation error, of order h² for smooth p (an estimate; no
run in this section measures it).

Two facts about L follow. The central differences are skew-adjoint on the periodic grid, $D = -G^T$,
so $L = -G^TG$ is negative semidefinite. Its null space is the null space of G: the grids constant on each of the four parity classes (n even),
the checkerboards among them; each leaves Gp unchanged. The
right-hand side is compatible: summed over a parity class, the central divergence telescopes to
zero, so Du* lies in the range of L.

### Gauss–Seidel, its rate, and the stopping rule

The solver sweeps the grid, setting


$$
p_{ij} \leftarrow (p_{i+2j} + p_{i-2j} + p_{ij+2} + p_{ij-2} - 4h^2 b_{ij}) / 4, \text{with} b = \mathrm{Du}*,
$$


 and stops when the largest magnitude of b − Lp is at or below $10^{-12}$ s⁻¹. It refuses to
return after 20 000 sweeps (A13a.2.1).

The rate. A parity class is an (n/2)-place periodic five-point Laplacian. Its Jacobi iteration
matrix has eigenvalues $(\cos \theta_x + \cos \theta_y) / 2$, and the largest of these that is not the constant
is

$$
\rho_J = (1 + \cos(4\pi/n)) / 2.
$$

For a matrix of this consistently ordered kind, Gauss–Seidel's
asymptotic factor per sweep is $\rho_J^2$ (Varga, cited below; the relation is taken from the reference's
general theory and not checked against its text). For $n = 32$, $\rho_J = 0.96194$ and $\rho$_GS = 0.92533.

The stopping rule bounds the divergence directly, and the solution's error needs its own bound.
The divergence left after the projection is exactly the residual, D(u* − Gp) = b − Lp, so stopping at the residual tolerance
bounds the divergence by $10^{-12}$ s⁻¹. The pressure error has its own bound. With r the residual,

$$
\lVert e\rVert_2 \le \lVert r\rVert_2 / \lambda_1,
$$

where $\lambda_1 = \sin^2(2\pi/n) / h^2$ is the least nonzero eigenvalue of −L, and
$\lVert r\rVert_2 \le n \cdot 10^{-12}$. For $n = 32$, $\lambda_1 = 0.987$ and the pressure is within $3.2 \times 10^{-11}$ of a solution, modulo
the null space, which the velocity does not feel. The error in the corrected velocity is not bounded
here.

### Measured

| quantity | value |
|---|---|
| $\max\,\lvert\nabla\cdot u\rvert$ of the Taylor–Green vortex at the start | $2.8 \times 10^{-15}$ s⁻¹ |
| after one upwind self-advection step, $C = 1/2$ | 0.190 s⁻¹ |
| continuum estimate $\mathrm{dt} \max\,\lvert\mathrm{tr}\,A^2\rvert$ | 0.196 s⁻¹ |
| after the projection | $9.4 \times 10^{-13}$ s⁻¹ |
| Gauss–Seidel sweeps to the $10^{-12}$ tolerance | 288 |
| asymptotic estimate of sweeps from 0.190 s⁻¹ at $\rho$_GS | 335 |
| pressure error bound, 2-norm | $3.2 \times 10^{-11}$ |
| time for one projection, pure Python, this machine | 0.2 s |

The sweep count is below the asymptotic estimate. That estimate is the slowest mode's rate applied
to the start's largest residual, so it is a guide and not a bound proved here.

### Literature

- Chorin (1968), "Numerical solution of the Navier–Stokes equations", Mathematics of Computation 22
  (104), 745–762, doi 10.1090/S0025-5718-1968-0242392-2: the projection method. Title, authors,
  volume, issue and pages confirmed through Crossref; the paper's text not opened.
- Varga (2000), Matrix Iterative Analysis, second edition, Springer, doi 10.1007/978-3-642-05156-2:
  Gauss–Seidel and the rate $\rho_J^2$. The book's metadata is confirmed through Crossref; its chapter on
  successive overrelaxation (doi 10.1007/978-3-642-05156-$2_4$) is listed but its text is not opened, so
  the relation used above is unverified against the text.
- Helmholtz (1858) and Hodge (1941), the decomposition: named from memory; unverified, as its text is not opened.
- Strang and Hancock, MIT 18.085 and 18.303, as the spec names them, for the discretization; the
  lecture is not yet identified, so the reference is unverified at the lecture level.

### Not yet done

The Taylor–Green decay e^{$-2\nu t$} under viscosity (optional, still to do). The lid-driven cavity at
Re = 100 against Ghia, Ghia and Shin (1982), with its data in `docs/guides/data.md`. The presets, the
explainers and the sandbox's view of the velocity field. The velocity's dimension in the presets is
still to be decided: the Taylor–Green vortex is dimensionless, a physical flow is in m/s.

## 13a.2.2: the walled cavity

Code: `engine/tier13a_continuum/cavity.py`, assumption `A13a.2.2` in `engine/tier13a_continuum/assumptions.py`,
tests `tests/test_tier13a_cavity.py`. The periodic path of 13a.2.1 is unchanged.

### The trigger

The lid of a square box moves at $U = 1$ along $y = L = 1$, the other three walls stand still, with no slip. The
periodic grid cannot hold a wall, so this sub-tier needs its own boundary rule. The reference is Ghia, Ghia and
Shin (1982), Table I, Re = 100 (`docs/guides/data.md`, the minimum flagged UNVERIFIED).

### The scheme

Staggered (MAC) grid: u on the vertical faces, v on the horizontal, pressure at the cell centres. The walls' normal
velocity is zero on the face, so no fluid crosses a wall. No slip is by ghost rows: the tangential ghost is the
negative of its neighbour at a fixed wall and 2U minus the neighbour at the lid. Advection is first-order upwind,
diffusion explicit, the pressure from Chorin's projection: the predictor u* is corrected by the gradient of
phi = dt p, with lap phi = div u*. The Poisson operator is the cell-centred five-point Laplacian with the mirrored
ghost, which is the Neumann condition at a wall, so its right side has zero sum over the cells and the system is
consistent.

### The steady criterion

The largest rate of change of a face velocity, |u^{n+1} - $u^n$| / dt, is at or below 1e-3 per second. The Poisson
residual is held to 1e-6 per second. The time step is 0.9 / (2U/h + 4 nu/h²), the explicit bound for upwind and
diffusion together.

### Measured

| N | steady at t (s) | steps | wall time | $\min$ u on $x = 1/2$ | y of the $\min$ | against Ghia (-0.21090, y 0.4531) |
|---|---|---|---|---|---|---|
| 16 | 7.12 | 334 | 1.9 s | -0.17535 | 0.4925 | 16.9 % low, y +0.039 |
| 24 | 7.63 | 602 | 9.9 s | -0.18677 | 0.4851 | 11.4 % low, y +0.032 |
| 32 | 7.94 | 926 | 28.4 s | -0.19274 | 0.4802 | 8.6 % low, y +0.027 |

The u at the face column $x = 1/2$ is read at the cell centres; the minimum is the vertex of the parabola through the
three centres about the least value.

### The grid's error and Richardson's extrapolation

First-order upwind adds the numerical viscosity |u| h / 2 in each direction to the physical nu = 1/Re = 0.01
(labelled estimate; the modified equation of 13a.1 applied to the momentum). At the lid's speed and $N = 24$ that is
1/48, about 0.021, an effective Reynolds number of 33; at the centreline minimum, |u| is about 0.2 and the added
viscosity about 0.004. So the effective Re lies between about 33 near the lid and 70 in the core, and one grid's
minimum carries an error of order h.

With $f(h) = f0 + C h^p$ through the three grids $(h = 1/16, 1/24, 1/32)$, the ratio of the differences,
(f16 − f24) / (f24 − f32) = 0.011414 / 0.005971 = 1.912, fixes p, and p fixes f0 (`cavity.richardson`):

| quantity | value |
|---|---|
| observed order p | 0.872 |
| limit f0 at the observed order | −0.21369 |
| limit at order one, from $N = 24$ and 32 | −0.21066 |
| labelled error estimate of the limit, the spread of the two | 0.0030 |
| Ghia, Table I (UNVERIFIED) | −0.21090 |
| gap, limit minus Ghia | −0.0028, within one estimate |
| the error of the $N = 32$ minimum against the limit | 0.0210, 9.8 % |

The observed order is near the scheme's one, below it because the coarsest grid is not yet in the asymptotic range
(the vortex centre still moves, y of the minimum 0.492, 0.485, 0.480). The estimate of the limit's error is a
labelled estimate and not a proved range: three grids determine p and f0 exactly, and nothing in them measures the
next term of the expansion.

The test runs the three grids (about 46 s) and asserts p between 0.5 and 1.5 and the limit within three estimates of
Ghia's value (the $3\sigma$ rule of `docs/guides/data.md`, the estimate standing in for a standard uncertainty). The earlier
single-grid bound, within 25 % at $N = 24$, said only that the scheme is first order at a coarse grid; it is replaced.

Two caveats rest on the reference. Ghia's −0.21090 is from memory of Table I, unverified, and the comparison rests
on it. And it is u at the table's place $y = 0.4531$, which need not be the minimum of the profile: the table's places near the
minimum are 0.05 to 0.17 apart (from memory as well), so the profile's true minimum can lie a little below the
tabulated value. Read at $y = 0.4531$ by the same parabola (`cavity.centreline_value`), the runs give −0.17302,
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
projection from its run: 0.19 s⁻¹ before, $9.4 \times 10^{-13}$ s⁻¹ after, at every tick. [The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY)
runs on 24 by 24 places to the steady criterion at 7.63 s. Its centreline's least u is −0.18678 at $y = 0.4850$, 0.0241 above
Ghia's −0.21090 (UNVERIFIED: the table was recorded from memory and the paper not opened). The three-grid Richardson limit
of the record, −0.21369 at observed order 0.872, is the comparison the notes above make; the first-order error of one grid
is the 0.0241.

## 13a.3: Poiseuille flow in a channel (re-opening of 13a)

Code: `engine/tier13a_continuum/channel.py`, assumptions A13a.3.1 to A13a.3.4 in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_channel.py` and
`tests/test_tier13a_channel_presets.py`, the Scene kind in `simulation/flow_grid.py`, presets [CHANNEL_POISEUILLE](preset:CHANNEL_POISEUILLE),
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

### Re-opening 1 (2026-10-21): the outflow corrector at half a place

Trigger: the cylinder's corrector (13a.5) takes the gradient over half a place, and the channel's took a full place, so
the faces' divergence at the outflow was phi/h off. Where the pressure is zero (the channel's steady state) the error is
invisible, so the steady tests of 13a.3 did not show it. The change is one line in `_correct`: the outflow column's
gradient is (0 - phi)/(h/2), the Dirichlet ghost's own place, with A13a.3.1 and its docstring updated to match.

Measured on the presets, main before the change and the fix after it (the largest divergence over every step of the run
to 1.5 s, the rate of change of a face velocity at 0.109 s, the steady states):

| Preset | Places across | Largest divergence over the run, main (1/s) | Fixed (1/s) | Rate at 0.109 s, main to fixed (m/s²) |
|---|---|---|---|---|
| CHANNEL_POISEUILLE_COARSE | 4 | 0.375 (step 1) | below 1e-6 (every step) | 0.2795 to 0.2701 |
| CHANNEL_POISEUILLE | 8 | 0.6875 (step 1; 0.0693 at step 2) | 9.98e-7 | 0.09887 to 0.09822 |
| CHANNEL_POISEUILLE_FINE | 16 | 1.344 (step 1; 0.00919 at step 10) | 9.95e-7 | 0.06088 to 0.06074 |

The steady states do not move: the centre speeds (0.25 m/s), the fluxes in and out (0.1875, 0.171875 and 0.16797 m²/s),
and the first steady times (0.5, 0.36 and 0.34 s) are those of the table above. The explainers' transient rates are
re-read from the fixed runs and quoted to the digits printed. The regression test
`test_the_outflow_divergence_is_at_the_solver_residual_while_the_pressure_is_not_zero` pins the 8-place channel's first
steps, where main's divergence was 0.6875 per second at the first step and 0.0693 at the second.
On main the divergence after the first step grows as the grid is refined (0.375, 0.6875 and 1.344 per second on 4, 8
and 16 places), and it decays over the transient.

## 13a.5: a solid cylinder in the channel, its drag, and Lamb's formula (phase A slice 25)

Code: `engine/tier13a_continuum/cylinder.py`; assumptions `A13a.5.1` to `A13a.5.7`; tests `tests/test_tier13a_cylinder.py`
and `tests/test_tier13a_cylinder_presets.py` (the preset runs are marked slow); presets [CYLINDER_DRAG](preset:CYLINDER_DRAG),
[CYLINDER_DRAG_RE_HALF](preset:CYLINDER_DRAG_RE_HALF), [CYLINDER_DRAG_RE_TWO](preset:CYLINDER_DRAG_RE_TWO), [CYLINDER_DRAG_RE_FIVE](preset:CYLINDER_DRAG_RE_FIVE), [CYLINDER_BLOCKAGE_EIGHTH](preset:CYLINDER_BLOCKAGE_EIGHTH)
(`simulation/presets/tier13a_cylinder.py`); the Scene's flow kind `cylinder` (`simulation/flow_grid.py`); the sweep's
record `docs/assets/cylinder_sweep.json` and its figure `docs/assets/cylinder_drag.svg`, built by
`tools/cylinder_figure.py`. The sub-tier is numbered 13a.5 in the ids because `A13a.4.1` is the strong blast.

### Conclusion: this slice does not test Lamb's formula

At the blockages and grids that run in minutes, the walls dominate the drag. At blockage 1/4 the ratio of the drag to
Lamb's unbounded value is 7.1 at Re 0.5 and 5.5 at Re 1, and at blockage 1/16 it is still 2.9 and 2.2. The unbounded
formula cannot judge these runs. The polynomial extrapolation to zero blockage below is an illustration of the trend.
It carries no sigma verdict against Lamb. The case that tests the formula, a blockage of 1/32 or less on sixteen places
per diameter, takes about an hour a run in pure Python; it is written into `docs/plans/tier15_onward.md`, "Where Phase A
ends", and is not run here.

### The trigger

The cavity and the channel have no obstacle, so a flow with no body in it has no force on a body to compute. The trigger
tests in `tests/test_tier13a_cylinder.py` state it. The body-free channel's momentum balance gives zero drag to the
steady criterion's rate times the box's area.

### The body, as a staircase (A13a.5.1)

A cell is solid when its centre lies inside the disc (`solid_mask`). Faces that touch a solid cell are blocked, and the
pressure solve takes the Neumann condition across them. A tangential neighbour across a solid or wall boundary takes the
ghost `-u`. The diameter error of the staircase, `2 sqrt(A/pi)/D - 1`, is -0.023 at four places per diameter and +0.017 at
eight (measured).

### The pressure solve: conjugate gradient in place of SOR (A13a.5.5)

Successive over-relaxation at fixed omega = 1.7 stalled at eight places per diameter: its rate falls as 1 - O(1/N^2),
and it did not reach the residual of 1e-6 per second within 5000 sweeps. The solver is now conjugate gradient on the same
symmetric positive definite operator, warm-started from the previous phi, and it returns only when the largest residual
is at or below 1e-6 per second. At four places per diameter it reproduces the SOR values to 1e-4 (132.2344 against
132.2346). Each run records the last step's CG iteration count and residual in `docs/assets/cylinder_sweep.json`; the
residual is 6e-7 to 1e-6 per second in every run.

### A correction found in this sprint: the outflow corrector

The Dirichlet ghost at the outflow (phi = 0 on the face) is half a place from the last cell's centre, but the corrector
took the gradient over a full place. The two disagree by phi/h at the outflow column. The divergence there was 0.026 per
second at Re 5, against a residual of 1e-6. Where the pressure is zero (the channel's steady state), the error is
invisible, which is why 13a.3's channel tests did not show it. The cylinder's corrector takes the gradient over half a
place, and the divergence after each step is at the residual (about 1e-6 per second in every run). The channel of 13a.3 kept the full-place gradient until its re-opening (13a.3, Re-opening 1), which took the same half place.

### The drag, by the momentum balance (A13a.5.2)

The surface of the body is not used. The force the fluid exerts on the body is the body force on the fluid in a box of
columns `ia` to `ib`, less the momentum flux and normal stress through its planes and the shear through its walls. The
pressure-only sum over the staircase is an independent check: at Re 1 and blockage 1/4 it is 1.47 of the total 2.85, so
the shear on the body supplies the rest.

`C_D = F / (1/2 U^2 D)` per unit length, with `U = G H^2 / (12 nu)`, the undisturbed channel's mean speed. The two plane
pairs agree to 0.3 to 1.6 per cent in every run (the larger spreads at higher Re), which is the balance's own check.

### Lamb's formula (A13a.5.3)

`C_D = 8 pi / (Re (1/2 - gamma - ln(Re/8)))`, `Re = U D / nu`. The stream-function argument and the paradox that no Stokes
law exists in two dimensions are read from the Wikipedia article on Stokes's paradox, which cites Lamb, *Hydrodynamics*
(6th ed., 1945, pp. 602 to 604) and Van Dyke (1975). The formula is positive only below `8 exp(1/2 - gamma)`, about 7.4,
and `lamb_coefficient` refuses above it. Euler's gamma is the Euler–Maclaurin expansion of $H_n$ at n = 1000, error below 1e-14. Its
omitted order is not stated: the next term is to read (Proudman and Pearson 1957).

### Measured (all runs: steady, residual at 1e-6 per second; the record is `docs/assets/cylinder_sweep.json`)

| Places per diameter | Blockage D/H | Grid | Re | C_D | C_D (other planes) | Lamb (unbounded) | ratio |
|---|---|---|---|---|---|---|---|
| 4 | 1/4 | 32 x 16 | 0.5 | 132.23 | 133.21 | 18.65 | 7.09 |
| 4 | 1/4 | 32 x 16 | 1 | 68.49 | 69.06 | 12.55 | 5.46 |
| 4 | 1/4 | 32 x 16 | 2 | 36.78 | 37.16 | 9.60 | 3.83 |
| 4 | 1/4 | 32 x 16 | 5 | 18.04 | 18.32 | 12.80 | 1.41 |
| 4 | 1/8 | 32 x 32 | 0.5 | 69.78 | 70.01 | 18.65 | 3.74 |
| 4 | 1/8 | 32 x 32 | 1 | 36.27 | 36.47 | 12.55 | 2.89 |
| 4 | 1/8 | 32 x 32 | 2 | 20.00 | 20.18 | 9.60 | 2.08 |
| 4 | 1/8 | 32 x 32 | 5 | 10.71 | 10.89 | 12.80 | 0.84 |
| 4 | 1/16 | 32 x 64 | 0.5 | 53.36 | 53.49 | 18.65 | 2.86 |
| 4 | 1/16 | 32 x 64 | 1 | 27.96 | 28.07 | 12.55 | 2.23 |
| 4 | 1/16 | 32 x 64 | 2 | 16.02 | 16.11 | 9.60 | 1.67 |
| 4 | 1/16 | 32 x 64 | 5 | 9.26 | 9.35 | 12.80 | 0.72 |
| 8 | 1/4 | 64 x 32 | 0.5 | 135.71 | 136.24 | 18.65 | 7.28 |
| 8 | 1/4 | 64 x 32 | 1 | 69.21 | 69.52 | 12.55 | 5.51 |
| 8 | 1/4 | 64 x 32 | 2 | 36.17 | 36.36 | 9.60 | 3.77 |

Two remarks on the table. The ratio falls with Re at fixed blockage, and at Re 5 with blockage 1/8 and 1/16 it drops below
one. Lamb's formula is the leading term in the small parameter `epsilon = 1/(1/2 - gamma - ln(Re/8))`
(`lamb_parameter`): 0.37 at Re 0.5, 0.50 at Re 1, 0.76 at Re 2 and 2.55 at Re 5. At Re 5 epsilon is above one, so the
formula is outside its range there (epsilon passes one at Re 2.72), and its value of 12.80 at Re 5, above its 9.60 at Re 2,
is the breakdown showing. Its own error at Re 2 is not stated (the next term is to read), so a ratio near one at Re 5 is
not agreement. At Re 0.5 and 1 the ratio is set by the walls, as stated above.

### The grid (A13a.5.6)

At blockage 1/4 the drag rises by 2.6 per cent from four to eight places per diameter at Re 0.5, and by 1.1 per cent at Re
1. The order of the drag cannot be measured from two grids, and the sixteen-place grid was not run. The staircase's
geometric error, measured from the masked area at 16 to 256 places per diameter, is irregular: its worst value over four
centre offsets falls from 0.017 at 16 places to 0.005 at 32, 0.002 at 64, and 0.001 at 128, which is an order of about
1.5 over 16 to 64 places. Richardson's limit at Re 0.5 and blockage 1/4 is 139.19 with order 1 (error estimate 3.48) and
136.87 with order 2 (error estimate 1.16), both labelled as assumptions.

### The blockage: an illustration only (A13a.5.7)

At four places per diameter the three blockages give a drag that falls with the blockage. A polynomial through the three
points, evaluated at D/H = 0, gives 46.8 at Re 0.5 (the linear fit through the two smallest blockages gives 36.9) and 24.9
at Re 1 (linear: 19.7). Against Lamb's 18.65 and 12.55, these are the trend's extrapolation and are shown as such: their
spread between the fits is a range of the form, and it is no measured error; no sigma verdict is given. Faxen's correction
for a cylinder between plates is to read, and no wall theory is used.

### Presets and the Scene

The five presets run in the Scene to the steady state before t = 2 s and report the drag through
`drag_coefficient()`. Their explainers quote the drag to the digits printed, and the slow test reads the run and the
explainer and checks that they agree. The figure `docs/assets/cylinder_drag.svg` plots C_D against Re for the sweep, with
Lamb's unbounded curve drawn dashed and labelled as a reference only.

### Not done

Blockage 1/32 and sixteen places per diameter (the case that tests Lamb's formula, about an hour a run). Tritton (1959)'s
measured C_D (to read, J. Fluid Mech. 6, 547). Faxen's wall correction (to read). The next term of Lamb's expansion (to
read). The eight-place runs at blockage 1/8 for Re 1 to 5 were not finished in this sprint.

## The 13a families (lab pass, 2026-11-14)

Each topic's family: the base case, the historical apparatus where one is built, a sweep, the breakdown, and the alternate universe where a Scene switch bends its assumption. Built in this pass: the diffusion's coarse grid and its sweep across D ([DYE_SPREADS_COARSE_GRID](preset:DYE_SPREADS_COARSE_GRID), [DYE_SPREADS_TEN_TIMES_D](preset:DYE_SPREADS_TEN_TIMES_D)); the stream's sweep at Courant one half and its breakdown past one ([DYE_IN_A_STREAM_HALF_COURANT](preset:DYE_IN_A_STREAM_HALF_COURANT), [DYE_IN_A_STREAM_COURANT_TWO](preset:DYE_IN_A_STREAM_COURANT_TWO)); the channel's breakdown past the explicit bound ([CHANNEL_POISEUILLE_STEP_PAST_BOUND](preset:CHANNEL_POISEUILLE_STEP_PAST_BOUND)). Not yet built, each with the reason in its explainer: the historical apparatus of Fick and Graham, of Hagen and Poiseuille, of Reynolds (1883), of Ghia, Ghia and Shin's cavity profiles and of Tritton's or Wieselsberger's drag (their records are marked to read); the alternate universes (diffusion run backwards, viscosity that grows with speed, a world without the projection), which need a bendable assumption in 13a; the coupled effect of buoyancy with Tier 12's temperature, which 13a does not couple.

## The 13a families, sprint 2 (lab pass, 2026-11-14)

The cavity family. The base case is [LID_DRIVEN_CAVITY](preset:LID_DRIVEN_CAVITY) with Ghia, Ghia and Shin's Re = 100 record. The sweep in Re: [LID_DRIVEN_CAVITY](preset:LID_DRIVEN_CAVITY) at 100, [LID_DRIVEN_CAVITY_RE_400](preset:LID_DRIVEN_CAVITY_RE_400) at 400 and [LID_DRIVEN_CAVITY_RE_1000](preset:LID_DRIVEN_CAVITY_RE_1000) at 1000. The breakdown is the Re = 1000 run on 24 places: its numerical viscosity exceeds the physical one, and its least u is weaker than at Re 100 on the same grid (−0.14834 against −0.19149). The historical record for Re = 400 is GHIA_1982_RE_400, to read. Not built: the alternate universe of a world without the pressure projection, which needs A13a.2.1 registered as bendable (`engine/tier13a_continuum/assumptions.py`, the check of `projection.project`); it is left for the next sprint and is not in the Scene's bend list.

The cylinder family. The sweep in Re at blockage 1/4 is [CYLINDER_DRAG_RE_HALF](preset:CYLINDER_DRAG_RE_HALF), [CYLINDER_DRAG](preset:CYLINDER_DRAG), [CYLINDER_DRAG_RE_TWO](preset:CYLINDER_DRAG_RE_TWO) and [CYLINDER_DRAG_RE_FIVE](preset:CYLINDER_DRAG_RE_FIVE); the blockage sweep is [CYLINDER_BLOCKAGE_EIGHTH](preset:CYLINDER_BLOCKAGE_EIGHTH). The coupled effect, the street's onset near Re 47, is [CYLINDER_DRAG_RE_FORTY_SEVEN](preset:CYLINDER_DRAG_RE_FORTY_SEVEN): at 16 places across the grid holds no street, the run is not steady at 2 s, and its largest speed is 7.04 m/s against a mean of 0.577 m/s. That is shown as the model's breakdown. Historical record: CYLINDER_DRAG_LOW_RE (Tritton 1959; Wieselsberger 1921), to read. Lamb's formula's model error is not yet sourced: its first omitted term is to read in the printed expansion, and the comparison of the run with Lamb's formula stays as the notes of 13a.5 state it.

The records of the four historical apparatus of this sprint are in `simulation/datasets/tier13a_flows.py` and listed in `docs/sources/TO_READ.md`. Each holds no figure until it is read: GHIA_1982_RE_400, CYLINDER_DRAG_LOW_RE, DIFFUSION_GRAHAM_FICK, PIPE_TRANSITION_REYNOLDS. The preset per record waits for its figures, since a comparison in σ needs a measured value.

The tool. `tools/run_preset.py` reads each flow (its largest speed, divergence, steady flag and rate) and each dye grid (its mass, its peak and the peak's place) by name, and with `--line x=VALUE` or `y=VALUE` a profile along the place nearest that line.


## The 13a families, sprint 3 (lab pass, 2026-11-14): the alternate universes, a re-opening of 13a

Re-opening of Tier 13a (its own commit, rule 5 of CLAUDE.md): three assumptions of 13a are made bendable, each a Scene switch registered in `simulation/flow_bends.py` and read on the line of its check, the engine's functions taking the parameter as an argument whose default is our universe's value (`engine/tier13a_continuum/diffusion.py`, `projection.py`, `cavity.py`, through `enforce`). Nothing enforces the old rule silently: each refusal still stands in our universe and names its id.

| Assumption | Our rule | The bend | The check that reads it | The preset |
|---|---|---|---|---|
| A13a.0.2 | D above zero | `scene.bend("A13a.0.2", "either")`: D of either sign and nonzero; the explicit scheme alone (A13a.0.3 reads \|r\| at most 1/2; A13a.0.4 keeps r above zero) | `diffusion.checked_diffusivity`, `explicit_step`; `GridFieldMixin.add_field` | [DIFFUSION_RUN_BACKWARDS](preset:DIFFUSION_RUN_BACKWARDS): the largest value is 1.12 × 10¹¹ kg/m³ at 22.5 s, 5.8 × 10⁷ times the start's peak |
| A13a.2.1 | the projection removes the divergence | `scene.bend("A13a.2.1", False)`: no projection; the periodic vortex alone | `projection.project(projected=)`; `FlowField._tick`; `add_flow` refuses the walled flows | [VORTEX_WITHOUT_THE_PROJECTION](preset:VORTEX_WITHOUT_THE_PROJECTION): ∇·u passes 1 per second at 0.49 s and reads 4.175 per second at 1.47 s, the hand's 2 t per second at first |
| A13a.2.2 | nu above zero, Re above zero | `scene.bend("A13a.2.2", "either")`: Re of either sign and nonzero; the cavity alone | `cavity.checked_reynolds`, `start`, `stable_time_step` (\|nu\|), `step` (the bound at the fastest face); `_add_cavity` | [CAVITY_OF_NEGATIVE_VISCOSITY](preset:CAVITY_OF_NEGATIVE_VISCOSITY): the fastest face passes the lid's speed at 0.063 s and reads 1.39 m/s at 0.076 s; the seventh step, at 0.0887 s, is refused, since the explicit bound read at the fastest face (`cavity.step`, A13a.2.2) is passed |

A13a.2.1's earlier statement that it "is not bendable" is withdrawn: the bend is the projection switch above, and the closed form for D below zero stays refused (no meaning). One test per switch: `tests/test_tier13a_universes.py`.

The remaining members of the 13a.2 family: [TAYLOR_GREEN_LOOSE_PROJECTION](preset:TAYLOR_GREEN_LOOSE_PROJECTION), the Gauss-Seidel stopping-rule sweep (the vortex's projection stopped at 10⁻⁴ s⁻¹: 40 sweeps for the first step against 288 at 10⁻¹², measured; the factor 0.92533 of the source's own mode, wavenumber 2, gives 28.8 sweeps a decade measured against 29.8 by hand), and [TAYLOR_GREEN_COURANT_TWO](preset:TAYLOR_GREEN_COURANT_TWO), the self-advection's Courant breakdown (a step of 0.4 s, C = 2.037, refused naming A13a.1.1). `add_flow` gains `tolerance=` for the vortex.

Sources read in this pass. Reynolds 1883, Phil. Trans. 174, 935 to 982: read from the JSTOR scan the Cambridge DAMTP page hosts (an OCR text, digits to confirm against a page image); Table I, p. 954, the three glass pipes' diameters 0.0268, 0.01527 and 0.007886 m and the mean log B = 1.64139 (B = 43.79) enter `PIPE_TRANSITION_REYNOLDS` with their printed least counts; the runs' B scatter by about 10 %, and no preset sets a run beside it, since the engine has no transition. Not reached: the royalsocietypublishing.org page returned 403; Fick 1855, Graham 1850 and Poiseuille 1846 were not searched in this pass; Ghia 1982 and Tritton 1959 stay "to read". Lamb's formula's first omitted term was not reached either (Kaplun 1957; Proudman and Pearson 1957 are the places to read); the CYLINDER_DRAG explainer leaves the model error undecided.
