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
recorded in `docs/DATA.md`. The pressure projection (13a.2) is not begun; advection is in the
section below.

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
