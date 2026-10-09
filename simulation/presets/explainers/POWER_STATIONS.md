**The question.** A power station is a heat engine between its boiler and its cooling water. How close do real plants come to Carnot's bound?

**The calculator's answer.** Curzon and Ahlborn's Table I (1975) gives three plants' temperatures and observed efficiencies. Carnot's bound is 1 − T_c/T_h. Curzon and Ahlborn's engine takes its heat across finite conductances and is run at its greatest power; its efficiency is 1 − √(T_c/T_h).

| Plant | T_c | T_h | Carnot | Curzon–Ahlborn | Observed |
|---|---|---|---|---|---|
| West Thurrock, coal | 298.15 K | 838.15 K | 0.644 | 0.404 | 0.36 |
| CANDU, heavy-water reactor | 298.15 K | 573.15 K | 0.480 | 0.279 | 0.30 |
| Larderello, geothermal | 353.15 K | 523.15 K | 0.325 | 0.178 | 0.16 |

The table prints no uncertainties. Each observed efficiency's σ is estimated from the scatter about Curzon and Ahlborn's formula, about 10 percent of the value (DATA.md, rule 3). That σ cannot test Curzon and Ahlborn's formula; it tests Carnot's.

**In the scene.** One Carnot engine of 1000 argon atoms between baths at West Thurrock's 838.15 K and 298.15 K, from 1 µm to 2 µm, its piston at 1.75 m/s. A turn lasts 2.690 µs; the scene stops at 8.7 µs, after three turns.

**Look.**

*t = 8.7 µs.* The three turns give 0.618, 0.599 and 0.668, a mean of **0.628 ± 0.020**, which agrees with Carnot's 0.644 at 0.79 standard errors. Beside it the plants: West Thurrock's 0.36 ± 0.036 lies **7.86 σ** below Carnot's bound, CANDU's 0.30 ± 0.030 lies **5.97 σ** below, Larderello's 0.16 ± 0.016 **10.26 σ** below: each disagrees. Curzon and Ahlborn's figures lie 1.20, 0.70 and 1.14 σ away, each labelled circular, and their residuals, −11, +8 and −10 percent, show no trend with temperature.

**What it shows.** Carnot's bound is a ceiling, and a plant that is paid for its power sits far below it. A slow engine reaches the ceiling and delivers nothing; the molecules here reach 0.63 at a piston speed of 0.7 percent of their thermal speed. A plant's heat crosses metal walls and boundary layers at finite rates, and the efficiency at greatest power, 1 − √(T_c/T_h), predicts all three plants within their scatter with no parameter fitted. The second law sets the ceiling; the rates of heat flow set where engines run.

**Try.** Raise the hot bath to 1100 K: Carnot's bound becomes 0.729 and Curzon and Ahlborn's 0.479. [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) shows the molecules' engine losing efficiency as it gains power.

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-8", SECOND))
scene.add_heat_engine("Engine at West Thurrock's temperatures", "carnot",
                      decimal("838.15", KELVIN), decimal("298.15", KELVIN),
                      decimal("1e-6", METRE), decimal("2e-6", METRE),
                      decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)
scene.stop_at_time(decimal("8.7e-6", SECOND))
```

**Sources.** F. L. Curzon and B. Ahlborn, 'Efficiency of a Carnot engine at maximum power output', *American Journal of Physics* 43, 22–24 (1975), Table I. MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2.
