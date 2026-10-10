### The question

Apollo 11 stood on Pad 39A at 28.4470° N geocentric, 80.6041° W (Orloff, *Apollo by the Numbers*, liftoff row). The record gives its space-fixed speed at liftoff as 1 340.7 ft/s, 408.645 m/s, before the engines had moved it more than a few centimetres. Where does a rocket on its pad get 409 m/s?

### The calculator's answer

The Earth turns about its pole at Ω = 7.292115 × 10⁻⁵ rad/s (IERS 2010), and every place on it moves at Ω k × x, x its place from the centre and k the pole's direction. The size is Ω r cos ψ, r the distance from the centre and ψ the geocentric latitude, since |k × x| is the distance from the axis. On the WGS 84 ellipsoid the pad's r is a b / √(b² cos² ψ + a² sin² ψ) = 6 373 265.8 m, so

v = 7.292115 × 10⁻⁵ × 6 373 265.8 m × cos 28.4470° = 408.632 m/s, eastward.

### In the scene

Three axes, the Earth centred at the origin and turning about z (`set_planet("earth", turning=True, centred=True)`, A5.45). `Scene.ground_place` puts a 1 kg body at the pad's latitude and longitude, at the ellipsoid's radius, and gives it the velocity the turning carries it at. The body is taken out of the Earth's pull and has no ground under it, so after its first moment it moves in a straight line. The run lasts 1 s at a step of 1 s.

### Look

At t = 0 s, the body is at (914 842, −5 528 565, 3 035 877) m and moves at (403.149, 66.711, 0) m/s, 408.632 m/s along the ground, at right angles to its place. `planet_fixed` reads it in the Earth's frame at rest, its velocity zero within 1.1 × 10⁻⁴ m/s; the frame adds the centrifugal pull Ω² r cos ψ = 0.0298 m/s², straight out from the axis, and no Coriolis pull.

At t = 1 s, the body has gone 408.6 m in a straight line. The Earth's frame now reads it moving at 0.0298 m/s outward from the axis, the centrifugal pull times one second, with a Coriolis pull of 4.3 × 10⁻⁶ m/s² from that small speed: the ground that held it is gone, and the turning frame sees it drift off.

The evidence row sets 408.632 ± 0.0001 m/s beside the record's 408.645 m/s, σ 0.0088 m/s from the printed digits (a lower bound on the true σ): 1.5σ apart, they agree.

### What it shows

The pad's speed is the frame change itself: v = Ω k × x, and in the frame that turns with the Earth it is zero. A rocket launched east keeps it, so a parking orbit needs 7 800 m/s less 409 m/s from the engines. A pad nearer the equator gains more: at 5.2° N (Kourou) Ω r cos ψ = 463 m/s.

### Try

Stop the Earth turning (`set_planet("earth", centred=True)`): the pad has no speed, and the launch needs 409 m/s more. Move the pad to the equator, latitude 0: 465.1 m/s on the equatorial radius.

### Build it yourself

```python
import math

from engine.tier1_vectors import angles
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_RADIUS

a, b = 6378137.0, 6378137.0 * (1.0 - 1.0 / 298.257223563)  # WGS 84
psi = math.radians(28.4470)
reach = a * b / math.sqrt((b * math.cos(psi)) ** 2 + (a * math.sin(psi)) ** 2)
scene.set_axes(3)
scene.set_step_size(decimal("1", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth", turning=True, centred=True)
x, v = scene.ground_place(
    angles.degrees(decimal("28.4470", DIMENSIONLESS)),
    angles.degrees(decimal("-80.6041", DIMENSIONLESS)),
    Quantity(reach, METRE, radius=0.05) - EARTH_RADIUS,
)
pad = scene.add_body("Pad 39A", x=x, v=v, mass=decimal("1", KILOGRAM))
scene.unregister("planet", pad.id)
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

R. W. Orloff, *Apollo by the Numbers*, NASA SP-2000-4029 (2000), Apollo 11 Ascent table; IERS Conventions (2010), Table 1.2; NIMA TR8350.2 (2000), WGS 84. Derivation: `docs/tier_notes/tier5.md`, "The turning Earth: a frame centred on the planet".
