### The question

Our space has three axes (A1.14). This universe bends that to four: x, y, z and a fourth, w, at right angles to all three. A vector there has four parts, and every operation Tier 1 defined, the sum, the scalar multiple, the dot product, the length, works on it unchanged. A 10¹⁰ kg body sits at the origin. A 1 kg body 1 m out along x is launched along y at 0.8088 m/s, 99% of the speed of a circular orbit; another 1 m out along z is launched along w at 0.8251 m/s, 101% of it. The two orbits lie in the x-y and z-w planes, which in four axes meet only at the origin. What do the bodies do?

### The calculator's answer

Gravitation between bodies has no closed form in the scene (A5.9), so the answer is worked by hand.

First the law. Gauss's law says the flux of a mass's field through any closed surface about it is fixed, −4π G M in three axes. The field of a point mass points inward with one size at every place a distance r away, so the size times the sphere's area is that fixed flux. In three axes the area is 4π r², and g = G M / r². In four axes the sphere about the mass is a 3-sphere of volume 2π² r³, and the field falls as 1 / r³. The scene keeps Newton's pull at 1 m, as A5.3's bent law does: g = G M (1 m) / r³, with K = G (M + m) × 1 m = 0.667430 m⁴/s².

Then the orbits. The pull is central, so each orbit stays in the plane of its start, and h = r v_t is kept. The radial equation is

r̈ = h² / r³ − K / r³,

the turning and the pull falling off alike. With s = r², s̈ = 2 (h² − K) / r₀², so r² = r₀² + (h² − K) t² / r₀². For the slow body h² − K = −0.0132726 m⁴/s²: it falls in for good and reaches the centre at 1 / √0.0132726 s = 8.680 s. For the fast body h² − K = +0.0133600 m⁴/s²: it flies out for good, its radial speed tending to √0.0133600 = 0.11559 m/s and its angle to (h / √(h² − K)) π/2 = 11.213 rad, 1.785 turns, a straight line out.

| t | slow body's r | its place (x, y) | fast body's r | its place (z, w) |
|---|---|---|---|---|
| 2 s | 0.97309 m | (−0.07425, 0.97026) m | 1.02637 m | (−0.05224, 1.02504) m |
| 4 s | 0.88749 m | (−0.83150, −0.31024) m | 1.10171 m | (−1.10032, 0.05523) m |
| 6 s | 0.72263 m | (0.68740, −0.22287) m | 1.21695 m | (−0.45583, −1.12835) m |

In three axes the same launches give two ellipses, the slow body's coming in to 0.96100 m and returning to 1 m every 7.467 s.

### In the scene

A scene of four axes whose universe bends A1.14, with three bodies with a mass and gravitation between them, stepped by velocity Verlet at 10 ms. The scene's gravitation takes the power of distance from the number of axes, d − 1 = 3, by Gauss's law, and a bend of A5.3 to any other power is refused. The sandbox's views draw two axes or three and do not open a four-axis scene yet; the readings here are `tools/run_preset.py`'s. The laws' check takes the exterior derivative of the pull, its six parts ∂F_j/∂x_i − ∂F_i/∂x_j in place of the curl, and finds them zero. It stops at 6 s.

### Look

At t = 0. The scene's bends read A1.14 = 4: a scene may have four axes. The laws promise energy and momentum; angular momentum is read in a plane alone and stays undecided here, though h is kept in each body's plane.

At t = 2 s. The slow body is at (−0.0742456, 0.97028, 0, 0) m, the hand's (−0.07425, 0.97026) within its ranges of 0.0001 m; the fast body at (0, 0, −0.0522319, 1.02506) m against the hand's (−0.05224, 1.02504). Each has kept its own plane: their parts out of it are below 2 × 10⁻¹⁰ m, the pull of the other 1 kg body.

At t = 4 s. The slow body is 0.887 m from the centre and the fast body 1.102 m: one in, one out, from launches 2% apart.

At t = 6 s. The slow body is at (0.687397 ± 0.00022, −0.224022 ± 0.0054) m in the x-y plane, the hand's (0.68740, −0.22287) m within it, 0.723 m out and falling faster each turn. The fast body is at (−0.456275 ± 0.0026, −1.12833 ± 0.00016) m in the z-w plane, the hand's (−0.45583, −1.12835) m within it, 1.217 m out. The system's energy reads 3.5 × 10⁻⁵ ± 0.015 J beside its start of 4.37 × 10⁻⁵ J, and momentum is kept.

### What it shows

Every law of motion holds in four axes, and still no planet does. A circular orbit is stable only where the pull falls off more slowly than the turning's demand h² / r³, so a body nudged out is pulled back; Gauss's law in d axes makes the pull fall as 1 / r^(d−1), and from four axes up it falls as fast as the turning or faster. Paul Ehrenfest made the argument in 1917: in a space of more than three axes no planet could keep a bound orbit, nor an electron a bound state about a nucleus by the same law, and a world like ours needs three.

The number of axes has been measured. The inverse square holds for the planets' orbits, closing each to within the precessions general relativity accounts for, and at the other end in the laboratory: Lee, Adelberger, Cook, Fleischer and Heckel (Phys. Rev. Lett. 124, 101101, 2020) found the pull between test masses follows 1 / r² down to 52 μm, so any extra axis gravity could spread into is curled up smaller than about 30 μm (95% confidence). A large fourth axis would show as a 1 / r³ pull at every distance, and none appears.

### Try

Launch the slow body at 0.81696 m/s, the circular speed: it circles, but any change in the last digit sends it in or out. Bend A1.14 back to 3 with a three-axis scene of the same start: both bodies swing on ellipses.

### Build it yourself

```python
scene.bend("A1.14", 4)
scene.set_axes(4)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
scene.add_body(
    "Heavy body",
    x=Vector(zero, zero, zero, zero),
    v=Vector(still, still, still, still),
    mass=decimal("1e10", KILOGRAM),
)
scene.add_body(
    "Slow body, x-y plane",
    x=Vector(decimal("1", METRE), zero, zero, zero),
    v=Vector(still, decimal("0.8088", METRE_PER_SECOND), still, still),
    mass=decimal("1", KILOGRAM),
)
scene.add_body(
    "Fast body, z-w plane",
    x=Vector(zero, zero, decimal("1", METRE), zero),
    v=Vector(still, still, still, decimal("0.8251", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("6", SECOND))
```

### Sources

P. Ehrenfest, 'In what way does it become manifest in the fundamental laws of physics that space has three dimensions?', Proc. KNAW Amsterdam 20, 200-209 (1918), read 1917; Roger Cotes, Harmonia Mensurarum (1722); J. G. Lee, E. G. Adelberger, T. S. Cook, S. M. Fleischer and B. R. Heckel, Phys. Rev. Lett. 124, 101101 (2020); MIT 8.02 Spring 2002 (Lewin), Lecture 3 (Gauss's law); docs/notes/UNIVERSES.md for the bend.
