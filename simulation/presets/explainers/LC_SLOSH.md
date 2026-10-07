**The question.** A capacitor of 1 μF, charged to 1 V, is joined to a coil of 1 mH with no resistance between them. The capacitor holds ½ C V² = 0.5 μJ in the electric field between its plates. Where does that energy go, and how often does it come back?

**The calculator's answer.** Round the loop Kirchhoff's law reads L q̈ + q/C = 0, Tier 9's oscillator with L for the mass and 1/C for the stiffness (A11.28). The charge swings as q(t) = q₀ cos ωt with q₀ = C V = 1 μC and ω = 1/√(LC) = 31 622.8 rad/s, a frequency of 5.03292 kHz and a period of 198.692 μs. The current is I = −ω q₀ sin ωt, of amplitude 31.623 mA. The capacitor's energy ½ q²/C and the coil's ½ L I² sum to 0.5 μJ at every moment: a quarter period after the start the capacitor is empty and the coil's field holds it all, ½ × 1 mH × (31.623 mA)² = 0.5 μJ.

**In the scene.** A lumped coil with its capacitor, no shape, stepped by the implicit midpoint rule every 0.5 μs, 397 steps a period (A11.28). Its phase error per step is of order (ω h)³/12 = 3.3 × 10⁻⁷ rad. The run stops at 0.4 ms, two periods.

**Look.**

*t = 0.05 ms.* A quarter period, to the step: q = −0.0103094 μC, I = −31.6211 mA, the coil's field holding 0.499947 μJ. The calculator at 50 μs gives q₀ cos(1.58114) = −0.01034 μC: the step's grid lands 0.33 μs past the quarter.

*t = 0.0995 ms.* Half a period: q = −0.999988 μC, the capacitor charged the other way round, and I = 0.152 mA, nearly still.

*t = 0.199 ms.* A whole period: q = 0.999954 μC, back where it began. The ledger reads no heat, no source, and a field gain of (1.1 ± 0.4) × 10⁻²¹ J: the energy has gone round the loop and come back whole.

*t = 0.4 ms.* q = 0.996601 μC and I = −2.60518 mA. The calculator gives q₀ cos(0.08257) = 0.996593 μC and −2.608 mA; the gap in the current, 3 μA, is the phase the midpoint rule gathers over 800 steps, about 10⁻⁴ rad.

**What it shows.** An LC circuit is a pendulum made of two fields. The energy sits in the capacitor's electric field, then in the coil's magnetic field, then back, 10 066 times a second (twice each period), and with no resistance none of it leaves. The quasi-static ratio reads none here, because the lumped coil has no size: a real coil 10 cm across would read 0.1 m/(c × 31.6 μs) = 1.1 × 10⁻⁵ (A11.26).

**Try.** Give the coil a resistance of 10 Ω: Q = (1/R)√(L/C) = 3.1623, and the amplitude decays as e^(−t/0.2 ms), the energy as e^(−t/0.1 ms), every joule of it heat. Quadruple C: the frequency halves.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.0000005", SECOND))
# 1 uF charged to 1 V holds 1 uC
scene.add_coil(
    "Circuit",
    decimal("0.001", HENRY),
    decimal("0", OHM),
    decimal("0.000001", FARAD),
    charge=decimal("0.000001", COULOMB),
)
scene.stop_at_time(decimal("0.0004", SECOND))
```

**Sources.** MIT 8.02 Spring 2002 (W. Lewin), Lecture 25; Purcell and Morin, Electricity and Magnetism, ch. 8; Tier 9's notes.
