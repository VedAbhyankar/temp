### The question

Io circles Jupiter in about 42½ hours and is eclipsed in Jupiter's shadow once a turn: a clock in the sky, which every observatory of the 1670s timed to fix longitudes. In September 1676 Ole Rømer told the Académie des sciences that the emersion due on 9 November would come late. It came at Paris "at 5 a Clock, 35′. 45″. at Night, 10 minutes later than it was to be expected, by deducing it from those that had been observed in the Month of August, when the Earth was much nearer to Jupiter" (Philosophical Transactions, 1677). Rømer's explanation: light takes time to cross the extra distance, "twenty two" minutes for the whole diameter of the Earth's orbit. How far did the Earth draw away from Jupiter between August and November 1676, and what delay does that give?

### The calculator's answer

An eclipse is seen when its light arrives. If the Earth is D from Jupiter, the eclipse is seen D / c after it happens. Io's turns are regular, so a timetable fitted to eclipses seen while the Earth was at distance D₁ predicts each later one as if it were seen from D₁; seen from D₂ it comes late by

Δt = (D₂ − D₁) / c.

The report names no day in August, so D₁ is any of August's distances, and the delay is a range. Rømer's own figure, 22 minutes for 2 au, is a rate of 660 s for each astronomical unit of extra distance, against today's 499.005 s, the light time for 1 au (JPL).

The Earth and Jupiter in 1676 come from JPL's mean elements (Table 2a with Table 2b's terms for Jupiter, valid 3000 BC to 3000 AD), at 1 August 1676 (Gregorian, the calendar of Paris), projected on the ecliptic: the Earth at (1.0513687 × 10¹¹, −1.0939165 × 10¹¹) m, Jupiter at (3.1362759 × 10¹¹, −7.0307446 × 10¹¹) m. Jupiter stands 1.3° above the ecliptic at most, and leaving that height out changes the distance by under 3 × 10⁻⁵ of it, 0.1 s of light. The opposition of Jupiter had passed in July: the Earth was drawing away.

### In the scene

The Sun, the Earth (with the Moon's mass, DE440) and Jupiter, gravitation between them, velocity Verlet every 6 hours, from 1 August 1676 to 9 November at 6 h, 100.25 days. The scene stops there; Rømer's emersion was seen at 5 h 35′ 45″ Paris time, half an hour earlier, when the distance was smaller by 0.0002 au, 0.1 s of light.

### Look

At t = 0, 1 August. The Earth is 4.20612 au from Jupiter: light takes 2098.9 s, 34.98 minutes.

At t = 15 days, 16 August. 4.32723 au, 35.99 minutes.

At t = 31 days, the end of August. 4.50944 au, 37.50 minutes. Over August the light time grew by 2.5 minutes.

At t = 61 days. 4.94079 au, 41.09 minutes.

At t = 100.25 days, 9 November. 5.52247 au, 45.93 minutes. The Earth's energy and momentum with the Sun's and Jupiter's are kept.

The evidence table reads the whole run. From August's distances to November's the light time grew by 505.5 to 656.9 s: 8.4 to 10.9 minutes late, at today's speed of light. Rømer's 10 minutes lies inside. At Rømer's own rate of 660 s per au the same distances give 11.1 to 14.5 minutes. The report prints no uncertainty, so both rows are undecided; Rømer's observed 10 minutes sits nearer the delay today's c gives than the one his own 22 minutes gives. Across the Earth's orbit, 2 au / c = 998.0 s, 16.63 minutes, beside his 22.

### What it shows

Light has a speed, and the size of the solar system makes it show. The eclipse timetable fails by minutes because the Earth's distance from Jupiter swings by 2 au over a year; nothing on the Earth could have shown a delay of 3 μs over a kilometre in 1676.

Rømer's 22 minutes is a third too large. His single eclipse of 9 November agrees with today's light time across the 1.0 to 1.3 au the Earth drew away. The 22 minutes for 2 au came from many eclipses through the year, and the timing of Io's emersions carries errors of the observers and of Io's own irregular motion that Rømer could not yet separate. With the astronomical unit then poorly known as well, the speed it gave was a rough one: what the eclipses established in 1676 was that the speed is finite, and the time light takes across the Earth's orbit. [Foucault's turning mirror](preset:FOUCAULT_SPEED_OF_LIGHT_1862), in Tier 11d, carries the measurements on toward the exact c of today.

The scene's gravitation acts at once while its light takes 46 minutes to cross: the idealization of A5 is plain here. Gravitation's own speed is a question for later tiers.

### Try

Stop the run at 16 August (t = 15 days) and read the distance: an emersion timed then and the November one differ by 596.4 s, 9.94 minutes of light at today's c. Start the scene in February 1677 instead (the Earth near the far side, closing on Jupiter): the emersions come early.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("21600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Sun",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("-11.3126", METRE_PER_SECOND), decimal("-5.72635", METRE_PER_SECOND)),
    mass=decimal("1.988410e30", KILOGRAM),
    radius=decimal("695700000", METRE),
)
scene.add_body(
    "Earth",
    x=Vector2(decimal("1.0513687e11", METRE), decimal("-1.0939165e11", METRE)),
    v=Vector2(decimal("20975.07", METRE_PER_SECOND), decimal("20532.91", METRE_PER_SECOND)),
    mass=decimal("6.045630e24", KILOGRAM),
)
scene.add_body(
    "Jupiter",
    x=Vector2(decimal("3.1362759e11", METRE), decimal("-7.0307446e11", METRE)),
    v=Vector2(decimal("11781.42", METRE_PER_SECOND), decimal("5932.099", METRE_PER_SECOND)),
    mass=decimal("1.898520e27", KILOGRAM),
)
scene.stop_at_time(decimal("8661600", SECOND))
```

### Sources

'A Demonstration concerning the Motion of Light', Philosophical Transactions 12, 893-894 (1677), the English of the Journal des sçavans of 7 December 1676; JPL, Approximate Positions of the Planets, Tables 2a and 2b, and Astrodynamic Parameters; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/roemer.py.
