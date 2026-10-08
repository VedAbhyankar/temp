### The question

Io circles Jupiter in about 42½ hours and is eclipsed in Jupiter's shadow once a turn: a clock in the sky, which every observatory of the 1670s timed to fix longitudes. In September 1676 Ole Rømer told the Académie des sciences that the emersion due on 9 November would come late. It came at Paris "at 5 a Clock, 35′. 45″. at Night, 10 minutes later than it was to be expected, by deducing it from those that had been observed in the Month of August, when the Earth was much nearer to Jupiter" (Philosophical Transactions, 1677). Rømer's explanation: light takes time to cross the extra distance, "twenty two" for the whole diameter of the Earth's orbit. How far did the Earth draw away from Jupiter between August and November 1676, and what delay does that give?

#### Where the 22 minutes comes from

The report in the Journal des sçavans of 7 December 1676, "Démonstration touchant le mouvement de la lumière trouvé par M. Roemer", is anonymous and written in the third person; the Philosophical Transactions printed it in English in 1677. It gives the delay that forty revolutions of Io gather "in proportion of twenty two for the whole interval of H E, which is the double of the interval that is from hence to the Sun": a number with no unit printed beside it. Minutes is the reading the same paragraph supports, where a second of light for each diameter of the Earth would make "3½ minutes" over 210 of them. Huygens, in the Traité de la lumière (1690, written in 1678, chapter I), reads it so: light "requires about 22 minutes of time" to cross the whole diameter of the annual orbit, and from it he gave the first figure for the speed of light, about 230 000 km/s in today's units (Bobis and Lequeux 2008, after Wróblewski 1985). The discovery's attribution is disputed. Cassini told the Académie on 22 August 1676 that the emersion of 16 November would come about 10 minutes late, and a later text of his gives light "ten or eleven minutes" for half the diameter of the orbit; Bobis and Lequeux read the first written account as Cassini's, and the discovery as perhaps the Observatory's together. Fabricius (2019) finds in the primary sources no reason to think Cassini took part. Cassini himself soon rejected the hypothesis, and his later tables of Io carry 14 min 10 s.

### The calculator's answer

An eclipse is seen when its light arrives. If the Earth is D from Jupiter, the eclipse is seen D / c after it happens. Io's turns are regular, so a timetable fitted to eclipses seen while the Earth was at distance D₁ predicts each later one as if it were seen from D₁; seen from D₂ it comes late by

Δt = (D₂ − D₁) / c.

The report names no day in August, so D₁ is any of August's distances, and the delay is a range. The 22 minutes for 2 au, as Huygens read it, is a rate of 660 s for each astronomical unit of extra distance, against today's 499.005 s, the light time for 1 au (JPL).

The Earth and Jupiter in 1676 come from JPL's mean elements (Table 2a with Table 2b's terms for Jupiter, valid 3000 BC to 3000 AD), at 1 August 1676 (Gregorian, the calendar of Paris), projected on the ecliptic: the Earth at (1.0513687 × 10¹¹, −1.0939165 × 10¹¹) m, Jupiter at (3.1362759 × 10¹¹, −7.0307446 × 10¹¹) m. Jupiter stands 1.3° above the ecliptic at most, and leaving that height out changes the distance by under 3 × 10⁻⁵ of it, 0.1 s of light. The opposition of Jupiter had passed in July: the Earth was drawing away.

### In the scene

The Sun, the Earth (with the Moon's mass, DE440) and Jupiter, gravitation between them, velocity Verlet every 6 hours, from 1 August 1676 to 9 November at 6 h, 100.25 days. The scene stops there; Rømer's emersion was seen at 5 h 35′ 45″ Paris time, half an hour earlier, when the distance was smaller by 0.0002 au, 0.1 s of light.

### Look

At t = 0, 1 August. The Earth is 4.20612 au from Jupiter: light takes 2098.9 s, 34.98 minutes.

At t = 15 days, 16 August. 4.32723 au, 35.99 minutes.

At t = 31 days, the end of August. 4.50944 au, 37.50 minutes. Over August the light time grew by 2.5 minutes.

At t = 61 days. 4.94079 au, 41.09 minutes.

At t = 100.25 days, 9 November. 5.52247 au, 45.93 minutes. The Earth's energy and momentum with the Sun's and Jupiter's are kept.

The evidence table reads the whole run. From August's distances to November's the light time grew by 505.5 to 656.9 s: 8.4 to 10.9 minutes late, at today's speed of light. Rømer's 10 minutes lies inside. At Rømer's own rate of 660 s per au the same distances give 11.1 to 14.5 minutes. The report prints no uncertainty, so both rows are undecided: the observed 10 minutes lies inside the first range and below the second, and without a σ neither is a verdict. Across the Earth's orbit, 2 au / c = 998.0 s, 16.63 minutes, beside his 22.

### What it shows

Light has a speed, and the size of the solar system makes it show. The eclipse timetable fails by minutes because the Earth's distance from Jupiter swings by 2 au over a year; nothing on the Earth could have shown a delay of 3 μs over a kilometre in 1676.

The 22 minutes is a third too large: 2 au / c is 16.63 minutes. The single eclipse of 9 November, 10 minutes late, lies within the 8.4 to 10.9 minutes that today's c gives across the 1.0 to 1.3 au the Earth drew away; with no uncertainty printed, the evidence table leaves it undecided. The 22 for 2 au came from many eclipses through the year, and the timing of Io's emersions carries errors of the observers and of Io's own irregular motion that Rømer could not yet separate. With the astronomical unit then poorly known as well, the speed it gave was a rough one: what the eclipses established in 1676 was that the speed is finite, and the time light takes across the Earth's orbit. [Foucault's turning mirror](preset:FOUCAULT_SPEED_OF_LIGHT_1862), in Tier 11d, carries the measurements on toward the exact c of today.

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

'A Demonstration concerning the Motion of Light', Philosophical Transactions 12, 893-894 (1677), the English of the Journal des sçavans of 7 December 1676, read from the Internet Archive's copy of JSTOR's scan; C. Huygens, Traité de la lumière (Leiden, 1690), chapter I, in S. P. Thompson's translation, Treatise on Light (1912), read from Project Gutenberg's text (eBook 14725); L. Bobis and J. Lequeux, 'Cassini, Rømer and the velocity of light', Journal of Astronomical History and Heritage 11, 97-105 (2008), pp. 98-102 and note 12; C. Fabricius, 'Paris 1676: the discovery of the velocity of light and the roles of Rømer and Cassini', Journal for the History of Astronomy 50, 456-475 (2019), read in its abstract; JPL, Approximate Positions of the Planets, Tables 2a and 2b, and Astrodynamic Parameters; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/roemer.py.
