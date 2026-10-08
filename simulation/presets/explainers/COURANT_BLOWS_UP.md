**The question.** In 1928 Richard Courant, Kurt Friedrichs and Hans Lewy proved that a difference scheme for a wave converges only when its step in time is short enough that the scheme's own reach, one cell a step, covers the distance the wave goes in a step. On Yee's grid the condition reads S = c dt / ds at most 1/√d on d axes (A11.36), and our universe's engine refuses a longer step. What happens on a grid that takes one?

**The calculator's answer.** On a line Yee's scheme gives each wave of wavenumber k a frequency ω from

sin(ω dt / 2) = S sin(k ds / 2).

For S at most 1 the right side is at most 1, every ω is real, and every wave keeps its height. For S = 1.1 the shortest wave the grid holds, two cells long (k ds = π), asks sin(ω dt / 2) = 1.1, which no real ω meets. Its ω dt / 2 = π/2 + i arccosh 1.1, and each step multiplies the wave by

g = (S + √(S² − 1))² = (1.1 + 0.458258)² = **2.42817**.

No one paints such a wave. The rounding of each step seeds it, near 10⁻¹⁶ of the field, and it grows by 2.43 a step: after n steps it has grown by 2.43ⁿ, 10¹⁶ times in 41 steps. Under the limit, at S = 0.99, the same pulse splits into two halves of 0.5 V/m running at c.

**In the scene.** The universe bends A11.36 to "allowed" (`scene.bend("A11.36", "allowed")`), so a grid may be stepped past the limit and every reading says so. Two lines of 200 cells of 1 cm, periodic, carry the same pulse of E, 1 V/m high and 4 cm wide at 1 m, released from rest: one at S = 1.1, dt = 36.692 ps, and one at S = 0.99, dt = 33.023 ps. A probe on each stands at 1.5 m. The scene's step is 10 ps, shorter than either grid's, and the scene stops at 3 ns.

**Look.**

*t = 1.50 ns.* The probe on the S = 0.99 line reads E_y = 0.268 V/m at step 45, the right-hand half passing on its way to its peak of 0.5 V/m. The S = 1.1 line's probe reads 0.239 V/m at step 40: the half arrives there too, its largest value still 0.49993 V/m. So far the two grids look alike.

*t = 1.84 ns, step 50 at S = 1.1.* The largest value on the S = 1.1 line has jumped to 454 V/m, and a step multiplies it by 2.407. The two-cell wave has grown out of the rounding: a sawtooth that flips sign from cell to cell.

*t = 2.24 ns.* The S = 1.1 probe reads −7.18 V/m; the S = 0.99 probe reads 4 × 10⁻⁵ V/m, the pulse gone past.

*t = 2.97 ns.* The S = 1.1 line's largest value is 1.33 × 10¹⁴ V/m at step 80, multiplied by 2.4144 in the last step; its probe reads −1.69 × 10⁹ V/m. Its rounding radius is infinite: no energy bounds the rounding past the limit (A11.39). The S = 0.99 line's largest value is 0.49988 V/m, its probe reads 7 × 10⁻¹⁷ V/m, and its rounding radius is 6.4 × 10⁻¹⁰ V/m.

*t = 3 ns.* The scene stops: 81 steps at S = 1.1 with largest value 3.22 × 10¹⁴ V/m, 90 steps at S = 0.99.

**What it shows.** The ratio of one step's largest value to the last climbs toward 2.42817 (2.4067 at step 50, 2.4146 at step 81), the growth of the two-cell wave; the waves next to it in wavenumber grow a little slower and share the field for a while. The bend changes the numerical method and leaves nature untouched: the Courant condition is a property of the grid, and the engine in our universe refuses the step (A11.36) because the blow-up shown here would swamp every reading.

**Try.** Set the bend back to "refused" and add the S = 1.1 line: the engine refuses it, naming A11.36. Try S = 1.01: g = 1.327 a step, and the seed of 10⁻¹⁶ takes about 130 steps to reach the pulse's height. On a plane the limit is 1/√2 ≈ 0.7071; S = 0.75 there gives r = S √2 = 1.0607 and g = 2.00 along the diagonal.

**Build it yourself.**

```python
scene.bend("A11.36", "allowed")
scene.set_step_size(decimal("0.00000000001", SECOND))
for name, courant in (("S = 1.1", 1.1), ("S = 0.99", 0.99)):
    scene.add_field_grid(name, cells=(200,), cell=decimal("0.01", METRE), courant=courant)
    scene.paint_field(name, "E", 1, (1.0,), 0.04, decimal("1", VOLT_PER_METRE))
    scene.release_field(name)
    scene.add_probe(f"1.5 m at {name}", name, (1.5,))
scene.add_object("Probe charge", x=decimal("1.5", METRE), v=decimal("0", METRE_PER_SECOND),
                 a=decimal("0", METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("0.000000003", SECOND))
```

**Sources.** R. Courant, K. Friedrichs and H. Lewy, "Über die partiellen Differenzengleichungen der mathematischen Physik", *Mathematische Annalen* 100, 32–74 (1928); K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966); A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), chapter 4.
