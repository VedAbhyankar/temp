**The question.** Tiers 2 and 3 drop balls in a uniform field, g = 9.8 m/s² pointing down, and give a ball h metres up the potential energy m g h. Newton's law says the Earth pulls with G M m / r², weaker the higher the ball, and gives it the potential energy −G M m / r. How can m g h be the potential energy of gravitation? Drop two 1 kg balls side by side from 490 m, one under each law, and compare.

**The calculator's answer.** The Earth's potential, φ = −G M / r in J/kg, expands in the height h above its surface, r = R + h:

φ(R + h) = −G M / R + g h − g h² / R + g h³ / R² − …,  with g = G M / R².

The first term is a constant, and a constant added to a potential changes no force, since the force is −∇ of the potential energy. The second is the uniform field's potential, g h: in vector form φ = −g · x with g = (0, −g), so U = −m g · x = +m g y. The minus sign belongs to the vector form, where g points down. So the uniform field is Newton's to first order in h / R. For the Earth, M = 5.972 × 10²⁴ kg and R = 6371 km, g = G M / R² = **9.819973 ± 0.00022 m/s²**, its range G's 22 parts per million. The presets' 9.8 is the standard 9.80665 m/s² rounded: a convention fixed in 1901, near the fall measured at sea level at 45° of latitude, which folds in the Earth's spin and its flattening. Newton's law for a sphere at rest gives 9.82.

While h < R the rest of the series alternates in sign with shrinking terms, so what g h leaves out is at most g h² / R. For the 1 kg ball at 490 m, Newton's rise in potential energy, m G M h / (R (R + h)) = **4811.4169 J**, and m g h = **4811.7870 J** differ by 0.3701 J, inside the bound g h² / R = 0.37008 J. Over the fall the pull runs from G M / (R + 490 m)² = 9.818463 m/s² at the top to 9.819973 m/s² at the ground. The field built for the fall, `gravity.surface_field`, takes g = **9.819218 ± 0.00142 m/s²**, a range that holds the pull at every height the ball passes (A5.21). A ball whose acceleration stays in that range falls between the two falls at its ends, so the uniform field's closed form holds Newton's ball: it lands the uniform ball at **9.99021 ± 0.0029 s**. Newton's ball falls straight in from r₀ = R + 490 m. The radial fall's closed form, √(r₀³ / 2 G M) [√(x (1 − x)) + arcsin √(1 − x)] with x = R / r₀, lands it at **9.990465 s**, inside that range.

**In the scene.** A flat scene, x along and y up, stepped every 0.01 s by *Velocity Verlet*. Its environment has two fields. The uniform field, g = (0, −9.819218 ± 0.00142) m/s², holds the **Ball in the uniform field**, 1 kg at rest at (−10, 490) m. Gravitation holds the **Earth**, 5.972 × 10²⁴ kg, its centre at (0, −6 371 000) m and its radius 6371 km, so its top is the ground; and the **Ball pulled by the Earth**, 1 kg at rest at (0, 490) m. Each ball is registered to one field. The first ball has a calculator, the closed form of a fall in a uniform field. The second has none, since bodies pulling one another have no closed form the scene follows (A5.9), and its range is the World's estimate (A5.6). Two watches ask when each ball reaches y = 0, and the second ball's arrival stops the scene. The view fits the Earth: zoom in on the balls with the wheel.

**Look.**

*t = 0.* The uniform ball's acceleration is (0, −9.81922 ± 0.00098) m/s²: the field's g, its range the spread of the pull over the 490 m. Newton's ball feels a pull of 9.81846 ± 0.00022 N, G M m / (R + 490 m)², 0.0015 N less than at the ground. The Earth feels the same pull the other way, an acceleration of 1.644 × 10⁻²⁴ m/s².

*t = 5.* The uniform ball is at y = 367.26 m, falling at 49.0961 m/s, its calculator's range ± 0.012 m. Newton's ball is at 367.268 m, falling at 49.0929 m/s: 8 mm higher, inside that range. Its pull has grown to 9.81884 N as it nears the Earth.

*t = 10.* Both balls cross y = 0 in the step from 9.99 s to 10 s, and both windows run from 9.99 s to 10.00 s. The uniform ball's event is **validated**: its window holds the calculator's 9.99021 ± 0.0029 s. Newton's ball's is *undetermined*, with no calculator; the radial fall's 9.990465 s lies in its window and in the uniform ball's calculated range. At 10 s the uniform ball is at y = −0.960913 m, its calculator's range ± 0.071 m, and Newton's ball at −0.935763 m: 2.5 cm higher, inside. Newton's pull has reached 9.81998 N, G M m / R² at the ground. The system's mechanical energy, the pair's −G M m / r plus the uniform ball's m g y plus both balls' kinetic energy, reads −6.2553428 × 10⁷ J, its range ± 1406 J from G, as at the start.

**What it shows.** The uniform field is Newton's gravitation seen from near a planet's surface: the first-order term of its potential in h / R. Over 490 m the pull changes by 0.0015 m/s², 154 parts per million, and the two falls end 2.5 cm apart, which the field's range, built from the pulls at the top and at the bottom, holds. The ranges say what each number is. The uniform ball's calculator holds every fall whose acceleration lies in g's range: the proven statement. The World's ranges for both balls, 10⁻⁷ m or less, are its estimate of its own integration error, worked from its nominal run (A5.6); they carry neither g's range nor G's from one step to the next.

**Try.** Build the field from the surface value alone: in the code below, replace `gravity.surface_field(earth_mass, earth_radius, decimal("490", METRE))` with `gravity.surface_gravity(earth_mass, earth_radius)`. Then g is 9.819973 ± 0.00022 m/s², the pull at the ground. The uniform ball lands a step earlier, its window 9.98 s to 9.99 s holding the calculator's 9.98983 ± 0.00045 s, and at 10 s it is at −0.998671 m, its calculator's range ± 0.011 m. Newton's ball, at −0.935763 m, is 6.3 cm higher, outside that range: a uniform field that stands in for Newton's must hold the pull at every height the ball passes.

Measured. The Evidence panel sets the pull of this Earth beside Kater's pendulum. In 1817 Captain Henry Kater hung a bar with a knife edge near each end and slid a weight along it until it kept the same time from either edge; the edges then stood the length of a simple pendulum with that period apart. Twelve sets of experiments in Portland Place, London, reduced to a vacuum, to 62 degrees Fahrenheit and to the level of the sea, gave a seconds pendulum 39.13860 inches long on Sir George Shuckburgh's scale (Philosophical Transactions 108, 1818): 0.99412 m at today's inch. He judged the sources of error to come to "about 0,0003 of an inch", which bounds how far each of his twelve runs lies from their mean (the largest distance in his table is 0.00028 inch) and bounds no error of the mean. The mean's standard uncertainty is the scatter of the twelve printed runs: a standard deviation of 0.000155 inch, and s/√12 = 0.0000446 inch, 1.13 μm, for their mean if the runs are independent. Errors common to all twelve are not in it. A pendulum of two seconds' period has L = g/π², so Kater's length is g = 9.81158 m/s² at latitude 51.519° north. The Earth of this scene, a sphere at rest, pulls with G M/R² = 9.82022 m/s², and a seconds pendulum of 0.994997 m. The range of that length holds what the sphere leaves out: the flattening puts the sea-level surface between the polar radius, 6 356 752 m, and the equatorial, 6 378 137 m (GRS80), and the Earth's turning takes up to Ω²a = 0.0339 m/s² from the pull. It runs from 0.98934 m to 1.00066 m, and Kater's length lies inside: the row reads agrees, though at the nominal values the two stand 773σ apart. The sphere cannot decide at that width; it shows that the flattening and the turning together are larger than Kater's precision, which is why a seconds pendulum measures the latitude. The three scales Kater compared, Shuckburgh's, General Roy's and Bird's, differ by 3.7 parts in 10⁵, and the range holds that too, as today's inch is not read against them.

**Build it yourself.**

```python
from engine.tier5_gravitation import gravity

earth_mass, earth_radius = decimal("5.972e24", KILOGRAM), decimal("6371000", METRE)
g = gravity.surface_field(earth_mass, earth_radius, decimal("490", METRE))
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED, -g))
scene.set_gravitation(True)
earth = scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, -earth_radius),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=earth_mass,
    radius=earth_radius,
)
uniform = scene.add_body(
    "Ball in the uniform field",
    x=Vector2(decimal("-10", METRE), decimal("490", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
newton = scene.add_body(
    "Ball pulled by the Earth",
    x=Vector2(0.0 * METRE, decimal("490", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.unregister("uniform field", earth.id)
scene.unregister("uniform field", newton.id)
scene.unregister("gravitation", uniform.id)
scene.watch_position(uniform.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(newton.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (gravitational potential energy: m g h near the Earth's surface, −G M m / r far from it); MIT 18.01 Fall 2006 (Jerison), Lecture 38 (Taylor's series); 3rd CGPM (1901), declaration on the unit of mass and the definition of weight (the standard g_n = 9.80665 m/s²).
