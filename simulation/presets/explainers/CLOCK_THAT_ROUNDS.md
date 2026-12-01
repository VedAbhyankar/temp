### The question

The Patriot battery at Dhahran held a tenth of a second in a register of 23 binary places and cut the rest off toward zero (A0.44): after 100 hours its clock stood 0.343 s behind and its range gate 575.5 m from a Scud. A register could round to the nearest place instead. How far, and in which direction, would its clock be wrong?

### The calculator's answer

0.1 s in 23 binary places is 0.1 x 2^23 = 838860.8 ticks of 2^-23 s. A cut keeps 838860, the clock behind by 0.8 x 2^-23 = 9.5367e-08 s a tick. Rounding to the nearest keeps 838861, the clock ahead by 0.2 x 2^-23 = 2.3842e-08 s a tick, one fourth of the cut's and of the other sign. After 1 h (36 000 ticks) the cut lags 0.00343323 s and the rounding leads by 0.000858307 s; after 100 h, 0.343323 s and 0.0858307 s. At a Scud's 1676.4 m/s the gate stands 575.546 m behind with the cut and 143.887 m ahead with the rounding.

### In the scene

The scene of PATRIOT_CLOCK (a Scud and a range gate on one axis, stepped hourly in 360 s, a register of tick 0.1 s with 23 places, stop at 100 h) bent before the run to A0.44 "nearest". `scene.register_lag()` reads the register's time against the clock's; the gate's speed is the Scud's times the register's tick over 0.1 s. A range that spans a half tick of the register has two roundings and is refused, as a cut's range that spans a tick is.

### Look

At t = 1 h the lag is -0.000858307 s (the clock ahead) and the gate is 1.438866 m ahead of the Scud; the cut's is 0.00343322754 s behind and 5.755463 m.

At t = 20 h the lag is -0.0171661 s, the gate 28.7773 m ahead; the cut's 0.0686646 s and 115.109 m behind.

At t = 100 h the lag is -0.0858307 s and the gate 143.887 m ahead, the lag times the Scud's 1676.4 m/s (0.0858307 × 1676.4 = 143.887 m). The readings print both bodies at 6.03504 × 10⁸ m, to six figures, which cannot show a 143.9 m gap: the run does not show this figure. The cut's 0.343323 s and 575.546 m behind. The ratio of every nearest lag to the cut's is 4.000, with a minus sign.

### What it shows

The drift is the register's fractional part: a tenth of a second is 0.8 of a tick above a whole tick, and a cut drops that 0.8 where a rounding adds 0.2. The size of the loss is a choice of rule and of places, and the Patriot's 575.5 m was neither a law nor an accident but the cut of 0.8 of a tick, made 3.6 million times. A rounding register is not exempt: 143.9 m is still a missed intercept. Only a register with no least count has no lag (CLOCK_WITHOUT_A_LEAST_COUNT).

### Try

Set A0.44 to "chop" (ours): the lag is 0.343323 s at 100 h, and the gate behind. Set the places to 24: a cut's fraction is 0.6 of a tick, 0.6 x 2^-24 s a tick; a rounding's is 0.4 of the other sign, and the ratio is 1.5, not 4. Set the register to "exact": see the next world.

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
