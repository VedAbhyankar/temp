### The question

Two mirrors face each other 1 m apart, and a flash of light runs between them; each round trip is one tick. One such clock stands still, a second moves at 0.6 c along a line across its mirrors. Light runs at c in this frame for both clocks. How often does each tick?

### The calculator's answer

At rest the flash goes 1 m out and 1 m back: 2 m/c = 6.67128 ns a tick. The moving clock's second mirror moves on while the flash crosses, so the flash runs along a diagonal. In the half tick t/2 it covers c t/2 on the hypotenuse of a triangle whose legs are 1 m across and 0.6 c t/2 along: (c t/2)² = (1 m)² + (0.6 c t/2)², so t = 2 m/(0.8 c) = 8.33910 ns, γ = 1.25 times the clock at rest. The mirrors stay 1 m apart in this frame: a boost changes a length along its velocity and leaves one across it as it was (A13.28).

### In the scene

A relativistic scene in a plane, stepped every 0.1 ns, run for 55 ns. The clock at rest has its mirrors at y = 0 and 1 m; the moving clock has them at y = 2 and 3 m, both moving at 0.6 c along x. Each mirror is a body of the scene with its own clock. A watch asks when the moving clock's first mirror has aged six of the resting clock's ticks, 6 × 6.67128 ns = 40.0277 ns of its own time.

### Look

At t = 50.05 ns, the watch's event, its window 50.0 to 50.1 ns, validated. The calculator's moment is 1.25 × 40.0277 ns = 50.0346 ns, the moving clock's sixth tick: six ticks of the moving clock and six ticks of its mirror's own clock come at one event.

At t = 55 ns, the clock at rest has ticked 8 times and the moving one 6 times. The Relativity readings give the moving flash's velocity a magnitude of 2.99792 × 10⁸ m/s within its range, c, along the diagonal, and its mirrors' clocks read 44.0 ns, behind the scene's 55.0 ns by 11.0 ns.

### What it shows

Time dilation follows from light's speed alone. The moving clock ticks every 8.33910 ns in the frame where it moves, and every 6.67128 ns by its own mirrors' clocks, which run slow by the same factor γ. A rider on the moving clock sees the light go straight up and down and counts 6.67128 ns a tick, the same as the resting clock in its own frame (A13.1).

### Try

In the build below, give the moving clock 0.8 c: γ = 5/3, and it ticks every 11.1188 ns. At 0.99 c, γ = 7.08881 and it ticks every 47.2915 ns. Load [Muons at γ = 29.33](preset:MUONS_AT_GAMMA_29), whose clocks are muons.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-10", SECOND))
scene.set_relativity(True)
across = Vector2(ZERO, decimal("1", METRE))
scene.add_light_clock("At rest", Vector2(ZERO, ZERO), across, STILL)
scene.add_light_clock("At 0.6 c", Vector2(ZERO, decimal("2", METRE)), across, speed("0.6"))
moving_mirror = scene.objects()[2]
six_ticks_at_rest = decimal("12", METRE) / C  # six round trips of 2 m at c
scene.watch_proper_time(moving_mirror.id, six_ticks_at_rest)
scene.stop_at_time(decimal("55e-9", SECOND))
```

### Sources

A. Einstein, "Zur Elektrodynamik bewegter Körper", Annalen der Physik 17, 891 (1905), §4; E. F. Taylor and J. A. Wheeler, Spacetime Physics, 2nd edition (1992), chapter 1; MIT 8.20, Introduction to Special Relativity, time dilation.
