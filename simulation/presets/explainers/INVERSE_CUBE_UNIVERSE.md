**The question.** In our universe gravitation falls off as the inverse square of the distance, and the planets' orbits nearly close: each comes back to its perihelion facing the same way, orbit after orbit. What if the pull fell off as r⁻²·¹, or as r⁻³? Three bodies of 1 kg, each about a fixed centre that pulls 1 N at 1 m, are sent sideways from 1 m: two at 1.02 rad/s, 2% over the circular speed, under r⁻² and r⁻²·¹; one at 1.01 rad/s under r⁻³.

**The calculator's answer.** For a pull F₀ (a/r)ⁿ, a nearly circular orbit of radius r₀ swings in and out at ω_r while it goes round at ω_φ, and the curvature of the effective potential U + ℓ²/(2 m r²) at r₀ gives ω_r/ω_φ = √(3 − n). From one perihelion to the next the body goes round 360°/√(3 − n): 360° at n = 2, the orbit closed; **379.473°** at n = 2.1, its long axis turning **19.473°** each orbit. Bertrand proved in 1873 that only n = 2 and Hooke's n = −1 close every bounded orbit (D10.16). The inverse square keeps one more quantity, the eccentricity vector e = (P × L − m k r̂)/(m k), which points at the perihelion with the orbit's eccentricity for its size; started at 1.02 rad/s from 1 m it is 1.02² − 1 = **0.0404** along the start's direction. At n = 3 the pull −k/r³ and the centrifugal ℓ²/(m r³) fall off alike, so their difference keeps one sign at every r: a body over the circular speed has H = (ℓ² − m k)/(2 m r²) > 0 and spirals out forever, one under it spirals into the centre (Cotes's spirals).

**In the scene.** Three systems from the catalogue's central power, in the coordinates r and φ: **Newton's law, n = 2**; **n = 2.1**; and **n = 3, nudged 1% fast**. The exponent is a parameter of the system, and n other than 2 is flagged as a law of another universe (A10.16). Each is stepped by RK4 every 10 ms, and the Systems panel shows each body's eccentricity vector. The scene stops at 15 s.

**Look.**

*t = 0.* The eccentricity vector is 0.0404 at 0° for both n = 2 and n = 2.1, and 0.0201 for n = 3. H = −0.4798 J under n = 2, −0.388891 J under n = 2.1 and +0.01005 J under n = 3: (1.01² − 1)/2.

*t = 7.5.* Newton's body has gone round once (its period is 2π √(a³/k) = 6.684 s, a = 1.04211 m); its eccentricity vector still reads 0.0404 at 0.000000°. Under n = 2.1 the vector reads 0.0404 at 19.43°: one radial swing, and the axis has turned on.

*t = 14.25.* Under n = 2 the vector is unmoved, to the six decimals shown. Under n = 2.1 it reads 0.0404 at 38.97°, two turns of 19.47°: the orbit traces a rosette. Within each orbit its direction wobbles by a few degrees, since e is the vector the inverse square keeps and this pull is a different one.

*t = 15.* The n = 3 body is at r = 2.35 m and still drifting out at 0.128 m/s, its rate of turning down to 0.183 rad/s: having gone round 1.3 times, it is on its way out of the system. Each run's H holds its start within 10⁻¹² J.

**What it shows.** A closed orbit is a fact about the force law. Under r⁻² the eccentricity vector is kept: its Poisson bracket with H is zero (the engine's test, A10.13), a symmetry beyond rotations that makes every bounded orbit close. Under r⁻²·¹ that bracket is φ̇ r² (F − k/r²) φ̂ / k, surely nonzero where r differs from 1 m, and the axis turns. Under r⁻³ no circular orbit is stable: a nudge of 1% sends the body off for good. Our Solar System's orbits nearly close because gravitation is nearly an inverse square: the turning of Mercury's perihelion by 43″ a century, beyond what the other planets' pulls account for, is the excess Hall once matched with n = 2.00000016 (D10.15) and general relativity explained.

**Try.** Set the second body's exponent to 2.5: the axis turns 360°/√0.5 − 360° = 149.1° an orbit. Set it to 1.9: 360°/√1.1 − 360° = −16.8°, the axis turning backward. Send the n = 3 body at 0.99 rad/s: H is negative and it spirals into the centre.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
rate = DIMENSIONLESS / SECOND
start = ([decimal("1", METRE), 0.0 * DIMENSIONLESS], [0.0 * METRE_PER_SECOND, decimal("1.02", rate)])
for name, exponent in (("Newton's law, n = 2", 2.0), ("n = 2.1", 2.1)):
    scene.add_lagrangian_system(name, "central power", start, {"exponent": exponent})
    scene.set_system_integrator(name, "rk4")
nudged = ([decimal("1", METRE), 0.0 * DIMENSIONLESS], [0.0 * METRE_PER_SECOND, decimal("1.01", rate)])
scene.add_lagrangian_system("n = 3, nudged 1% fast", "central power", nudged, {"exponent": 3.0})
scene.set_system_integrator("n = 3, nudged 1% fast", "rk4")
scene.stop_at_time(decimal("15", SECOND))
```

**Sources.** H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., §3.6 and appendix A (Bertrand's theorem), §3.9 (the Laplace–Runge–Lenz vector); J. Bertrand, *C. R. Acad. Sci.* 77, 849 (1873); MIT 8.223 (IAP 2017, M. Evans), Lec. 8, Kepler's laws, and Lec. 16, Poisson brackets; A. Hall, *Astron. J.* 14, 49 (1894).
