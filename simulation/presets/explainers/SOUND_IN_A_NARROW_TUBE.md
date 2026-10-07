### The question

Newton's sound assumed that the heat of each squeeze leaves at once, so the air keeps its temperature. In open air it does not, and Laplace's adiabatic speed is the one measured. Is there a place where Newton's assumption comes true? Kirchhoff (1868) found one: a tube so narrow that the heat of a squeeze reaches the tube's wall before the squeeze has passed. What does the push of [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE) do in such a tube?

### The calculator's answer

A thermal wall re-emits each disc that meets it with a velocity drawn at its own temperature (A12.17), so a gas beside it is pulled toward that temperature within a few meetings with the wall. In a channel 8 nm wide, a disc at 273.15 K crosses the width in some 42 ps at its mean speed across the channel, √(2kT/πm) = 190 m/s, while the front takes some 130 ps to cross the channel's 60 nm. Within that time a disc meets a long wall about three times, so the gas behind the front is held near 273.15 K: Newton's isothermal front, 326.43 m/s, is the limit of a narrow enough tube, and Laplace's adiabatic one, 467.90 m/s, the limit of a wide one. The books now hold heat: dU = W + Q, Q the heat the walls give (A12.97).

### In the scene

Eight channels as in [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE), alike but for their seeds, each with its bottom wall and its top wall thermal at 273.15 K; the far wall and the piston keep the speed of each rebound's normal part, as before. The run stops at 0.24 ns.

### Look

At t = 0.24 ns. The pistons have done 9.6 to 12.0 × 10⁻¹⁹ J of work on the eight gases, and the long walls have drawn off 79 to 91 percent of it: in the channel of seed 1, W = 9.968591647 × 10⁻¹⁹ J, Q = −7.886423416 × 10⁻¹⁹ J, dU = 2.082168231 × 10⁻¹⁹ J, the books kept within 2.6 × 10⁻³¹ J. The gases end at 297 to 331 K. The same channels with walls that keep the speed ended at 510 to 543 K.

The far wall's pressure steps from 0.00206 N/m to 0.00356 N/m, a third of the step in the adiabatic channels. The step's middle arrives at 0.1486 ns, a speed of 401.6 ± 43.9 m/s: 1.5 σ beyond Laplace's range and 1.7 σ beyond Newton's, so both agree with it. In stretches of 30 ps the step's share reads 0.07, −0.07, 0.31, 0.42, −0.02, 0.52, 0.75, 1.06: a smaller step in the same noise.

### What it shows

The heat of the squeeze leaves through the long walls, and the gas behind the push stays within 60 K of where it began. That is the condition of Newton's sound. The speed of the push, read from eight seeds, lies between the two theories and cannot yet choose between them: the smaller step leaves the arrival less certain, ± 44 m/s against ± 17 m/s in the adiabatic channels. The energy books choose: four fifths of the work left as heat, which an adiabatic sound would keep. In air Kirchhoff's theory has the speed fall toward Newton's √(P/ρ) as a tube narrows toward the depth √(2D/ω) that heat diffuses in a period of the sound: with air's thermal diffusivity D = 1.9 × 10⁻⁵ m²/s, some 0.25 mm at 100 Hz.

### Try

[Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE) is the same push with walls that keep the heat in. [Sound where molecules never meet](preset:SOUND_WITHOUT_MEETINGS) removes the meetings.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
for seed in range(1, 9):
    name = f"Tube {seed}"
    scene.add_gas(
        name, 264, Vector(length, width), decimal("273.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
        low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
    )
    for wall in ("bottom wall", "top wall"):
        scene.set_gas_wall(name, wall, "thermal", decimal("273.15", KELVIN))
    push = decimal("100", METRE_PER_SECOND)
    scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
scene.stop_at_time(decimal("0.24e-9", SECOND))
```

### Sources

G. Kirchhoff, 'Ueber den Einfluss der Wärmeleitung in einem Gase auf die Schallbewegung', Annalen der Physik 210, 177 (1868). Lord Rayleigh, The Theory of Sound, vol. II (1896), sections 347 to 350.
