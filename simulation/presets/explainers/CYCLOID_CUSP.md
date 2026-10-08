**The question.** A bicycle rolls without slipping at 6.72 m/s. The valve on its rim traces a cycloid. At the top the valve moves twice as fast as the bicycle; at the ground it stops. What are its speed, its acceleration and its radius of curvature at each, and what happens at the instant it touches the ground?

**The calculator's answer.** Let the wheel of radius R = 0.336 m turn at ω = 20 rad/s, so the hub moves at Rω = 6.72 m/s. The valve's place is the hub's plus a spoke turning about it, r = h + R ê(φ) with φ = −ωt − π/2. Differentiating, v = Rω x̂ + Rω ê(φ − π/2), and since the hub's velocity is constant, a = Rω² ê(φ + π): always **134.4 m/s²**, pointing from the valve to the hub. The speed is v = 2Rω |sin(ωt/2)| and the radius of curvature ρ = 4R |sin(ωt/2)|. At the top (ωt = π) v = **13.44 m/s** and ρ = 4R = **1.344 m**. At the ground (ωt = 2π) v = 0, and ρ → 0: the cycloid has a cusp, and the acceleration of 134.4 m/s² points straight up, the direction the valve leaves in.

**In the scene.** A flat scene with one prescribed path, the **Valve**, on a wheel rolling along x on the ground y = 0, the valve at the bottom at t = 0. Read every millisecond, it stops at 0.628 s, just short of two turns (2 × 0.31416 s).

**Look.** Show T, N and the osculating circle, and watch the circle shrink into the cusp.

*t = 0.* The valve is at the ground, its speed 1e-14 ± 1e-14 m/s: a range that holds zero. The split is refused (A1.21): there is no direction of motion at a stop, so no T, no N and no ρ. The acceleration is (0, 134.4) m/s², straight up.

*t = 0.157.* Near the top: the valve is at (1.0545, 0.672) m, moving at 13.44 m/s. dv/dt = 0.107 m/s², v²/ρ = 134.4 m/s², ρ = 1.344 m. The osculating circle has twice the wheel's diameter, centred on the ground below the valve.

*t = 0.3.* Coming down: v = 1.8967 m/s, dv/dt = −133.06 m/s², v²/ρ = 18.97 m/s², ρ = 0.18967 m.

*t = 0.314.* 0.16 ms before the cusp: v = 0.0214 m/s, dv/dt = −134.4 m/s², v²/ρ = 0.214 m/s², ρ = 0.00214 m. Almost all of the acceleration lies along the path, braking the valve to rest.

**What it shows.** The cusp is where the general split breaks down: a = (dv/dt) T + (v²/ρ) N needs a direction of motion, and at v = 0 there is none. Approaching it, ρ = v²/a_n → 0 as v → 0 while |a| stays 134.4 m/s². The same 134.4 m/s² read in the hub's frame is uniform circular motion, Rω².

**Try.** Roll at 10 rad/s: the acceleration is 33.6 m/s², a quarter, and the cycloid's shape is unchanged, its ρ at the top still 1.344 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
rim = curvilinear.cycloid(
    Vector2(0.0 * METRE, 0.0 * METRE), decimal("0.336", METRE), decimal("20", SECOND**-1)
)
scene.add_path("Valve", rim)
scene.stop_at_time(decimal("0.628", SECOND))
```

**Sources.** Christiaan Huygens, *Horologium oscillatorium* (1673), Part III: the evolute of a cycloid is an equal cycloid, which gives ρ = 4R |sin(ωt/2)|. The wheel's radius and rate are illustrative.
