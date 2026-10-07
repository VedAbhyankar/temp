**The question.** A 0.1 kg bead slides without friction on a circular hoop of radius 0.5 m, and a motor turns the hoop about its upright diameter at a fixed rate Ω, in the Earth's real pull. The bead is let go at rest, 10° up from the bottom. At Ω = 4 rad/s, and at Ω = 6 rad/s, where does it swing?

**The calculator's answer.** In the hoop's angle θ from the bottom, the bead's L is ½ m R²(θ̇² + Ω² sin² θ) − U(θ): the hoop's turning adds ½ m R² Ω² sin² θ, which pushes the bead out from the axis. Held still on the hoop, the bead feels U_eff = −m g R cos θ − ½ m R² Ω² sin² θ, whose slope is zero at the bottom and, once Ω² > g/R, at cos θ₀ = g/(R Ω²). So the bottom is stable below √(g/R) = **4.43175 rad/s** and unstable above; at 6 rad/s the bead rests at θ₀ = **56.937°** and swings about it at ω = Ω sin θ₀ = **5.0284 rad/s**. L has no t, so Jacobi's integral h = T₂ − T₀ + U is kept; the bead's energy T + U is not, since the motor works on it. Let go at 10°, the bead on the fast hoop swings between 10° and the other angle of equal U_eff, 83.90°.

**In the scene.** Two systems from the catalogue: **Slow hoop**, a bead on a hoop turned at 4 rad/s, and **Fast hoop**, at 6 rad/s, both let go at θ = 10°. Each is stepped by the implicit midpoint rule in 2.5 ms substeps of the scene's 10 ms clock: the hoop's places depend on t, so H is not T(p) + U(q) and Störmer–Verlet is refused (A10.9). The scene stops at 5 s.

**Look.**

*t = 0.* Both at θ = 0.174533 rad. Jacobi's integral is −0.489582 J on the slow hoop and −0.497121 J on the fast one.

*t = 1 to 4.* The slow hoop's bead swings about the bottom: θ = −0.064, −0.126, 0.159 and 0.008 rad at whole seconds, inside ±10°. The fast hoop's bead climbs: θ = 1.428 rad (81.8°) at 1 s, 0.201 rad at 2 s, 1.174 rad at 3 s, 0.287 rad at 4 s, swinging between 10° and about 84° through 56.9°.

*t = 5.* Jacobi's integral on the slow hoop is −0.489582380 J, 3 × 10⁻¹² J from its start; on the fast hoop −0.497120116 J, 6.9 × 10⁻⁷ J from its start, as large as its own Richardson estimate, 6.9 × 10⁻⁷ J: both promised by a shift in time and kept within the run's declared error. Every hundredth step, Krawczyk's test proves the implicit step's solution and its Jacobian is checked symplectic.

**What it shows.** A system can be held stable by its own motion. Below 4.43175 rad/s the bottom is the one place to rest; above it, the bottom becomes a hilltop of U_eff and two new valleys appear at ±θ₀, a pitchfork: the symmetric rest gives way to a choice of sides. Noether's theorem says what is kept: the motor's turning is a given function of time, yet L in the hoop's angle has no t, so a shift in time keeps h, the energy seen from the turning hoop. The energy seen from the room changes as the motor pushes the bead round, and the Noether table reads both.

**Try.** Turn the slow hoop at 4.4 rad/s, just below the threshold: its swing about the bottom slows, to √(g/R − Ω²) = 0.52 rad/s for a small swing. Turn the fast one at 10 rad/s: θ₀ = arccos(0.19640) = 78.67°.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
start = ([Quantity(math.radians(10.0))], [0.0 * (DIMENSIONLESS / SECOND)])
for name, spin in (("Slow hoop", "4"), ("Fast hoop", "6")):
    scene.add_lagrangian_system(name, "bead on a hoop", start, {"spin": decimal(spin, DIMENSIONLESS / SECOND)})
    scene.set_system_integrator(name, "implicit-midpoint", decimal("0.0025", SECOND))
scene.stop_at_time(decimal("5", SECOND))
```

**Sources.** MIT 8.223 (IAP 2017, M. Evans), Lec. 5, a full example and the conservation of energy; L. D. Landau and E. M. Lifshitz, *Mechanics*, §6 (energy) and §40 (Hamilton's function); MIT 8.09 (Fall 2014), Chapter 1, a review of analytical mechanics.
