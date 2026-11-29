### The question

In our universe a vector's length is Euclid's norm, |v| = √(v · v) = √(vx² + vy²) (A1.26). This universe keeps Euclid's distances between places (A1.3) and bends the norm of every vector's length to the Manhattan norm, |v|₁ = |vx| + |vy|: a speed is read as a taxi would drive it, along the grid. Every force and every step stay as they were, since both are built from components and the dot product. A 1 kg body circles a 10¹⁰ kg body 1 m away at 0.81696 m/s. Its Euclidean speed never changes. What do its speed and its kinetic energy read?

### The calculator's answer

Gravitation between two bodies has no closed form in the scene (A5.9), so the calculator follows neither body; the answer is worked by hand. With G = 6.67430(15) × 10⁻¹¹ m³/(kg s²) (CODATA 2018), GM = 0.66743 m³/s², and a circular orbit of radius r = 1 m has the speed √(GM / r) = 0.816964 m/s. The launch at 0.81696 m/s lies 5 parts in a million below it, within the 2.2 × 10⁻⁵ relative uncertainty of G itself. One turn takes 2π r / v = 7.6909 s, so the velocity points north-west, at 45° to both axes, after one eighth of a turn, 0.96136 s, and points west after a quarter, 1.9227 s.

The velocity turns at a steady Euclidean speed v. At angle θ from north it is v (−sin θ, cos θ), and its Manhattan length is

|v|₁ = v (|sin θ| + |cos θ|),

which is v heading along an axis and √2 v heading between two: 0.81696 m/s and 1.15536 m/s. The kinetic energy ½ m |v|₁² goes from ½ × 1 kg × (0.81696 m/s)² = 0.33371 J to 1 kg × (0.81696 m/s)² = 0.66742 J, and back, four times a turn.

No work is done on the body. The pull points at the centre, at right angles to v, so F · v = 0. In our universe that is the reason the kinetic energy stays put: with m dv/dt = F, d(½ m v · v)/dt = m v · dv/dt = F · v. With the Manhattan norm, d(½ m |v|₁²)/dt = m |v|₁ (sgn(vx) dvx/dt + sgn(vy) dvy/dt), which equals F · v for every force only when v lies along an axis. The mechanical energy, ½ m |v|₁² − GMm / r, swings between −0.33372 J and 0 J with nothing to account for it.

### In the scene

Two bodies with a mass and gravitation between them, in a plane with no other field, stepped by velocity Verlet at 1 ms. The scene bends A1.26 to the Manhattan norm before the run, the same call as `set_norm("manhattan")`, and stops at 2 s.

### Look

At t = 0. The Universe panel shows A1.26 in purple: a vector's length is the sum of the components' sizes. A1.3, the metric of distances, stays Euclid's. The Laws table promises momentum and angular momentum, and withdraws energy with the reason "½ m |v|² by the manhattan norm changes as a velocity turns at a steady speed (A1.26 bent)". The turning body moves at (0, 0.81696) m/s; its speed reads 0.81696 m/s and its mechanical energy −0.333718 ± 0.000045 J.

At t = 0.962 s, an eighth of a turn. The turning body is at (0.706738, 0.707472) m and moves at (−0.577983, 0.577376) m/s, each part within 0.000045 m/s. Its Euclidean speed is still 0.81696 m/s, yet its speed reads 0.577983 + 0.577376 = 1.15536 m/s, and the hand's √2 × 0.81696 m/s = 1.15536 m/s lies within it. Its kinetic energy reads 0.66743 J, twice the start. The system's mechanical energy reads −0.0000047 ± 0.00015 J, beside the hand's 0 J, and the Laws table marks energy as changed from the first step. The momentum (0, 0.81696) kg m/s and the angular momentum 0.81696 kg m²/s are kept: both are vectors and products of vectors, and no length enters them.

At t = 1.923 s, a quarter turn. The velocity is (−0.816968, −0.00019) m/s, pointing west, and the speed reads 0.81716 m/s again; the mechanical energy is back to −0.333559 ± 0.00028 J, beside its start of −0.333718 J.

At t = 2 s. The velocity is (−0.81534, −0.05155) m/s and the speed reads 0.86689 m/s, rising toward the next diagonal.

### What it shows

Turning a velocity changes its length in this universe. A body coasting at a steady Euclidean speed reads faster heading north-west than heading north, so its kinetic energy depends on the direction it moves, and no bookkeeping of work can balance it.

The Euclidean norm is the one fixed by two facts. It is the only norm, up to a constant factor, that a rotation leaves unchanged: turn a vector and its Euclidean length stays the same, while its Manhattan length grows by up to √2 and its max-norm length shrinks by up to 1/√2. And it comes from the dot product, |v|² = v · v, so the change of ½ m |v|² is m v · dv/dt = F · v, the power, for every force in every direction: the work-energy theorem. A norm that comes from no inner product, as the Manhattan and the max norm do not, breaks the theorem, and energy with it. The two facts are one: the dot product is unchanged by rotations, and so is the norm it makes.

Our universe's space has no preferred direction to measure. Isotropy of inertia was tested by Hughes, Robinson and Beltran-Lopez (1960) and by Drever (1961), who watched a nucleus's energy levels as the Earth turned the laboratory relative to the galaxy and found no change; the anisotropy of inertia they set a bound on is of order 10⁻²⁰ of a nucleon's mass energy (Will, 1993, section 2.4). A Manhattan norm would make the kinetic energy of a nucleon change by a fraction of order one as it turned.

### Try

Bend the norm to chebyshev in the Universe panel while the run is going: at 0.962 s, just past the diagonal, the speed reads 0.57798 m/s, the larger part of the velocity, where 1/√2 of the Euclidean speed, 0.57768 m/s, is the least it reads, on the diagonal itself; the kinetic energy falls to half its start there. Bend it back to euclidean: the speed reads 0.81696 m/s at every moment and the Laws table promises energy again from that moment.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A1.26", "manhattan")
scene.add_body(
    "Heavy body",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.add_body(
    "Turning body",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.81696", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 11 (work, kinetic energy) and Lecture 14 (orbits); E. Tiesinga et al., CODATA 2018, Rev. Mod. Phys. 93 (2021), 025010, for G; V. W. Hughes, H. G. Robinson and V. Beltran-Lopez, Phys. Rev. Lett. 4 (1960), 342; R. W. P. Drever, Phil. Mag. 6 (1961), 683; C. M. Will, Theory and Experiment in Gravitational Physics (1993), section 2.4; docs/notes/UNIVERSES.md for the bend; docs/notes/tier_notes/tier1.md, re-opening 10, for the derivation.
