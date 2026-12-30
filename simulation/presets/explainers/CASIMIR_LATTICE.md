### The question

A chain of N masses and springs, fixed at both ends, has normal modes ω_n = 2 (c/a) sin(nπ / (2(N + 1))) (Tier 9). Classically its lowest energy is zero. Quantized, each mode is an oscillator with levels (j + ½) ħω_n, so its ground state holds ½ħω_n, and the vacuum holds E0 = Σ ½ħω_n. Part of that sum depends only on the length L of the box: the Casimir energy. Does it approach −πħc / (24 L) as the lattice grows? And how hard do two plates one micrometre apart pull on each other, in 3D?

### The calculator's answer

Write M = N + 1 and L = M a, with a = 1 nm. The exact vacuum energy is E0 = (ħc/a) Σ sin(nπ / (2M)). Euler–Maclaurin splits it into a bulk term, 2ħcL / (πa²), a surface term, −ħc / (2a), and the Casimir term, −πħc / (24L), followed by terms of relative size π² / (240 M²). The first two are subtracted in closed form, so the Casimir energy is the sum less them.

The mode sums are interval sums, their radii given below the table; the continuum column, the deviations' predicted column and the plates' figures further on are closed forms in binary64, estimates whose rounding is far below the last digit shown.

| N | L | from the modes | −πħc / (24L) | deviation | predicted π² / (240 M²) |
| --- | --- | --- | --- | --- | --- |
| 200 | 201 nm | −2.058921931 × 10⁻²⁰ J | −2.058919835 × 10⁻²⁰ J | 1.01784 × 10⁻⁶ | 1.01788 × 10⁻⁶ |
| 400 | 401 nm | −1.032027413 × 10⁻²⁰ J | −1.032027149 × 10⁻²⁰ J | 2.55359 × 10⁻⁷ | 2.55741 × 10⁻⁷ |
| 800 | 801 nm | −5.166578203 × 10⁻²¹ J | −5.166577864 × 10⁻²¹ J | 6.56694 × 10⁻⁸ | 6.40949 × 10⁻⁸ |

The deviation falls by about four each time N doubles, as π² / (240 M²) says. Its interval radius is 1.1 × 10⁻⁹ at N = 200, 7.1 × 10⁻⁹ at 400 and 4.5 × 10⁻⁸ at 800: at 800 the radius is as large as the deviation, so the figure there is consistent with the prediction but does not resolve it.

Between two plates in three dimensions, for the electromagnetic field, E/A = −π² ħc / (720 d³) and the pressure F/A = −π² ħc / (240 d⁴). At d = 1 μm: E/A = −4.33375 × 10⁻¹⁰ J/m², and F/A = −1.30013 × 10⁻³ Pa, an attraction of 1.30 mPa, about 1.3 × 10⁻⁸ of an atmosphere.

### In the scene

Six sites of Tier 9's chain, fixed at both ends, span 3 m on the screen. The springs are scaled so that √(k/m) = 10 per second. The field's own c / a is 3 × 10¹⁷ per second at a = 1 nm, and would need a step of 10⁻¹⁸ s. The mode shapes and the ratios of the frequencies are the same at any scale; the energies in the table are the field's, from the closed forms (A17a.1). The step is 1 ms, and the scene stops at 2 ms.

At t = 0.002 s, the scene stops.

### Look

The energy from the modes and the continuum value −πħc / (24L) agree to six or seven digits and then part; the deviation column is where they part, and it sits on the predicted π² / (240 M²) column. The deviation is a pure number, so it does not change if the spacing a is changed.

### What it shows

The Casimir energy depends on the box's length alone, and it is negative: the two ends of the box are drawn together. The plates' pressure is the same effect in three dimensions, with a power of d one higher. The 1+1 result is the analogue of the 3D one; both come from the same mode sum, and their numbers are different.

### Try

Change `LATTICE_SPACING` in `simulation/casimir_readings.py` to 1 μm. The energies scale with 1 / a, and the deviations stay where they are. Then set `PLATE_SEPARATION` to 100 nm: the pressure rises by 10⁴, to 13 Pa.

### Build it yourself

```python
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_oscillation import STIFFNESS

scene.set_axes(2)
scene.set_step_size(decimal("1e-3", SECOND))
scene.set_integrator("velocity verlet")
start = Vector2(decimal("0", METRE), decimal("0", METRE))
end = Vector2(decimal("3", METRE), decimal("0", METRE))
scene.add_chain("Lattice field", 6, start, end, decimal("1", KILOGRAM),
                decimal("100", STIFFNESS), ends="fixed")
scene.stop_at_time(decimal("2e-3", SECOND))
```
