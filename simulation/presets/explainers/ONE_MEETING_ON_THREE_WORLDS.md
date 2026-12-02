### The question

On the Earth, on the Moon and on Jupiter, a ball is let go from 20 m at the moment a second ball is thrown straight up beneath it at 20 m/s. The three worlds pull at 9.82, 1.62 and 24.79 m/s² at their surfaces. On which world do the balls meet first?

### The calculator's answer

On none: they meet at the same moment on all three. With a pull g, the dropped ball is at 20 − ½gt² and the thrown one at 20t − ½gt²; the ½gt² cancels from their gap, 20 − 20t, which is zero at t = 1 s whatever g is. The place does depend on the world: 20 − ½g × (1 s)², 15.09 m on the Earth, 19.19 m on the Moon and 7.61 m on Jupiter.

### In the scene

For each world a Dropped ball at 20 m at rest and a Thrown ball at 0 m rising at 20 m/s, both given that world's surface pull G M / R² from the planet record. Watches mark the three meetings; the run stops at 1.2 s. The step is 1 ms.

### Look

At t = 0 s, on each world the dropped ball hangs at 20 m and the thrown one leaves the ground at 20 m/s.

At t = 0.5 s, each pair is 10 m apart, though each world has pulled its balls a different distance: the Earth's pair stands at 18.77 and 8.77 m, the Moon's at 19.80 and 9.80 m, Jupiter's at 16.91 and 6.91 m.

At t = 1 s, all three pairs meet in the same step: at 15.09 m on the Earth, 19.19 m on the Moon and 7.62 m on Jupiter. On Jupiter the thrown ball is already falling, at 4.79 m/s: it passed its top at 0.81 s.

At t = 1.2 s, the run stops, each pair 4 m apart again, the thrown ball now above the dropped one.

### What it shows

Two bodies that share an acceleration move uniformly relative to each other: seen from the dropped ball, the thrown one approaches at a steady 20 m/s on every world. A uniform pull shared by everything cannot be seen from within, the seed of Tier 2's falling elevator; and Tier 0 cannot say why every body on a world is given the same pull, which Tier 2 answers with the equality of the two masses.

### Try

Give the Moon's dropped ball the Earth's pull: the pair no longer shares an acceleration, their gap is 20 − 20t − 4.098t², and the meeting moves to 0.851 s.

### The measurement

The pulls come from the record's G M and radius: Jupiter's, 24.7865 ± 0.0084 m/s², from JPL's G M (126 686 531.9 ± 0.42 km³/s²) over its equatorial radius (71 492 ± 4 km). NASA's Jupiter Fact Sheet prints 23.12 m/s² at the equator at 1 bar: the planet turns and is flattened, and the still sphere's figure is 1.67 m/s² above it, a model error far beyond its ±. The meeting time is untouched; Jupiter's meeting place moves by ½ × 1.67 m/s² × (1 s)² = 0.8 m.

### Where the model stops

Each world is a still sphere with a uniform pull over the 20 m (A0.14) and no air; Jupiter has no ground at all at the level of its 1 bar surface.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
scene.carry_model_error(
    "the uniform field over the Earth's fall",
    uniform_field_model_error(decimal("20", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the uniform field over the Moon's fall",
    uniform_field_model_error(decimal("20", METRE), "moon"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the uniform field over Jupiter's fall",
    uniform_field_model_error(decimal("20", METRE), "jupiter"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
worlds = (
    ("Earth", -surface_pull("earth")),
    ("Moon", -surface_pull("moon")),
    ("Jupiter", -surface_pull("jupiter")),
)
for world, pull in worlds:
    dropped = scene.add_object(
        f"Dropped on {world}",
        x=decimal("20", METRE),
        v=0.0 * METRE_PER_SECOND,
        a=pull,
    )
    thrown = scene.add_object(
        f"Thrown on {world}",
        x=0.0 * METRE,
        v=decimal("20", METRE_PER_SECOND),
        a=pull,
    )
    scene.watch_meeting(dropped.id, thrown.id)
scene.stop_at_time(decimal("1.2", SECOND))
```

### Sources

NASA Space Science Data Coordinated Archive, *Moon Fact Sheet* (surface gravity 1.62 m/s²); JPL Solar System Dynamics, the planetary satellite physical parameters (JUP365's G M of Jupiter, 126686531.9 ± 0.42 km³ s⁻²) and the planetary physical parameters (Jupiter's equatorial radius, 71492 ± 4 km, citing Archinal et al. 2018), both retrieved 2026-10-21, giving 24.7865 ± 0.0084 m/s²; NASA's *Jupiter Fact Sheet* (last updated 2 October 2024) prints 25.92 m/s² as its mean gravity at 1 bar, a different definition, and is not the source of the pull; MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion under constant acceleration) and Lec. 4 (free-falling reference frames).
