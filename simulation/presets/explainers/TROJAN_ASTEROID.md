**The question.** The Sun and Jupiter circle their common centre once every 11.87 years. Is there a place where a small asteroid can ride along with them, its distance from each fixed, turning with the pair as if bolted to it?

**The calculator's answer.** The calculator has no closed form for three bodies (A5.9); Lagrange found the answer in 1772 for this case, a body too light to pull the other two. In the frame turning with the Sun and Jupiter at their rate ω = √(G (M + m) / a³), a body at rest must have its two pulls and the centrifugal pull ω² r sum to zero. At the corner of an equilateral triangle on the Sun and Jupiter, the two pulls, G M / a² and G m / a², each along a side, sum to a pull toward the pair's centre of mass, of the size that turning at ω needs: the triangle turns rigidly. With M = 1.989 × 10³⁰ kg, m = 1.898 × 10²⁷ kg and a = 7.7857 × 10¹¹ m, ω = 1.67796 × 10⁻⁸ rad/s, a period of 3.7445 × 10⁸ s; the Sun sits 7.4224 × 10⁸ m from the centre of mass and Jupiter moves at 13 051.6 m/s. The place 60° ahead of Jupiter is L4. A place 90° ahead on the same circle has no such balance: Jupiter's pull there has a part along the circle, and the asteroid drifts.

**In the scene.** A flat scene with gravitation between its bodies and no field, stepped every 864 000 s, ten days, by velocity Verlet. The Sun and Jupiter start on the x axis, on either side of their centre of mass at the origin, each moving at the speed that circles it. The Trojan at L4, 10¹⁸ kg, starts at the triangle's third corner, 60° ahead of Jupiter, moving with the turning triangle; the Asteroid 90 degrees ahead, 10¹⁸ kg, starts on Jupiter's circle a quarter turn ahead, moving at Jupiter's speed along the circle. The scene stops after 3.744 × 10⁸ s, a Jupiter year.

**Look.**

t = 1.87488 × 10⁸ s, half a Jupiter year. Jupiter reads (−7.77903 × 10¹¹, −3.23208 × 10⁹) m, at 180.24° from the x axis; the Trojan reads (−3.85779 × 10¹¹, −6.75941 × 10¹¹) m, 60.05° ahead of Jupiter; the other asteroid is 89.85° ahead.

t = 3.74976 × 10⁸ s, the end. Jupiter reads (7.77801 × 10¹¹, 6.46483 × 10⁹) m, round once. The Trojan reads (3.82925 × 10¹¹ ± 8.7 × 10⁸, 6.77467 × 10¹¹ ± 4.9 × 10⁸) m: 60.05° ahead of Jupiter, its range ± 0.06° in angle, and 778.570 × 10⁹ m from the Sun and from Jupiter alike, the Sun and Jupiter themselves 778.570 × 10⁹ m apart. The triangle has held. The asteroid set 90° ahead reads (2.02698 × 10¹⁰, 7.84332 × 10¹¹) m: 88.04° ahead of Jupiter and 784.6 × 10⁹ m from the Sun, 6 × 10⁹ m outside the circle it started on. The system's energy, momentum and angular momentum read kept.

**What it shows.** The three-body problem has no general solution, and still has exact special ones: at L4 and L5 the pulls of two bodies and the turning of their line balance, and a third, light body rides with them. Nature fills these places. Jupiter's Trojan asteroids gather round its L4 and L5 points, the first, 588 Achilles, found by Max Wolf in 1906. Away from the balance the asteroid wanders: set 90° ahead, it slides 2° back toward Jupiter in a year and swings outward.

**Try.** Start the Trojan at L5, 60° behind Jupiter, at (3.885427591 × 10¹¹, −6.742613986 × 10¹¹) m moving at (11 313.81742, 6519.58105) m/s: the mirror image of L4 across the line of the Sun and Jupiter, turning the same way, it keeps that place as well.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("864000", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name, x, y, vx, vy, mass in (
    ("Sun", "-7.422408682e8", "0", "0", "-12.4544838", "1.989e30"),
    ("Jupiter", "7.778277591e11", "0", "0", "13051.61658", "1.898e27"),
    ("Trojan at L4", "3.885427591e11", "6.742613986e11", "-11313.81742", "6519.58105", "1e18"),
    (
        "Asteroid 90 degrees ahead",
        "-7.422408682e8",
        "7.7857e11",
        "-13057.84234",
        "-12.4544838",
        "1e18",
    ),
):
    scene.add_body(
        name,
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
        mass=decimal(mass, KILOGRAM),
    )
scene.stop_at_time(decimal("374400000", SECOND))
```

**Sources.** J.-L. Lagrange, "Essai sur le problème des trois corps", prize essay of the Académie royale des sciences de Paris (1772), the equilateral solution; MIT 8.01 Fall 1999 (Lewin), Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites". The Sun's and Jupiter's masses and Jupiter's distance as NASA's fact sheets give them (D. R. Williams, NSSDCA). The discovery of 588 Achilles by M. Wolf in 1906 is cited from the general record; its paper was not read here.
