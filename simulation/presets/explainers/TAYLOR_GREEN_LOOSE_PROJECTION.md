### The question

The pressure projection of the periodic vortex solves ∇²p = ∇·u* by Gauss-Seidel sweeps and stops when the largest residual of the equation is at or below a tolerance (A13a.2.1). The base case, TAYLOR_GREEN_PROJECTED, stops at 10⁻¹² s⁻¹. Here the tolerance is 10⁻⁴ s⁻¹. How many sweeps does the looser rule save, and what does the run pay for them?

### The calculator's answer

The divergence left after the projection is exactly the residual, D(u* − Gp) = b − Lp, so stopping at a residual of 10⁻⁴ s⁻¹ bounds the divergence by 10⁻⁴ s⁻¹ (A13a.2.1). The sweeps' count follows Gauss-Seidel's factor per sweep for the mode the source holds (wavenumber 2, as b = −(cos 2x + cos 2y) s⁻² at first), ρ = ρ_J² = 0.92533 on 32 places (the tier notes, "Gauss-Seidel, its rate, and the stopping rule"), a residual falling as ρⁿ from b's size 0.1901 s⁻¹ after the first step: n ≈ ln(tolerance / 0.1901) / ln ρ, which gives 97, 216 and 335 sweeps for 10⁻⁴, 10⁻⁸ and 10⁻¹² s⁻¹. The solver's own counts, read from the first step's solve, are 40, 173 and 288: the factor holds for the last decades, (288 − 173) / 4 = 28.8 sweeps per decade against the hand's ln 10 / (−ln ρ) = 29.8, and the first decades fall faster, because the start's error is the smooth mode that Gauss-Seidel removes quickly. So the hand's counts are upper estimates (labelled), the stopping rule at 10⁻⁴ s⁻¹ saves 248 of 288 sweeps, 86%.

### In the scene

The vortex of TAYLOR_GREEN_PROJECTED on 32 by 32 places with the call's `tolerance=1e-4` (a residual in s⁻¹, above zero), stopped at 2 s, 20 steps. The tolerance sets the vortex's projection alone; the walled flows' solvers keep their own (A13a.2.2).

2D/3D: two axes. The rate ρ is the periodic five-point Laplacian's, and a third axis would change it.

### Look

At t = 0. The divergence is 2.827 × 10⁻¹⁵ s⁻¹, the rounding of the start.

At t = 0.0982 s, after one step. The largest divergence is 9.963 × 10⁻⁵ s⁻¹, at the tolerance of 10⁻⁴ and not below it: the sweeps stopped as soon as the rule was met. The base case reads 9 × 10⁻¹³ s⁻¹ here.

At t = 0.491 s. The divergence is 9.731 × 10⁻⁵ s⁻¹ and the largest speed 0.957435 m/s, the base case's 0.957416 m/s: the speeds differ by 2 × 10⁻⁵ m/s.

At t = 1.964 s, after 20 steps. The divergence is 9.182 × 10⁻⁵ s⁻¹ and the largest speed 0.85881 m/s, the base case's 0.85878 m/s: the looser rule's price after 20 steps is 3 × 10⁻⁵ m/s in the speed, the size of the tolerance times the time. The readings are estimates computed in floats.

### What it shows

The tolerance is a choice with a price that is known: the divergence is bounded by it at every step, and the velocity differs from the tight run by about the tolerance. A residual of 10⁻⁴ s⁻¹ is a vortex with a divergence of one part in 10⁴ of its own gradient, and the count of sweeps falls from 288 to 40. The tolerance of the base case is not a physical number; it is what the rounding of a 32 by 32 grid leaves (A13a.2.1), and a stopping rule must be stated with the error it permits, which the residual gives here for the divergence and the notes' bound n tol / λ₁ gives for the pressure.

### Try

[The base case at 10⁻¹²](preset:TAYLOR_GREEN_PROJECTED). Set `tolerance=0`: refused at the call, a tolerance above zero (A13a.2.1).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

scene.add_flow("Taylor-Green vortex, loose projection", kind="taylor_green", n=32, tolerance=1e-4)
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

Varga, Matrix Iterative Analysis (1962), for the rate of Gauss-Seidel on a consistently ordered matrix, as the tier notes cite it; docs/tier_notes/tier13a.md, 13a.2, "Gauss-Seidel, its rate, and the stopping rule".
