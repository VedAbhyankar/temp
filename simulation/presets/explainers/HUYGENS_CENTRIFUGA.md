### The question

In 1659 Huygens compared a body whirled on a circle with a body let fall. In *De vi centrifuga* (published 1703) he found that a body going round a circle with the speed it gains falling through a quarter of the diameter strains outward exactly as hard as its weight pulls it down. What does that say in modern form?

### The calculator's answer

A quarter of the diameter is half the radius. Falling from rest through r/2 gives v² = 2g(r/2) = gr, so v²/r = g: the acceleration toward the centre equals the acceleration of fall. Huygens's "centrifugal tendency" is v²/r read in the body's own turning frame; his rule that it grows as the square of the speed over the radius is v²/r itself. With r = 1 m and Huygens's own g, 9.809 m/s², v = 3.132 m/s, and the fall through 0.5 m takes 0.319 s.

### In the scene

The Ball on the circle, a prescribed path of radius 1 m at 3.132 m/s, and the Stone let fall from 0.5 m with Huygens's g. A watch marks the stone's arrival 0.5 m down. The run stops after one turn of the ball, at 2.01 s. The step is 1 ms.

### Look

At t = 0 s, the ball is at (1, 0) m moving at 3.13 m/s; its acceleration, 9.809 m/s², points at the centre.

At t = 0.32 s, the stone arrives half a radius down, moving at 3.13 m/s, the ball's speed. The ball has gone 1 rad round, and its acceleration toward the centre is the stone's 9.809 m/s².

At t = 2.01 s, the ball has gone once round, its acceleration still 9.809 m/s² toward the centre.

### What it shows

Huygens's rule is v²/r, found by comparing a fall and a turn, two decades before Newton's *Principia*. His centrifugal force belongs to a frame turning with the body; seen from the ground the same number is the acceleration toward the centre.

### Try

Make the circle 4 m and the fall 2 m: v = 6.26 m/s, and v²/r is again 9.809 m/s².

### The measurement

Huygens prints, in Proposition V of the same work, the height a body falls in one second: 15 Rhineland feet 7½ inches (*Œuvres complètes*, vol. XVI, pp. 279 to 280), worked from his pendulum. At 0.3139 m to the foot that is 4.905 m, so g = 9.809 ± 0.015 m/s², the ± from his printed half inch and the foot's length. The modern standard gravity, 9.80665 m/s², lies within that range, 0.002 m/s² below his figure.

### Where the model stops

The circle is prescribed (A1.20): what holds the ball on it, a string's tension, is Tier 2's.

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
