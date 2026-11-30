### The question

On the Earth, on the Moon and on Jupiter, a ball is let go from 20 m at the moment a second ball is thrown straight up from the ground at 20 m/s, beneath it. The three worlds pull with very different strengths: 9.82, 1.62 and 24.79 m/s² at their surfaces. On which world do the two balls meet first?

### The calculator's answer

On none: they meet at the same moment on all three. On a world whose pull gives every body the acceleration −g, the dropped ball is at 20 − ½gt² and the thrown one at 20t − ½gt². Their gap is the difference, 20 − 20t: the ½gt² is the same in both and cancels. The gap closes at a steady 20 m/s and is zero at t = 1 s, whatever g is. Where they meet does depend on the world: at 20 − ½g × 1 s², 15.09 m on the Earth, 19.19 m on the Moon and 7.607 m on Jupiter.

### In the scene

A line, stepped every millisecond. For each world a Dropped ball at 20 m at rest and a Thrown ball at 0 m moving up at 20 m/s, both given that world's acceleration: −9.820223 m/s² for the Earth (the planet record's surface pull, G M / R², simulation/uniform_field.py), −1.62422 m/s² for the Moon (the same record) and −24.7865 ± 0.0084 m/s² for Jupiter (the same record: JPL's G M of Jupiter over JPL's equatorial radius, G M / R², with its three-σ range). The record's pull is a still sphere's. Jupiter turns and is flattened, and NASA's Jupiter Fact Sheet prints 23.12 m/s² as the acceleration at the equator at 1 bar and 27.01 m/s² at the pole: the still sphere is 1.67 m/s² above the equatorial figure, a model error far beyond its ± and named here, kept out of the range. The meeting time does not depend on the pull; the meeting place does. Tier 0's bodies have no mass and no cause for their acceleration: it is given, and nothing here says why it is the same for both balls of a world. Three watches ask when each pair meets; the scene stops at 1.2 s.

### Look

At t = 0 s, on each world the dropped ball is at 20 m, at rest, and the thrown ball is at 0 m, moving up at 20 m/s.

At t = 0.5 s, on the Earth the dropped ball is at 18.7749 ± 0.0025 m and the thrown one at 8.77493 ± 0.0025 m (the calculator: 18.7725 and 8.77247 m); on the Moon at 19.7974 ± 0.00041 m and 9.79738 ± 0.00041 m; on Jupiter at 16.9079 ± 0.0073 m and 6.90788 ± 0.0073 m. Each pair is 10.000 m apart, 20 m less 20 m/s × 0.5 s, although each world has pulled its balls a different distance below where they would be with no pull. Each uniform field carries its first omitted term, 2 g_R dh / R over the 20 m fall: 6.17e-5, 3.74e-5 and 1.39e-5 m/s² for the Earth, the Moon and Jupiter, listed at the end of the run.

At t = 1 s, the three meetings are noticed, all at the step ending at 1 s. Each window holds the calculator's 1 s (0.9989 to 1.0011 s for the Earth and the Moon; 0.9979 to 1.0021 s for Jupiter), so each event is validated. At 1 s the meeting places are 15.0948 ± 0.005 m on the Earth, 19.1887 ± 0.00082 m on the Moon and 7.6191 ± 0.017 m on Jupiter, holding the calculator's 15.0899, 19.1879 and 7.6067 m; the Moon's calculated place lies at the lower edge of its range.

At t = 1.2 s, the scene stops. On the Earth the dropped ball is at 12.9353 ± 0.0059 m, moving at −11.7843 m/s, and the thrown one at 16.9353 ± 0.0059 m; on the Moon the pair is at 18.8315 ± 0.00098 m and 22.8315 ± 0.00098 m; on Jupiter at 2.16858 ± 0.021 m and 6.16858 ± 0.021 m, where the calculator gives 2.15371 m. The Jupiter pair's range is the widest, because its pull is the largest: the Euler error grows with the pull. Each pair has met at its 1 s, and the three balls stand at three different heights.

### What it shows

Two bodies that share an acceleration move uniformly relative to each other: their gap obeys the kinematics of no acceleration at all. Seen from the dropped ball, the thrown one rises toward it at a steady 20 m/s on every world. This is the seed of two ideas the later tiers grow. Galileo's: a uniform acceleration shared by everything cannot be seen from within (Tier 2's falling elevator, where an apple floats beside its passenger). And the question this tier cannot answer: why every body on a world is given the same acceleration. Tier 2 answers it, with the equality of the mass that the pull acts on and the mass that resists.

The 2D/3D switch: the falls run along x, the one axis of the line. Set to a plane or to space, each ball keeps y = 0 and z = 0, the sandbox adds those zeros to its readings, and the numbers stay the same.

### Try

Throw the ball on Jupiter at 10 m/s. The prediction is that the pair meets at 2 s, at 20 − 12.3933 × 4 = −29.57 m, below the ground. The run's event window is 2 ± 0.0091 s, validated, and the dropped Jupiter ball reads −29.5483 ± 0.042 m at 2 s. The ground at 0 m stops nothing (A0.31).

Give the Moon's dropped ball the Earth's acceleration. The pair no longer shares one: their gap is 20 − 20t − 4.0980t² metres, with ½ × (9.820223 − 1.62422) = 4.0980 m/s², and the meeting moves to its positive root, 0.85146 s. The run's window is 0.8515 ± 0.00051 s, validated, and holds the prediction.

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
