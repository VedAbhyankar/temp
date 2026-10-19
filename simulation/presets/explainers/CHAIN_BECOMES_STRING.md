### The question

A chain of masses on springs is a string once the masses are close together. How close, and how far does the chain's lowest normal-mode frequency fall short of the string's? Four chains of 4, 8, 16 and 32 masses, each one metre long in all with 1 kg of mass and a tension of 100 N, each started in its lowest three normal modes.

### The calculator's answer

A free chain of N masses m = M/N at the midpoints of N cells of length a = L/N, joined by springs of stiffness K = T/a, has normal modes w_n = 2 sqrt(K/m) sin(k_n a / 2) with k_n = n pi / L. The string of the same length, mass per length mu = m/a and tension T, has w = c k_n with c = sqrt(T/mu) = a sqrt(K/m). The chain's relative gap to the string is 1 - sin(x)/x with x = k_n a / 2, which is (k_n a)^2/24 to its leading order, with the first omitted term (k_n a)^4/1920 carried as the model error (A9.29). The criterion is k_n a, the spacing against the wavelength.

For N = 4 the criteria are 0.785, 1.571 and 2.356 for n = 1, 2 and 3, and the leading gaps are 0.02570, 0.10281 and 0.23132, with the first omitted terms 0.000198, 0.003171 and 0.016053. For N = 32 the criteria are 0.0982, 0.196 and 0.295, and the gaps are 0.00040, 0.00161 and 0.00361, with omitted terms below 1e-6 for the first two modes.

### In the scene

Seen from above, stepped every 0.46875 ms with velocity Verlet, so omega_max dt = 0.3 for the N = 32 chain. Twelve chains, each a row of free masses at its own height, with the mass 1 of each chain as its watch: a position watch at its rest place, whose crossings give the period. Each mode starts from its closed-form shape with an amplitude of one per cent of the spacing. The scene stops at 0.27 s.

### Look

At t = 0.27 s, the mass 1 of each chain has crossed its rest place at the times the watch recorded. The period of each mode is the time from the first crossing to the third, and its angular frequency 2 pi over that. Read from the run, the N = 4 chain's modes are 30.603, 56.558 and 74.056 rad/s, against the string's 31.416, 62.832 and 94.248 rad/s. The N = 32 modes are 31.391, 62.636 and 93.735 rad/s.

The run's gap for each chain is 1 - omega_run / (c k_n): 0.02588, 0.09986 and 0.21424 for N = 4; 0.00544, 0.02587 and 0.05813 for N = 8; 0.00312, 0.00775 and 0.01235 for N = 16; 0.00078, 0.00312 and 0.00544 for N = 32. Each period is read to about 0.24 ms, which is half a step, so the run's gap is good to about 0.0023 for the first modes and to 0.005 to 0.007 for the third; the N = 16 and N = 32 gaps lie inside that window.

### What it shows

A chain's modes fall below the string's by a fraction that grows as the square of the criterion k a: the lowest mode of the 32-mass chain is within 0.04 per cent of the string, and the third mode of the 4-mass chain is 0.23 of its frequency short. The run agrees with the exact chain gap 1 - sin(x)/x for every row within the run's window, and it shows the first omitted term where that term is large: for N = 4 and n = 3, (k a)^4/1920 is 0.016, 7 per cent of the leading gap. Beyond k a = pi the wave is shorter than two cells and the expansion no longer holds, so A9.29 refuses it.

Velocity Verlet's own frequency shift is (omega dt)^2/24, a relative 9e-6 for the lowest mode of the N = 32 chain and 8e-5 for its third. It is far smaller than the run's window, and it is carried beside the gap in the same column.

### Try

Make the tension 400 N and the step 0.234375 ms before running: each chain's frequencies double, while its criteria and its gaps stay the same.

### Build it yourself

```python
scene.set_axes(2)
scene.set_integrator("velocity verlet")
bar = decimal("1", METRE)  # the string's length L; the chains' masses total 1 kg
scene.set_step_size(decimal("0.00046875", SECOND))  # omega_max dt = 0.3 for N = 32 (A9.7)
tension = decimal("100", NEWTON)  # the string's tension T = K a, the same for every N
for row, (count, mode) in enumerate(
    ((4, 1), (4, 2), (4, 3), (8, 1), (8, 2), (8, 3), (16, 1), (16, 2), (16, 3),
     (32, 1), (32, 2), (32, 3))):  # fmt: skip
    spacing = bar * (1.0 / count)
    height = decimal(f"{0.1 + 0.07 * row:.2f}", METRE)
    start = spacing * 0.5  # the cells' midpoints: the chain's ends sit half a cell in
    ids = scene.add_chain(
        f"N {count} mode {mode}",
        count,
        Vector2(start, height),
        Vector2(bar - start, height),
        decimal("1", KILOGRAM) * (1.0 / count),
        tension * float(count) / bar,
        ends="free",
    )
    amplitude = spacing * 0.01
    for j, i in enumerate(ids, start=1):
        shape = math.cos(mode * math.pi * (2 * j - 1) / (2 * count))  # A9.16: the free mode
        place = start + spacing * float(j - 1) + amplitude * shape
        scene.set_position(i, Vector2(place, height))
    scene.watch_position(ids[0], start, axis=0)
scene.stop_at_time(decimal("0.27", SECOND))
```

### Sources

MIT 8.03 Fall 2004 (Lewin), Lectures 1 to 7: the chain of masses, its normal modes and waves on a string. L. Brillouin, Wave Propagation in Periodic Structures (McGraw-Hill, 1946), chapter 1: the dispersion relation of a chain and its expansion for long waves. The (k a)^2/24 gap and its next term are derived in docs/tier_notes/tier9.md (A9.29), from sin(x)/x = 1 - x^2/6 + x^4/120 - ...
