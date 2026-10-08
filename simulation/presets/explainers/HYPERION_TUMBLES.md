**The question.** Most moons turn once each orbit and keep one face to their planet, held there by the planet's pull on their elongated shape. In 1984 Jack Wisdom, Stanton Peale and François Mignard predicted that Saturn's moon Hyperion cannot: its orbit is too eccentric and its shape too irregular, so its spin wanders without a period. Lightcurves taken from the ground and published by James Klavetter in 1989 found its rotation not periodic. What does a body of Hyperion's shape do on Hyperion's orbit?

**The calculator's answer.** Wisdom, Peale and Mignard's planar model: the body turns in its orbit's plane, its long axis at θ, the orbit's direction from Saturn at φ. Saturn pulls the near end of the body harder than the far end, and the torque turns the long axis toward Saturn:

C θ̈ = −(3/2) (G M/r³) (B − A) sin 2(θ − φ),

with A < B the body's moments in the plane and C its moment about the spin axis. Divided by C n², n the mean motion, the shape enters through one number, ω₀² = 3(B − A)/C. On a circle, θ − φ swings about zero like a pendulum in 2(θ − φ) at ω₀ n, a period of 1/0.89 = 1.1236 orbits for small swings. On an eccentric orbit r and φ̇ change through each orbit, the torque is pumped, and the swing near the synchronous spin breaks up into a chaotic sea. The model's ω₀ = 0.89 and e = 0.1 are the classic inputs of the 1984 paper as later papers quote them; the paper's own values are untraced (D10.20). JPL's mean orbit of Hyperion today has e = 0.105.

The body here is two lumps on a light rod with a disc turning with it (A10.22, the lumps standing in for the shape as A6.6 allows): A = 0, B = 2 m d², C = 2 m d² + I, and the disc's I is set so that 3B/C = ω₀². Saturn's pull on each lump is −G M m/|x|, so the torque above is the leading term of the two lumps' pull, its next term smaller by (d/r)², 5 × 10⁻⁹.

**In the scene.** Two catalogue "spin orbit" systems, each a 5.6 × 10¹⁸ kg body of two lumps 100 km from its centre, about Saturn's system, G M = 3.79405848418 × 10¹⁶ m³/s² (JPL, DE440), on Hyperion's mean distance a = 1 481 500 km (JPL's mean elements), one orbit in 21.2896 days. Each starts at periapse at the vis-viva speed, turning at the mean motion n = 3.41586 × 10⁻⁶ rad/s: **Hyperion, e = 0.1**, its long axis 1.2 rad from Saturn's direction; **On a circle, e = 0**, the same body 0.2 rad from it. Each has a twin 10⁻⁹ rad further turned and a section at each periapse, φ = 0 mod 2π. RK4 steps every 9197 s, 1/200 of an orbit, for 40 orbits.

**Look.**

*t = 0.* Hyperion at r = 1.33335 × 10⁹ m, its spin p_θ = C n = 7.24484 × 10²³ kg m²/s.

*t = 4 orbits (7.36 × 10⁶ s).* The twin is 3.2 × 10⁻⁸ rad away.

*t = 8 orbits.* 1.6 × 10⁻⁵ rad. *t = 12 orbits.* 7.2 × 10⁻³ rad. *t = 16 orbits.* 0.40 rad: from 8 to 16 orbits the separation grew by e^10.1, a Lyapunov exponent of 1.26 an orbit read from the run: the error of a start grows by a factor e every 0.79 orbits, 16.9 days.

*t = 20 orbits.* 7.6 rad apart: the two bodies' spins no longer have anything in common.

*t = 40 orbits.* Hyperion has turned 349 rad, 55.6 turns, against the orbit's 40: its spin, read every two orbits as p_θ/(C n), has ranged from 0.56 to 2.25 times the mean motion, and its long axis has left Saturn's direction for good, θ − φ reaching 102 rad. The section holds 39 marks scattered over the plane of (θ, p_θ). On the circle the same body has rocked about facing Saturn within ±0.200 rad for the whole run, crossing the facing direction upward every 1.1348 orbits: the small-swing 1.1236 orbits lengthened by a swing of 0.4 rad in 2(θ − φ), 1 + 0.4²/16 = 1.010, to 1.1348. Its twin is still 4 × 10⁻⁹ rad away.

**What it shows.** The same body, under the same law, spins regularly on a circle and chaotically on Hyperion's orbit; the eccentricity alone makes the difference. The model is planar: Wisdom, Peale and Mignard also showed that Hyperion's spin axis cannot stay upright in the chaotic zone, so the real body tumbles in three axes, which Tier 6's three-axis rotation would hold. The torque on two lumps is the leading term of the gravity-gradient torque on any shape; a rigid body's higher terms are of order (size/r)², below 10⁻⁸ here.

**Try.** Start Hyperion with its long axis 0.2 rad from Saturn's direction at the mean motion: the run starts inside the synchronous island, and in a run of 60 orbits it stayed regular, its axis within ±1.05 rad of Saturn's direction and its twin within 1.2 × 10⁻⁷ rad. Set e = 0.105, JPL's mean figure. Set ω₀ = 0.2, a rounder body: the chaotic zone shrinks.

**Build it yourself.**

```python
rate = DIMENSIONLESS / SECOND
scene.set_step_size(decimal("9197", SECOND))
for name, r, orbit, tilt in (("Hyperion, e = 0.1", "1333350000", "4.19596739913e-06", 1.2),
                             ("On a circle, e = 0", "1481500000", "3.41585578525e-06", 0.2)):
    start = ([decimal(r, METRE), 0.0 * DIMENSIONLESS, Quantity(tilt)],
             [0.0 * METRE_PER_SECOND, decimal(orbit, rate), decimal("3.41585578525e-06", rate)])
    scene.add_lagrangian_system(name, "spin orbit", start)
    scene.set_system_integrator(name, "rk4")
    scene.add_twin(f"Twin of {name.split(',')[0]}", name, "theta", 1e-9)
    scene.add_section(f"Periapse, {name}", name, 1, 0.0, upward=True, period=2.0 * math.pi)
scene.stop_at_time(decimal("7.3576e7", SECOND))
```

**Sources.** J. Wisdom, S. J. Peale and F. Mignard, "The chaotic rotation of Hyperion", *Icarus* 58, 137–152 (1984), its ω₀ and e as quoted, unread (D10.20); J. J. Klavetter, *Astron. J.* (1989, two papers), the lightcurves, unread; JPL Solar System Dynamics, "Planetary satellite mean elements" (Hyperion: a = 1 481 500 km, e = 0.105, period 21.276658 d) and "Astrodynamic parameters" (G M of Saturn's system 37 940 584.841800 km³/s²), both retrieved 2026-10-08; C. D. Murray and S. F. Dermott, *Solar System Dynamics* (1999), chapter 5, spin-orbit coupling.
