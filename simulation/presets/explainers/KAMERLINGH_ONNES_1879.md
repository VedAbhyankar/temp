**The question.** In 1879 Heike Kamerlingh Onnes, at Groningen, defended a doctoral thesis on new proofs of the Earth's turning (*Nieuwe bewijzen voor de aswenteling der aarde*), on a short Foucault pendulum of about 1.5 m, suggested by Kirchhoff, whose plane turning he measured to about 1%. A short pendulum swung widely has an ellipse in its swing: Airy had shown in 1851 that an oval swing's apses advance by themselves. How large is Airy's share beside a 1% measurement, and how does a release remove it?

**The calculator's answer.** The scene stands at Groningen, 53.2189° N (the city's latitude, an input: no latitude is read from the thesis). The sine law gives Ω sin φ_a = 7.292115 × 10⁻⁵ × 0.800929 = 5.84047 × 10⁻⁵ rad/s, 12.0468 degrees an hour, clockwise seen from above, a full turn in 29.88 h. With L = 1.5 m, ω = √(g/L) = 2.5587 rad/s and the swing a = 0.3 m. Let go from rest on the turning floor, the bob swings on an ellipse of minor axis b = Ω sin φ_a a/ω = 6.848 μm, whose axis turns back at (3/8) ω a b/L² = 8.7607 × 10⁻⁷ rad/s: 1.5% of the sine law, (3/8)(a/L)² = 0.375 × 0.04. The plane then turns at 12.0468 × 0.985 = 11.8661 degrees an hour. Let go at the stars' rest, the bob moving south at Ω sin φ_a a = 5.84047 × 10⁻⁵ × 0.3 = 1.7521 × 10⁻⁵ m/s, it has no ellipse and its plane turns at the sine law.

**In the scene.** Two catalogue Foucault pendulums on the turning Earth (A5.30), L = 1.5 m, m = 5 kg, each let go at x = 0.3 m (arcsin 0.2 = 11.5°) and stepped by RK4 every 20 ms for 100 s, 40 swings. "Let go from rest" has no velocity; "Let go at rest among the stars" has z-velocity −1.7521 × 10⁻⁵ m/s. The length is from the plan's reading of the thesis (D10.3); the thesis was not read, and the amplitude and the mass are chosen. The mass cancels from the plane's turning.

**Look.**

*t = 0.* Both at x = 0.3 m, z = 0. p_x = 1393.945 kg m/s for both, the ground's eastward motion carried by the bob. Rates: 0 and −1.7521 × 10⁻⁵ m/s along z.

*t = 2.46.* The swings have returned: x = 0.299989 m for both; z = −42.606 μm and −43.196 μm. The period 2π/ω = 2.456 s.

*t = 49.2.* z = −875.32 μm and −886.94 μm: the second bob lies 11.6 μm further south than the first, its plane turning 1.5% faster; the offset of the plumb line is shared by both.

*t = 98.4.* z = −1.7499 mm and −1.7720 mm.

*t = 100.* The direction of the swing, fitted from each turning point to the next, turns at −11.8656 degrees an hour for the pendulum let go from rest and −12.0469 for the one let go among the stars. Airy's prediction for the first is 11.8661 and the sine law for the second is 12.0468: both within 5 × 10⁻⁵ of the rate. Airy's share is 1.50%: 12.0469 − 11.8656 = 0.1813 degrees an hour. H drifts by −1.85 × 10⁻⁶ J of −194 306.79 J in both.

**What it shows.** A short wire swung widely turns the plane by less than the Earth's rate, and the shortfall (3/8)(a/L)² is 1.5% at 0.3 m on 1.5 m: larger than the 1% the thesis claims for its measurement, so a release from rest at that amplitude would show it. The shortfall falls with the square of the amplitude: below 1% for a swing under 0.245 m. A demonstrator removes it by the release at the stars' rest, which Kamerlingh Onnes's accuracy would need. The sine law is a prediction and the thesis's rates are unread (docs/sources/TO_READ.md, D10.3), so no measured rate stands beside the run and the Evidence panel is empty. The idealizations are named: a point bob on a massless stiff wire, a support with no preference of direction, and a pull that acts at once (A5).

**Try.** Let go at 0.15 m: Airy's share falls to 0.375%, below the thesis's 1%. Let go at 0.6 m: the share rises to 6%. Set the latitude to the equator by `set_planet("earth", turning=True, latitude=decimal("0", DIMENSIONLESS))`: the plane does not turn.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.02", SECOND))
scene.set_planet("earth", turning=True, latitude=decimal("0.9288450292896102", DIMENSIONLESS))
wire = {"length": decimal("1.5", METRE), "mass": decimal("5", Dimension(mass=1))}
from_rest = ([decimal("0.3", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
scene.add_lagrangian_system("Let go from rest", "foucault pendulum", from_rest, wire)
stars_rest = ([decimal("0.3", METRE), decimal("0", METRE)],
              [0.0 * METRE_PER_SECOND, decimal("-1.7521e-5", METRE_PER_SECOND)])
scene.add_lagrangian_system("Let go at rest among the stars", "foucault pendulum", stars_rest, wire)
for name in ("Let go from rest", "Let go at rest among the stars"):
    scene.set_system_integrator(name, "rk4")
scene.stop_at_time(decimal("100", SECOND))
```

**Sources.** H. Kamerlingh Onnes, *Nieuwe bewijzen voor de aswenteling der aarde*, doctoral thesis, Groningen (1879): the title, the length and the accuracy as the plan's register D10.3 read them from search summaries; the thesis itself unread. G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", Mem. R. Astron. Soc. 20, 121 (1851); MIT 8.09 (Fall 2014), lecture 7. The Panthéon's version of the same release is [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON).
