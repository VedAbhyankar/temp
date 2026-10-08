### The question

Two blocks of 1 kg on springs of 100 N/m, each at rest on a level table with no friction, each pushed back and forth by a force of 1 N amplitude along its spring. One push repeats at 10 rad/s, the block's own angular frequency; the other at 8 rad/s. What does each block do?

### The calculator's answer

With the drive F₀ cos Ωt, Newton's second law reads x'' + ω₀² x = (F₀/m) cos Ωt, with ω₀ = 10 rad/s. Off resonance, from rest at the balance, x = F₀ (cos Ωt − cos ω₀t) / (m (ω₀² − Ω²)): at Ω = 8 rad/s that is (cos 8t − cos 10t)/36 m, two swings beating against each other, their sum within 2F₀/(m|ω₀² − Ω²|) = 0.0556 m, the beat's envelope returning to zero every 2π/(ω₀ − Ω) = π s. At resonance the two frequencies meet and the formula's limit is x = (F₀/(2mω₀)) t sin ω₀t: the swing grows by F₀/(2mω₀) = 0.05 m every second, without bound while the spring holds (A9.4).

### In the scene

A flat scene with no planet, stepped every 1 ms by velocity Verlet. Each block hangs at the end of a 1 m spring from a fixed point 1 m to its left: "At 10 rad/s" along y = 0.5 m, "At 8 rad/s" along y = −0.5 m. Each carries a drive of 1 N along x at its frequency. Each is alone on its spring's line, so each carries the oscillator's closed form, checked every step (A9.25). The scene stops at 1.6 s.

### Look


At t = 0.8 s. At 10 rad/s the block is at x = 0.0395748 ± 2.8 × 10⁻⁶ m, inside its growing envelope of 0.04 m; the calculator gives 0.0395743 m. At 8 rad/s the block is at 0.0316308 ± 2.3 × 10⁻⁶ m against the calculator's 0.0316301 m. The drives have done 0.159348 J of work, and the two blocks hold 0.159351 ± 4 × 10⁻⁵ J: the energy account balances.

At t = 1.6 s. The resonant block is at −0.0230352 ± 9.2 × 10⁻⁶ m, moving at 0.781 m/s, its envelope now 0.08 m; the calculator gives −0.0230323 m. The other is at 0.0536237 ± 6 × 10⁻⁶ m, near the top of its first beat (0.0556 m at π/2 s), against the calculator's 0.0536248 m. The drives have done 0.483542 J of work, and the blocks hold 0.483546 ± 0.00019 J.

### What it shows

A drive in step with the oscillator's own swing pushes the same way at the same moment of every cycle, so each push adds to the last: the amplitude grows in proportion to the time. Off resonance the drive is in step for a while and then against it, and the energy it gave is taken back every beat. With no damping nothing limits the resonant growth but the spring itself, which is how a singer breaks a glass and a marching column a bridge.

### Try

Add a dashpot of 2 kg/s to the resonant block: the growth stops at F₀/(b ω₀) = 0.05 m. Drive at 9.9 rad/s: the beats slow to 2π/0.1 = 62.8 s and swell to 2F₀/(m(ω₀² − Ω²)) = 1.005 m.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
for name, height, drive in (("At 10 rad/s", "0.5", "10"), ("At 8 rad/s", "-0.5", "8")):
    block = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(
        f"{name} spring",
        block.id,
        decimal("100", STIFFNESS),
        anchor=Vector2(decimal("-1", METRE), decimal(height, METRE)),
        rest_length=decimal("1", METRE),
    )
    scene.set_driving_force(
        block.id,
        "Drive",
        Vector2(decimal("1", NEWTON), 0.0 * NEWTON),
        decimal(drive, PER_SECOND),
    )
scene.stop_at_time(decimal("1.6", SECOND))
```

### Sources

MIT 8.03 (Walter Lewin), Lecture 4 (forced oscillations, resonance); A. P. French, Vibrations and Waves (1971), ch. 4.
