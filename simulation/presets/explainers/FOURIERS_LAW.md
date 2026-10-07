### The question

Heat a gas on one side and cool it on the other, and energy flows across at a rate proportional to the temperature's gradient: Fourier's law, q = −κ dT/dx. Why should the rate depend on the gradient alone, and why, as Maxwell found in 1865 for the viscosity of air, should a gas twice as dense carry the same flux, with twice the molecules?

### The calculator's answer

A molecule crossing a plane carries the energy it had at its last collision, about a free path λ away. The flux is a share of n ⟨v⟩ λ times the gradient of the energy a molecule holds, so κ ≈ n c_v ⟨v⟩ λ up to a number. Doubling n halves λ = 1/(2√2 n σ): twice the carriers, each carrying half as far. The density cancels (A12.91). Chapman and Enskog's theory gives the number; for discs of diameter σ = 0.34 nm and mass m = 6.6335 × 10⁻²⁶ kg,

    κ = (2k/σ) √(kT / πm) = (2 × 1.380649 × 10⁻²³ / 0.34 × 10⁻⁹) J/(K m) × 141.0 m/s
      = 8.121 × 10⁻¹⁴ × 141.0 = 1.145 × 10⁻¹¹ W/K at 300 K,

within 3 percent, plus Enskog's crowding, at most 6 times the packing: ranges of ±0.10 at a packing of 0.010 and ±0.069 at 0.005, in units of 10⁻¹¹ W/K. Since κ ∝ √T, the flux is q = −c √T dT/dx = −c dΘ/dx with Θ = ⅔ T^(3/2): the run fits Θ, which is straight across the gas however large the drop (A12.92).

### In the scene

Two boxes of argon discs, 150 nm by 20 nm, 330 and 165 discs (packings 0.010 and 0.005), each between a wall at 450 K on the left and one at 150 K on the right, the long sides specular. Each wall's heat is booked hit by hit; the gas is read every 50 ps after 1.5 ns, in ten slabs. Near a wall the gas does not reach the wall's temperature: a molecule leaving the wall has met it once, and the gas there jumps by about a free path's worth of gradient (Knudsen's jump). Only slabs two free paths from either wall are read for the gradient: 19 nm in the denser gas, 38 nm in the thinner.

### Look

At t = 4 ns, Denser gas: flux 0.0170 ± 0.0029 W/m, κ = 1.01 ± 0.19, 0.71 standard errors from 1.145, agrees.

At t = 8 ns, Denser: κ = 1.099 ± 0.12 (0.39); thinner: 1.089 ± 0.21 (0.27).

At t = 12 ns, Denser gas: the slabs read 394.6, 374.4, 362.3, 338.4, 319.0, 291.0, 265.3, 247.7, 226.8 and 191.7 K from left to right: the first slab is 55 K below the hot wall, the last 42 K above the cold one. The flux is 0.01702 ± 0.0012 W/m, κ = 1.098 ± 0.086, 0.55 standard errors from 1.145, agrees. The thinner gas carries 0.01224 ± 0.00082 W/m across a shallower interior gradient, its jumps at the walls larger, and gives κ = 0.93 ± 0.12, 1.74 standard errors from 1.145, agrees. The two κ, 1.098 and 0.93, agree with each other at 1.2 standard errors: half the molecules, the same conductivity.

#### Maxwell's air

From 0.54 to 29.3 inches of mercury, 54.6 times the density, his decrement changed by −0.012 ± 0.008 of the air's viscosity: 1.50 standard errors from kinetic theory's zero, agrees; a viscosity in proportion to the density would have changed it 53.6 times over, 6700 standard errors away.

### What it shows

The flux needs a gradient: with no difference between neighbouring slabs, molecules carry as much each way. And it is free of the density, because the carriers' number and their reach trade off exactly. Maxwell predicted this for viscosity in 1860 and found it hard to believe; his own measurement in 1865 confirmed it, and it was among the first proofs that gases are made of molecules with a size. The rarefied gas also shows where the law ends: when the free path is not small against the box, the jumps at the walls take a growing share of the temperature drop. In a gas this rarefied, heat crosses the gap in flight, molecule by molecule, and no gradient forms.

### Try

[Perrin's grains](preset:PERRINS_RINGS), the same molecular motion read through Einstein's relation; [a gas whose molecules never meet](preset:MOLECULES_NEVER_MEET).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("50e-12", SECOND))
length, width = decimal("150e-9", METRE), decimal("20e-9", METRE)
for name, count, corner in (("Packing 0.010", 330, "0"), ("Packing 0.005", 165, "30e-9")):
    scene.add_gas(
        name, count, Vector(length, width), decimal("300", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=1,
        low=Vector(0.0 * METRE, decimal(corner, METRE)), settle=decimal("1.5e-9", SECOND),
    )
    scene.set_gas_wall(name, "left wall", "thermal", decimal("450", KELVIN))
    scene.set_gas_wall(name, "right wall", "thermal", decimal("150", KELVIN))
    scene.set_gas_snapshots(name, decimal("50e-12", SECOND))
scene.stop_at_time(decimal("12e-9", SECOND))
```

### Sources

J. C. Maxwell, *Philosophical Magazine* 19, 19 (1860), and *Philosophical Transactions* 156, 249 (1866), Table IV. S. Chapman and T. G. Cowling, *The Mathematical Theory of Non-uniform Gases* (1970), ch. 10. D. M. Gass, *Journal of Chemical Physics* 54, 1898 (1971). J. B. J. Fourier, *Théorie analytique de la chaleur* (1822). Feynman, *Lectures on Physics* I, ch. 43 (diffusion). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 9 (the Boltzmann equation's transport).
