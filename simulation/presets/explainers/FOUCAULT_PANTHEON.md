**The question.** In 1851 Léon Foucault hung a 28 kg bob on a 67 m wire from the dome of the Panthéon in Paris, at 48.8462° N, and let it swing. The floor turned beneath the swing. How fast does its plane turn, and where does the turning come from in a theory with no Coriolis force written in it?

**The calculator's answer.** The scene's frame is inertial (A2.10). The pendulum is named in the ground's coordinates, x east and z north of the point below the pivot, and the ground turns with the Earth at Ω = 7.292115 × 10⁻⁵ rad/s (IERS 2010). Its places, read into the frame fixed to the stars, are x = (R + y) up(t) + x east(t) + z north(t) (A10.12), and T = ½ m ẋ · ẋ is written from them; the Coriolis and centrifugal terms come out of L by themselves. Three numbers predict the turning. The sine law, Ω sin φ, gives 11.3251° an hour at the geocentric latitude φ. The centrifugal pull tilts the plumb line toward the equator by δ, tan δ = Ω²R sin φ cos φ/(g − Ω²R cos²φ), 0.0981°: the pendulum hangs along the plumb line, so its latitude is φ + δ and the rate 11.3420° an hour, 0.150% more. Let go from rest on the ground, the bob carries the ground's motion, an angular momentum about the vertical, so it swings on a thin ellipse of minor axis b = Ω sin φ a/ω, whose own axis turns the other way at (3/8) ω a b/L² (Airy, 1851): 0.0752% of the sine law at a = 3 m. Together: 11.3335° an hour, a full turn in 31.76 h, clockwise seen from above.

**In the scene.** The scene stands on the Earth turning at its sidereal rate with the origin at 48.8462° N (`set_planet("earth", turning=True, latitude=…)`, A5.30). The **Pantheon pendulum** is the catalogue's Foucault pendulum, which takes the scene's planet, rate and latitude; it is let go at rest 3 m east of the point below the pivot, and stepped by RK4 at 20 ms, its shadow at 10 ms giving Richardson's estimate (A10.10). The scene stops at 70 s.

**Look.**

*t = 0.* x = 3 m, z = 0, at rest on the ground. The momentum conjugate to x reads p = 8560.5193 kg m/s, though the bob is still: it is ∂L/∂ẋ, which holds the ground's own eastward motion, m Ω R cos φ = 28 × 305.7 m/s. A canonical momentum is not m ẋ.

*t = 8.2 s.* The far end of the first swing: x = −3.00001 m, z = −0.227811 m. The swing does not pass under the pivot: it passes through the point the plumb line marks, δ L = 0.1147 m south of it, so the far end lies twice that, 22.8 cm, to the south.

*t = 16.4 s.* Back at x = 2.99995 m, z = −0.0027133 m: in one swing of 16.43 s the line from the start has turned 9.04 × 10⁻⁴ rad clockwise.

*t = 32.9 s, 49.3 s, 65.7 s.* z = −0.0054338 m, −0.0081271 m, −0.0108315 m at x ≈ 3.000 m: turns of 1.811 × 10⁻³, 2.709 × 10⁻³ and 3.610 × 10⁻³ rad, in proportion to the time. 3.610 × 10⁻³ rad in 65.7 s is 5.4947 × 10⁻⁵ rad/s, 11.334° an hour. The engine's test fits seven swings and finds the predicted 11.3335° an hour within 2 parts in a million (`tests/test_tier10_frames.py`).

*t = 70 s.* The bob is near the bottom, x = −0.217 m, moving west at 1.145 m/s. Richardson's estimate of x is 1.4 × 10⁻¹⁰ m: the step does not touch the turning, which is 3 × 10⁶ times larger.

**What it shows.** No force was typed for the turning. L in the ground's coordinates holds it, and the Euler–Lagrange equations bring out the Coriolis force −2 m Ω × v and the centrifugal pull as terms of T. The sine law is the leading term; a run accurate to a part in a million sees two corrections a demonstration in a museum never shows: the plumb line's latitude, from the same centrifugal term that sets the plumb line, and Airy's ellipse, from letting go on a turning floor. A demonstrator can remove the second by letting go with the bob moving east at Ω sin φ a, the stars' rest, and cannot remove the first, which belongs to the Earth.

**Try.** Set the latitude to 90°: the turning becomes Ω itself, 15.0411° an hour, and δ vanishes. Set it to 0°: no turning at all, and the swing stays in its plane. Let go from 30 cm: Airy's share falls to 0.00075%, a hundred times less, and the rate approaches 11.3420° an hour. Stop the Earth turning (`set_planet("earth")`): the scene then refuses the Foucault pendulum, which stands on a turning ground (A5.30).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.02", SECOND))
scene.set_planet("earth", turning=True, latitude=decimal("0.8525270170876542", DIMENSIONLESS))
start = ([decimal("3", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
scene.add_lagrangian_system("Pantheon pendulum", "foucault pendulum", start)
scene.set_system_integrator("Pantheon pendulum", "rk4")
scene.stop_at_time(decimal("70", SECOND))
```

**Sources.** L. Foucault, "Démonstration physique du mouvement de rotation de la Terre au moyen du pendule", *Comptes rendus* 32, 135 (1851); G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", *Mem. R. Astron. Soc.* 20, 121 (1851); MIT 8.09 (Fall 2014), lecture 7, rotating frames; L. D. Landau and E. M. Lifshitz, *Mechanics*, section 39. The measured turning of a modern Foucault pendulum, at Blumenau, is set beside its prediction in [Foucault's pendulum at Blumenau](preset:FOUCAULT_PENDULUM_AT_BLUMENAU).
