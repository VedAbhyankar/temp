### The question

On the Earth, on the Moon and on Jupiter, a ball is let go from 20 m at the moment a second ball is thrown straight up from the ground at 20 m/s, beneath it. The three worlds pull with very different strengths: 9.82, 1.62 and 24.79 m/s² at their surfaces. On which world do the two balls meet first?

### The calculator's answer

On none: they meet at the same moment on all three. On a world whose pull gives every body the acceleration −g, the dropped ball is at 20 − ½gt² and the thrown one at 20t − ½gt². Their gap is the difference, 20 − 20t: the ½gt² is the same in both and cancels. The gap closes at a steady 20 m/s and is zero at t = 1 s, whatever g is. Where they meet does depend on the world: at 20 − ½g × 1 s², 15.09 m on the Earth, 19.19 m on the Moon and 7.605 m on Jupiter.

### In the scene

A line, upright, stepped every millisecond. For each world a Dropped ball at 20 m at rest and a Thrown ball at 0 m moving up at 20 m/s, both given that world's acceleration: −9.820223 m/s² for the Earth (the planet record's surface pull, G M / R², simulation/uniform_field.py), −1.62422 m/s² for the Moon (the same record) and −24.79 m/s² for Jupiter (NASA's fact sheet; the code holds no Jupiter record, so its pull is a literal). Tier 0's bodies have no mass and no cause for their acceleration: it is given, and nothing here says why it is the same for both balls of a world. Three watches ask when each pair meets; the scene stops at 1.2 s.

### Look

At t = 0.5 s, on the Earth the dropped ball is at 18.7749 ± 0.0025 m and the thrown one at 8.77493 ± 0.0025 m (the calculator: 18.7725 and 8.77247 m); on the Moon at 19.7974 ± 0.00041 m and 9.79738 ± 0.00041 m; on Jupiter at 16.9074 ± 0.0062 m and 6.90745 ± 0.0062 m. Each pair is 10.000 m apart, 20 m less 20 m/s × 0.5 s, although each world has pulled its balls a different distance below where they would be with no pull.

At t = 1 s, the three meetings are noticed, all at the step ending at 1 s. Each window holds the calculator's 1 s (0.9989 to 1.0011 s for the Earth and the Moon; 0.9979 to 1.0021 s for Jupiter), so each event is validated. At 1 s the meeting places are 15.0948 ± 0.005 m on the Earth, 19.1887 ± 0.00082 m on the Moon and 7.6174 ± 0.013 m on Jupiter, holding the calculator's 15.0899 and 7.605 m, and the Moon's 19.1879 m at the lower edge of its range.

### What it shows

Two bodies that share an acceleration move uniformly relative to each other: their gap obeys the kinematics of no acceleration at all. Seen from the dropped ball, the thrown one rises toward it at a steady 20 m/s on every world. This is the seed of two ideas the later tiers grow. Galileo's: a uniform acceleration shared by everything cannot be seen from within (Tier 2's falling elevator, where an apple floats beside its passenger). And the question this tier cannot answer: why every body on a world is given the same acceleration. Tier 2 answers it, with the equality of the mass that the pull acts on and the mass that resists.

### Try

Throw the ball on Jupiter at 10 m/s: the pair meets at 2 s, but by then the dropped ball has fallen through the ground, and so has the meeting, at 20 − 12.395 × 4 = −29.58 m: the ground at 0 m stops nothing (A0.31). Give the Moon's dropped ball the Earth's acceleration: the pair no longer shares one, their gap is 20 − 20t − 4.0979t² metres, ½ × (9.82 − 1.62422) = 4.0979 m/s², and the meeting moves to its positive root, 0.85146 s.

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
worlds = (
    ("Earth", -surface_pull("earth")),
    ("Moon", -surface_pull("moon")),
    ("Jupiter", decimal("-24.79", METRE_PER_SECOND_SQUARED)),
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

NASA Space Science Data Coordinated Archive, *Moon Fact Sheet* and *Jupiter Fact Sheet* (surface gravity 1.62 and 24.79 m/s²); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion under constant acceleration) and Lec. 4 (free-falling reference frames).
