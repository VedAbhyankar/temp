**The question.** In George Gamow's story Mr Tompkins wakes in a town where light moves at a cyclist's speed. A what if: c = 10 m/s. What does a cyclist at 5 m/s look like, and what does her watch read?

**The calculator's answer.** At β = 0.5, γ = 1/√(1 − 0.25) = 1.1547. The cyclist is shorter along her motion by 1 − 1/γ = 13.4%, and her watch reads t/γ = 8.66025 s when the town's reads 10 s. A rider whose accelerometer reads 1 m/s² reaches u = 10 m/s of proper velocity after 10 s, a speed of u/√(1 + u²/c²) = 7.07107 m/s, and has ridden (c²/α)(√2 − 1) = 41.4214 m; her watch reads (c/α) asinh(1) = 8.81374 s.

**In the scene.** A relativistic scene in a plane whose speed of light is set to 10 m/s, stepped every 0.01 s. The cyclist moves at 5 m/s; the walker stands; the rider starts at rest with a proper acceleration of 1 m/s². The scene stops at 10 s.

**Look.**

*t = 10 s.* The cyclist's watch reads 8.66025 s, the walker's 10 s. The rider is at 41.4214 m moving at 7.07107 m/s, β = 0.707107, and her watch reads 8.81374 s. Every reading names the speed of light the scene uses, 10 m/s (A13.25).

**What it shows.** Relativity's effects scale with v/c. At our c of 299 792 458 m/s a cyclist's watch loses 1.4 × 10⁻¹⁶ of each second; in this town it loses 13.4%. Our universe hides relativity behind a large c.

**Try.** Raise c to 100 m/s: the cyclist's watch loses 0.125% and the rider reaches 9.95 m/s. Load [Galileo's universe](preset:GALILEOS_UNIVERSE), the other bent law.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_relativity(True)
scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
cruise = Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
scene.add_object("Cyclist", Vector2(ZERO, decimal("2", METRE)), cruise, NO_ACCELERATION)
scene.add_object("Walker", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
push = Vector2(decimal("1", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED)
scene.add_object("Rider", Vector2(ZERO, decimal("4", METRE)), STILL, push)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** G. Gamow, Mr Tompkins in Wonderland (Cambridge, 1940); MIT 8.20, length contraction and time dilation.
