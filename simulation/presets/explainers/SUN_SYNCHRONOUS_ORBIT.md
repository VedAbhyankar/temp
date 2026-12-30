### The question

A satellite that photographs the ground wants the same light on every pass: it should cross each latitude at the same local time all year. The Sun moves east along the sky by 360° in a tropical year, 0.98565° a day. An orbit's plane is fixed about a sphere, so the Sun would sweep round it. Can the Earth's bulge turn the plane east at the Sun's pace?

### The calculator's answer

J₂ turns the node at dΩ/dt = −(3/2) n J₂ (a_E/a)² cos i. A prograde orbit, cos i > 0, turns west; tilted past 90°, cos i < 0, it turns east. Setting the rate to the Sun's, 2π over 365.24219 days of 86 400 s (Explanatory Supplement, 3rd ed., 2013),

cos i = −(dΩ/dt) / ((3/2) n J₂ (a_E/a)²).

For a circle 700 km above the equatorial radius, a = 7 078.1366 km, i = 98.19°, and the formula's rate is 0.9857 ± 0.0069 °/day, its range what the first order leaves out.

### In the scene

Three axes, the Earth centred and oblate (A5.46), the pull −∇Φ by the calculus's `gradient` (the potential formulation). A 1000 kg body starts at the ascending node on the x axis at the speed of a circle there, tilted 98.19°. Velocity Verlet steps every 2.5 s, and the run stops at the descending node.

### Look

At t = 0 s, the node line points along x, and the orbit's plane leans 8.19° past the pole.

At t = 2 967.5 s, the body crosses the equator going south. The node has turned east at 0.9852 ± 0.0103 °/day, 0.0004 °/day from the formula's 0.9857 ± 0.0069.

The evidence row sets the run's rate beside the mean Sun's measured pace, 0.98565 °/day from the tropical year: the run's range holds it, and they agree. The formula's rate is not set there, since the tilt was chosen by it to meet the pace.

### What it shows

The bulge is put to use. A tilt of 98.19° at 700 km makes the node keep pace with the mean Sun, so the angle between the orbit's plane and the Sun's direction stays the same through the year, up to the Sun's own unevenness (the equation of time, at most 16 minutes). The Earth's oblateness, 0.1 % of its pull, does the work no engine could afford.

### Try

Lower the orbit to 400 km: n and (a_E/a)² grow, and the tilt that keeps pace falls to 97.03°. Raise it to 6 000 km: cos i would have to be below −1, and no orbit there keeps pace.

### Build it yourself

```python
from mathematics import angles
from mathematics.core.units_dynamics import KILOGRAM
from mathematics import calculus
from physics.gravitation import oblate
from physics.gravitation.fields import PlanetField
from physics.gravitation.units import EARTH_EQUATORIAL_RADIUS, EARTH_GM, EARTH_J2

day = decimal("86400", SECOND)
pace = 2.0 * angles.PI / (decimal("365.24219", DIMENSIONLESS) * day)
a = EARTH_EQUATORIAL_RADIUS + decimal("700e3", METRE)
tilt = oblate.inclination_for(pace, EARTH_GM, a, EARTH_J2, EARTH_EQUATORIAL_RADIUS)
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

IERS Conventions (2010), Table 1.1; S. E. Urban and P. K. Seidelmann (eds.), *Explanatory Supplement to the Astronomical Almanac*, 3rd ed. (2013); Y. Kozai, *Astron. J.* 64, 367 (1959). Derivation: `docs/notes/tier_notes/tier5.md`, "The oblate Earth: J2".
