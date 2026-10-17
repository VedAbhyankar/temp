### The question

In our universe Newton's constant G is the same at every moment (A5.2). In 1937 Paul Dirac noticed that the ratio of the electric to the gravitational pull between a proton and an electron, about 10³⁹, is near the age of the universe counted in the time light takes to cross a proton, and guessed that the two stay equal: G would then fall as 1 / t. This universe bends A5.2 the other way and fast: G grows as G₀ exp(λ t) with λ = Ġ / G = 0.02 per second. A 1 kg body circles a 10¹⁰ kg body at 1 m, at the circular speed √(G₀ M / r) = 0.81696 m/s. What does the orbit do as G grows?

### The calculator's answer

Gravitation between two bodies has no closed form in the scene (A5.9), so the calculator follows neither body; the answer is worked by hand.

The pull is still along the line between the bodies, whatever G is at the moment, so it exerts no torque about the centre: the angular momentum per unit of mass, h = r v_t, is kept exactly, 1 m × 0.81696 m/s = 0.81696 m²/s. On a round orbit the pull supplies the turning, G M / r² = v_t² / r, so G M r = h². With h fixed,

r G = h² / M, so r(t) = r₀ G₀ / G(t) = r₀ exp(−λ t).

That holds while G changes little in an orbit. The body starts with no radial velocity, while the round orbit it should follow is already shrinking at λ r₀ = 0.02 m/s. The difference sets the body swinging about that shrinking circle at the orbit's own rate ω, the epicycle of a Kepler orbit, with an amplitude near λ r / ω = 0.02 / 0.8170 = 2.4% of r. The table gives the guiding circle, r₀ exp(−λ t), and the period 2π √(r³ / (G M)), which falls as 1 / G².

| t | G / G₀ | guiding circle r₀ exp(−λ t) | period there |
|---|---|---|---|
| 0 s | 1 | 1 m | 7.691 s |
| 5 s | 1.1052 | 0.90484 m | 6.297 s |
| 10 s | 1.2214 | 0.81873 m | 5.155 s |
| 15 s | 1.3499 | 0.74082 m | 4.221 s |
| 20 s | 1.4918 | 0.67032 m | 3.456 s |

In our universe the same start keeps a circle of 1 m, once round every 7.691 s.

### In the scene

Two bodies with a mass and gravitation between them, in a plane with no other field, stepped by velocity Verlet at 10 ms. The scene bends A5.2 to λ = 0.02 per second before the run. Each step takes G at its middle, t + dt / 2, which leaves out (λ dt)² / 24 = 1.7 × 10⁻⁹ of the step's impulse, below a thousandth of G's measured range (A5.2). It stops at 20 s.

### Look

At t = 0. The Universe panel shows A5.2 in purple: G changes in time as G₀ exp(λ t). The Laws table no longer promises energy, and names A5.2: the potential energy −G(t) m₁ m₂ / r changes at fixed places. Momentum and angular momentum are still promised.

At t = 5 s. The light body is at (−0.2181, −0.856124) m, 0.88347 m from the heavy body, 2.4% inside the guiding circle's 0.90484 m, and falling inward at 0.0225 m/s.

At t = 10 s. It is 0.80807 m out, against the guiding 0.81873 m. The system's angular momentum reads 0.81696 ± 0.0026 kg m²/s, its start, and the Laws table reads kept for momentum and for angular momentum.

At t = 20 s. It is at (0.664798, −0.0750921) m, 0.66903 m from the heavy body, within 0.2% of the guiding 0.67032 m, and moving at 1.2212 m/s, half again its start. Its angular momentum still reads 0.81696 kg m²/s. The orbit has shrunk by a third and turns in 3.456 s, where it began at 7.691 s.

### Set beside the measurement

The evidence rows set three values of Ġ / G beside lunar laser ranging, which times laser pulses to the reflectors left on the Moon since 1969. A G that changes moves the Moon's orbit as the run shows, and Kepler's period with it as 1 / G². Williams, Turyshev and Boggs (2004) fitted 35 years of ranges: Ġ / G = (4 ± 9) × 10⁻¹³ per year, or (1.27 ± 2.85) × 10⁻²⁰ per second.

- This universe's 0.02 per second disagrees by 7 × 10¹⁷ σ.
- Dirac's G ∝ 1 / t gives Ġ / G = −1 / t₀ now. With Planck's age of the universe, 13.797 ± 0.023 billion years (Table 2, the column of its H₀ and Ω_m), that is −7.25 × 10⁻¹¹ per year, and it disagrees by 81 σ. It would push the Moon out by 2.8 cm a year beyond the tides' 3.8 cm, and change its period by 1.5 × 10⁻¹⁰ of itself a year.
- Ours, G the same at every moment, agrees at 0.44 σ.

### What it shows

Angular momentum is kept in any universe whose pull is central, so a G that changes cannot throw a planet out or drop it in at once. It moves every orbit slowly, keeping r G: a growing G draws the planets in and shortens their years as 1 / G², a falling G lets them out. Energy is no longer kept: the law that keeps it in ours comes from laws that are the same at every moment (Noether's theorem), and a G that changes is a law that is not. The Moon's orbit, measured to a centimetre for half a century, shows no such drift, and Dirac's hypothesis, in the form G ∝ 1 / t, is excluded.

### Try

Bend A5.2 to −0.02 per second, Dirac's sign: the same start lets the orbit out to exp(0.4) = 1.4918 m by 20 s. Bend it back to 0: the circle stays at 1 m.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A5.2", decimal("0.02", PER_SECOND))
scene.add_body(
    "Heavy body",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.add_body(
    "Light body",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.81696", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("20", SECOND))
```

### Sources

P. A. M. Dirac, 'The Cosmological Constants', Nature 139, 323 (1937); J. G. Williams, S. G. Turyshev and D. H. Boggs, Phys. Rev. Lett. 93, 261101 (2004); Planck Collaboration, Astron. Astrophys. 641, A6 (2020), Table 2; MIT 8.01 Fall 1999 (Lewin), Lecture 14 (orbits); docs/UNIVERSES.md for the bend.
