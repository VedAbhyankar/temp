### The question

A bicycle rolls without slipping at 6.72 m/s. The valve on its rim traces a cycloid: at the top it moves twice as fast as the bicycle, and at the ground it stops. What are its speed, acceleration and radius of curvature along the way, and what happens at the instant it touches the ground?

### The calculator's answer

The wheel, $R = 0.336 m$, turns at $ω = 20 rad/s$, so the hub moves at $Rω = 6.72 m/s$. The valve's place is the hub's plus a spoke turning about it, the valve at the ground at $t = 0$:

$$
r(t) = (Rωt, R) + R(−sin ωt, −cos ωt)
v(t) = Rω(1 − cos ωt, sin ωt)
a(t) = Rω²(sin ωt, cos ωt)
$$

The hub moves steadily, so the acceleration is the spoke's alone, pointing from the valve to the hub:

$$ |a| = Rω² = 0.336 m × (20 rad/s)² = 134.4 m/s² $$

The speed, with $1 − cos ωt = 2 sin²(ωt/2)$:

$$
|v| = Rω √((1 − cos ωt)² + sin² ωt)
    = Rω √(2 − 2 cos ωt)
    = 2Rω |sin(ωt/2)|
$$

The radius of curvature, from the flat cross product $v × a = −2R²ω³ sin²(ωt/2)$:

$$
ρ = |v|³ / |v × a|
  = 8R³ω³ |sin(ωt/2)|³ / (2R²ω³ sin²(ωt/2))
  = 4R |sin(ωt/2)|
$$

At the top, $ωt = π$: $|v| = 13.44 m/s$ and $ρ = 1.344 m$. At the ground, $ωt = 0$: both are zero, the cusp.

::: figure plot
xlabel: x, m
ylabel: y, m
path: the valve's cycloid | 0.336*(t - math.sin(t)) | 0.336*(1 - math.cos(t)) | 0 | 12.566
path: the wheel at the top of the first arch | 0.336*math.pi + 0.336*math.sin(t) | 0.336 + 0.336*math.cos(t) | 0 | 6.2832 | 4 3
point: top and cusp | 1.0556 | 0.672
point: top and cusp | 2.1112 | 0
caption: Two turns of the valve's cycloid, from the formula for r(t), with the wheel dashed at the top of the first arch: the valve tops at 0.672 m and comes down to a cusp at x = 2πR = 2.11 m.
:::

::: figure plot
xlabel: ωt, rad
ylabel: radius of curvature ρ, m
curve: ρ = 4R sin(ωt/2) | 1.344*math.fabs(math.sin(x/2)) | 0 | 12.566
point: the run's readings | 3.1416 | 1.344
point: the run's readings | 6.0 | 0.19
caption: The radius of curvature over two turns: 1.344 m at each top, falling to zero at each cusp, where the speed falls to zero with it, as both go as sin(ωt/2). The dots are the run's readings at 0.157 s and 0.3 s.
:::

### In the scene

A prescribed path, the Valve, on a wheel rolling along the ground, the valve at the bottom at $t = 0$. The readings show $T$, $N$ and the osculating circle. The run stops just short of two turns. The step is 1 ms.

### Look

At $t = 0 s$, the valve touches the ground with a speed that may be zero, and the sandbox refuses the split into $T$ and $N$ (A1.21): at a stop there is no direction of motion. The acceleration, 134.4 m/s², points straight up.

At $t = 0.157 s$, at the top, the valve moves at 13.44 m/s. Its acceleration is almost wholly normal, 134.4 m/s², and the osculating circle, $ρ = 1.344 m$, has twice the wheel's diameter.

At $t = 0.3 s$, coming down at 1.90 m/s, the acceleration is mostly along the path, $−133.1 m/s²$, braking the valve; $ρ$ has shrunk to 0.19 m.

At $t = 0.314 s$, 0.16 ms before the cusp, the valve moves at 0.021 m/s and $ρ$ is 2.1 mm: the osculating circle has shrunk into the cusp.

### What it shows

The split needs a direction of motion, and at the cusp there is none:

$$ a = (dv/dt) T + (v²/ρ) N $$

Approaching it, $ρ = v²/a_n$ goes to zero with $v$ while $|a|$ stays 134.4 m/s². Read in the hub's frame, the same 134.4 m/s² is uniform circular motion, $Rω²$.

### Try

Roll at 10 rad/s: the acceleration falls to a quarter, 33.6 m/s², and the cycloid's shape is unchanged, ρ at the top still 1.344 m.

### Where the model stops

The path is prescribed (A1.20): the wheel rolls without slipping by fiat, and the friction that makes it roll is Tier 7's.

### Sources

Christiaan Huygens, *Horologium oscillatorium* (1673), Part III: the evolute of a cycloid is an equal cycloid, which gives ρ = 4R |sin(ωt/2)|. The wheel's radius and rate are illustrative.
