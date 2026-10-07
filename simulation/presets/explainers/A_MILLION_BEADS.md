### The question

A metre of mild steel carries sound at 5200 m/s, and struck at one end it rings at c/(2L) = 2600 Hz, the lowest note of a bar free at both ends. The engine builds a bar as beads on springs. How many beads does it take before the beads ring at the bar's note, and could the engine run a chain of a million?

### The calculator's answer

N beads of mass m, a apart, joined by springs of stiffness k, with both ends free, have the normal modes (Tier 9's notes, "Waves, from Newton's second law")

ω_n = 2 √(k/m) sin(nπ/(2N)), n = 0, 1, ..., N − 1.

A bar of length L = N a whose sound speed is c = a √(k/m) has the modes ω_n = nπc/L. The lowest of the chain is then

f₁(N) = (N c/(π L)) sin(π/(2N)),

and since sin x ≥ x − x³/6, it falls short of c/(2L) by at most (π/(2N))²/6 of itself. With c = 5200 m/s and L = 1 m:

| N | f₁ | short of 2600 Hz by |
|---|---|---|
| 6 | 2570.401417 Hz | 1.14% |
| 24 | 2598.144135 Hz | 7.14 × 10⁻⁴ |
| 10⁶ | 2599.999999998931 ± 1.0 × 10⁻¹² Hz | 4.11 × 10⁻¹³ |

The million-bead line is computed by the same closed form with Tier 1's sine and its range; the shortfall 4.11 × 10⁻¹³ is 1850 times the rounding of a double, so a calculator of ranges still tells it from the bar's note.

Running the million is another matter. Velocity Verlet needs ω_max dt < 2, and ω_max = 2 √(k/m) = 2c/a (A9.7), so dt < a/c = 1.9 × 10⁻¹⁰ s for beads 1 µm apart. One ring of 1/2600 s is then at least 2 × 10⁶ steps. This scene's steps cost 4.0 ms a bead (a 100-bead chain takes 0.40 s a step here, each spring's force a dozen operations on ranges). A million beads through one ring: 2 × 10⁶ × 10⁶ × 4.0 ms = 8 × 10⁹ s, 254 years at the stable limit, and 1,270 years at this preset's step of 0.2 a/c. The normal modes give the same answer in a line.

A real bar is a chain too. Iron's cubic cell is 2.87 Å on a side (Kittel), so a metre holds about 3.5 × 10⁹ cells in a row, and its lowest note falls short of the continuum's by (π/(2 × 3.5 × 10⁹))²/6 = 3.4 × 10⁻²⁰. The continuum, a field with a wave equation, is the calculator for a chain too fine to step.

### In the scene

A flat scene stepped by velocity Verlet at dt = 0.2 a/c for the finer chain, 1.6026 µs, so that ω_max dt = 0.4 for it and 0.1 for the coarser. Two chains model the same 1 m, 1 kg bar: "6 beads", of 1/6 kg each, 1/6 m apart, at y = 0.1 m; "24 beads", of 1/24 kg, 1/24 m apart, at y = −0.1 m. Each spring has k = m (c/a)². The first bead of each is struck: it starts at 1 m/s. The run stops at 0.4 ms, a little over one ring.

### Look

At t = 0 s. The chains' modes, read by Scene.chain_modes: "6 beads" has 0.0833 J from the blow, of which 0.0139 J is in the zero mode, the whole bar moving at 1/6 m/s, and 0.0259 J in the lowest ring at 2570.40 Hz. "24 beads" has 0.0208 J, spread nearly evenly over its modes, 0.00173 J in the ring at 2598.14 Hz: a blow at one bead is sharp, and a sharp blow sounds every mode.

At t = 0.0002 s. The far bead of "6 beads" moves at 0.832 m/s, and that of "24 beads" at 0.651 m/s: the push has crossed. Both pushes crossed in about L/c = 192 µs; the short waves of the sharp blow lag behind, since the group speed a √(k/m) cos(qa/2) falls below c for them.

At t = 0.0004 s. Each mode holds the energy it started with, within its range: 0.0259172 ± 0.00029 J in the lowest mode of "6 beads". A linear chain's modes do not trade energy. The momentum of both chains, 0.208333 kg m/s, is kept.

### What it shows

A chain becomes its continuum fast in its lowest notes: at 24 beads the bar's note is right to 7 parts in 10,000, and the error falls as 1/N². The high notes converge last, since a wave whose length is a few beads feels their spacing. For those the engine's chain and the real bar's atoms both depart from the wave equation, and the departure, dispersion, is the subject of the next step down: phonons.

### Try

Add a chain of 96 beads: its lowest note is 2599.884 Hz, and each step costs four times the 24-bead chain's. Strike the last bead of "24 beads" as well, at −1 m/s: the blow is odd about the middle, and the even modes, the zero mode among them, stay silent. Make the ends fixed: the lowest note becomes (N c/(π L)) sin(π/(2(N + 1))), with N + 1 springs.

### Build it yourself

```python
scene.set_axes(2)
scene.set_integrator("velocity verlet")
speed, bar = decimal("5200", METRE_PER_SECOND), decimal("1", METRE)
scene.set_step_size(bar * (1.0 / 24) / speed * 0.2)
for count, height in ((6, "0.1"), (24, "-0.1")):
    spacing = bar * (1.0 / count)
    bead = decimal("1", KILOGRAM) * (1.0 / count)
    ids = scene.add_chain(
        f"{count} beads",
        count,
        Vector2(0.0 * METRE, decimal(height, METRE)),
        Vector2(spacing * float(count - 1), decimal(height, METRE)),
        bead,
        bead * (speed / spacing) * (speed / spacing),
        ends="free",
    )
    scene.set_velocity(ids[0], Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
scene.stop_at_time(decimal("0.0004", SECOND))
```

### Sources

Mild steel's bar speed, 5200 m/s: D. R. Lide (ed.), CRC Handbook of Chemistry and Physics, "Speed of sound in various media", row "Steel, mild", V_ext; its printed precision gives 2600 ± 25 Hz for the bar's note. Iron's cell: C. Kittel, Introduction to Solid State Physics, 8th edition (Wiley, 2005), chapter 1, Table 3, 2.87 Å. L. Brillouin, Wave Propagation in Periodic Structures (McGraw-Hill, 1946), chapter 1: the chain of masses and its dispersion. MIT 8.03 (Walter Lewin, Fall 2004): coupled oscillators and normal modes.
