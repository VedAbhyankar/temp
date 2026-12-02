### The question

A ship sails at a steady speed, and a stone is let go from the masthead, 20 m above the deck. Where does it land? Simplicio's expectation, as the notes record it, is that the stone falls about 10 m behind the mast's foot. Galileo's *Dialogue* (1632, Second Day, p. 148) gives two figures, each marked "v.g." (*verbi gratia*, for example) as an illustration and not a measurement: Sagredo lets the stone take "due battute di polso", two beats of the pulse, to fall from the masthead, and the ship go "venti braccia", twenty braccia, in that time. Read with a braccio of 0.5506 to 0.5836 m and a pulse of 60 to 120 beats a minute (a range chosen here; the page gives no rate), they make a ship of 5.506 to 11.672 m/s and a mast of 4.9 to 19.6 m under the Earth's pull. The page gives no mast's height and no ship's speed. The 5 m/s and the 20 m here are chosen, each a little outside those ranges.

### The calculator's answer

The stone leaves with the ship's velocity, (5, 0) m/s, and falls the 20 m under g = 9.820 m/s² in √(40 / 9.820) = 2.018 s, moving 5 × 2.018 = 10.09 m along meanwhile. The mast's foot moves with the ship and covers the same 10.09 m: the stone lands at the foot.

### In the scene

The Earth's real pull is on. The Ship's mast foot is a path moving at 5 m/s from the origin; the Stone from the masthead, 1 kg, is let go at (0, 20) m with the ship's velocity. A watch marks its landing; the run stops at 2.5 s. The step is 1 ms.

### Look

At t = 0 s, the stone and the foot move together at 5 m/s, the stone 20 m above.

At t = 2.019 s, the stone reaches the deck at x = 10.095 m, where the foot is, falling at 19.83 m/s.

At t = 2.5 s, the run stops with the stone and the foot both at x = 12.5 m; the stone has fallen on through the deck, since nothing stops it.

### What it shows

Nothing acts on the stone along the course, so it keeps the ship's velocity; seen from the ship it drops straight down as from a mast at rest. The 10.09 m is the distance the ship covered during the fall, a fact about the shore.

### Try

Set the ship to 10 m/s: the stone lands 20.18 m along the shore, still at the foot. Raise the mast to 80 m: the fall takes 4.04 s, and the stone still lands at the foot.

### Where the model stops

No air (A0.14), and a ship that neither pitches nor speeds up (A0.13): SHIP_THAT_FLUTTERS shows what an accelerating deck does.

### Build it yourself

```python
from mathematics.units_dynamics import KILOGRAM
SHIP_SPEED = decimal("5", METRE_PER_SECOND)
MAST = decimal("20", METRE)
BALL_MASS = decimal("1", KILOGRAM)
scene.set_axes(2)
scene.set_planet("earth")
scene.set_step_size(decimal("0.001", SECOND))
zero = 0.0 * METRE_PER_SECOND_SQUARED
ship = curvilinear.constant_acceleration(
    Vector2(0.0 * METRE, 0.0 * METRE),
    Vector2(SHIP_SPEED, 0.0 * METRE_PER_SECOND),
    Vector2(zero, zero),
)
scene.add_path("Ship's mast foot", ship)
stone = scene.add_body(
    "Stone from the masthead",
    Vector2(0.0 * METRE, MAST),
    Vector2(SHIP_SPEED, 0.0 * METRE_PER_SECOND),
    BALL_MASS,
)
scene.watch_position(stone.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("2.5", SECOND))
```

### Sources

Galileo Galilei, *Dialogo sopra i due massimi sistemi del mondo* (Florence, 1632), Second Day, p. 148 (Sagredo): the argument and the two illustrative figures, two beats of the pulse and twenty braccia, read on the page image of the first edition (archive.org `bub_gb_IikMx4fMvi4C`, 2026-12-01); the mast's 20 m and the ship's 5 m/s are chosen (`historical_presets.md`, row for the ship and the stone). The Earth's pull is that of `physics.gravitation.units`. Simplicio's 10.1 m behind is recorded in the notes (`tier1.md`); it is unverified against Galileo's text in this session.
