### The question

The Patriot battery at Dhahran held a tenth of a second in a register of 23 binary places and cut the rest off (A0.44): after 100 hours its clock stood 0.343 s behind, and its range gate looked 575.5 m away from the Scud. A register could round to the nearest place instead. How far, and in which direction, would its clock be wrong?

### The calculator's answer

A register of 23 binary places counts in units of 2⁻²³. A tenth of a second in those units is 0.1 × 2²³ = 838 860.8: no whole number. The register must drop the 0.8 or round it up.

- A cut keeps 838 860 units. Each tick is short by 0.8 × 2⁻²³ s = 9.54 × 10⁻⁸ s, and the clock falls behind.
- Rounding to the nearest keeps 838 861. Each tick is long by 0.2 × 2⁻²³ s = 2.38 × 10⁻⁸ s, and the clock runs ahead.

The error per tick is a quarter of the cut's, of the other sign. A clock that ticks ten times a second makes 3.6 × 10⁶ ticks in 100 h, so the rounding clock gains 3.6 × 10⁶ × 2.38 × 10⁻⁸ s = 0.0858 s. A Scud flies at 1676.4 m/s; in 0.0858 s it covers 1676.4 × 0.0858 = 143.9 m, so the gate looks 143.9 m ahead of the Scud where the cut put it 575.5 m behind.

### In the scene

The PATRIOT_CLOCK scene, with the register bent to round to the nearest place (A0.44 "nearest"). A Scud and the range gate fly side by side on one axis; the gate's speed is the Scud's scaled by the register's tick over the true 0.1 s. The clock steps an hour at a time in steps of 360 s and stops at 100 h.

### Look

At t = 1 h, the clock is 0.86 ms ahead and the gate 1.44 m ahead of the Scud. The cutting register of PATRIOT_CLOCK is 3.43 ms behind at this hour, its gate 5.76 m behind.

At t = 20 h, the clock is 17.2 ms ahead and the gate 28.8 m ahead; the cut's clock is 68.7 ms behind, its gate 115.1 m behind.

At t = 100 h, the clock is 85.8 ms ahead and the gate 143.9 m ahead; the cut's, 343.3 ms and 575.5 m behind. At every hour the rounding clock's error is minus a quarter of the cut's. The position readings print both bodies at 6.03504 × 10⁸ m to six figures, which hide the 143.9 m between them; the register's lag reading shows it.

### What it shows

The drift comes from the fraction the register cannot hold: a tenth of a second is 0.8 of a unit above a whole number of units. A cut drops the 0.8, a rounding adds 0.2, and either error, made ten times a second for 100 hours, grows into a fraction of a second. The size of the loss is a choice of rule and of places. Rounding cuts it by four, and 143.9 m is still a missed intercept.

### Try

Set A0.44 back to "chop", our universe's: the clock falls 0.343 s behind at 100 h, the PATRIOT_CLOCK figure. Set the places to 24: 0.1 × 2²⁴ = 1 677 721.6, so a cut drops 0.6 of a unit and a rounding adds 0.4, and the ratio of the two errors is 1.5. Set the register to "exact" and the drift vanishes (CLOCK_WITHOUT_A_LEAST_COUNT).

### Where the model stops

This register is an alternate universe (A0.44 bent); the Patriot's real register cut toward zero, and the measured lag belongs to PATRIOT_CLOCK.

### Build it yourself

```python
from simulation.presets.tier0_history import scud_speed

scene.bend("A0.44", "nearest")
scene.set_step_size(decimal("360", SECOND))
scene.set_clock_register(decimal("0.1", SECOND), 23)
speed = scud_speed()
scene.add_object("Scud", x=0.0 * METRE, v=speed, a=0.0 * METRE_PER_SECOND_SQUARED)
held = scene.clock_register()[1] / decimal("0.1", SECOND)
scene.add_object(
    "Range gate", x=0.0 * METRE, v=speed * held, a=0.0 * METRE_PER_SECOND_SQUARED
)
scene.stop_at_time(decimal("100", DIMENSIONLESS) * decimal("3600", SECOND))
```

### Sources

United States General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, GAO/IMTEC-92-26 (1992), the lag table and the Scud's speed; rounding to nearest, IEEE 754-2019 section 4.3.1; this bend, `docs/notes/tier_notes/tier0.md`, entry 39.
