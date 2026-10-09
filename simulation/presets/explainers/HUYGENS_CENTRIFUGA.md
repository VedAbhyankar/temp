**The question.** In 1659 Huygens compared a body whirled on a circle with a body let fall. In *De vi centrifuga* (published in 1703) he found that a body going round a circle with the speed it gains falling through half the radius strains outward exactly as hard as its weight pulls it down. What does this say in modern form?

**The calculator's answer.** Huygens's proposition, in his form: *if a body goes round a circle with the speed it acquires in falling from a height equal to a quarter of the diameter, its centrifugal tendency is equal to its weight.* A quarter of the diameter is half the radius, r/2. Falling from rest through r/2 gives v² = 2g(r/2) = gr. The modern statement of the circle's acceleration is v²/r, so here v²/r = **g**. Term by term: his "centrifugal tendency" is the size of the acceleration toward the centre, v²/r, read in the body's own turning frame; "equal to its weight" is v²/r = g; and his general rule, that the tendency varies as the square of the speed over the radius, is v²/r itself. With r = 1 m and g = 9.8 m/s²: v = √9.8 = **3.13050 m/s**, the fall through 0.5 m takes √(2 × 0.5/9.8) = **0.31944 s**, and the circle's acceleration is **9.8 m/s²**.

**In the scene.** A flat scene with a prescribed path, the **Ball on the circle**, on a 1 m circle about the origin at 3.1305 m/s, and a body without a mass, the **Stone let fall**, from (2, 0.5) m with a given acceleration of (0, −9.8) m/s². A watch asks when the stone reaches y = 0, half a radius below its start. Stepped every millisecond, the scene stops at 2.01 s, one turn of the ball (2π/3.1305 = 2.0071 s) and a little more.

**Look.** Show N and the normal part on the ball, and the stone's velocity arrow.

*t = 0.* The ball is at (1, 0) m moving at (0, 3.1305) m/s; its acceleration is (−9.8, 0) m/s², v²/ρ = 9.8 m/s² and ρ = 1 m.

*t = 0.32.* The stone's arrival at y = 0 is noticed: its window is 0.32 ± 0.001 s, and it holds the calculator's 0.31944 s, so the event is validated. The stone moves at 3.136 m/s, 0.32 s × 9.8 m/s²; at 0.31944 s it moved at 3.1305 m/s, the ball's speed. The ball has gone 1.0 rad round, and its normal part is still 9.8 m/s², the stone's acceleration.

*t = 2.01.* The ball has gone once round; its acceleration still reads 9.8 ± 1.4e-13 m/s².

**What it shows.** Huygens's rule is v²/r, found by comparing two motions, a fall and a turn, two decades before Newton's *Principia*. His "centrifugal" force belongs to a frame that turns with the body; seen from the ground, the same number is the acceleration toward the centre.

**Try.** Make the circle 4 m and the fall 2 m: v = √(2 × 9.8 × 2) = 6.261 m/s, and v²/r is again 9.8 m/s².

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
centre = Vector2(0.0 * METRE, 0.0 * METRE)
speed = sqrt(decimal("9.8", METRE_PER_SECOND_SQUARED) * decimal("1", METRE))
ball = curvilinear.circle(centre, decimal("1", METRE), Quantity(0.0), speed / decimal("1", METRE))
scene.add_path("Ball on the circle", ball, pole=centre)
stone = scene.add_object(
    "Stone let fall",
    x=Vector2(decimal("2", METRE), decimal("0.5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
)
scene.watch_position(stone.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("2.01", SECOND))
```

**Sources.** Christiaan Huygens, *De vi centrifuga* (written 1659, published in his *Opuscula postuma*, Leiden, 1703), Propositions I to V; in *Œuvres complètes*, vol. XVI (Société hollandaise des sciences, 1929). The proposition is given here in translation and paraphrase. MIT 8.01 Fall 1999 (Lewin), Lecture 5. The radius is illustrative and g = 9.8 m/s² is given.
