### The question

A pulse of E, 1 V/m high at its centre and 4 cm wide, is released from rest on a ring of 200 cells, each 1 cm, 2 m round. Where does it go, and when does it pass a probe 0.5 m from its start?

### The calculator's answer

A pulse of E released from rest splits into two halves, each 0.5 V/m high, one running along +x and one along −x, each at c (d'Alembert, 1747). The half running toward the probe covers 0.5 m in 0.5 m / c = 1.66782 ns. The other half goes round the ring the long way, 1.5 m, and passes the probe at 1.5 m / c = 5.00346 ns. The two halves meet half-way round the ring, 1 m from the start, at 1 m / c = 3.33564 ns, where their sum is 1 V/m again for an instant.

### In the scene

A line of 200 cells of 1 cm with periodic ends, stepped at the Courant number S = 0.5, so dt = S ds / c = 16.6782 ps; the scene's step is set to match. The pulse is painted as E across the line and released from rest (`release_field`), which sets c B half a step back so that the two halves start clean (A11.38). A probe stands at 1.5 m, where the Probe charge marks the place. The scene stops at 5.2 ns.

### Look

At t = 0 s, the largest value on the grid is 1 V/m, at 1 m. Poynting's account reads `holds`, with nothing given to any current.

At t = 1.66782 ns, step 100, the probe reads E_y = 0.49781 V/m and c B_z = 0.490999 V/m, each ± 2.5 × 10⁻¹¹ V/m: the right-hand half passing, but not yet at its peak. A step later it reads 0.498441 V/m, and then 0.491447 V/m. A parabola through the readings of steps 100 to 102 puts the peak at step 100.58, 9.7 ps after light's time, at 0.4991 V/m, 0.18% below 0.5. The half runs slow and a little blunted: at S = 0.5 the grid's waves of few cells to a wavelength run below c (A11.38). The parabola is an estimate; the readings themselves agree to six figures with the line's 200 waves summed, each at its own speed on the grid.

At t = 3.31896 ns, step 199, the probe reads zero to 10⁻¹⁶ V/m: the two halves are on the far side of the ring. The largest value on the grid is 0.960852 V/m, the halves overlapping where they meet.

At t = 5.00346 ns, step 300, the probe reads E_y = 0.483893 V/m and c B_z = −0.474622 V/m: the left-hand half, which has gone 1.5 m, passes from the other side. Its c B has the other sign: c B_z = E_y for a wave running right and −E_y for one running left. The readings rise to 0.492713 V/m at step 302 and fall after; the parabola puts the peak at step 301.64, 27.4 ps late, near three times the first delay for three times the distance, at 0.4932 V/m, 1.4% below 0.5. Over 1.5 m the half has run at about 0.9945 c, 0.55% slow, an estimate from the readings.

### What it shows

The grid carries a pulse at c, as the explainer of [the sheet](preset:SHEETS_IN_ONE_DIMENSION) shows at S = 1, and at S = 0.5 carries it a little slow and a little blunted: the larger the distance, the larger the delay and the loss in height. The field's energy, summed by Poynting's account (3.13265 × 10⁻¹³ J), holds throughout. A wave of E has a wave of c B of its own height beside it, and the sign of c B tells the direction.

### Try

Raise the Courant number to 1 on the same line, with the step at 33.3564 ps: each half moves exactly one cell a step, and the heights stay at 0.5 V/m (A11.37). Narrow the pulse to 2 cells: the peak falls faster at the second pass, a trail of ripples following it, since a narrow pulse holds waves of few cells to a wavelength, the slowest on the grid. Paint the pulse as c B and release it.

### Build it yourself

```python
scene.set_step_size(decimal("0.000000000016678", SECOND))
scene.add_field_grid("line", cells=(200,), cell=decimal("0.01", METRE), courant=0.5)
scene.paint_field("line", "E", 1, (1.0,), 0.04, decimal("1", VOLT_PER_METRE))
scene.release_field("line")
scene.add_probe("1.5 m", "line", (1.5,))
scene.stop_at_time(decimal("0.0000000052", SECOND))
```

### Sources

J. le R. d'Alembert, "Recherches sur la courbe que forme une corde tenduë mise en vibration", *Histoire de l'Académie royale des sciences et belles lettres de Berlin* 3, 214 (1747); K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966); A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), chapter 4; the guide to the Yee grid, `docs/lab/guide/tier11c_yee_grid.html`.
