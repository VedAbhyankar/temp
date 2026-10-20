### The question

A GPS satellite's clock runs in two fields at once: it stands higher in the Earth's potential, where clocks run faster, and it moves faster, where clocks run slower. Which effect is larger, and what is the daily net that the satellites' clocks are corrected for?

### The calculator's answer

Over one day, T = 86 400 s, the satellite's clock on its circular orbit of radius a = 26 561.75 km gains on a clock on the ground by the height's share and loses by its own speed's share. Ashby's rate offset is set against a clock on the geoid, which turns with the Earth, so the ground clock here stands on the equator, at Ashby's a₁ = 6 378 137 m, and moves at ω_E a₁ = 465.1 m/s with ω_E = 7.292115 × 10⁻⁵ rad/s.

The height's share is (G M/c²)(1/a₁ − 1/a) T, with G M = 3.986004418 × 10¹⁴ m³/s². It is 5.28378 × 10⁻¹⁰ of the time, 45.652 μs a day.

The speed's share is v²/(2c²) T with v² = G M/a for the satellite, that is 8.3485 × 10⁻¹¹ of the time, 7.213 μs a day. The ground clock's own speed, from the Earth's rotation, costs it 1.2034 × 10⁻¹², 0.104 μs a day, which the satellite gains. The reference for the speeds is therefore a clock at rest on the turning equator; a clock held still in space is a different reference, and it is set beside this one below. The two speeds are compared against the same turning ground.

The net, from the weak-field clock's path integrals (A15a.4), is 4.46096 × 10⁻¹⁰, 38.543 μs a day. Each clock keeps its distance and its speed, so each integrand is constant, its second derivative is 0, and the range is proven: the rounding alone. Ashby (2003) gives the rate offset as 4.4647 × 10⁻¹⁰ (equation 35), 38.575 μs a day. The speeds alone, with the ground turning, give 7.109 μs a day.

### In the scene

A satellite clock, a body of 1 kg in the Earth's pull at the orbit's radius with the circular speed along its tangent, and a ground clock at rest on the surface. The planet's pull, G M from the record, turns the satellite on its orbit: it stays at 26 561.75 km from the Earth's centre, rising by at most 1.0 km over the day (about 4 × 10⁻⁵ of its radius, the integrator's step error at 60 s), within the test's bound of 0.1 %. The scene steps every 60 s with velocity Verlet, the integrator the satellites of Tier 5 use, for one day.

The satellite is not yet a relativistic body of the Scene, so its clock is not read from the run. Its clock would be the Scene's proper time, which Tier 15a's weak field now supplies (A15a.5), but a relativistic body's declared error grows with each step: the planet's pull varies across the step, and the enclosure carries that forward. At the 60 s step the satellite's range is 9.3 m after the first step and 10^6 m after 25 steps, so the day-long run cannot be stated. The enclosure that stops the growth is Tier 5's Lohner-type method, on the sweep's backlog. The day's gains here therefore come from the path integrals along the orbit and along the turning equator.

### Look

At the end of the day the satellite has turned 2.0055 times about the Earth, the period being 11.97 hours (2π √(a³/GM) = 43 083 s), and the scene's trace draws that orbit.

Tier 15a's path integrals give the satellite clock 38.543 μs a day ahead of the ground clock on the turning equator. Ashby's offset, read as the same gain, is 38.575 μs. The two differ by 0.032 μs a day, 3.75 × 10⁻¹³ of the time. That is the Earth's quadrupole term in Ashby's geoid potential, G M J₂/(2 a₁ c²) = 3.764 × 10⁻¹³ (equation 18), 0.0325 μs a day: the point mass of A15a.2 leaves it out. The orbit's eccentricity adds a periodic term with no daily mean (Ashby's e sin E), and the Sagnac correction applies to signals between clocks and leaves their rates alone, so neither enters the offset. Ashby's figure carries no uncertainty, so the comparison is not in standard uncertainties.

The speed-only figure, 7.109 μs a day, is the satellite's speed share (7.213 μs) less the turning ground's (0.104 μs). A ground clock held at rest in space, which does not turn with the Earth, would show 7.213 μs instead: the difference is the rotation, and the reference here includes it.

A ground clock at rest at the Earth's mean radius, 6 371 008.8 m, gives 38.506 μs a day instead: its larger height share (+0.067 μs) and its missing rotation (−0.104 μs) and quadrupole (−0.0325 μs) leave it 0.069 μs short.

### What it shows

The orbit is taken circular. Ashby's section 5 gives the eccentricity term of a satellite of e = 0.01 as about 23 ns at most; the constellation's own e is not printed in that source, so the figure is illustrative. The term is periodic over the orbit, and its largest size, 2 √(G M a) e / c², is 22.9 ns, against the daily gain's 38.5 μs: a term of 0.06 % of the day's gain, which the circular calculation leaves out.


The height's share is about six times the satellite's speed's share, and the two signs are opposite. Tier 13b alone, with the speeds and no height, predicts a satellite clock running slow by 7.1 μs a day. The height's share is what the satellites' clocks gain on the ground, and the speed's share is what they lose.

### Try

Load [Pound and Rebka's tower](preset:POUND_REBKA_1960), the same weak field at 22.5 m, where the height's share is 2.46 × 10⁻¹⁵ and the speed's share vanishes.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import sqrt
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS

ORBIT = decimal("26561750", METRE)
speed = sqrt(EARTH_GM / ORBIT)
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.set_planet("earth")
scene.add_body("Satellite clock", Vector2(0.0 * METRE, ORBIT - EARTH_RADIUS),
               Vector2(speed, 0.0 * METRE_PER_SECOND), mass=decimal("1", KILOGRAM))
scene.add_object("Ground clock", Vector2(0.0 * METRE, decimal("0", METRE)),
                 Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                 Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("86400", SECOND))
```

### Sources

N. Ashby, "Relativity in the Global Positioning System", Living Rev. Relativ. 6, 1 (2003), https://link.springer.com/article/10.12942/lrr-2003-1; equation (35) for the rate offset, equation (18) for the geoid's potential and its quadrupole term, section 9 for the semi-major axis and the equatorial radius, as simulation/datasets/relativity.py records them.

The data: simulation/datasets/relativity.py (GPS figures). The engine: engine/tier15a_clocks_in_gravity/clocks.py, proper_time_along.
