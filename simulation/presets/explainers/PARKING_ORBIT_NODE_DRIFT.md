### The question

Apollo 11 coasted in a parking orbit 6 562.8 km from the Earth's centre, tilted 32.52° to the equator, for 2.64 hours before the burn to the Moon. About a sphere that orbit's plane stays where it was set. The Earth bulges at the equator. Does the bulge move the orbit, and by how much?

### The calculator's answer

The bulge's pull, the J₂ term of the Earth's potential, Φ = −(G M/r)[1 − J₂ (a_E/r)² P₂(sin φ)], has a part across the orbit's plane. It turns the plane about the pole, and the line of nodes, where the orbit crosses the equator, swings round. Averaged over an orbit (Gauss's planetary equations; Kozai 1959),

dΩ/dt = −(3/2) n J₂ (a_E/p)² cos i.

With J₂ = 1.0826359 × 10⁻³ and a_E = 6 378 136.6 m (IERS 2010), n = 1.18753 × 10⁻³ rad/s and i = 32.52°, it is −7.603 ± 0.062 °/day, the range being what the first-order formula leaves out, 8 J₂ (a_E/p)² of itself. Over 2.64 h the node moves 0.84° west.

### In the scene

Three axes, the Earth centred at the origin with its J₂ (`set_planet("earth", centred=True)`, `set_oblateness(2)`, A5.46), the pull −∇Φ by the calculus's `gradient` (the potential formulation). A 1000 kg body starts at the ascending node on the x axis, moving at the speed of a circle there, v² = r |g|, with J₂'s pull at the equator, tilted 32.52°. Velocity Verlet steps every 2.5 s, n h = 3.0 × 10⁻³ rad, and the run stops at the descending node, where z crosses zero.

### Look

At t = 0 s, the node line, k × (x × v), points along x.

At t = 2 642.5 s, the body crosses the equator going south. The node line has turned west: read between the two nodes and widened by the node's short-period swing (`nodes.read_turn`), the node's rate is −7.594 ± 0.057 °/day.

The formula gives −7.603 ± 0.062 °/day: 0.009 °/day apart, within both proven ranges, they agree. No measured rate of Apollo 11's node is held, so the preset has no evidence row.

### What it shows

The node's turn is the bulge's torque on the orbit, averaged: the instantaneous rate swings as sin² u through every orbit, zero at the nodes, and the average is the formula. A run at 10 s a step declares ± 0.52 °/day and one at 5 s ± 0.153: the step map's error falls nearly as h², and at 2.5 s the run's ± 0.057 is below the formula's own range.

### Try

Turn the bulge off (`set_oblateness(0)`): the node stays where it was. Tilt the orbit to 90°: cos i = 0 and the node stays. Tilt it past 90°: the node turns east.

### Build it yourself

```python
from engine.tier1_vectors import angles
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import calculus
from engine.tier5_gravitation.fields import PlanetField

a = decimal("6562.8e3", METRE)
tilt = angles.degrees(decimal("32.52", DIMENSIONLESS))
start = Vector3(a, 0.0 * METRE, 0.0 * METRE)
pull = PlanetField("earth", 3, "potential", centred=True, degree=2).field_at(start)
speed = calculus.sqrt(a * pull.magnitude())
scene.set_axes(3)
scene.set_step_size(decimal("2.5", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth", centred=True)
scene.set_oblateness(2)
scene.set_formulation("planet", "potential")
body = scene.add_body(
    "Satellite",
    x=start,
    v=Vector3(0.0 * METRE_PER_SECOND, speed * angles.cos(tilt), speed * angles.sin(tilt)),
    mass=decimal("1000", KILOGRAM),
)
scene.stop_when(scene.watch_position(body.id, 0.0 * METRE, axis=2))
```

### Sources

IERS Conventions (2010), Table 1.1; Y. Kozai, *Astron. J.* 64, 367 (1959); D. Brouwer, *Astron. J.* 64, 378 (1959); `docs/plans/mission.md`, item 9. Derivation: `docs/tier_notes/tier5.md`, "The oblate Earth: J2".
