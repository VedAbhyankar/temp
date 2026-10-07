### The question

In July 1887 Albert Michelson and Edward Morley floated an interferometer on mercury in Cleveland. Light split into two arms at right angles, ran out and back, and met again in fringes. Mirrors folded each arm into a path of about 11 m, "or 2 × 10⁷ wave-lengths of yellow light". The ether theory of their day held that light runs at c through a medium at rest, and that the Earth carries the apparatus through it at its orbital speed, v/V = 10⁻⁴. Turned through a right angle, how far should the fringes move?

### The calculator's answer

In the frame where light runs at c both ways, an arm of length D across the motion returns its flash after 2D/√(c² − v²) = γ 2D/c: the flash runs along the diagonal while the mirror moves on. An arm of length D along the motion takes D/(c − v) out and D/(c + v) back, 2Dγ²/c in all. The two differ by c ΔT = 2D(γ² − γ) ≈ D β² of path. Turning the instrument through 90° swaps the arms, so the fringes move by twice that, in wavelengths:

shift = 2 c ΔT / λ = 4 (D/λ)(γ² − γ) ≈ 2 (D/λ) β² = 2 × 2 × 10⁷ × 10⁻⁸ = 0.40 fringe.

That is Michelson and Morley's own number: "the displacement to be expected was 0.4 fringe". If the arm along the motion is shorter by the factor γ in this frame, its round trip is (2D/γ)γ²/c = γ 2D/c, equal to the arm across, and the shift is zero. FitzGerald (1889) and Lorentz (1892) proposed that contraction to save the ether; Einstein (1905) derived it from the transformation between frames, with no ether at all (A13.4).

### In the scene

A relativistic scene in a plane, stepped every 1 ns, run for 250 ns. The scene's frame is the one where light runs at c both ways, the ether's frame of 1887. Three light clocks move along x at 10⁻⁴ c = 29 979.2 m/s, each a pair of mirrors with a flash between them (A13.28). The arm across has its mirrors 11 m apart along y. One arm along has its mirrors 11 m/γ apart along x, a rest length of 11 m. The other arm along has its mirrors 11 m apart along x in this frame: the rigid arm the ether theory assumed.

### Look

At t = 0. The Relativity readings give each clock's tick. The arm across ticks every 73.384101 ns: out 36.692051 ns and back 36.692051 ns. The contracted arm along ticks every 73.384101 ns too, out 36.695720 ns, chasing the receding mirror, and back 36.688381 ns, meeting the approaching one. The rigid arm along ticks every 73.384102 ns, 0.366920 fs later than the arm across.

At t = 250 ns. Each clock has made three round trips. Each mirror has moved 7.49 mm.

The Evidence panel converts the ticks to fringes, 2 c ΔT/λ with λ = 11 m / (2 × 10⁷). The rigid arm gives 0.40000 fringe; Michelson and Morley's bound is "certainly less than the twentieth part of this", 0.02, and "probably less than the fortieth part", 0.01. The rigid arm is excluded at 20 and 40 times the bound. The contracted arm gives zero within its range of ±1.3 × 10⁻⁷ fringe: allowed by both bounds.

### What it shows

The two arms along differ by 55 nm at rest: the rigid arm's clock reads a rest length of 11.000000055 m, L0 = γ × 11 m. That is one tenth of a wavelength, out and back a fifth, and swapped by the turn, 0.4 of a fringe. A null result means the two arms of equal rest length return light together in every frame, which is what Lorentz's transformation says. The ether theory of 1887 kept Galileo's transformation and rigid lengths; the null result removed it, and Einstein replaced the whole picture with two postulates, one of them that c is the same in every frame (A13.1).

### Try

In the build below, set the wind to 10⁻³ c: the rigid arm's shift grows a hundredfold, to 40 fringes, and the contracted arm stays at zero. Load [Galileo's universe](preset:GALILEOS_UNIVERSE), where Newton's mechanics is kept at every speed.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-9", SECOND))
scene.set_relativity(True)
wind = Vector2(ETHER_WIND * C, 0.0 * METRE_PER_SECOND)
gamma = lorentz.gamma_of_speed(ETHER_WIND * C)
scene.add_light_clock("Arm across", Vector2(ZERO, ZERO), Vector2(ZERO, ARM), wind)
scene.add_light_clock("Arm along, contracted", Vector2(ZERO, decimal("15", METRE)),
                      Vector2(ARM / gamma, ZERO), wind)
scene.add_light_clock("Arm along, rigid", Vector2(ZERO, decimal("20", METRE)),
                      Vector2(ARM, ZERO), wind)
scene.stop_at_time(decimal("250e-9", SECOND))
```

### Sources

A. A. Michelson and E. W. Morley, "On the relative motion of the Earth and the luminiferous ether", Am. J. Sci. (3rd series) 34, 333 (1887); A. Einstein, "Zur Elektrodynamik bewegter Körper", Annalen der Physik 17, 891 (1905); MIT 8.20, the Michelson–Morley experiment.
