### The question

On 20 July 1969, at GET 101:36:14.0, Eagle flew 56.4 nmi above the Moon at 5 364.9 ft/s. Its descent engine fired against the motion for 30.0 s and took 76.4 ft/s, 23.29 m/s, off the speed. Half an orbit later Eagle passed its lowest point, near 50 000 ft, where the powered descent to the surface began. How low does that small burn take it, and when?

### The calculator's answer

A burn against the motion at one point of a near-circular orbit makes that point the far end of an ellipse; the near end comes half an orbit later, half of Hohmann's transfer. With r₁ the radius at the burn and v₁ the speed after it, the energy and the angular momentum fix the other apsis: r₂ = r₁ / (2 G M / (r₁ v₁²) − 1). For a point-mass Moon of G M = 4.9028001 × 10¹² m³/s², r₁ = 1 737.4 km + 104.45 km and v₁ = 1 635.22 − 23.29 m/s, the pericynthion comes 18.557 km above the mean sphere, 10.02 nmi, and the half orbit, π √(a³/G M) with a = (r₁ + r₂)/2, takes 3 423.3 s. That is the impulse's answer; the record's burn lasts 30 s.

### In the scene

A flat scene, the Moon centred at the origin (`set_planet("moon", centred=True)`), a point mass of mean radius 1 737.4 km. A 1 kg body stands for Eagle: the record gives the burn by its Δv, so the force is that Δv over 30 s, 0.776 N on 1 kg, fixed along −v at ignition and switched off at 30 s. Eagle's mass fell by about 1 % in the burn; A2.1 holds within that bound. The step is 2 s, under Velocity Verlet, and the run stops when the body crosses the x axis on the far side.

### Look

At t = 0 s, the body is 1 841.85 km from the centre, moving at 1 635.22 m/s across the radius, the speed of the circle there being 1 631.5 m/s.

At t = 30 s, the burn is over: the speed has fallen by 23.29 m/s, and the orbit has turned 0.027 rad.

At t = 3 424 s, the body is on the far side. Its closest approach was 18.572 ± 0.013 km above the mean sphere, 10.03 nmi, 15 m above the impulse's 18.557 km: the 30 s burn spreads the Δv over 0.027 rad of the orbit, and part of it is spent before the far apsis is set.

The evidence row sets 18.572 km beside the record's three readings, 47 400, 50 000 and 52 000 ft, 15.24 ± 0.41 km: 8σ apart, they disagree.

### What it shows

The burn and the half orbit are Kepler's, and the time agrees with the record's: 3 424 s against 3 411.01 s from the burn's ignition to the powered descent's, which began a little before the low point by design. The height does not. Three causes stand outside a point-mass Moon of mean radius: the Apollo lunar heights are measured from the landing site's radius, near 1 735.5 km (TO_READ), where the scene takes the mean radius, about 2 km; the flight-path angle at ignition, which the record does not print; and the Moon's mass concentrations, which moved Columbia's orbit by 2.5 nmi in two days (S2 §7.4.4).

### Try

Double the Δv: the pericynthion falls below the surface. Set the burn to zero: the body circles at 56.4 nmi, a little above the circle's speed, and its low point is where it started.

### Build it yourself

```python
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation.units import MOON_RADIUS

height = decimal("56.4", DIMENSIONLESS) * decimal("1852", METRE)
speed = decimal("5364.9", DIMENSIONLESS) * decimal("0.3048", METRE_PER_SECOND)
burn = decimal("30", SECOND)
scene.set_axes(2)
scene.set_step_size(decimal("2", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("moon", centred=True)
eagle = scene.add_body(
    "Eagle",
    x=Vector2(MOON_RADIUS + height, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, speed),
    mass=decimal("1", KILOGRAM),
)
push = (decimal("23.28672", METRE_PER_SECOND) / burn) * decimal("1", KILOGRAM)
scene.set_force(eagle.id, "descent engine", Vector2(0.0 * NEWTON, -(push / NEWTON) * NEWTON))
scene.schedule_force(eagle.id, burn, "descent engine", None)
scene.stop_when(scene.watch_position(eagle.id, 0.0 * METRE, axis=1))
```

### Sources

R. W. Orloff, *Apollo by the Numbers*, NASA SP-2000-4029 (2000), Apollo 11 Lunar Orbit table; Apollo 11 Mission Report, MSC-00171 (1969), §5.1 and Table 5-II; W. Hohmann, *Die Erreichbarkeit der Himmelskörper* (1925). Derivation: `docs/notes/tier_notes/tier5.md`, "Eagle's descent orbit: half a Hohmann ellipse".
