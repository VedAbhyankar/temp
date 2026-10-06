### The question

At the critical point liquid and vapour become the same. What does the isotherm through that point look like, and what does the fluid do there?

### The calculator's answer

On the critical isotherm, t = 1,

    p = 8/(3v − 1) − 3/v².

At v = 1 both dp/dv = −24/(3v − 1)² + 6/v³ = −6 + 6 and d²p/dv² = 144/(3v − 1)³ − 18/v⁴ = 18 − 18 vanish: the isotherm passes through (1, 1) with a level inflection. Near it p − 1 ≈ −(3/2)(v − 1)³. The isothermal compressibility, −(1/v) dv/dp, is infinite there: the smallest push changes the volume by a finite amount. At t = 1.2 the same volume gives p = 9.6/2 − 3 = 1.8, and the slope there is −24(1.2)/4 + 6 = −1.2: the fluid resists.

### In the scene

Two fluids compressed from v = 3 to 0.5 in 100 s, one at t = 1 and one at t = 1.2, read every 0.5 s. Each reaches v = 1 at t = 80 s.

### Look

At t = 50 s, v = 1.75: the critical fluid at p = 0.9028, the hotter at 1.2792.

At t = 60 s, v = 1.5: 0.9524 against 1.4095. Over these 0.25 critical volumes the critical fluid's pressure rose by 0.050, the hotter one's by 0.130.

At t = 80 s, v = 1: p = 1.000 and 1.800.

At t = 100 s, v = 0.5: p = 4.00 and 7.20, both liquid-like and stiff.

### What it shows

At the critical point the fluid gives way to any push, and its density fluctuates over regions of every size: a region can grow denser or thinner at almost no cost in pressure. Those fluctuations scatter light, and a sample at its critical point turns milky, critical opalescence, which Andrews saw in carbon dioxide. Measured, the compressibility diverges as (T − T_c)^(−γ) with γ near 1.24; van der Waals's mean field gives γ = 1. The mean field fails exactly where the fluctuations it ignores grow without bound, as [Fluctuations shrink as one over root N](preset:FLUCTUATIONS_SHRINK) shows they otherwise shrink.

### Try

Add a fluid at t = 1.05: its pressure at v = 1 is 8(1.05)/2 − 3 = 1.2, and its slope there is −24(1.05)/4 + 6 = −0.3.

### Build it yourself

```python
scene.set_step_size(decimal("0.5", SECOND))
scene.add_van_der_waals("At t_c", 1.0, 3.0, [(100.0, 1.0, 0.5)])
scene.add_van_der_waals("Above, t = 1.2", 1.2, 3.0, [(100.0, 1.2, 0.5)])
scene.stop_at_time(decimal("100", SECOND))
```

### Sources

T. Andrews, "Philosophical Transactions of the Royal Society" 159, 575 (1869). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 4; MIT 8.334 Statistical Mechanics II (Kardar), Lec. 1 (critical exponents).
