### The question

A cycloid is sharp at its cusps and flat at its top. How large is its radius of curvature along the arch, and where are the centres of curvature? Huygens needed both to make a pendulum swing in equal times.

### The calculator's answer

With x = R(θ − sin θ), y = R(1 − cos θ), the radius of curvature ρ = (x'² + y'²)^(3/2) / |x'y'' − y'x''| works out to 8R³ sin³(θ/2) / 2R² sin²(θ/2) = 4R|sin(θ/2)|. For R = 1 m: zero at the cusp, 2.83 m at θ = π/2, 4 m at the top, where the centre of curvature lies 2R below the arch.

### In the scene

A path of kind `cycloid` of radius 1 m and rate 1 rad/s, so θ = t. The readings show the radius and centre of curvature. The run stops at the top of the arch, t = π s. The step is 1 ms.

### Look

At t = 0 s, the point is at the cusp with speed zero; the sandbox refuses the split (A1.21), and the radius of curvature is zero.

At t = 1.571 s, θ = π/2, the point is at (0.57, 1.00) m moving at 1.41 m/s. The radius of curvature is 2.83 m, and its centre is at (2.57, −1.00) m, below the ground: the circle of curvature is larger than the wheel.

At t = 3.1416 s, the top, the point is at (3.14, 2) m moving at 2 m/s, and the radius of curvature is 4 m, its centre at (3.14, −2) m, two radii below the arch.

### What it shows

The radius of curvature grows from zero at the cusp to 4R at the top. The centres of curvature trace a second cycloid of the same size, the evolute, displaced so that its cusp lies under the first arch's top. A pendulum whose string wraps on cheeks shaped as that evolute swings along the cycloid in equal times, Huygens's cycloidal pendulum (*Horologium Oscillatorium*, 1673, Part III).

### Try

Set R to 2 m: every ρ doubles, 8 m at the top. Set the rate to 2 rad/s: the top comes at π/2 s and ρ there is still 4R, since ρ depends on θ and R alone.

### Where the model stops

The path is prescribed (A1.20); the pendulum's isochronism on the cycloid is Tier 8's to run.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
rim = curvilinear.cycloid(Vector.zero(2, METRE), decimal("1", METRE), decimal("1", SECOND**-1))
scene.add_path("Rim", rim)
scene.stop_at_time(decimal("3.1416", SECOND))
```

### Sources

Huygens, *Horologium Oscillatorium* (1673): Part II (the cycloid) and Part III (the evolutes). The proposition numbers in the Latin are not yet read: the dossier lists both parts as unread, so no proposition number is cited here, and the number is to be read from the Latin file named in the dossier (`docs/project/stops/stop01_specs.md`, section 4, T1-12). The radius of curvature is worked by hand from the parametric curve (`[hand]`), and the run's readings are the sandbox's, with ranges as printed.
