**The question.** On 21 July 1820 Hans Christian Ørsted laid a wire above a compass needle, along it, and closed a battery's circuit: the needle turned. How far does it turn, and how does the turning fall as the needle is moved away from the wire?

**The calculator's answer.** The needle lies along the horizontal part of the Earth's field, B_h. A long straight wire carrying I makes a field of size B_w = μ₀ I/(2π d) at the distance d, along circles about the wire (the Biot–Savart law, A11.9): under a wire that runs north and south it points east or west, at right angles to B_h. The needle sets along the sum of the two, turned from north by tan δ = B_w/B_h. Ørsted reports about 45° within three quarters of an inch, 0.01905 m (the translation of his paper, D11a.7); the plan takes B_h = 17 μT, a value of the order of Denmark's horizontal intensity, chosen and not read from the field model of 1820 (D11a.14), and solves for the current he never measured, for the ampere was 61 years away: I = 2π d B_h/μ₀ = 1.6193 A gives δ = 45° exactly. The scene's I = 1.619 A gives tan δ = 0.99985, δ = 44.996°. Moved to 2d and 4d the needle turns tan δ = 0.49992 and 0.24996, δ = 26.56° and 14.03°. The wire here is 200 m long, so its field falls short of an endless wire's by under 3 × 10⁻⁷ of itself at the three places.

**In the scene.** A scene in space, since a wire across a flat scene would lift charges out of it (A11.7). North is +y, east +x, up +z. The **Earth, horizontal** field is B_h = 17 μT along +y. The **Wire above the needles** runs along y from −100 m to 100 m, 0.01905 m above the origin, 0.5 mm thick, carrying 1.619 A toward +y. Three small bodies mark where a needle sits: **Needle at 3/4 inch** at the origin, **Needle at 1 1/2 inch** 0.01905 m lower and **Needle at 3 inches** 0.05715 m lower, so that their distances from the wire are d, 2d and 4d. The scene holds no pivoted magnet, and a needle is not a body that turns: it lies along B at its place, and the sandbox reads B there (scene.magnetic_field_at).

**Look.**

*t = 0.* At the first needle B = (−1.69974 × 10⁻⁵, 1.7 × 10⁻⁵, 0) T, the wire's part, 1.69974 × 10⁻⁵ T toward the west, equal to B_h within 0.015%: a needle along B stands 44.996° west of north. At the second, B = (−8.49869 × 10⁻⁶, 1.7 × 10⁻⁵, 0) T and 26.56°; at the third, (−4.24934 × 10⁻⁶, 1.7 × 10⁻⁵, 0) T and 14.03°. The ranges read 8 × 10⁻¹⁵ T and less.

*t = 0.1.* Nothing has changed: the bodies are at rest, the fields do not depend on time, and the scene says so (A11.8: a field is that of its sources where they are now).

**What it shows.** A current acts on a magnet with a force that is not along the line from the wire to the magnet but round the wire, a kind of force no earlier tier had: Ørsted wrote that the electric conflict acts in circles. And the turning follows 1/d: tan δ is 1, 1/2 and 1/4 at d, 2d and 4d, the straight line through Ørsted's point that Biot and Savart measured in October of the same year (D11a.8). The source states no uncertainty for the 45°, so A0.40 gives no verdict beside it, only the agreement of the order. The scene's 1.619 A is the current that would have turned the needle so, with the plan's chosen B_h.

**Try.** Double the current: tan δ = 2 at the first needle, δ = 63.4°. Reverse it: every needle turns the same angle to the east. Put the wire under the first needle (z = −0.01905 m): the needle turns the other way, as Ørsted found.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_uniform_magnetic_field("Earth, horizontal", _field("0", "17e-6", "0"))  # north is +y
scene.add_wire("Wire above the needles", _place("0", "-100", "0.01905"),
               _place("0", "100", "0.01905"), decimal("1.619", AMPERE),
               decimal("0.0005", M))  # fmt: skip
for name, z in (("Needle at 3/4 inch", "0"), ("Needle at 1 1/2 inch", "-0.01905"),
                ("Needle at 3 inches", "-0.05715")):  # fmt: skip
    scene.add_body(name, _place("0", "0", z), _speed("0", "0", "0"),
                   decimal("0.001", KILOGRAM))  # fmt: skip
scene.stop_at_time(decimal("0.1", SECOND))
```

**Sources.** H. C. Ørsted, *Experimenta circa effectum conflictus electrici in acum magneticam* (Copenhagen, 21 July 1820), in its English translation; the passage on three quarters of an inch is in the register as D11a.7, without an uncertainty. J.-B. Biot and F. Savart, *Annales de chimie et de physique* 15, 222 (1820). MIT 8.02, Walter Lewin, Spring 2002: Lecture 14 (the Biot–Savart law). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 13.
