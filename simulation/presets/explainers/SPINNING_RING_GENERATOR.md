**The question.** Spin the trigger's ring 50 times a second about a diameter in a field of 0.01 T. What EMF does it make, what current, and who pays for the heat?

**The calculator's answer.** The flux through the ring is B A cos ωt with A = π (5 cm)² = 7.85398 × 10⁻³ m², so the EMF is B A ω sin ωt, of amplitude 24.674 mV at ω = 314.159 rad/s (A11.20). The ring's impedance is √(R² + (ωL)²) = 1.7262 mΩ, so the current's amplitude is 14.294 A, lagging the EMF by atan(ωL/R) = 2.78°. The mean heat is ½ R I₀² = 0.176 W, and the field's mean torque against the spin does that much work each second: the generator's account closed.

**In the scene.** A line along the ring's axis; the spin's EMF is a source in the ring, EMF₀ sin ωt, and the ring takes its exact step every 20 μs. The run stops at 0.04 s, two turns.

**Look.**

*t = 0.025 s.* The EMF at its peak, 24.674 mV; the current 14.275 ± 0.005 A, the calculator's I₀ cos 2.78° = 14.277 A, the lag seen at a moment.

*t = 0.04 s.* Two whole turns: heat 7.0456 mJ, so 0.17614 W on average, beside the source's 7.0467 mJ.

**What it shows.** A generator is a ring and a field and something to turn it. The current lags the EMF by the ring's own inductance, and the turning hand does work against the field's torque, every joule of it heat in the ring.

**Try.** Spin it ten times faster: the EMF grows tenfold and the lag grows to 25.9°.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.00002", SECOND))
scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
# B A omega for 0.01 T through the ring's 7.85398e-3 m^2 at 50 turns a second
scene.drive_ring_alternating(
    "Ring", decimal("0.0246740110", VOLT), decimal("314.159265358979", RADIAN_PER_SECOND)
)
scene.stop_at_time(decimal("0.04", SECOND))
```

**Sources.** M. Faraday, Experimental Researches, First Series (the disc and the spinning conductor, to read); MIT 8.02 Spring 2002 (W. Lewin), Lecture 17.
