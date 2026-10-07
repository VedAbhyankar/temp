### The question

Pump a bicycle tyre and the pump's barrel grows warm: the work done on the air has gone into its molecules. Push the handle slowly and the air follows a fixed curve of pressure against volume, the adiabat, the same curve whichever way the handle goes. Slam it and the air ends hotter than the adiabat allows, and the extra heat never returns as work. Here the air is a gas of 100 argon-like discs, and the piston halves its area. How much warmer does it get, and where does the slammed gas's extra heat come from?

### The calculator's answer

A disc that meets a wall moving at u along its normal n leaves as from a moving mirror, v' = v + 2(u − v·n)n, and its kinetic energy changes by ½m(v'² − v²). That change is the work the wall does on it, so the gas's energy rises by the piston's work, rebound by rebound: dU = W, the first law with no heat (A12.94).

Hard discs hold no potential energy, so their energy is all kinetic, U = (d/2)NkT, and the entropy splits into a part from the momenta and a part from the room the discs have: S = (d/2)Nk ln T + k ln Q(V). A compression with no heat and no entropy produced keeps (d/2) d ln T = −Z d ln V, with Z = PV/(NkT) (A12.95). For points Z = 1 and T V^(2/d) stays fixed: in a plane, d = 2, TV is constant and γ = (d + 2)/d = 2. Discs have room taken by their own size: with Henderson's Z for a fluid of discs, ln(T₁/T₀) = ln(η₁/η₀) + F(η₁) − F(η₀), F(η) = 9/(8(1 − η)) − (7/8) ln(1 − η) − 9/8, η the packing. In a box of 100 discs the walls thin the gas beside them (A12.35); the adiabat with that thinning and without it bound the estimate.

For the dense gases, halved from a packing of 0.1082 to 0.2248 at 273.15 K, the adiabat of points ends at 567.36 K, the adiabat of discs at 745.88 K with the walls' thinning and 775.26 K without it. A compression that ends at T where the adiabat ends at T_ad has produced the entropy ΔS/k = (d/2)N ln(T/T_ad) = 100 ln(T/T_ad).

### In the scene

Six gases of 100 discs of argon's mass, 0.34 nm across, at 273.15 K. The dilute one fills a square 30 nm a side; the five dense ones a square 9.5 nm a side. Each box's left wall is a piston that moves in by half the box and then rests: the dilute gas at 20 m/s, the dense gases at 6 m/s and at 20 m/s, each twice with different seeds, and once at 400 m/s, 95 percent of the dense gas's sound speed at the start, c = 423 m/s by the formula of [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE); the dilute gas's is 344 m/s. The run stops at 0.84 ns, after the slowest stroke has ended at 0.79 ns.

### Look

At t = 0.84 ns, every piston at rest. The books: the dense gas at 6 m/s took W = 6.715517398 × 10⁻¹⁹ J and gained dU = 6.715517398 × 10⁻¹⁹ J, within a rounding bound of 2.6 × 10⁻³⁰ J; every gas's books are kept to that bound.

| Gas | T at the end | adiabat, walls thinned and not | ΔS/k |
|---|---|---|---|
| dense, 6 m/s | 759.55 K | 745.88 to 775.26 K | 1.8 ± 3.9 |
| dense, 6 m/s, again | 748.74 K | 745.88 to 775.26 K | 0.4 ± 3.9 |
| dense, 20 m/s | 748.64 K | 745.88 to 775.26 K | 0.4 ± 3.9 |
| dense, 20 m/s, again | 772.46 K | 745.88 to 775.26 K | 3.5 ± 3.9 |
| dense, 400 m/s | 1516.46 K | 745.88 to 775.26 K | 71.0 ± 3.9 |
| dilute, 20 m/s | 583.34 K | 564.42 to 564.73 K | 3.3 ± 0.06 |

Each ± is the walls' estimate alone. The two seeds of each slow speed differ by 1.4 and 3.1 in ΔS/k: the scatter of one run's ΔS/k, estimated from these two pairs, is 1.7, with two degrees of freedom.

### What it shows

The first law holds rebound by rebound, to 10⁻³⁰ J in 10⁻¹⁸ J. The four slow compressions of the dense gas end between the two bounds of the adiabat of discs and far from the adiabat of points, 567 K: a dense gas ends 32 percent hotter than an ideal one, because the discs' own size leaves less room, and the gas pushes back harder. Their entropy produced is zero within the walls' estimate and the scatter of the seeds.

The piston at 400 m/s ends at 1516 K, twice the adiabat's temperature, and produces 71 k of entropy. A piston that fast drives a front ahead of it, at 937 m/s, 2.2 times c, by Rankine and Hugoniot's conditions (A12.96); the gas it crosses is thrown in a few meetings from rest to the piston's speed and from 273 K to 804 K. That sudden crossing is irreversible: the front returns from the far wall and crosses the gas again, and the extra 1.0 × 10⁻²⁰ J each disc holds at the end, k × 756 K, is the work the piston did on a gas that had no time to arrange itself.

The dilute gas, its discs crossing some 18 nm between meetings at the start in a box 30 nm wide, ends 19 K above its adiabat, ΔS/k = 3.3 ± 1.7 when the scatter of the dense pairs is borrowed: it lies at 1.9 times that scatter, so this one run does not decide whether a piston at 6 percent of the sound speed already produces entropy in so rarefied a gas.

### Try

[Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE) pushes a long channel at 100 m/s and times the front. [An engine made of molecules](preset:CARNOT_ENGINE) runs a piston through a whole cycle.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("20e-12", SECOND))
side = decimal("9.5e-9", METRE)
for name, speed, seed, corner in (
    ("Dilute, 20 m/s", "20", 1, "0"), ("Dense, 6 m/s", "6", 1, "35e-9"),
    ("Dense, 6 m/s, again", "6", 2, "50e-9"), ("Dense, 20 m/s", "20", 1, "65e-9"),
    ("Dense, 20 m/s, again", "20", 2, "80e-9"), ("Dense, 400 m/s", "400", 1, "95e-9"),
):
    width = decimal("30e-9", METRE) if name.startswith("Dilute") else side
    scene.add_gas(
        name, 100, Vector(width, width), decimal("273.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
        low=Vector(decimal(corner, METRE), 0.0 * METRE),
    )
    stroke = width / 2.0
    rate = decimal(speed, METRE_PER_SECOND)
    scene.set_gas_piston(name, "left wall", [(stroke / rate, rate)])
scene.stop_at_time(decimal("0.84e-9", SECOND))
```

### Sources

D. Henderson, 'A simple equation of state for hard discs', Molecular Physics 30, 971 (1975). H. B. Callen, Thermodynamics and an Introduction to Thermostatistics, 2nd ed. (1985), ch. 4 and 16. Ya. B. Zel'dovich and Yu. P. Raizer, Physics of Shock Waves and High-Temperature Hydrodynamic Phenomena (1966), ch. I.
