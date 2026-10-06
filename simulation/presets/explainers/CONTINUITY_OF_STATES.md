### The question

Is a liquid a different thing from a gas? Andrews titled his Bakerian Lecture of 1869 "On the continuity of the gaseous and liquid states of matter": carbon dioxide can be taken from gas to liquid without ever boiling. How?

### The calculator's answer

Two van der Waals fluids start as vapour at t = 0.9, v = 3, p = 8(0.9)/8 − 3/9 = 0.5667, and both end at t = 0.9, v = 0.55, which lies below v_l = 0.6034: liquid, at p = 8(0.9)/0.65 − 3/0.3025 = 1.1596.

- The first is compressed along its isotherm. It meets the coexistence region at v_g = 2.349, boils there at Maxwell's p = 0.647, and is all liquid at 0.603.
- The second goes round the critical point: heated at fixed volume to t = 1.1, compressed at t = 1.1 to v = 0.55, cooled at fixed volume to t = 0.9. Above t = 1 an isotherm has no loop, so the compression crosses no coexistence region; and on the way down v = 0.55 lies below v_l(t) at every t from 1 to 0.9, so the cooling crosses none either.

### In the scene

The two fluids, read every 0.5 s; the scene stops at 60 s, when both have arrived.

### Look

At t = 20 s, the first is at v = 2.183, liquid share 0.095, p = 0.647. The second has reached t = 1.1 at v = 3, p = 0.767: one phase.

At t = 30 s, the first: v = 1.775, liquid share 0.329. The second: v = 1.775 at t = 1.1, p = 1.082, one phase.

At t = 40 s, the second has reached v = 0.55 at t = 1.1, p = 3.621.

At t = 60 s, both read t = 0.9, v = 0.55, p = 1.15957, liquid share 1.

### What it shows

Liquid and gas are two regions of one fluid, separated by a line of first-order transitions that ends at the critical point. Go round the end and there is no boundary to cross: the density rises smoothly from a gas's to a liquid's. Above the critical point the fluid is "supercritical", neither and both: supercritical carbon dioxide dissolves caffeine from coffee beans.

### Try

Go round at t = 1.02: the path passes close to the critical point, and the compression's slope dp/dv nearly vanishes near v = 1.

### Build it yourself

```python
scene.set_step_size(decimal("0.5", SECOND))
scene.add_van_der_waals("Through boiling", 0.9, 3.0, [(60.0, 0.9, 0.55)])
scene.add_van_der_waals("Round the critical point", 0.9, 3.0,
                        [(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])
scene.stop_at_time(decimal("60", SECOND))
```

### Sources

T. Andrews, "Philosophical Transactions of the Royal Society" 159, 575 (1869). J. D. van der Waals, "Over de continuiteit van den gas- en vloeistoftoestand" (Leiden, 1873). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 4.
