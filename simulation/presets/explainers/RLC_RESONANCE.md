**The question.** A coil of 1 mH, a resistor of 10 Ω and a capacitor of 1 μF in a loop, driven by 1 V at 31 623 rad/s. How large does the current grow, and how fast?

**The calculator's answer.** The loop obeys L q̈ + R q̇ + q/C = EMF, Tier 9's damped oscillator with L for the mass, R for the damping and 1/C for the stiffness (A11.28). Its natural frequency is 1/√(LC) = 31 623 rad/s, the drive's, so the coil's and the capacitor's reactances cancel and the steady current is EMF/R = 0.1 A in phase with the drive. It builds as 1 − e^(−t R/(2L)), with 2L/R = 0.2 ms. Q = (1/R)√(L/C) = 3.1623.

**In the scene.** A lumped coil with its capacitor, no shape, stepped by the implicit midpoint rule every 0.5 μs; the drive is a source EMF₀ sin ωt. The run stops at 2 ms.

**Look.**

*t = 0.0002 s.* One time constant 2L/R: I = 5.554 mA with the drive at 41.36 mV.

*t = 0.001 s.* I = 20.65 mA as the drive reads 205.38 mV: the current is 0.1005 times the drive, nearly in phase.

*t = 0.002 s.* I = 40.19 mA with the drive at 402.0 mV: I/EMF = 0.09997 per ohm, 1/R. The stored energy, ½ L I² + ½ q²/C, has reached 5.0 μJ, ½ L I₀² for I₀ = 0.1 A. The source has given 89.42 μJ, the resistor has made 84.41 μJ of heat.

**What it shows.** Tier 9's resonance, in a circuit: the drive's energy goes all to heat once the stored energy has built, and the stored energy passes between the coil's field and the capacitor's.

**Try.** Drive at 20 000 rad/s: the reactance ωL − 1/(ωC) is −30 Ω, and the steady current falls to EMF/|Z| = 31.6 mA, leading the drive. Set R to 1 Ω: the current builds ten times more slowly to 1 A.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.0000005", SECOND))
scene.add_coil(
    "Circuit", decimal("0.001", HENRY), decimal("10", OHM), decimal("0.000001", FARAD)
)
scene.drive_ring_alternating(
    "Circuit", decimal("1", VOLT), decimal("31622.7766016838", RADIAN_PER_SECOND)
)
scene.stop_at_time(decimal("0.002", SECOND))
```

**Sources.** MIT 8.02 Spring 2002 (W. Lewin), Lecture 25; Tier 9's notes, "Resonance".
