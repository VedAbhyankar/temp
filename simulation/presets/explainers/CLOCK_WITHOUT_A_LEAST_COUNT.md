### The question

The Patriot's range gate drifted because its register held a tenth of a second to 23 binary places, a set count (A0.44). What if the register had no least count, and held a tenth of a second as the real number it is?

### The calculator's answer

The clock's time is the count of ticks n times the tick the register holds. The lag after n ticks is n × (0.1 s − held tick). With 23 places and a cut, the held tick is 0.1 s less 9.54 × 10⁻⁸ s, and the lag grows by that much every tick: 0.343 s after the 3.6 × 10⁶ ticks of 100 h. A register with no least count holds 0.1 s itself, so the difference in the bracket is zero and the lag is zero at every hour, however many ticks pass. The gate flies with the Scud.

### In the scene

The PATRIOT_CLOCK scene, with the register bent to "exact" (A0.44 bent): it holds the tick at 0.1 s. A Scud and the range gate fly side by side on one axis, stepped in 360 s steps, and the run stops at 100 h.

### Look

At t = 1 h, the lag reads 0 s and the gate sits on the Scud. The cutting register of PATRIOT_CLOCK lags 3.43 ms at this hour, its gate 5.76 m behind.

At t = 20 h, the lag is 0 s; the cut's is 68.7 ms and 115.1 m.

At t = 100 h, the lag is still 0 s and the gate within 0.1 mm of the Scud; the cut's is 0.343 s and 575.5 m. The 0.1 mm is the rounding of the positions themselves, 6 × 10⁸ m long after 100 hours of flight.

### What it shows

The lag is the whole of the Patriot's failure, and it vanishes with the least count. A register of unlimited places is no real computer: the Patriot's register was a price chosen, and the run beside PATRIOT_CLOCK puts a figure on it, 5.76 m of gate error after 1 h of running and 575.5 m after 100 h.

### Try

Set A0.44 to "chop" and the places to 24: a cut then drops 0.6 of a unit of 2⁻²⁴ s each tick, against 0.8 of a unit of 2⁻²³ s with 23 places, so the lag falls to 0.6 / 1.6 = 3/8 of the 23-place figure, 0.129 s at 100 h. Set it to "nearest" for CLOCK_THAT_ROUNDS.

### Where the model stops

This register is an alternate universe (A0.44 bent); every register a computer holds has a set count of places, and the Patriot's measured lag belongs to PATRIOT_CLOCK.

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
