### The question

A car that hits a wall must lose all its momentum, whatever its front is made of: 1500 kg at 56 km/h carries 23 333 kg m/s, and the wall's impulse must take all of it. A rigid car would lose it in an instant, under an infinite force. Why does a car built to crumple protect the people inside, and by how much?

### The calculator's answer

The impulse is fixed, J = m u. The force is the impulse spread over the time the front takes to crush, so the longer the crush, the smaller the force. A front that crushes like a spring of stiffness k pushes with F = k d at a crush d. The car's motion against it is half a swing at ω = √(k / m): its speed is u cos ω t and its crush (u / ω) sin ω t, so

d_max = u √(m / k),   F_max = k d_max = u √(k m),   a_max = F_max / m = u √(k / m) = u² / d_max,

reached at a quarter swing, t = (π / 2) √(m / k). The deceleration a passenger belted to the car feels is a_max at the deepest crush. For a given crush distance the elastic front is not the gentlest. A front that pushes with a constant force over the same distance stops the car at a = u² / (2 d), half the elastic peak: that is the ideal crumple zone's target, a force that rises at once and holds steady while the front folds.

At u = 56 km/h = 15.5556 m/s, the speed of the US frontal test into a rigid barrier, and m = 1500 kg:

| Front | k | d_max | Time to stop | F_max | a_max |
| --- | --- | --- | --- | --- | --- |
| Stiff | 3.6 × 10⁷ N/m | 0.10041 m | 10.14 ms | 3.6148 MN | 2409.9 m/s², 245.7 g |
| Crumple zone | 10⁶ N/m | 0.60246 m | 60.84 ms | 0.60246 MN | 401.6 m/s², 40.96 g |
| Constant force, 0.60246 m | | 0.60246 m | 77.46 ms | 0.30123 MN | 200.8 m/s², 20.48 g |

g here is the standard 9.80665 m/s², the unit decelerations are quoted in. The rigid car is the limit k → ∞: d_max and the time go to zero, and F_max to infinity as √k.

### In the scene

A flat scene seen from above, the road's push and the planet's pull balancing and left out, stepped every 0.1 ms by velocity Verlet. Two 1500 kg cars as points, each 1 mm short of a wall at 15.5556 m/s, computed in the build as 56 × 1000 m / 3600 s. Each wall is a Hooke contact spring with the car (A9.12), stiff for one car and soft for the other. A watch catches each car at v = 0, its deepest crush. The front is elastic: after the deepest crush it pushes the car back out. A real front folds and keeps the energy as heat and bent steel, and the scene leaves that out.

### Look

At t = 0.0102 s. The stiff car has crushed 0.100411 m and moves at 0.0088 m/s, nearly stopped. Its wall pushes with 3.6 × 10⁷ × 0.100411 = 3.6148 MN, and its deceleration is 2410 m/s², 245.7 g. The crumple car has slowed only to 15.0259 m/s, 0.155873 m into its front.

At the watched moments the cars stop: the stiff one in the window 0.01025 ± 5 × 10⁻⁵ s, the crumple car at 0.06095 ± 5 × 10⁻⁵ s. Each window holds the 0.064 ms the car needs to cross its 1 mm gap plus its quarter swing, 10.20 ms and 60.90 ms.

At t = 0.0609 s. The crumple car has crushed 0.602464 m and moves at 0.00038 m/s. Its wall pushes with 0.602464 MN: 401.6 m/s², 40.96 g, six times less than the stiff car's, from a crush six times longer.

At t = 0.13 s. Both cars have bounced back at −15.5556 m/s, since the fronts give back all they stored. The system's momentum, both cars together, went from 46 667 to −46 667 kg m/s, as the walls pushed from outside (the Laws table names them), and its energy, 362 963 J, is kept.

### What it shows

The wall's impulse is the same for every front; the front chooses the time it takes. Stretching the crush from 0.1 m to 0.6 m cuts the peak deceleration from 246 g to 41 g, and a front that holds its force steady would halve that again, to 20.5 g over the same 0.6 m. That is why crumple zones are designed to fold progressively at a near-constant force, and why the passenger compartment is made stiff: the people inside ride the car's deceleration, and the belt and airbag add their own few tenths of a metre of crush.

A real car's front is plastic: it does not bounce back, and the 363 kJ ends as heat and deformed metal. Measured barrier tests give peak decelerations of tens of g over crushes near half a metre; their figures are not traced here (`docs/project/sources/TO_READ.md`), so the scene sets none beside its run.

### Try

Halve the crumple car's stiffness to 5 × 10⁵ N/m: d_max grows by √2 to 0.852 m and a_max falls by √2 to 29.0 g. Run at 64 km/h, Euro NCAP's test speed: every crush and every peak grows by 64/56 = 1.143.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_integrator("velocity verlet")
speed = decimal("56", DIMENSIONLESS) * decimal("1000", METRE) / decimal("3600", SECOND)
for row, y, stiffness in (("Stiff front", "2", "36000000"), ("Crumple zone", "-2", "1000000")):
    car = scene.add_body(
        row,
        x=Vector2(decimal("-0.001", METRE), decimal(y, METRE)),
        v=Vector2(speed, 0.0 * METRE_PER_SECOND),
        mass=decimal("1500", KILOGRAM),
    )
    scene.add_contact_spring(
        f"{row} wall",
        car.id,
        decimal("1", METRE),
        anchor=Vector2(decimal("1", METRE), decimal(y, METRE)),
        stiffness=decimal(stiffness, STIFFNESS),
    )
    scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND, axis=0)
scene.stop_at_time(decimal("0.13", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (impulse and collisions); the BIPM SI Brochure (2019), the standard acceleration of gravity, 9.80665 m/s², a definition; the test speeds, 56 km/h (US NCAP, full frontal) and 64 km/h (Euro NCAP, offset), as test protocols name them, their documents unread here.
