**The question.** What if light crawled at 10 m/s, the speed of a sprinter? A sheet of current is switched on, and a charge waits 5 m away.

**The calculator's answer.** The bench's constants fix light's speed, c = 1/√(μ₀ ε₀). This universe keeps μ₀ as measured and makes ε₀ = 1/(μ₀ c²) ten million million times larger, 7957.75 F/m. The news of the switch reaches 5 m at 5 m / (10 m/s) = **0.5 s**. The sheet's field, −K/(2 ε₀ c) = −μ₀ c K / 2, is then **−6.2832 × 10⁻⁶ V/m** for K = 1 A/m: the slower light, the weaker the field a current makes.

**In the scene.** The what if is set first: light at 10 m/s, flagged in every reading (A11.51). A line of 400 cells of 5 cm, S = 0.5, so dt = 2.5 ms. A sheet of 1 A/m along y is switched on at t = 0 at the origin; a probe reads the field 5 m along, where the **Charge 5 m away** marks the place. The scene's clock steps every 10 ms and stops at 1 s.

**Look.**

*t = 0.45 s.* 180 grid steps. The probe reads E_y = −4.12392 × 10⁻¹⁰ V/m: the grid's dispersion lets a faint precursor run ahead of the front, waves shorter than a few cells travelling slower than c and the longest ones arriving first. The field near the sheet already holds −7.9 × 10⁻⁶ V/m at its largest.

*t = 0.55 s.* 220 steps. The front has passed: E_y = −5.72088 × 10⁻⁶ V/m and c B_z = −5.46316 × 10⁻⁶ V/m, rising to the formula's value.

*t = 1 s.* 400 steps. E_y = −6.22774 × 10⁻⁶ V/m, within 0.9% of −6.2832 × 10⁻⁶ V/m, the rest still settling behind the smeared front at S = 0.5.

**What it shows.** Every interaction carries its news at a finite speed, and the speed sets what "at once" means. In our universe the 3.3 ns light needs to cross a metre is far below any time a hand can measure, which is why Coulomb's and Ampère's laws looked instantaneous for a century.

**Try.** Set the Courant number to 1: the front arrives sharp at 0.5 s, the line's magic step. Drag light's speed to 1 m/s: the charge waits 5 s.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
scene.add_field_grid(
    "line", cells=(400,), cell=decimal("0.05", METRE), origin=(decimal("-10.025", METRE),)
)
scene.add_field_source("sheet", "line", "switched", (0.0,), 1, decimal("1", AMPERE / METRE))
scene.add_probe("5 m away", "line", (5.0,))
```

**Sources.** J. C. Maxwell, "A dynamical theory of the electromagnetic field", *Phil. Trans. R. Soc.* 155, 459 (1865), Part VI; G. Gamow, *Mr Tompkins in Wonderland* (1940), where the speed of light is a few metres a second.
