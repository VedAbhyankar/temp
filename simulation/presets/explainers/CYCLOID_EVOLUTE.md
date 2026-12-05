### The question

A cycloid is sharp at its cusps and flat at its top. How large is its radius of curvature along the arch, and where are the centres of curvature? Huygens needed both to make a pendulum swing in equal times.

### The calculator's answer

The arch, and its derivatives in $θ$:

$$
x = R(θ − sin θ),   y = R(1 − cos θ)
x′ = R(1 − cos θ),   y′ = R sin θ
x″ = R sin θ,   y″ = R cos θ
$$

With $1 − cos θ = 2 sin²(θ/2)$:

$$
x′² + y′² = R²(2 − 2 cos θ) = 4R² sin²(θ/2)
x′y″ − y′x″ = R²((1 − cos θ) cos θ − sin² θ) = −2R² sin²(θ/2)
$$

so the radius of curvature is

$$
ρ = (x′² + y′²)^{3/2} / |x′y″ − y′x″|
  = 8R³ |sin(θ/2)|³ / (2R² sin²(θ/2))
  = 4R |sin(θ/2)|
$$

The centre of curvature lies a distance $ρ$ along the inward normal:

$$ (x_c, y_c) = (R(θ + sin θ), −R(1 − cos θ)) $$

For $R = 1 m$:

| $θ$ | $ρ$ | centre |
|---|---|---|
| 0, the cusp | 0 | (0, 0) m |
| $π/2$ | 2.83 m | (2.57, −1.00) m |
| $π$, the top | 4 m | (3.14, −2) m, $2R$ below the arch |

::: figure plot
xlabel: x, m
ylabel: y, m
path: the arch | t - math.sin(t) | 1 - math.cos(t) | 0 | 6.2832
path: the centres of curvature, the evolute | t + math.sin(t) | -(1 - math.cos(t)) | 0 | 6.2832 | 4 3
path: the circle of curvature at θ = π/2 | 2.5708 + 2.8284*math.cos(t) | -1 + 2.8284*math.sin(t) | 0 | 6.2832 | 2 3
point: the run's centres | 2.57 | -1.0
point: the run's centres | 3.14 | -2.0
caption: The arch for R = 1 m and its evolute, from the formulas: the centres of curvature trace an equal cycloid hanging below the ground, its cusp under the arch's top. The dotted circle, radius 2.83 m about (2.57, −1.00) m, osculates the arch at θ = π/2.
:::

### In the scene

A path of kind `cycloid` of radius 1 m and rate 1 rad/s, so $θ = t$. The readings show the radius and centre of curvature. The run stops at the top of the arch, $t = π s$. The step is 1 ms.

### Look

At $t = 0 s$, the point is at the cusp with speed zero; the sandbox refuses the split (A1.21), and the radius of curvature is zero.

At $t = 1.571 s$, $θ = π/2$, the point is at $(0.57, 1.00) m$ moving at 1.41 m/s. The radius of curvature is 2.83 m, and its centre is at $(2.57, −1.00) m$, below the ground: the circle of curvature is larger than the wheel.

At $t = 3.1416 s$, the top, the point is at $(3.14, 2) m$ moving at 2 m/s, and the radius of curvature is 4 m, its centre at $(3.14, −2) m$, two radii below the arch.

### What it shows

The radius of curvature grows from zero at the cusp to 4R at the top. The centres of curvature trace a second cycloid of the same size, the evolute, displaced so that its cusp lies under the first arch's top. A pendulum whose string wraps on cheeks shaped as that evolute swings along the cycloid in equal times, Huygens's cycloidal pendulum (*Horologium Oscillatorium*, 1673, Part III).

### Try

Set R to 2 m: every ρ doubles, 8 m at the top. Set the rate to 2 rad/s: the top comes at π/2 s and ρ there is still 4R, since ρ depends on θ and R alone.

### Where the model stops

The path is prescribed (A1.20); the pendulum's isochronism on the cycloid is Tier 8's to run.

### Sources

Christiaan Huygens, *Horologium Oscillatorium* (1673): Part II (the cycloid) and Part III (evolutes, where the evolute of a cycloid is shown to be an equal cycloid). The radius of curvature here is worked from the parametric curve x = R(θ − sin θ), y = R(1 − cos θ), and the run's readings agree with it: 2.8287 m at $t = 1.571 s$, 0.2 ms past θ = π/2, where 4 sin(π/4) m = 2.8284 m.
