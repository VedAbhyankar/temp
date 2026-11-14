### The question

In our universe the viscous term ν∇²u smooths the velocity, with ν above zero and so Re = U L / ν above zero (A13a.2.2). This universe bends A13a.2.2 to a viscosity of either sign and sets Re = −100: ν = −0.01 m²/s, with the lid at 1 m/s on a square of side 1 m, on 24 by 24 places. What does the cavity do?

### The calculator's answer

A mode of wavenumber k of the velocity is multiplied by exp(−ν k² t) in the continuum: it dies for ν above zero, and grows as exp(|ν| k² t) for ν below zero, fastest for the shortest wavelengths. On this grid the shortest wave has k = π / h = 75.4 m⁻¹, and |ν| k² = 57 s⁻¹: a growth of e^(57 t), a factor of 3 × 10² in 0.1 s by this estimate alone. The explicit predictor's own factor at that mode, 1 + 4 |ν| dt / h² with dt = 0.01267 s, is 1.29 a step. The run grows faster than either: from 8.7 m/s at 0.253 s to 3.5 × 10⁵ m/s at 0.355 s, a factor of 4 × 10⁴ in 8 steps, since the lid's shear and the velocity's own transport feed what the viscous term amplifies (the feedback is not isolated here: a labelled estimate). There is no steady state to compare with: the steady criterion of A13a.2.2 is never met.

### In the scene

The cavity of LID_DRIVEN_CAVITY at Re = −100 with the viscosity bent to either sign before the run (`scene.bend("A13a.2.2", "either")`), stopped at 0.36 s, 28 steps. The explicit step's bound reads |ν|: 1 / (2 U / h + 4 |ν| / h²) = 0.01408 s, and the step is 0.9 of it. In our universe the cavity is refused at the call, naming A13a.2.2. The bend reaches the cavity alone; the channel and the cylinder keep ν above zero (A13a.3.2).

2D/3D: two axes, as in the base case. A viscosity below zero in three axes would add the third direction's modes to the same growth.

### Look

At t = 0. The cavity is at rest.

At t = 0.0887 s. The largest speed at a cell centre is 1.83 m/s, nearly twice the lid's, at x = 0.479 m just below the lid: the fluid moves faster than the wall that drives it. The divergence stays at the pressure solve's residual, 8.3 × 10⁻⁷ s⁻¹.

At t = 0.190 s. The largest speed is 9.996 m/s, ten times the lid's, at x = 0.396 m, y = 0.979 m.

At t = 0.279 s. The largest centre speed is 9.57 m/s and the largest rate of change of a face velocity 550 m/s²; the centre reading lags the face speeds, which are the larger.

At t = 0.355 s, the 28th step. The largest face speed is 3.5 × 10⁵ m/s, 3.5 × 10⁵ times the lid's. The next step, at 0.367 s, is refused: the pressure's relaxation does not reach its tolerance in 5000 sweeps (A13a.2.2), as the right side of its equation has grown past what the solver can settle. The readings are estimates computed in floats.

### What it shows

A viscosity below zero is a viscous stress that adds energy to a shear in place of removing it. Stokes (1845) gave the viscous stress as proportional to the rate of strain; the work of that stress on a deforming fluid is 2 μ ∫ e : e dV, with e the rate-of-strain tensor, and the second law requires it to turn motion into heat only, so μ is above zero: a negative μ would let a fluid at rest and at one temperature stir itself from its heat. The lid-driven cavity shows the same law twice: with ν above zero a shear spreads, the corner vortex steadies and the run ends at a steady state (7.63 s at Re = 100), and with ν below zero a shear steepens, the shortest waves win and the run ends in a refusal.

### Try

Bend A13a.2.2 back to positive: the scene refuses while it holds the cavity of Re = −100, naming A13a.2.2. Run [the cavity at Re = 100](preset:LID_DRIVEN_CAVITY) for the steady state of the same square. [The diffusion run backwards](preset:DIFFUSION_RUN_BACKWARDS) is the same law for the dye.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, decimal

scene.bend("A13a.2.2", "either")
scene.add_flow("Lid-driven cavity, Re = -100", kind="cavity", n=24, Re=-100.0, lid=decimal("1", METRE_PER_SECOND))
scene.stop_at_time(decimal("0.36", SECOND))
```

### Sources

Stokes, On the theories of the internal friction of fluids in motion, Transactions of the Cambridge Philosophical Society 8, 287 (1845). The cavity, its predictor and its pressure solve: docs/tier_notes/tier13a.md, 13a.2.2.
