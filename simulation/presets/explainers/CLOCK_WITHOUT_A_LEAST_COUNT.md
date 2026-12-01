### The question

The Patriot's gate drifted because its register kept a tenth of a second to 23 binary places, and the places were a set count (A0.44). What if the register had no least count: a clock that holds a tenth of a second as the real number it is?

### The calculator's answer

With no cut the register's tick is 0.1 s whatever the count of ticks, so the lag n (tick - held tick) is 0 at every hour, within the range of the tick's own representation. The gate holds: its speed is the Scud's, and the gate error at 100 h is 0 ± 1e-4 m, against our universe's 575.546 m (the cut) in the run PATRIOT_CLOCK.

### In the scene

The scene of PATRIOT_CLOCK bent before the run to A0.44 "exact": the register's held tick is 0.1 s itself, with the radius of the decimal 0.1. The register still counts whole ticks (A0.46), and its places count, 23, is kept in the scene and used by no cut. In our universe no call asks for it: A0.44 says a register keeps a set count of binary places, and the bend to "exact" is refused until A0.44 is bent.

### Look

At t = 1 h the lag reads 0 s, the gate 0.000000 ± 1.4e-8 m from the Scud; in PATRIOT_CLOCK the lag is 0.00343323 s and the gate 5.7555 m behind.

At t = 20 h the lag is 0 s; the cut's 0.0686646 s and 115.109 m.

At t = 100 h the lag is 0 s and the gate error 0 ± 9.7e-5 m: the 575.546 m of PATRIOT_CLOCK, 0.343323 s of the clock, is the price of 23 binary places.

### What it shows

The lag is the whole of the Patriot's failure, and it vanishes with the least count. A real register of unbounded places is no computer; the lesson of the Patriot is that a least count is a price chosen, and the run beside PATRIOT_CLOCK's puts a figure on it: 575.5 m at 100 h, 5.76 m at 1 h. The remaining uncertainty is the float's own rounding, 1e-4 m after 3.6 million ticks, which A0.8's ranges carry.

### Try

Set A0.44 to "chop" and the places to 24: the lag changes by the run's figure, 0.6 x 2^-24 s a tick against 0.8 x 2^-23 s, so it does not halve exactly. Set it to "nearest": CLOCK_THAT_ROUNDS.

### Build it yourself

```python
from simulation.presets.tier0_history import scud_speed

scene.bend("A0.44", "exact")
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

United States General Accounting Office, GAO/IMTEC-92-26 (1992), the Dhahran failure; this bend, `docs/notes/tier_notes/tier0.md`, entry 39.
