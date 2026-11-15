# A box of 87Rb through its condensation

### The question

A dilute gas of 87Rb atoms at 1 × 10²⁰ atoms per cubic metre: at what temperature does it begin to condense, and what share of
its atoms sits in the ground state at each temperature below that?

### The calculator's answer

The mass of an 87Rb atom is 86.909180529 u. The AME 2020 row for Z = 37, A = 87 gives its mass excess as −84597.802 ± 0.006 keV, one
standard deviation as printed; the range carried is three of them, and the atomic mass unit's own range is added. The critical
temperature is T_c = (2πħ²/m k)(n/ζ(3/2))^(2/3). With ζ(3/2) = 2.6123753487, its range from the partial sum and the integral-test
tail being 2.6123753328 to 2.6123753645, the calculator gives T_c = 398.33 nK, with range
398.330689 to 398.330694 nK.

The density is a model value chosen for this preset; no measurement gives it.

### In the scene

The scene holds one body, a cloud of 87Rb at rest, so the sandbox has something to show. The condensate fraction is a closed form
with no motion in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Rb-87 gas in a box, at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

Below T_c the excited states hold (T/T_c)^(3/2) of the atoms, and the rest sit in the ground state. The table reads the fraction at four
temperatures; each range is the critical temperature's.

| T / T_c | N_0 / N | range |
| --- | --- | --- |
| 0.25 | 0.8750000000 | 0.8749999990 to 0.8750000010 |
| 0.5 | 0.6464466094 | 0.6464466066 to 0.6464466122 |
| 0.75 | 0.3504809472 | 0.3504809421 to 0.3504809522 |
| 0.9 | 0.1461850318 | 0.1461850251 to 0.1461850384 |

At T_c and above the condensate is zero. At T_c the phase-space density n λ_T³ equals ζ(3/2) = 2.612375: the excited states
hold every atom only up to that density (A14d.3), and the trigger of this tier is that density.

### Try

The critical temperature grows as the density to the two-thirds power. At 8 × 10²⁰ m⁻³ it is four times as large: 1593.32 nK.

### Build it yourself

`critical_temperature_box(n, m)` and `condensate_fraction_box(t, t_c)` are in `physics/quantum/statistics/condensation.py`; the mass is
`rb87_atomic_mass()` in `simulation/presets/tier14d_statistics.py`. A14d.3 holds on the lines of the two fraction functions.

### Sources

- Einstein (1924, 1925), Sitzungsberichte der Preussischen Akademie der Wissenschaften; Bose (1924), Z. Phys. 26, 178.
- Anderson, Ensher, Matthews, Wieman and Cornell (1995), Science 269, 198 (doi:10.1126/science.269.5221.198). Its figures are to read,
  so this preset quotes none of them.
- Wang et al. (2021), The AME 2020 atomic mass evaluation (II), Chinese Physics C 45, 030003 (doi:10.1088/1674-1137/abddaf); the table
  saved in `simulation/datasets/files`.
- Pathria and Beale, Statistical Mechanics, 3rd ed., section 7.2.
