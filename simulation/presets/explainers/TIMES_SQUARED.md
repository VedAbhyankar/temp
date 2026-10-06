**The question.** Three balls are let go together from 4.9 m, 19.6 m and 44.1 m. The heights are as 1 : 4 : 9. When does each land?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. From rest, h = ½gt², so t = √(2h/g): √(9.8/9.8) = **1 s**, √(39.2/9.8) = **2 s** and √(88.2/9.8) = **3 s**. Heights as the squares 1 : 4 : 9 give times as 1 : 2 : 3. This is Galileo's theorem that the spaces fallen from rest are as the squares of the times.

**In the scene.** Three balls start at rest, each with a = −9.8 m/s², and are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for when it reaches x = 0 m, and the scene stops when the highest lands. The strobe marks every ball's place each half second.

**Look.**

*t = 0.* The three balls hang at 4.9 m, 19.6 m and 44.1 m.

*t = 1.* The lowest ball's height has reached 0.0049 m ± 0.0049 m, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The step ending at 1.001 s notices the landing, an event. Its window, the stretch of time it surely lies in, runs from 0.999 s to 1.002 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it. The ball lands at 9.8 m/s. The others have each fallen 4.9 m, to 14.7 m and 39.2 m: every ball falls alike, wherever it started.

*t = 2.* The middle ball lands, noticed at 2.001 s, window 1.999 s to 2.002 s, at 19.6 m/s: validated.

*t = 3.* The top ball lands, noticed at 3.001 s, window 2.999 s to 3.002 s, at 29.4 m/s, and the scene stops.

**What it shows.** Distance fallen from rest grows as the square of the time. Each ball's velocity at landing, 9.8, 19.6 and 29.4 m/s, grows as the time. Every ball follows the same law, so all three are one motion seen from three heights; the strobe shows their spacing growing in step.

**Try.** Add a fourth ball at 78.4 m: it lands at 4 s. Add one at 9.8 m: √2 s = 1.414 s. Change one ball's acceleration to −1.62 m/s², the Moon's, and the 4.9 m drop takes 2.46 s.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
for height in ("4.9", "19.6", "44.1"):
    ball = scene.add_object(
        f"Ball from {height} m",
        x=decimal(height, METRE),
        v=0.0 * METRE_PER_SECOND,
        a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE)
scene.stop_when(landing)
```

**Sources.** Galileo, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", Theorem II, Proposition II; tr. H. Crew and A. de Salvio (1914). MIT 8.01 Fall 1999 (Lewin), Lec. 2.
