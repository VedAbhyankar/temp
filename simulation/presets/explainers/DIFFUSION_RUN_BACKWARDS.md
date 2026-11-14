### The question

In our universe a drop of dye spreads: dc/dt = D ∂²c/∂x² with D above zero (A13a.0.2), and the drop of DYE_SPREADS widens until the water is one colour. This universe bends A13a.0.2 to a diffusivity of either sign and sets D = −4.25 × 10⁻¹⁰ m²/s, fluorescein's value with its sign reversed. The drop of 1 kg/m² on 200 places 20 µm apart, 10.3 places wide at the start, is stepped by the explicit scheme at r = D dt / dx² = −0.398. What does the grid do?

### The calculator's answer

The closed form of 13a.0 has no meaning for D below zero (its square root is of a negative number), so the calculator is the continuum's own backward solution. A Gaussian of variance σ² under dc/dt = −|D| ∂²c/∂x² keeps its shape and loses variance, σ²(t) = σ₀² − 2 |D| t, with σ₀² = 2 |D| × 50 s = 4.25 × 10⁻⁸ m². The peak is M / √(2π σ²):

| t | peak by hand | grid's peak |
|---|---|---|
| 0 s | 1932.88 kg/m³ | 1932.88 kg/m³ |
| 3.75 s | 2012.1 kg/m³ | 2008.83 kg/m³ |
| 11.25 s | 2198.2 kg/m³ | 2191.67 kg/m³ |

The hand's peak reaches infinity at t = σ₀² / (2 |D|) = 50 s, when the drop is a point: the backward equation un-spreads the drop into a delta, and nothing can be said past it.

The grid never gets there. A mode of wavenumber k is multiplied each step by 1 − 4 r sin²(k dx / 2) (A13a.0.3), and with r below zero that factor is above one for every mode: 1 + 4 × 0.3984 sin²(k dx / 2), at most 1 + 1.594 = 2.594 for the grid's highest mode, k dx = π, a checkerboard. The start holds none of it beyond rounding, about 10⁻¹⁶ of the peak (a labelled estimate: the rounding of the Gaussian's values). It reaches a million times the start's peak, 10⁻¹⁶ × 2.594ⁿ = 10⁶, at n = ln(10²²) / ln 2.594 = 53 steps, 19.9 s. The run passes that bound between its 50th step and its 60th.

### In the scene

The fluorescein grid of DYE_SPREADS cut to 200 places, a 4 mm window, with the diffusivity of either sign bent before the run (`scene.bend("A13a.0.2", "either")`) and the explicit scheme at a step of 0.375 s, stopped at 22.5 s, 60 steps. Our universe's own check refuses the grid at the call, naming A13a.0.2. The bent universe takes it only with the explicit scheme: Crank-Nicolson's pivots stay positive only for r above zero (A13a.0.4), and that check holds in every universe. The explicit bound reads |r| ≤ 1/2 here (A13a.0.3).

2D/3D: one axis, as in the base case. In two or three axes the highest mode is the corner of the wavenumber cell, and the factor is 1 + 4 |r| (sin² (kₓ dx / 2) + sin² (k_y dy / 2)) at most, larger, so the blow-up comes sooner.

### Look

At t = 0. The Universe panel shows A13a.0.2 in purple. The grid's mass is 1 kg/m² and its peak 1932.88 kg/m³ at x = −10 µm.

At t = 3.75 s. The peak is 2008.83 kg/m³, the hand's 2012.1 within 0.2%: the drop has narrowed by the reversed diffusion, and the dye's mass still reads 1 kg/m².

At t = 11.25 s. The peak is 2191.67 kg/m³, the hand's 2198.2 within 0.3%; the drop is narrower, and the highest mode, unseen, has grown by 2.594³⁰ ≈ 3 × 10¹² from rounding, still 10⁻⁴ of the peak.

At t = 15 s. The peak is 2869.53 kg/m³ at x = 70 µm: the checkerboard has reached the size of the drop's own peak, and the hand's 2313 kg/m³ is no longer read.

At t = 18.75 s. The peak is 9.555 × 10⁶ kg/m³, and the profile alternates in sign from place to place.

At t = 22.5 s. The peak is 1.1206 × 10¹¹ kg/m³, 5.8 × 10⁷ times the start's, past the stated bound of 10⁶. The grid's dye total still reads 1 kg/m² to rounding; the values at neighbouring places are of opposite sign and cancel in the sum. The readings are estimates computed in floats.

### What it shows

The backward heat equation is ill posed. Hadamard (1902) called a problem well posed when its solution exists, is unique and depends continuously on its data; here a change of 10⁻¹⁶ in the data, at wavenumber k, becomes a change of exp(|D| k² t) in the answer. At the grid's highest mode k = π / dx = 1.57 × 10⁵ m⁻¹ the continuum's factor in one step is exp(|D| k² dt) = e^3.9 = 51, a factor the explicit scheme undercounts (2.594): the real equation is worse than the grid. Data of any finite precision are lost within seconds.

Why this is the law our universe lacks: the forward equation is the dye's second law. For a profile of mass M the quantity S = −∫ (c / M) ln (c / M) dx changes at dS/dt = D ∫ (∂c/∂x)² / (M c) dx, which for a Gaussian is D / σ². With D above zero it is above zero: a drop spreading mixes, and no mixture un-mixes. With D below zero this run's S falls at 0.0100 per second at the start. Fick (1855) wrote diffusion by the analogy of Fourier's heat conduction (1822), with the flux running down the concentration, and the molecules behind it make that direction the likely one: of all arrangements of the dye's molecules the spread ones are overwhelmingly more numerous, S = k ln W (Boltzmann, 1877), the second law of Clausius (1865). A film of the drop spreading, run backwards, is this universe, and the equation's ill posedness is why no such film can be a solution one sets up by hand.

### Try

Bend A13a.0.2 back to positive: the same grid is refused at the call, naming A13a.0.2. Set the step to 0.75 s: r = −0.797, past |r| ≤ 1/2, and the explicit step is refused (A13a.0.3). [The drop spreading in our universe](preset:DYE_SPREADS); [the coarse grid](preset:DYE_SPREADS_COARSE_GRID).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.grid_field import SQUARE_METRE_PER_SECOND
from simulation.presets.tier13a_diffusion import DX, drop

scene.bend("A13a.0.2", "either")
scene.add_field("Fluorescein grid, D below zero", drop(0.0, cells=200), DX, decimal("0.375", SECOND),
                decimal("-4.25e-10", SQUARE_METRE_PER_SECOND), scheme="explicit")
scene.stop_at_time(decimal("22.5", SECOND))
```

### Sources

Hadamard, Sur les problèmes aux dérivées partielles et leur signification physique, Princeton University Bulletin 13, 49 (1902). Fick, Über Diffusion, Annalen der Physik 170, 59 (1855). Fourier, Théorie analytique de la chaleur (1822). Clausius, Annalen der Physik 125, 353 (1865). The explicit scheme and its factor: docs/tier_notes/tier13a.md, 13a.0 (A13a.0.3).
