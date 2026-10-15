### The question

In 1659 Huygens compared a body whirled on a circle with a body let fall. In *De vi centrifuga* (published in 1703) he found that a body going round a circle with the speed it gains falling through half the radius strains outward exactly as hard as its weight pulls it down. What does this say in modern form, and what value of g did he have?

### The calculator's answer

Huygens's proposition, in his form: if a body goes round a circle with the speed it acquires in falling from a height equal to a quarter of the diameter, its centrifugal tendency is equal to its weight. A quarter of the diameter is half the radius, r/2. Falling from rest through r/2 gives v² = 2g(r/2) = gr. The modern statement of the circle's acceleration is v²/r, so here v²/r = g. Term by term: his "centrifugal tendency" is the size of the acceleration toward the centre, v²/r, read in the body's own turning frame; "equal to its weight" is v²/r = g; and his general rule, that the tendency varies as the square of the speed over the radius, is v²/r itself.

Huygens's own g is printed in the same work. Proposition V's demonstration says that calculation shows ("Quum calculus doceat") the height a falling body passes through in one second to be 15 Rhineland feet and 7½ inches (pp. 279 to 280 of the *Œuvres complètes*, vol. XVI). He worked the figure from his pendulum; no fall was timed. At 0.3139 m to the foot that is 4.9047 m, so g = 2h = 9.809 ± 0.015 m/s², where the ± is the least counts of his printed half inch and of the foot's 0.3139 m. The modern standard value, 9.80665 m/s², lies within it. The scene takes g from that record (`simulation/datasets/huygens_centrifuga.py`); no modern table is used.

With r = 1 m and Huygens's g: v = √9.80938 = 3.13199 m/s, the fall through 0.5 m takes √(2 × 0.5/9.80938) = 0.31929 s, and the circle's acceleration is 9.80938 m/s².

### In the scene

A flat scene with a prescribed path, the Ball on the circle, on a 1 m circle about the origin at 3.1320 m/s, and a body without a mass, the Stone let fall, from (2, 0.5) m with a given acceleration of (0, −9.80938) m/s². A watch asks when the stone reaches y = 0, half a radius below its start. Stepped every millisecond, the scene stops at 2.01 s, one turn of the ball (2π/3.1320 = 2.0061 s) and a little more.

### Look

Show N and the normal part on the ball, and the stone's velocity arrow.

At t = 0 s, the ball is at (1, 0) m moving at (0, 3.1320) m/s; its acceleration is (−9.80938 ± 0.015, 0) m/s², v²/ρ = 9.8094 m/s² and ρ = 1 m.

At t = 0.32 s, the stone's arrival at y = 0 is noticed: its window is 0.32 ± 0.0011 s, and it holds the calculator's 0.31929 s, so the event is validated. The stone moves at 3.139 m/s at 0.32 s, and at 0.31929 s it moved at 3.1320 m/s, the ball's speed. The ball has gone about 1.0 rad round, and its normal part is still 9.8094 m/s², the stone's acceleration.

At t = 2.01 s, the ball has gone once round; its acceleration still reads 9.8094 ± 0.18 m/s² in the run's stated range.

### What it shows

Huygens's rule is v²/r, found by comparing two motions, a fall and a turn, two decades before Newton's *Principia*. His "centrifugal" force belongs to a frame that turns with the body; seen from the ground, the same number is the acceleration toward the centre. His own g, from his own fall, is within 0.2 % of the modern value.

### Try

Make the circle 4 m and the fall 2 m: v = √(2 × 9.80938 × 2) = 6.2640 m/s, and v²/r is again 9.8094 m/s².

### Build it yourself

```python
from simulation.datasets.huygens_centrifuga import HUYGENS_G
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
centre = Vector2(0.0 * METRE, 0.0 * METRE)
speed = sqrt(HUYGENS_G * decimal("1", METRE))
ball = curvilinear.circle(centre, decimal("1", METRE), Quantity(0.0), speed / decimal("1", METRE))
scene.add_path("Ball on the circle", ball, pole=centre)
stone = scene.add_object(
    "Stone let fall",
    x=Vector2(decimal("2", METRE), decimal("0.5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -HUYGENS_G),
)
scene.watch_position(stone.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("2.01", SECOND))
```

### Sources

Christiaan Huygens, *De vi centrifuga* (written 1659, published in his *Opuscula postuma*, Leiden, 1703), Propositions I to V; in *Œuvres complètes*, vol. XVI (Société hollandaise des sciences, 1929), pp. 279 to 280, read at the DBNL edition. The Rhineland foot is 0.3139 m by the NAHC encyclopedia, a secondary source with no primary standard read; its least count of 10⁻⁴ m is taken either side. Huygens's second is the second of his own clock, unverified here. The proposition is given here in translation and paraphrase. MIT 8.01 Fall 1999 (Lewin), Lecture 5 (unverified in this session).
