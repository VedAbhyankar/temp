### The question

Three copies of the block on a spring, 1 kg on 100 N/m in the Earth's pull, each pulled 0.1 m below its balance and let go. Each has a dashpot beside its spring that resists motion with b times the speed: b = 4, 20 and 50 kg/s. How does each come back to rest, and where does its energy go?

### The calculator's answer

With the dashpot, Newton's second law reads x'' + 2γ x' + ω₀² x = 0, with ω₀ = √(k/m) = 10 rad/s and γ = b/(2m). The roots of λ² + 2γλ + ω₀² = 0 decide the motion (A9.15).

- b = 4 kg/s, γ = 2 s⁻¹, below ω₀: under-damped. The block rings at ω_d = √(ω₀² − γ²) = 9.79796 rad/s inside the envelope 0.1 e^(−2t) m; its quality factor ω₀/(2γ) is 2.5.
- b = 20 kg/s, γ = ω₀: critical. x = −0.1 (1 + 10 t) e^(−10t) m, the quickest return with no overshoot: −4.043 mm at 0.5 s.
- b = 50 kg/s, γ = 25 s⁻¹: over-damped. The roots are −2.0871 s⁻¹ and −47.913 s⁻¹; the slow one rules, and the block creeps back.

Each block starts with ½ k (0.1 m)² = 0.5 J above its balance, 1.5 J in all, and the dashpots turn it to heat at the rate b v² (A9.18).

### In the scene

A flat scene on the Earth, stepped every 1 ms by velocity Verlet. The three springs hang one below the other on the line x = 0, their tops fixed at y = 1, −1 and −3 m, each with its dashpot to the same top: Under (4 kg/s), Critical (20 kg/s) and Over (50 kg/s). Each block starts at rest 1.1982022 m below its top, 0.1 m below its balance. Each is alone on its own line along the pull, so each carries the oscillator's closed form (A9.25). The scene stops at 1.5 s.

### Look

At t = 0.5 s, under has passed its balance and come back: 0.55 mm above it, moving down at 0.369 m/s. Critical is 4.043 mm below its balance, as the closed form gives, and still rising at 0.034 m/s. Over is 36.8 mm below its balance. Every block's range holds its calculator's value: Under's −0.0976488 ± 1.8 × 10⁻⁶ m against the closed form's −0.0976488 m.

At t = 1.5 s, under rings on, 1.78 mm above its balance, inside its envelope of 4.98 mm. Critical has come home: −2.0982 ± 4.1 × 10⁻⁶ m, its balance at −2.0982022 m. Over is still 4.57 mm below. The dashpots have made 1.49779 ± 0.00068 J of heat; with the 2.2 mJ left in the motion and the springs, the energy account balances within its ranges ("ledger kept True").

### What it shows

Damping decides how an oscillator comes to rest, and the critical value b = 2√(k m) = 20 kg/s divides ringing from creeping. A car's shock absorber is tuned near it. Too much damping is as slow as too little: Over, with the most damping, is the last to arrive. Every joule the springs lose turns up as heat in the dashpots.

### Try

Set Under's damping to 0: it swings for ever, its energy kept. Set it to −1 kg/s with a source named ("wind"): the swing grows as e^(t/2), fed from outside (A9.3). Without a source the scene refuses a damping below zero.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
for name, top, damping in (
    ("Under", "1", "4"),
    ("Critical", "-1", "20"),
    ("Over", "-3", "50"),
):
    anchor = Vector2(0.0 * METRE, decimal(top, METRE))
    block = scene.add_body(
        name,
        x=anchor + Vector2(0.0 * METRE, decimal("-1.1982022", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(
        f"{name} spring",
        block.id,
        decimal("100", STIFFNESS),
        anchor=anchor,
        rest_length=decimal("1", METRE),
    )
    scene.add_dashpot(f"{name} dashpot", block.id, decimal(damping, DAMPING), anchor=anchor)
scene.stop_at_time(decimal("1.5", SECOND))
```

### Sources

MIT 8.03 (Walter Lewin), Lecture 2 (damped oscillations); A. P. French, "Vibrations and Waves" (MIT Introductory Physics Series, 1971), ch. 3.
