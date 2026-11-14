### The question

In our universe the viscous term ν∇²u smooths the velocity, with ν above zero and so Re = U L / ν above zero (A13a.2.2). This universe bends A13a.2.2 to a viscosity of either sign and sets Re = −100: ν = −0.01 m²/s, with the lid at 1 m/s on a square of side 1 m, on 24 by 24 places. What does the cavity do?

### The calculator's answer

A mode of wavenumber k of the velocity is multiplied by exp(−ν k² t) in the continuum: it dies for ν above zero, and grows as exp(|ν| k² t) for ν below zero, fastest for the shortest wavelengths. On this grid the shortest wave has k = π / h = 75.4 m⁻¹, and |ν| k² = 57 s⁻¹: a growth of e^(57 t), a factor of 3 × 10² in 0.1 s by this estimate alone. The explicit predictor's own factor at that mode, 1 + 4 |ν| dt / h² with dt = 0.01267 s, is 1.29 a step; at the grid's checkerboard, k = √2 π / h, it is 1 + 8 |ν| dt / h² = 1.58 a step, and the continuum's |ν| k² is 114 s⁻¹.

The step is 0.9 of the explicit bound 1 / (2 U / h + 4 |ν| / h²) with U the lid's speed, and that bound holds only while no face moves faster than the lid. The viscous term here drives the fluid past the lid: the bound is passed once the fastest face exceeds (1 / dt − 4 |ν| / h²) h / 2 = (78.93 − 23.04) / 48 = 1.164 m/s. The fastest face grows 0.134, 0.296, 0.493, 0.734, 1.028 and 1.390 m/s over the first six steps, a factor near 1.35 a step at the end, between the one-axis and the checkerboard factors. So the seventh step, at 0.0887 s, is past the bound. Past it the upwind step's own factor |1 − 2C| exceeds one as well, and a run that went on would show the scheme's growth and not the viscosity's: the check on the step stops the run there (A13a.2.2). There is no steady state to compare with: the steady criterion of A13a.2.2 is never met.

### In the scene

The cavity of LID_DRIVEN_CAVITY at Re = −100 with the viscosity bent to either sign before the run (`scene.bend("A13a.2.2", "either")`), stopped at 0.08 s, 6 steps. The explicit step's bound reads |ν|: 1 / (2 U / h + 4 |ν| / h²) = 0.01408 s at the lid's speed, and the step is 0.9 of it; each step reads the bound again at the fastest face. In our universe the cavity is refused at the call, naming A13a.2.2. The bend reaches the cavity alone; the channel and the cylinder keep ν above zero (A13a.3.2).

2D/3D: two axes, as in the base case. A viscosity below zero in three axes would add the third direction's modes to the same growth.

### Look

At t = 0. The cavity is at rest.

At t = 0.0507 s, after 4 steps. The largest speed at a cell centre is 0.734 m/s at x = 0.521 m, y = 0.979 m, just below the lid, and the largest rate of change of a face velocity 19 m/s². The divergence stays at the pressure solve's residual, 8.9 × 10⁻⁷ s⁻¹.

At t = 0.0760 s, after 6 steps. The largest centre speed is 1.389 m/s at the same place, 1.39 times the lid's: the fluid moves faster than the wall that drives it, and the rate is 28.5 m/s². The divergence is 7.6 × 10⁻⁷ s⁻¹.

At t = 0.0887 s, the seventh step. Refused: the bound read at the fastest face, 1.390 m/s, is 0.01114 s, below the step of 0.01267 s (A13a.2.2). The readings are estimates computed in floats.

### What it shows

A viscosity below zero is a viscous stress that adds energy to a shear in place of removing it. Stokes (1845) gave the viscous stress as proportional to the rate of strain; the work of that stress on a deforming fluid is 2 μ ∫ e : e dV, with e the rate-of-strain tensor, and the second law requires it to turn motion into heat only, so μ is above zero: a negative μ would let a fluid at rest and at one temperature stir itself from its heat. The lid-driven cavity shows the same law twice: with ν above zero a shear spreads, the corner vortex steadies and the run ends at a steady state (7.63 s at Re = 100), and with ν below zero a shear steepens, the shortest waves win and the run ends in a refusal.

### Try

Bend A13a.2.2 back to positive: the scene refuses while it holds the cavity of Re = −100, naming A13a.2.2. Run [the cavity at Re = 100](preset:LID_DRIVEN_CAVITY) for the steady state of the same square. [The diffusion run backwards](preset:DIFFUSION_RUN_BACKWARDS) is the same law for the dye.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, decimal

scene.bend("A13a.2.2", "either")
scene.add_flow("Lid-driven cavity, Re = -100", kind="cavity", n=24, Re=-100.0, lid=decimal("1", METRE_PER_SECOND))
scene.stop_at_time(decimal("0.08", SECOND))
```

### Sources

Stokes, On the theories of the internal friction of fluids in motion, Transactions of the Cambridge Philosophical Society 8, 287 (1845). The cavity, its predictor and its pressure solve: docs/tier_notes/tier13a.md, 13a.2.2.
