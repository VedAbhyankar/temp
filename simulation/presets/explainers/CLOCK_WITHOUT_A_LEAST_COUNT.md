### The question

The Patriot's range gate drifted because its register held a tenth of a second to 23 binary places (A0.44). What if the register had no least count?

### The calculator's answer

After n ticks the lag is n × (0.1 s − held tick). The cut register holds a tick 9.54 × 10⁻⁸ s short, and its lag reaches 0.343 s after 3.6 × 10⁶ ticks. A register with no least count holds 0.1 s itself: the bracket is zero, and so is the lag, however many ticks pass.

### In the scene

The PATRIOT_CLOCK scene with A0.44 bent to "exact": a Scud and the range gate fly side by side, stepped in 360 s; the run stops at 100 h.

### Look

At t = 1 h, the lag reads 0 s and the gate sits on the Scud; PATRIOT_CLOCK's cut lags 3.43 ms and 5.76 m.

At t = 20 h, the lag is 0 s; the cut's 68.7 ms and 115.1 m.

At t = 100 h, the lag is 0 s and the gate within 0.1 mm of the Scud, the rounding of positions 6 × 10⁸ m long; the cut's 0.343 s and 575.5 m.

### What it shows

The lag is the whole of the Patriot's failure, and it vanishes with the least count. Set beside PATRIOT_CLOCK, the run puts a price on 23 binary places: 5.76 m of gate error after 1 h, 575.5 m after 100 h.

### Try

Set A0.44 to "chop" with 24 places: the cut drops 0.6 of a unit of 2⁻²⁴ s, and the lag falls to 3/8 of the 23-place figure, 0.129 s at 100 h.

### Where the model stops

An alternate universe (A0.44 bent): every computer's register has a set count of places.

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
