**The question.** A pendulum, a 1 kg bob on a massless 1 m rod in the Earth's real pull, is let go at rest at 60°. Its energy H = T + U is kept exactly by the motion. Stepped every 0.05 s, a twentieth of a second, by three integrators, which of them keeps it, and how?

**The calculator's answer.** H at the start is U alone, −m g ℓ cos 60° = −4.91011 J, with U zero at the pivot. The swing at 60° takes 2.15175 s (the AGM's period, 4 √(ℓ/g) K(sin 30°)), and its small-swing angular frequency is ω = √(g/ℓ) = 3.13372 rad/s, so ω h = 0.157 at h = 0.05 s. Theory gives each integrator's fate. Forward Euler multiplies a small swing's area in phase space by 1 + (ω h)² = 1.0246 each step, so its energy grows without end. RK4 is accurate to the fourth power of h but is no symplectic map: its energy error grows in proportion to the time. Störmer–Verlet is a symplectic map: for a linear swing it keeps exactly a shadow energy H̃, and H lies within a share (ω h)²/(4 − (ω h)²) of it, so H stays in a band that does not grow, for any number of steps (Hairer, Lubich and Wanner, ch. IX).

**In the scene.** Three copies of the catalogue's pendulum, **Euler**, **RK4** and **Verlet**, each started at 60° at rest and stepped every 0.05 s by its own integrator. Every hundredth step the Verlet step's Jacobian is worked in the proven arithmetic and its defect Φᵀ Ω Φ − Ω checked to agree with zero entry by entry (A10.7). The scene stops at 100 s, 2000 steps, 46 swings.

**Look.**

*t = 5.* Euler's H is +10.248 J, up 15.16 J: past the top's +9.82 J, its bob goes round and round. RK4's H is −4.910186 J, down 7.5 × 10⁻⁵ J. Verlet's is −4.928992 J, 0.0189 J below H₀, and the first check finds its step symplectic.

*t = 50.* Euler's bob has gone round 75 times (θ = 474 rad) with H = +114.76 J. RK4 has lost 7.01 × 10⁻⁴ J, 1.43 × 10⁻⁴ of H₀. Verlet's H is 0.0275 J below H₀, 0.56% of it: within the band of 0.563% that the plan's run of 10⁵ steps never leaves.

*t = 100.* Euler's H is +229.19 J. RK4 has lost 1.412 × 10⁻³ J, twice its loss at 50 s: its error grows in step with the time, and at this rate reaches 1.43% of H₀ at 5000 s. Verlet's H is −4.910224 J, 1.1 × 10⁻⁴ J below H₀: back near the top of its band, and every check found its step symplectic.

**What it shows.** Three steps, three fates. Euler's step stretches phase space, and the stretch feeds the energy at every step. RK4 is far more accurate over a short time, its drift at 5 s 250 times smaller than Verlet's excursion, and its error still grows without bound. Verlet's error is larger at any one moment and bounded for all time, because its step keeps area in phase space and so keeps a nearby energy exactly. This is why a planet's orbit over a billion years, or a molecule's over a billion steps, is stepped by a symplectic method.

**Try.** Set every step to 1 ms (the plan's run, 10⁵ steps): Euler's H climbs 110% in 100 s, RK4's stays within 10⁻¹² of H₀, and Verlet's band narrows to 2.25 × 10⁻⁶ of H₀, its width falling as h². Set the step to 0.65 s, past ω h = 2 at 0.638 s: Verlet's step is unstable, and its band, (ω h)²/(4 − (ω h)²) for a linear swing, has no finite size.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.05", SECOND))
start = ([Quantity(math.radians(60.0))], [0.0 * (DIMENSIONLESS / SECOND)])
for name, method in (("Euler", "forward-euler"), ("RK4", "rk4"), ("Verlet", "stormer-verlet")):
    scene.add_lagrangian_system(name, "pendulum", start)
    scene.set_system_integrator(name, method)
scene.stop_at_time(decimal("100", SECOND))
```

**Sources.** E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch. I (the pendulum), VI (symplectic integration) and IX (backward error analysis); MIT 8.223 (IAP 2017, M. Evans), Lec. 15, introduction to Hamiltonian mechanics; L. Susskind, *Classical Mechanics* (Stanford, Fall 2011), Lec. 7, the flow in phase space.
