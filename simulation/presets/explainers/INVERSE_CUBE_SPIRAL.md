### The question

In our universe two bodies pull each other with G m₁ m₂ / r², the inverse square (A5.3). This universe bends the power of r to 3: the pull is G m₁ m₂ / r² × (1 m / r), the same as Newton's at 1 m, weaker beyond and stronger within. A 1 kg body 1 m from a 10¹⁰ kg body is launched sideways at 0.8088 m/s, 99% of the speed of a circular orbit there. In our universe it would swing in a little and back out, round and round. What does it do here?

### The calculator's answer

Gravitation between two bodies has no closed form in the scene (A5.9), so the calculator follows neither body; the answer is worked by hand. Write r for the distance between the bodies, and K = G (M + m) × 1 m = 6.6743 × 10⁻¹¹ × (10¹⁰ + 1) m⁴/s² = 0.667430 m⁴/s². The relative motion obeys

r̈ = L² / r³ − K / r³,

where L = r v = 1 m × 0.8088 m/s is the angular momentum per unit of reduced mass, kept since the pull is central. The pull and the turning both go as 1 / r³, so neither ever wins by more than at the start: with L² = 0.654157 m⁴/s² below K, the body falls in for good. With s = r², the equation gives s̈ = −2 (K − L²) / r₀², so

r² = r₀² − (K − L²) t² / r₀², and r reaches 0 at t = r₀² / √(K − L²) = 1 / √0.0132726 s = 8.680 s.

The angle swept, θ = L ∫ dt / r², is (L / √(K − L²)) artanh(√(K − L²) t / r₀), with L / √(K − L²) = 7.0204. The table gives both at the moments the scene reports, and the place (r cos θ, r sin θ) with the heavy body at the origin.

| t | r | θ | turns | place |
|---|---|---|---|---|
| 2 s | 0.97309 m | 1.6472 rad | 0.262 | (−0.07425, 0.97026) m |
| 4 s | 0.88749 m | 3.4987 rad | 0.557 | (−0.83150, −0.31024) m |
| 6 s | 0.72263 m | 5.9697 rad | 0.950 | (0.68740, −0.22287) m |
| 8 s | 0.38802 m | 11.232 rad | 1.788 | (0.09087, −0.37723) m |

As t comes near 8.680 s the angle grows without bound: the body winds round the centre infinitely many times as it falls in, on one of the spirals Roger Cotes described.

In our universe the same launch gives an ellipse. Its semi-major axis is a = 1 / (2 / r₀ − v² / GM) = 0.98050 m, so the body comes in to 2a − r₀ = 0.96100 m and returns to 1 m every 2π √(a³ / GM) = 7.467 s.

### In the scene

Two bodies with a mass and gravitation between them, in a plane with no other field, stepped by velocity Verlet at 2 ms. The scene bends A5.3 to the power 3 before the run, and stops at 6 s. The step is small enough that velocity Verlet's error moves no reading: run at 1 ms, the body ends at (0.687398, −0.222884) m, 3.5 × 10⁻⁵ m from the 2 ms run's place. Verlet's error grows as dt², so the 2 ms run's own error is 4/3 of that difference, 4.7 × 10⁻⁵ m, about 1% of the 0.0043 m range on the place, and the 2 ms step halves the run's computing to about a minute.

### Look

At t = 0. The Universe panel shows A5.3 in purple: the pull between two bodies falls as 1 / r³. The Laws table still promises energy, momentum and angular momentum: the bent law is central and comes from a potential energy, U = −G m₁ m₂ (1 m) / (2 r²).

At t = 2 s. The light body is at (−0.0742503, 0.970257) m, each part within 0.0001 m, and the hand's place is (−0.07425, 0.97026) m. It has come in 2.7 cm and turned a quarter of the way round. Its momentum, energy and angular momentum are all kept: the system's angular momentum reads 0.8088 ± 0.00017 kg m²/s, its start.

At t = 4 s. The light body is at (−0.831506, −0.310232) m, within 0.0007 m of the hand's (−0.83150, −0.31024) m, 0.887 m from the heavy body. In our universe it would by now be swinging back out towards 1 m.

At t = 6 s. The light body is at (0.687398 ± 0.00021, −0.222919 ± 0.0043) m, and the hand's place (0.68740, −0.22287) m lies within it: 0.723 m from the heavy body, nearly one turn done, and falling faster at every turn. The system's energy is −0.00663668 ± 0.011 J beside its start of −0.00663628 J, and the Laws table reads kept for all three laws. The ranges have grown from 0.0001 m at 2 s to 0.0043 m: in this universe a small change in the start grows as the body spirals in, and the ranges carry the growth.

### What it shows

Every conservation law holds in this universe, and still it has no planets. Under a pull that falls as 1 / rⁿ, a circular orbit is stable only for n below 3: nudge the body outward and the pull must fall off more slowly than the turning's demand L² / r³, or nothing brings it back. At n = 3 the two fall off alike, and a body a little slow falls in, a little fast flies off. Bertrand's theorem of 1873 says more: of all central pulls, only the inverse square and the spring's pull proportional to r close every bound orbit.

This is why the power is 2 in a space of three axes. Gauss's law says the pull of a mass spreads over the surface around it: over 4πr² in three axes, so it falls as 1 / r². In a space of four axes the surface grows as r³ and the pull falls as 1 / r³, this universe's law. Paul Ehrenfest made the argument in 1917: in four or more axes no planet could keep its orbit, and a world like ours needs three.

The power has been measured. The Moon's and the planets' orbits close to within their tiny measured precessions: Le Verrier's 1859 analysis of Mercury left 38″ a century unexplained, which general relativity accounts for, and a power of 2 + δ would turn each orbit's perihelion by about πδ per turn. Lunar laser ranging since 1969 bounds any departure from the inverse square at the Moon's distance to below a part in 10⁸ of the pull (Williams, Turyshev and Boggs, 2004).

### Try

Launch the light body at 0.8250 m/s, a little above the circular speed 0.81696 m/s: it spirals out and leaves. Bend A5.3 back to 2: the same launch closes its ellipse every 7.467 s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A5.3", 3)
scene.add_body(
    "Heavy body",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.add_body(
    "Light body",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.8088", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("6", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 14 (orbits and escape velocity); Roger Cotes, Harmonia Mensurarum (1722), the spirals of an inverse-cube pull; J. Bertrand, Comptes Rendus 77 (1873), 849; P. Ehrenfest, Proc. KNAW Amsterdam 20 (1918), 200; U. Le Verrier, Annales de l'Observatoire de Paris 5 (1859); J. G. Williams, S. G. Turyshev and D. H. Boggs, Phys. Rev. Lett. 93 (2004), 261101; docs/notes/UNIVERSES.md for the bend.
