# Tier 13a: continuum mechanics, sub-tier 0 (diffusion)

Code: `engine/tier13a_continuum/diffusion.py`, assumptions `A13a.0.1` to `A13a.0.5` in
`engine/tier13a_continuum/assumptions.py`, tests `tests/test_tier13a_diffusion.py`.

Failure that opened the tier: tier 12's walkers have no field. A drop's profile read from N
independent walkers is a histogram, and a bin's count is binomial, so its relative noise is
about 1 / sqrt(N p) for a bin holding the fraction p. At N = 10⁴ walkers the worst bin of the
dye's profile, at the test's time of 1000 s, is off by 12 %. The test asserting 1 % is kept as
an expected failure, `test_the_walkers_cannot_give_the_profile_to_one_percent`.

## The trigger, and the field as the abstraction

Tier 12 follows each grain. A drop of dye spreading in water is the case where that stops being the right thing to do. Which fluorescein molecule is where is of no interest; the concentration at a place and time is. Read as a histogram of N walkers, a bin holding the fraction p of them has a count that is binomial, so its relative noise is about 1 / √(N p). At N = 10⁴ the worst bin of the profile, at 1000 s, is off by 12 % with the test's seed and 9.7 % in the preset's run. The walkers cannot give the profile to one percent, and no number of them that a run can hold will: the noise falls only as the square root. The field is the right abstraction: a concentration c(x, t) on a grid, which carries no molecule's identity and reaches one percent with a few hundred places. The preset [the dye spreads](preset:DYE_SPREADS) runs the walkers beside the same drop; its numbers are in its explainer.

The two schemes, with their stability and their order. Write r = D dt / dx², the one dimensionless number both depend on.

- Explicit (FTCS): c_i' = c_i + r (c_{i+1} − 2 c_i + c_{i−1}). The amplification factor of the mode of wavenumber k is 1 − 4 r sin²(k dx / 2), within [−1, 1] only for r ≤ 1/2, that is dt ≤ dx² / (2D) (A13a.0.3). Above that bound the highest mode grows without limit, so the engine refuses the step. Its truncation error is O(dt) + O(dx²).
- Crank–Nicolson: the average of the explicit and implicit schemes, (I − (r/2) L) c' = (I + (r/2) L) c, with L the no-flux second difference. Its factor (1 − 2 r s)/(1 + 2 r s), s = sin²(k dx / 2), has modulus at most one for every r > 0 (A13a.0.4), so no bound applies. Its truncation error is O(dt²) + O(dx²).

At a fixed r, dt is tied to dx², so both are second order in dx; halving dx gives errors in ratio 4. Measured at 100 s: explicit order 2.001, Crank–Nicolson 1.998 (A13a.0.5). At 1000 s, dx = 20 µm, r = 0.425: the errors are 8.9 × 10⁻⁵ and 5.8 × 10⁻⁵ of the peak.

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
The truncation error is O(dt) + O(dx²).

Crank–Nicolson. The average of the explicit and the implicit scheme,
(I - (r/2) L) c' = (I + (r/2) L) c, with L the no-flux second difference. The factor becomes
g = (1 - 2 r s)/(1 + 2 r s), s = sin²(k dx / 2), whose modulus is at most 1 for every r > 0
(A13a.0.4). The left matrix is tridiagonal, with -r/2 off the diagonal, 1 + r inside, and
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

The preset DYE_SPREADS runs the walkers only: the Scene has no field view, so the grid's profile
against the Gaussian at 250, 500 and 1000 s is in the explainer's numbers and in the tests; the
sandbox draws no profile. The walkers' D is the brief's value, its uncertainty not recorded. Advection (13a.1) and the
pressure projection (13a.2) are not begun.
