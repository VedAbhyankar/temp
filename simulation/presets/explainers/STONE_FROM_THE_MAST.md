### The question

A ship sails at a steady speed, and a stone is let go from the masthead, 20 m above the deck. Where does it land? Simplicio's expectation, as the notes record it, is that the stone falls about 10 m behind the mast's foot. Galileo's *Dialogue* (1632, Second Day) gives no figure for the mast, the speed or the height; the 5 m/s and the 20 m here are chosen.

### The calculator's answer

The stone is let go with the ship's velocity, so in the shore's frame it starts at (0, 20) m moving at (5, 0) m/s. Under the Earth's pull, g = G M / R² = 9.8202 m/s², it falls the 20 m in t = √(2 × 20 / g) = 2.01822 s. In that time it moves 5 × 2.01822 = 10.0912 m along the shore.

The mast's foot moves with the ship, so at the same moment it is at 5 × 2.01822 = 10.0912 m too. The stone lands at the foot: its horizontal range relative to the mast is 0 m, in the ship's frame and the shore's. Measured from the point on the shore under the mast at the release, the stone lands 10.09 m ahead, where the foot has gone.

### In the scene

A flat scene under the Earth's pull (`scene.set_planet("earth")`), with a path, the Ship's mast foot, at 5 m/s from the origin, and a stone of 1 kg, the Stone from the masthead, let go at (0, 20) m with the ship's velocity. A watch asks when the stone reaches y = 0 m. The scene stops at 2.5 s, after the landing.

### Look

Show the velocity arrows of the stone and of the ship's foot.

At t = 0 s the stone and the ship's foot move together at (5, 0) m/s, the stone from (0, 20) m and the foot from the origin.

At t = 2.0182 s the stone reaches the deck, and its x is the foot's x: 10.0912 m along the shore for both. The arrows are of the same length, the stone's horizontal part the ship's own.

### What it shows

Velocities add: the stone's horizontal velocity is the ship's, since no force acts horizontally, and gravity acts only down. So the stone's motion, seen from the ship, is the drop straight down that a stone takes at rest, and the mast's foot is under the masthead at the landing. The figure 10.09 m is the ship's distance covered in the fall: a number about the shore.

### Try

Set the ship's speed to 10 m/s: the stone lands 20.18 m ahead on the shore, and its range relative to the mast is still 0 m. Set the mast to 80 m: the fall takes 4.04 s and the landing moves 40.4 m, still 0 m relative.

### Build it yourself

```python
from engine.tier2_dynamics.units import KILOGRAM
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

Galileo Galilei, *Dialogo sopra i due massimi sistemi del mondo* (1632), Second Day, the ship and the stone from the mast: the argument is Galileo's; the figures are not, and the ones here are chosen (`historical_presets.md`, row for the ship and the stone). The Earth's pull is that of `engine.tier5_gravitation.units`. Simplicio's 10.1 m behind is recorded in the notes (`tier1.md`); it is unverified against Galileo's text in this session.
