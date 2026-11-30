### The question

A ship sails at a steady speed, and a stone is let go from the masthead, 20 m above the deck. Where does it land? Simplicio's expectation, as the notes record it, is that the stone falls about 10 m behind the mast's foot. Galileo's *Dialogue* (1632, Second Day, p. 148) gives two figures, each marked "v.g." (*verbi gratia*, for example) as an illustration and not a measurement: Sagredo lets the stone take "due battute di polso", two beats of the pulse, to fall from the masthead, and the ship go "venti braccia", twenty braccia, in that time. Read with a braccio of 0.5506 to 0.5836 m and a pulse of 60 to 120 beats a minute (a range chosen here; the page gives no rate), they make a ship of 5.506 to 11.672 m/s and a mast of 4.9 to 19.6 m under the Earth's pull. The page gives no mast's height and no ship's speed. The 5 m/s and the 20 m here are chosen, each a little outside those ranges.

### The calculator's answer

The stone is let go with the ship's velocity, so in the shore's frame it starts at (0, 20) m moving at (5, 0) m/s. Under the Earth's pull, g = G M / R² = 9.8202 m/s², it falls the 20 m in t = √(2 × 20 / g) = 2.01822 s. In that time it moves 5 × 2.01822 = 10.0912 m along the shore.

The mast's foot moves with the ship, so at the same moment it is at 5 × 2.01822 = 10.0912 m too. The stone lands at the foot: its horizontal range relative to the mast is 0 m, in the ship's frame and the shore's. Measured from the point on the shore under the mast at the release, the stone lands 10.09 m ahead, where the foot has gone.

### In the scene

A flat scene under the Earth's pull (`scene.set_planet("earth")`), with a path, the Ship's mast foot, at 5 m/s from the origin, and a stone of 1 kg, the Stone from the masthead, let go at (0, 20) m with the ship's velocity. A watch asks when the stone reaches y = 0 m. The scene stops at 2.5 s, after the landing.

### Look

Show the velocity arrows of the stone and of the ship's foot.

At t = 0 s, the stone and the ship's foot move together at (5, 0) m/s, the stone from (0, 20) m and the foot from the origin. The run reads the stone's place as (0, 20) m and the foot's as (0, 0) m, both with velocity (5, 0) m/s. The system's mechanical energy, the stone's and the planet's together, is 208.904 ± 1.3e-6 J at the start.

At t = 2.019 s, the step ending here notices the stone's landing on the deck. Its window is 2.019 ± 0.0011 s, and the calculator's landing is at 2.01823 s, which the window holds, so the event is validated. The stone is at (10.095 ± 2.4e-8, |y| ≤ 0.016) m, and the foot is at the same x, 10.095 m, since 5 m/s for 2.019 s is 10.095 m. The run's velocity arrows are the same length at this step: the stone has (5, −19.8269 ± 6.7e-7) m/s and the foot (5, 0) m/s. The arrows differ only in the stone's downward part, which is 19.83 m/s at this moment. The calculator's landing x is 10.0912 m, the foot's place at 2.01823 s.

At t = 2.5 s, the run stops by its own stop, after the landing. The stone is at (12.5 ± 3.7e-8, −10.6758 ± 0.013) m, with its height below the deck because the run has no floor. The foot is at (12.5 ± 5.4e-15, 0) m. The two x places agree to 4e-8 m, so the stone lands under the foot.

### What it shows

Velocities add: the stone's horizontal velocity is the ship's, since no force acts horizontally, and gravity acts only down. So the stone's motion, seen from the ship, is the drop straight down that a stone takes at rest, and the mast's foot is under the masthead at the landing. The figure 10.09 m is the ship's distance covered in the fall: a number about the shore.

The 2D/3D switch: this preset is in two axes, x along the ship's course and y up, the plane of the fall. Switching to 3D keeps every body in the plane z = 0 and places a new body there.

### Try

Set the ship's speed to 10 m/s: the stone lands 20.18 m ahead on the shore, and its range relative to the mast is still 0 m. The run of this change gives the stone's landing at 2.019 ± 0.0011 s, validated, with its place at (25 ± 7.3e-8, −10.6758 ± 0.013) m at 2.5 s, its x equal to the foot's.

Set the mast to 80 m: the fall takes 4.04 s, and the landing moves the ship 20.2 m, 5 m/s for 4.04 s, still 0 m relative. The run of this change gives the landing at 4.037 ± 0.0011 s, validated, and the stone at (20.4999 ± 9.8e-8, −2.51713 ± 0.021) m at 4.1 s.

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
