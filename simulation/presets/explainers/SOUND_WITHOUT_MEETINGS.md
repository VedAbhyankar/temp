### The question

Sound is a front passed from molecule to molecule: each meeting hands the push on. In a universe whose molecules pass through one another (A12.3 bent), a gas still has a pressure and a temperature, as [a gas whose molecules never meet](preset:MOLECULES_NEVER_MEET) shows. Does it still carry a sound?

### The calculator's answer

With no meetings, each disc keeps its velocity between walls. A disc that meets the piston moving at u leaves with its velocity along the channel raised by 2u, and carries that news at its own speed. The news reaches the far wall, L = 59.66 nm off, at L/v_x for each disc: a fast disc at 700 m/s in 85 ps, a slow one at 150 m/s after the run's end. No front forms, since nothing makes the discs that were pushed travel together, and the far wall feels the push as a ramp spread over the discs' speeds. Rankine and Hugoniot's conditions hold for a gas in local equilibrium, which needs meetings, so they predict nothing here (A12.97).

### In the scene

Eight channels as in [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE), alike but for their seeds, in a universe where molecules never meet (A12.3 bent). Each left wall moves in at 100 m/s. The run stops at 0.24 ns.

### Look

At t = 0.24 ns. No disc has met another. The pistons' work went into the gases as it does in our universe, dU = W in every channel within 6 × 10⁻³³ J: seed 1 took W = 1.036283918 × 10⁻¹⁸ J and ends at 557.46 K.

The far wall's pressure, in eight stretches of 30 ps, reads 0.00, 0.00, 0.07, 0.31, 0.64, 0.55, 0.77, 1.13 of its rise from 0.00197 N/m to 0.00881 N/m. In our universe the same push read 0.01, −0.01, −0.03, 0.13, 0.72, 0.81, 1.02, 0.96. The impulse balance puts the ramp's middle at 0.1359 ns, 439.1 ± 15.0 m/s, the mean of the arrivals of the pushed discs' momentum.

### What it shows

Without meetings the push still reaches the far wall, carried by the discs it struck, and it arrives smeared: from 60 ps on the wall's pressure climbs, and it is still climbing at the end. With meetings the far wall feels nothing until 90 ps and then most of the step in one 30 ps stretch: the meetings bind the pushed gas into a front that moves as one. The speed of that front, 452.7 ± 16.6 m/s, is set by the gas's stiffness through its equation of state; the free gas's mean arrival of 439.1 ± 15.0 m/s is set by the spread of single discs' speeds, and lies near it by coincidence of these two numbers at this temperature. Sound as a front, with a speed fixed by P and ρ, is a work of the meetings.

### Try

Unbend A12.3 for [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE). [An engine of atoms that never meet](preset:ENGINE_WITHOUT_COLLISIONS) shows the piston's work kept on one axis alone.

### Build it yourself

```python
scene.bend("A12.3", False)
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
for seed in range(1, 9):
    name = f"Free {seed}"
    scene.add_gas(
        name, 264, Vector(length, width), decimal("273.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
        low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
    )
    push = decimal("100", METRE_PER_SECOND)
    scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
scene.stop_at_time(decimal("0.24e-9", SECOND))
```

### Sources

M. Knudsen, 'Die Gesetze der Molekularströmung', Annalen der Physik 333, 75 (1909). C. Cercignani, The Boltzmann Equation and Its Applications (1988), ch. 1.
