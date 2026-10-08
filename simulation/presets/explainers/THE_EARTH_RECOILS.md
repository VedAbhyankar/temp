**The question.** A 1 kg ball falls 10 m to the ground and gains 14 kg m/s of downward momentum. Where does that momentum come from? If momentum is kept, something must gain as much upward. The only candidate is the Earth. How fast does the Earth rise to meet the ball, and does anything in the scene see it?

**The calculator's answer.** The calculator has no closed form for two bodies pulling on each other (A5.9), so the answer is worked by hand. The ball and the Earth pull each other with equal and opposite forces, G M m/r², so whatever momentum the ball gains downward the Earth gains upward, and their sum stays zero. Ten metres above a ground 6 371 008.8 m from the Earth's centre, the pull on each kilogram is G M/r² = 6.67430 × 10⁻¹¹ × 5.9722 × 10²⁴ / (6 371 018.8 m)² = **9.82024 m/s²**, barely changing over the fall. The ball reaches the ground after √(2 × 10 m / 9.82024 m/s²) = **1.42710 s**, moving at 14.0145 m/s. The Earth gains the same 14.0145 kg m/s upward, and with 5.9722 × 10²⁴ kg it moves at 14.0145 / 5.9722 × 10²⁴ = **2.3466 × 10⁻²⁴ m/s**. Their centre of mass does not move: the Earth rises by 10 m × 1 kg / 5.9722 × 10²⁴ kg = 1.67 × 10⁻²⁴ m, a millionth of a proton's radius.

**In the scene.** A flat scene with gravitation between its bodies switched on and no field of the environment, stepped every millisecond by velocity Verlet. The **Earth**, 5.9722 × 10²⁴ kg, is a body of the scene, its centre at (0, −6 371 008.8) m, so its surface is at y = 0. The **Ball**, 1 kg, starts at rest at (0, 10) m. The scene stops when the ball reaches y = 0.

**Look.**

*t = 0.* The Laws table reads energy, momentum and angular momentum *kept*, each with its reason: "every acting field pulls in equal and opposite pairs" for momentum. The system's momentum is (0, 0) kg m/s.

*t = 1.428.* The scene stops one step after the ball reaches the ground: the event's window is 1.427 to 1.428 s, holding the 1.42710 s worked by hand; the calculator has no moment for it, since nothing here has a closed form. Having fallen one step past the ground, 9.82024 × 1.428 = 14.0233 m/s, the ball moves at (0, −14.0233 ± 0.00095) m/s, the Earth at (0, 2.3481 × 10⁻²⁴ ± 1.6 × 10⁻²⁸) m/s. Their momenta, −14.0233 kg m/s and 5.9722 × 10²⁴ × 2.3481 × 10⁻²⁴ = 14.0233 kg m/s, cancel: the system's momentum reads (0, −7 × 10⁻¹⁵ ± 0.0019) kg m/s, and the Laws table still reads momentum *kept*.

**What it shows.** A falling ball keeps no momentum of its own; the pair of ball and Earth keeps theirs. Each kilogram-metre-per-second the ball gains downward the Earth gains upward, at a speed 10²⁴ times smaller, which no instrument could see but the engine's arithmetic carries with a range of 10⁻²⁸ m/s. The same fall in a pull fixed in space, `set_planet("earth")`, has no Earth to recoil: there the ball's momentum grows by 14 kg m/s and nothing balances it, since a pull from a fixed centre comes from outside the bodies. A place in space that pulls, and is no body, breaks the sameness of space, and momentum goes with it.

**Try.** Delete the Earth and call `scene.set_planet("earth")` before the run. The ball lands at the same 1.43 s with the same 14.02 kg m/s, and the Laws table now reads momentum *changes, as the environment allows*, with its reason, "the planet's pull pulls from outside the bodies".

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, decimal("-6371008.8", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.9722e24", KILOGRAM),
)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("10", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation; the centre of mass); R. P. Feynman, *The Feynman Lectures on Physics*, Vol. I, Chapter 10 (conservation of momentum, from the third law); E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen* (1918), 235–257 (a symmetry of space and the momentum it keeps). G: CODATA 2018, Tier 5's GRAVITATION dataset; the Earth's mass, 5.9722 × 10²⁴ kg, from NASA's Earth Fact Sheet (D. R. Williams, NSSDCA), and its mean radius, 6 371 008.8 m, the IUGG's (H. Moritz, "Geodetic Reference System 1980", *J. Geodesy* 74 (2000) 128–133), as Tier 5's planet takes it.
