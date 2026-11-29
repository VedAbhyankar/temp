### The question

On 31 March 1851 Léon Foucault hung a bob from the dome of the Panthéon in Paris and let it swing. The scene takes the figures usually given for it, 28 kg on a 67 m wire, and the Panthéon's stated latitude, 48.8462° N, as its inputs: none is printed in Foucault's note, and none is yet traced to a primary source (`docs/project/sources/TO_READ.md`, D10.1), so no measured rate stands beside the run. The floor turned beneath the swing. How fast does its plane turn, and where does the turning come from in a theory with no Coriolis force written in it?

### The calculator's answer

The scene's frame is inertial (A2.10). The pendulum is named in the ground's coordinates, x east and z north of the point below the pivot, and the ground turns with the Earth at Ω = 7.292115 × 10⁻⁵ rad/s (IERS 2010). Its places, read into the frame fixed to the stars, are x = (R + y) up(t) + x east(t) + z north(t) (A10.12), and T = ½ m ẋ · ẋ is written from them; the Coriolis and centrifugal terms come out of L by themselves. The pendulum hangs along the plumb line, so the latitude that turns its plane is the plumb line's, φ_a, the angle of the local vertical with the equator's plane. That is, near enough, the latitude a place is stated at: the Panthéon's 48.8462° N is a geodetic latitude, the angle of the ellipsoid's normal, which the plumb line follows to within the local deflection of the vertical, a few seconds of arc that the scene leaves out (its size at the Panthéon is not read here); it is not an angle from the Earth's centre. The scene's Earth is a sphere, and on a sphere the plumb line leans from the radius toward the equator by δ, the centrifugal pull's share: tan δ = Ω²R sin φ cos φ/(g − Ω²R cos²φ), where φ is the geocentric latitude, the radius's. The two are tied by tan φ_a = tan φ/(1 − q), q = Ω²R³/(G M) = 0.00344980, so the scene stands at φ = 48.748068°, where δ = 0.098132° and the plumb line points to 48.8462° (A10.12). Two numbers then predict the turning. The sine law, Ω sin φ_a, gives 11.3251° an hour. Let go from rest on the ground, the bob carries the ground's motion, an angular momentum about the vertical, so it swings on a thin ellipse of minor axis b = Ω sin φ_a a/ω, whose own axis turns the other way at (3/8) ω a b/L² (Airy, 1851): 0.0752% of the sine law at a = 3 m. Together: 11.3166° an hour, a full turn in 31.81 h, clockwise seen from above. Had the scene stood at the geocentric 48.8462°, its plumb line would have pointed to 48.9443° and the rate read 0.150% high, 11.3335° an hour: a sphere's plumb line, taken for the Earth's.

### In the scene

The scene stands on the Earth turning at its sidereal rate with the origin's plumb line at 48.8462° N (`set_planet("earth", turning=True, latitude=…)`, A5.30), the sphere's own origin at the geocentric 48.748068° beneath it. The Pantheon pendulum is the catalogue's Foucault pendulum, which takes the scene's planet, rate and latitude; it is let go at rest 3 m east of the point below the pivot, and stepped by RK4 at 20 ms, its shadow at 10 ms giving Richardson's estimate (A10.10). The scene stops at 70 s.

### Look

At t = 0, x = 3 m, z = 0, at rest on the ground. The momentum conjugate to x reads p = 8577.2821 kg m/s, though the bob is still: it is ∂L/∂ẋ, which holds the ground's own eastward motion, m Ω R cos φ = 28 × 306.33 m/s. A canonical momentum is not m ẋ.

At t = 8.2 s, the far end of the first swing: x = −3.00001 m, z = −0.227919 m. The swing does not pass under the pivot, which stands on the sphere's radius: it passes through the point the plumb line marks, δ L = 0.1148 m south of it, so the far end lies twice that, 22.8 cm, to the south.

At t = 16.4 s, back at x = 2.99995 m, z = −0.0027093 m: in one swing of 16.41 s the line from the start has turned 9.03 × 10⁻⁴ rad clockwise.

At t = 32.9 s, 49.3 s, 65.7 s, z = −0.0054257 m, −0.0081149 m, −0.0108153 m at x ≈ 3.000 m: turns of 1.809 × 10⁻³, 2.705 × 10⁻³ and 3.605 × 10⁻³ rad, in proportion to the time. 3.605 × 10⁻³ rad in 65.7 s is 5.4865 × 10⁻⁵ rad/s, 11.317° an hour. The engine's test fits seven swings and finds the predicted 11.3166° an hour within 1 part in 10⁵ (`tests/test_tier10_frames.py`).

At t = 70 s, the bob is near the bottom, x = −0.217 m, moving west at 1.145 m/s. Richardson's estimate of x is 1.4 × 10⁻¹⁰ m: the step does not touch the turning, which is 3 × 10⁶ times larger.

### What it shows

No force was typed for the turning. L in the ground's coordinates holds it, and the Euler–Lagrange equations bring out the Coriolis force −2 m Ω × v and the centrifugal pull as terms of T. The sine law is the leading term; a run accurate to a part in a million sees Airy's ellipse, from letting go on a turning floor, which a demonstration in a museum never shows; a demonstrator removes it by letting go with the bob moving east at Ω sin φ_a a, the stars' rest. The latitude that enters is the plumb line's, the one a place is stated at, and the sphere is placed so that its plumb line points there. The real Earth is flattened, 1/f = 298.25642 ± 0.00001 (IERS 2010), and at Paris its geocentric latitude lies 0.190778° below the plumb line's, 1.94 times the sphere's 0.098132°: the rest of the gap is the bulge's own pull, which the sphere leaves out. The plane's turning reads the vertical alone, so the flattening does not reach it. The sine law at the stated latitude is also how [Foucault's pendulum at Blumenau](preset:FOUCAULT_PENDULUM_AT_BLUMENAU) predicts its turning, so the two Foucault presets agree in method.

### Try

Set the latitude to 90°: the turning becomes Ω itself, 15.0411° an hour, and δ vanishes. Set it to 0°: no turning at all, and the swing stays in its plane. Let go from 30 cm: Airy's share falls to 0.00075%, a hundred times less, and the rate approaches the sine law's 11.3251° an hour. Stop the Earth turning (`set_planet("earth")`): the scene then refuses the Foucault pendulum, which stands on a turning ground (A5.30).

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.02", SECOND))
scene.set_planet("earth", turning=True, latitude=decimal("0.8525270170876542", DIMENSIONLESS))
start = ([decimal("3", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
scene.add_lagrangian_system("Pantheon pendulum", "foucault pendulum", start)
scene.set_system_integrator("Pantheon pendulum", "rk4")
scene.stop_at_time(decimal("70", SECOND))
```

### Sources

L. Foucault, "Démonstration physique du mouvement de rotation de la Terre au moyen du pendule", Comptes rendus 32, 135 (1851), the sine law and the cellar and Observatoire pendulums, with no Panthéon pendulum, no latitude and no rate; G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", Mem. R. Astron. Soc. 20, 121 (1851); MIT 8.09 (Fall 2014), lecture 7, rotating frames; L. D. Landau and E. M. Lifshitz, Mechanics, section 39; the Earth's flattening, G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note 36, table 1.1. The measured turning of a modern Foucault pendulum, at Blumenau, is set beside its prediction in [Foucault's pendulum at Blumenau](preset:FOUCAULT_PENDULUM_AT_BLUMENAU).
