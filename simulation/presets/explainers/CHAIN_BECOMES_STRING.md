### The question

A chain of masses on springs is a string once the masses are close together. How close, and how far does the chain's lowest normal-mode frequency fall short of the string's? Four chains of 4, 8, 16 and 32 masses, each one metre long in all with 1 kg of mass and a tension of 100 N, each started in its lowest three normal modes.

### The calculator's answer

A free chain of N masses m = M/N at the midpoints of N cells of length a = L/N, joined by springs of stiffness K = T/a, has normal modes w_n = 2 sqrt(K/m) sin(k_n a / 2) with k_n = n pi / L. The string of the same length, mass per length mu = m/a and tension T, has w = c k_n with c = sqrt(T/mu) = a sqrt(K/m), which is 10 m/s for every N here, so the string's frequencies are 10 n pi rad/s: 31.4159, 62.8319 and 94.2478 rad/s.

The chain's relative gap to the string is 1 - sin(x)/x with x = k_n a / 2. It equals (k_n a)^2/24 - (k_n a)^4/1920 + (k_n a)^6/322560 - ..., so the leading term is (k a)^2/24 and its first omitted term (k a)^4/1920 is the model error (A9.32). The criterion is k a, the spacing against the wavelength.

Velocity Verlet, the integrator, does not reproduce the chain's frequency exactly: it raises it by w (w dt)^2/24, which lowers the gap by (w dt)^2/24. That shift is carried beside the gap as well.

### In the scene

Seen from above, stepped every 0.46875 ms with velocity Verlet, so omega_max dt = 0.3 for the N = 32 chain. Twelve chains, each a row of free masses at its own height, with its mass 1 watched at its rest place. Each mode starts from its closed-form shape with an amplitude of one per cent of the spacing and no velocity, so it is one pure mode. The scene stops at 0.27 s, and the run is saved: the sandbox plays it from its file.

### Look

At t = 0.27 s, the run has recorded 29 frames every 20 steps (9.375 ms apart). A pure mode sampled at a uniform spacing obeys u(m+1) + u(m-1) = 2 cos(w D) u(m) exactly, so the frequency is read from the frames of each mass 1 by least squares, with no period counted by hand. Each reading carries a bound from the radius the run gives each frame, the sum of the frame radii weighted by how the frequency moves with each frame. For N = 4, 8, 16 and 32 the reading is taken with all frames within 0.27 s, which spans from 1.3 to 4 periods of the modes.

The frequencies read from the run agree with velocity Verlet's exact frequency for the discrete chain to about 1e-11 of themselves, for all twelve modes.

The gaps read from the run, each with its bound, against the leading term (k a)^2/24:

| N | mode | k a | gap from the run | bound | (k a)^2/24 | (k a)^4/1920 | Verlet (w dt)^2/24 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 1 | 0.7854 | 0.0254963 | 0.0000157 | 0.0257021 | 0.000198 | 0.0000086 |
| 4 | 2 | 1.5708 | 0.0996573 | 0.0000770 | 0.1028084 | 0.003171 | 0.0000293 |
| 4 | 3 | 2.3562 | 0.2157475 | 0.0000738 | 0.2313189 | 0.016053 | 0.0000500 |
| 8 | 1 | 0.3927 | 0.0064043 | 0.0000219 | 0.0064255 | 0.0000124 | 0.0000089 |
| 8 | 2 | 0.7854 | 0.0254712 | 0.0000629 | 0.0257021 | 0.000198 | 0.0000343 |
| 8 | 3 | 1.1781 | 0.0567664 | 0.0001634 | 0.0578297 | 0.001003 | 0.0000723 |
| 16 | 1 | 0.1963 | 0.0015966 | 0.0000263 | 0.0016064 | 0.00000077 | 0.0000090 |
| 16 | 2 | 0.3927 | 0.0063777 | 0.0000831 | 0.0064255 | 0.0000124 | 0.0000357 |
| 16 | 3 | 0.5890 | 0.0143170 | 0.0001468 | 0.0144574 | 0.0000627 | 0.0000790 |
| 32 | 1 | 0.0982 | 0.0003925 | 0.0000274 | 0.0004016 | 0.000000048 | 0.0000090 |
| 32 | 2 | 0.1963 | 0.0015696 | 0.0000954 | 0.0016064 | 0.00000077 | 0.0000360 |
| 32 | 3 | 0.2945 | 0.0035300 | 0.0001899 | 0.0036144 | 0.0000039 | 0.0000807 |

The gap from the run equals (k a)^2/24 minus the first omitted term minus the Verlet shift, to within the bound and the third term: for N = 4 and n = 3 the third term is 5.3e-4, and the difference between the run and the three-term sum is also 5.3e-4.

### What it shows

A chain's modes fall below the string's by a fraction that grows as the square of the criterion k a. The lowest mode of the 32-mass chain is 0.04 per cent short of the string and the third mode of the 4-mass chain is 22 per cent short. Where the run's bound is smaller than the term, the run resolves that term: the leading term is resolved at every N, to 0.03 to 7 per cent of itself. The first omitted term is resolved at N = 4 and at N = 8 for n = 2 and 3, and lies inside the bound for the other rows. Velocity Verlet's shift is 9e-6 for the lowest mode and 8e-5 for the third at the step used, and is carried in the table beside the gap.

Beyond k a = pi the wave is shorter than two cells: the chain cannot tell it from a longer wave, the same motion at 2 pi / a less its k, so no long wave is left to set beside the string, and A9.32 refuses it.

### Try

Make the tension 400 N and the step 0.234375 ms before running: each chain's frequencies double, while its criteria and its gaps stay the same. The sandbox runs the scene live with the new settings, and the saved run is not used for them.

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

MIT 8.03 Fall 2004 (Lewin), Lectures 1 to 7: the chain of masses, its normal modes and waves on a string. L. Brillouin, Wave Propagation in Periodic Structures (McGraw-Hill, 1946), chapter 1: the dispersion relation of a chain and its expansion for long waves. The (k a)^2/24 gap and its next terms are derived in docs/notes/tier_notes/tier9.md (A9.32), from sin(x)/x = 1 - x^2/6 + x^4/120 - x^6/5040 + ...
