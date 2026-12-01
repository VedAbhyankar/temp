### The question

On 23 September 1999 the Mars Climate Orbiter fired its engine to enter orbit around Mars and was not heard from again. The Mishap Investigation Board found that a ground program, "Small Forces", wrote the impulse of each angular momentum desaturation (AMD) firing into a file in pound-force seconds. The interface specification required newton seconds, and the navigation software read the figures as newton seconds. Why did no check of dimensions catch the mix, and how far off was each impulse?

### The calculator's answer

A pound-force second and a newton second are both impulses, force times time, of dimension M L T⁻¹. A check of dimensions passes either. The two differ in scale. The pound-force is defined as the weight of one pound under standard gravity, both factors exact:

1 lbf = 0.45359237 kg × 9.80665 m/s² = 4.4482216152605 N.

A file figure f meant f × 4.4482216 N s and was read as f N s, so each impulse entered the navigation at 1/4.4482216 = 0.224809 of its size, and 1 − 0.224809 = 0.775191 of it was left out. The board prints the factor as 4.45 ("1 pound force=4.45 Newtons", p. 14), the exact 4.4482216 rounded to three figures. On a craft of mass m, an impulse J changes the velocity by J/m: four file figures of 1 on a 1000 kg craft give 4 × 4.4482216/1000 = 0.0177929 m/s as flown, and 0.004 m/s as navigated.

### In the scene

A plane with no field: two craft of 1000 kg each, at rest, 1 m apart. Each receives four firings of 1 s, starting at 1, 3, 5 and 7 s, every one built from the same file figure, 1. For As flown the figure is multiplied by a pound-force second; for As navigated by a newton second. Tier 0's dimension check (A0.5) takes both thrusts, the right one and the wrong one, since each is an impulse over a second. In the engine `POUND_FORCE_SECOND + NEWTON_SECOND` gives 5.44822 kg m/s, and that total is correct: a quantity holds its value in SI, so the pound-force second enters as 4.4482216 kg m/s. The navigation's sum was of bare figures read in the wrong unit: a figure 1 written in lbf s and a figure 1 in N s, both read as N s, give 2 N s where 5.44822 N s was meant. That wrong sum has the same dimension, kg m/s, and the check passes it as readily; a length added to either impulse, `POUND_FORCE_SECOND + decimal("1", METRE)`, is refused with "kg m/s is not m". The craft's mass, the count of firings and their size are chosen; the board's report gives none of them.

### Look

The steps are 0.001 s. A thrust is constant over each firing, so the calculator's positions are exact, and the integrator's stay within 9e-6 m of them: the figures below are the calculator's.

At t = 2 s, one firing is done. As flown moves at 0.00444822 m/s, as navigated at 0.001 m/s: the ratio is 4.44822.

At t = 4 s, two firings are done. 0.00889644 m/s against 0.002 m/s; the craft are 0.0133447 m and 0.003 m along.

At t = 10 s, four firings are done. As flown moves at 0.0177929 m/s and is 0.0978609 m along; as navigated, 0.004 m/s and 0.022 m. Each firing of 1 s at acceleration a adds a/2 over the firing and a times the seconds left after it, so the place at 10 s is (8.5 + 6.5 + 4.5 + 2.5) a = 22 a. The navigation's craft is behind by 0.0137929 m/s and 0.0758609 m, and the gap grows by 0.0138 m every second from here on. The Evidence panel sets the exact scale, 4.44822, beside the board's printed 4.45: agrees, at 0.62σ. The printed 4.45 is the rounding of a computed ratio to two places, least count 0.01, so its sigma is 0.01/(2√3) = 0.0029.

### What it shows

Dimensional analysis checks that a quantity is an impulse; it cannot tell which unit an impulse was written in. Carrying the unit, the scale beside the dimension, would have caught the mix: a figure in lbf s can enter an SI computation only through its conversion written out. Over the nine-month cruise the AMD events came 10 to 14 times more often than the navigators expected (p. 6, "10-14 times"), and each left 77.5 % of its velocity change out of the orbit determination. The last correction aimed for a first periapsis of 226 km; the reconstruction with the impulses in newton seconds gave 57 km, below the 80 km the craft could survive (pp. 13 to 14). A model, labelled as one: if the periapsis moved in proportion to the AMD velocity changes left out, the 226 − 57 = 169 km shift is 0.775191 of the AMD events' whole effect, 218.0 km, and the share the navigation did model moved the periapsis by 49.0 km. The board's own figure for the shift is "approximately 170 kilometers" (p. 7). Each figure here is checked against the report's text, the NASA copy the dataset links, page numbers as printed; none carries an uncertainty, so each stands as a statement.

### Try

Give the navigated craft the file's figures times 4.4482216 N s: the two craft move as one. Halve the craft's mass: both velocities double, and their ratio stays 4.44822.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
zero = 0.0 * METRE_PER_SECOND
for name, unit, y in (
    ("As flown: the file's figures in lbf s", POUND_FORCE_SECOND, "0"),
    ("As navigated: the same figures read as N s", NEWTON_SECOND, "-1"),
):
    craft = scene.add_body(
        name, x=Vector2(0.0 * METRE, decimal(y, METRE)), v=Vector2(zero, zero), mass=CRAFT
    )
    for n, figure in enumerate(FILE_IMPULSES):
        start = decimal(str(2 * n + 1), SECOND)
        thrust = decimal(figure, DIMENSIONLESS) * unit / decimal("1", SECOND)
        scene.schedule_force(craft.id, start, "thrusters", Vector2(thrust, 0.0 * NEWTON))
        scene.schedule_force(craft.id, start + decimal("1", SECOND), "thrusters", None)
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

Mars Climate Orbiter Mishap Investigation Board, *Phase I Report*, NASA, 10 November 1999, pp. 6, 7, 13 and 14 (`simulation/datasets/mars_climate_orbiter.py`); B. N. Taylor and A. Thompson, *Guide for the Use of the International System of Units (SI)*, NIST Special Publication 811 (2008), notes 22 and 23 to its conversion table (the pound and standard gravity, exact); MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units and dimensions) and Lec. 6 (Newton's laws).
