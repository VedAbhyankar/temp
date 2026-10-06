### The question

Compress steam slowly at a fixed temperature and at some point droplets form; the pressure then stops rising while the liquid grows, until all is liquid. The ideal gas law, P V = N k T, holds a gas at every volume as one phase. What must be added to it, and where does it predict the gas will begin to condense?

### The calculator's answer

Johannes van der Waals (1873) added two facts about molecules. They have a size, so N molecules leave a volume V − N b to move in. They attract one another weakly, so the pressure on a wall falls short of the ideal one by a N²/V². Then

    (P + a N²/V²)(V − N b) = N k T.

The critical point, where an isotherm has dP/dV = 0 and d²P/dV² = 0, lies at V_c = 3 N b, k T_c = 8a/(27 b), P_c = a/(27 b²). In reduced units p = P/P_c, v = V/V_c, t = T/T_c every van der Waals fluid obeys one equation (A12.80):

    p = 8t/(3v − 1) − 3/v².

Below t = 1 the isotherm has a loop between the spinodal points, where dp/dv > 0: there a squeeze would lower the pressure, and the fluid is unstable. Maxwell (1875) replaced the loop by a level line at the pressure that makes the two areas between line and loop equal; at that pressure liquid and vapour have the same free energy and coexist (A12.81). At t = 0.9 the bisection gives

    p = 0.64699835,   v_l = 0.6034019,   v_g = 2.3488424.

Between them a share (v_g − v)/(v_g − v_l) of the molecules is liquid: the lever rule.

### In the scene

One fluid at t = 0.9, its volume taken from 4 to 0.5 critical volumes in 100 s, read every 0.5 s (A12.82). The panel draws the isotherm with Maxwell's line, the loop dashed, the coexistence dome dotted and the path in blue.

### Look

At t = 25 s, v = 3.125, p = 0.5525: a gas, its pressure rising as the volume falls.

At t = 50 s, v = 2.25, inside the dome: p = 0.646998, the level line, and the liquid share is 0.0566, as the lever rule gives: (2.3488 − 2.25)/(2.3488 − 0.6034).

At t = 75 s, v = 1.375: p still 0.646998, liquid share 0.558.

At t = 100 s, v = 0.5, beyond v_l: all liquid, p = 2.40. From v = 0.603 to 0.5 the pressure has risen from 0.647 to 2.40: the liquid is stiff, its molecules pressed against their own size.

### What it shows

Two parameters, a size and an attraction, turn the ideal gas into a fluid that condenses, boils and has a critical point. The flat stretch is a phase transition: a range of volumes at one pressure, the system split into two phases. Van der Waals's mean field, each molecule feeling the average pull of the others, is an approximation, and [Carbon dioxide and van der Waals's equation](preset:ANDREWS_CARBON_DIOXIDE) measures how far it misses.

### Try

Run at t = 0.8: the line falls to p = 0.383 and the liquid and vapour volumes spread to 0.517 and 4.17. At t = 0.99 they close in to 0.831 and 1.243 about p = 0.960.

### Build it yourself

```python
scene.set_step_size(decimal("0.5", SECOND))
scene.add_van_der_waals("At t = 0.9", 0.9, 4.0, [(100.0, 0.9, 0.5)])
scene.stop_at_time(decimal("100", SECOND))
```

### Sources

J. D. van der Waals, "Over de continuiteit van den gas- en vloeistoftoestand" (Leiden, 1873). J. C. Maxwell, "Nature" 11, 357 (1875). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 4 (the van der Waals equation and Maxwell's construction).
