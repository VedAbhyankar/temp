**The question.** A flat sheet of current, 1 A along y for every metre of its width, is switched on at t = 0 at x = 0. A second sheet stands 1 m away. When does the second sheet first feel the first, and how strong is the field when it does?

**The calculator's answer.** Light crosses 1 m in 1 m / c = **3.33564 ns**. Maxwell's equations give a sheet's field in closed form (Feynman, *Lectures* Vol. II, §18-4): E_y = −K(t − |x|/c) / (2 ε₀ c), and c B_z of the same size. With K = 1 A/m that is −μ₀ c K / 2 = **−188.365 V/m**, μ₀ being CODATA 2018's 1.25663706212 × 10⁻⁶ N/A². Before 3.33564 ns the field at the far sheet is zero; after, −188.365 V/m.

**In the scene.** A line of 1024 cells, each 1/128 m = 7.8125 mm wide, stepped at the Courant number S = c dt / ds = 1, so dt = 26.0597 ps. The line's origin sits at −4.00390625 m, which puts x = 0 exactly half-way between two nodes: the sheet's current is shared equally by them. A probe reads E and c B at x = 1 m, where the **Far sheet** marks the place. The scene's clock steps every 0.1 ns, and after each of its steps the grid takes as many of its own steps as fit. The scene stops at 5 ns.

**Look.**

*t = 3.3 ns.* The grid stands at 126 steps, 3.28352 ns. The probe reads E = (0, 0, 0) V/m and c B = (0, 0, 0) V/m: the light from the sheet has not yet crossed the metre. The field near the sheet already holds −188.365 V/m, its largest value.

*t = 3.4 ns.* 130 steps, 3.38776 ns. The probe reads E_y = −188.365 V/m and c B_z = −188.365 V/m, each ± 1.4 × 10⁻⁷ V/m. The front passed the far sheet at 128 steps, 3.33564 ns: the nearer of its two nodes, 127.5 cells from the sheet, turned on then, and the farther one a step later.

*t = 5 ns.* 191 steps. Every node within 191 cells of the sheet holds −188.365 V/m, every node beyond it 0. The radius 2 × 10⁻⁷ V/m holds the grid's rounding and μ₀'s three standard uncertainties.

**Against what was measured.** The scene sets Maxwell's 1/√(μ₀ ε₀), its own c, beside every measured speed of light (`LIGHT_SPEED` in `simulation/datasets/light_speed.py`; the apparatus printed beside the speeds is a dataset of its own and is no evidence). Evenson's methane laser of 1972, 299 792 456.2 ± 1.1 m/s, stands **1.64σ** off: it agrees. Foucault's 298 million m/s of 1862 is, in his words, "la vitesse absolue de la lumière dans l'espace" (*C. R.* 55, p. 501), the speed in vacuum, so it meets c itself; he bounds its corrections at 500 000 m/s, read as a maximum (σ = 500 000/√3 = 288.7 km/s). It stands **6.21σ** below c: it disagrees, his error larger than he allowed. Rømer's 22 minutes across the orbit (2 au / c = 998.01 s), Fizeau's figure as Maxwell quoted it, 314 858 km/s, Foucault's own repetition of 298 000 km/s in November 1862 with no bound beside it, the 308 000 km/s he says was received before him, and Weber and Kohlrausch's ratio of units, 310 740 km/s, were printed with no uncertainty: each verdict is undecided.

**What it shows.** The field travels. Before the displacement current, Ampère's law set B by the currents at every instant, and the far sheet would have felt the switch at once. With ε₀ ∂E/∂t added, Faraday's and Ampère–Maxwell's laws pass the change from E to B and back, one cell a step, and at S = 1 on a line the grid carries it exactly: each node holds the formula's value to rounding, the discrete d'Alembert solution (A11.37).

**Try.** Set the Courant number to 0.5: the front spreads over a few cells, the grid's dispersion, and the field arrives smeared. Move the sheet so that it sits on a node: the two neighbours are no longer shared equally, and the field alternates cell by cell around the formula's value. Slow light to 10 m/s ([What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE)).

**Build it yourself.**

```python
scene.set_step_size(decimal("0.0000000001", SECOND))
scene.add_field_grid(
    "line",
    cells=(1024,),
    cell=decimal("0.0078125", METRE),
    courant=1.0,
    origin=(decimal("-4.00390625", METRE),),
)
scene.add_field_source("sheet", "line", "switched", (0.0,), 1, decimal("1", AMPERE / METRE))
scene.add_probe("far sheet", "line", (1.0,))
```

**Sources.** R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, §18-4 (a travelling field); A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), ch. 2 (the magic time step); MIT 8.02 Spring 2002 (W. Lewin), Lecture 18 (the displacement current).
