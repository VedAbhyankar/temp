### The question

A bicycle rolls without slipping at 6.72 m/s. The valve on its rim traces a cycloid: at the top it moves twice as fast as the bicycle, and at the ground it stops. What are its speed, acceleration and radius of curvature along the way, and what happens at the instant it touches the ground?

### The calculator's answer

The wheel, R = 0.336 m, turns at ω = 20 rad/s, so the hub moves at Rω = 6.72 m/s. The valve's place is the hub's plus a spoke turning about it; the hub moves steadily, so the valve's acceleration is the spoke's alone, Rω² = 134.4 m/s², always pointing from the valve to the hub. Its speed is v = 2Rω|sin(ωt/2)| and its radius of curvature ρ = 4R|sin(ωt/2)|: 13.44 m/s and 1.344 m at the top, zero and zero at the ground, the cusp.

### In the scene

A prescribed path, the Valve, on a wheel rolling along the ground, the valve at the bottom at t = 0. The readings show T, N and the osculating circle. The run stops just short of two turns. The step is 1 ms.

### Look

At t = 0 s, the valve touches the ground with a speed that may be zero, and the sandbox refuses the split into T and N (A1.21): at a stop there is no direction of motion. The acceleration, 134.4 m/s², points straight up.

At t = 0.157 s, at the top, the valve moves at 13.44 m/s. Its acceleration is almost wholly normal, 134.4 m/s², and the osculating circle, ρ = 1.344 m, has twice the wheel's diameter.

At t = 0.3 s, coming down at 1.90 m/s, the acceleration is mostly along the path, −133.1 m/s², braking the valve; ρ has shrunk to 0.19 m.

At t = 0.314 s, 0.16 ms before the cusp, the valve moves at 0.021 m/s and ρ is 2.1 mm: the osculating circle has shrunk into the cusp.

### What it shows

The split a = (dv/dt) T + (v²/ρ) N needs a direction of motion, and at the cusp there is none. Approaching it, ρ = v²/a_n goes to zero with v while |a| stays 134.4 m/s². Read in the hub's frame, the same 134.4 m/s² is uniform circular motion, Rω².

### Try

Roll at 10 rad/s: the acceleration falls to a quarter, 33.6 m/s², and the cycloid's shape is unchanged, ρ at the top still 1.344 m.

### Where the model stops

The path is prescribed (A1.20): the wheel rolls without slipping by fiat, and the friction that makes it roll is Tier 7's.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
rim = curvilinear.cycloid(
    Vector2(0.0 * METRE, 0.0 * METRE), decimal("0.336", METRE), decimal("20", SECOND**-1)
)
scene.add_path("Valve", rim)
scene.stop_at_time(decimal("0.628", SECOND))
```

### Sources

Christiaan Huygens, *Horologium oscillatorium* (1673), Part III: the evolute of a cycloid is an equal cycloid, which gives ρ = 4R |sin(ωt/2)|. The wheel's radius and rate are illustrative.
