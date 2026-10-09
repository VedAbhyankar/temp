**The question.** On a hot day a road far ahead looks wet: a pool of sky lies on it, and cars stand in it upside down. Nothing wet is there. What brings the sky down onto the road, and from how far away is it seen?

**The calculator's answer.** Air's index falls as its temperature rises, since warm air is thinner. The modified Edlén equation (D11d.9), for dry air at 101 325 Pa and 589.3 nm, gives n = 1.000247 at 50 °C and 1.000263 at 30 °C: the index rises **1.635 × 10⁻⁵** across the 10 cm above the road. A ray bends toward the higher index, d/ds(n dr/ds) = ∇n, and along the road nothing changes, so n cos θ is kept along the ray (θ its angle to the horizontal). A ray that leaves the uniform air heading down at θ₀ turns flat where n falls to n_top cos θ₀, and turns back up if that happens above the road. The steepest ray that turns back has cos θ₀ = n_road/n_top: **θ₀ = 0.3276°**. A ray grazing the layer curves with radius n/(dn/dy) = **6118 m**.

From an eye 1.5 m up, a ray at that angle would meet the road 1.5 m / tan 0.3276° = 262 m ahead. Every ray aimed at the road beyond about 260 m turns back before it gets there and comes from the sky: the eye sees sky on the road.

**In the scene.** A table of two axes holds the road's air: 50 °C at the road, rising linearly to 30 °C at 10 cm, uniform above to 3 m, in 8 strata each with n² linear in height (A11.80). Inside each stratum the ray is a parabola, traced exactly (A11.61). Four rays leave an eye 1.5 m up, heading down with slopes 0.0050, 0.0054, 0.0058 and 0.0060 (0.286°, 0.309°, 0.332° and 0.344°). Heights are drawn stretched.

**Look.**

*t = 400 ns.* Light has run 120 m. All four rays are still straight: above 10 cm the air is uniform.

*t = 1.4 µs.* The scene stops. The two shallower rays turned back inside the layer: the one at slope 0.0050 reached below 2.5 cm and leaves at x = 400 m heading 0.8486° upward; the one at 0.0054 reached below 1.25 cm. The two steeper ones, past 0.3276°, met the road at 271.3 m and 259.2 m.

**What it shows.** The wet road is an image of the sky, refracted by air whose index changes by a sixtieth of a thousandth. Light takes the path of stationary optical length, and near hot ground the quickest path from the sky to the eye dips down and up. The pool sits where the turning rays end, at the boundary angle, and recedes as the eye approaches, since the angle stays fixed.

**Try.** Cool the road to 40 °C: the index rises half as much, the boundary angle falls to 0.23°, and the pool moves out to about 370 m. Raise the eye to 3 m: the pool moves out in proportion.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from simulation.presets.tier11d import at

scene.set_step_size(decimal("1e-8", SECOND))
scene.stop_at_time(decimal("1.4e-6", SECOND))
scene.add_optical_table("Hot road")
scene.add_hot_road("Hot road", "Air over the road", decimal("50", DIMENSIONLESS),
                   decimal("30", DIMENSIONLESS), decimal("0.1", METRE), decimal("3", METRE),
                   decimal("400", METRE))
for slope in ("-0.0050", "-0.0054", "-0.0058", "-0.0060"):
    scene.add_ray("Hot road", f"Eye, slope {slope}", at("0", "1.5"),
                  Vector2(decimal("1", DIMENSIONLESS), decimal(slope, DIMENSIONLESS)))
```

**Sources.** Stone and Zimmerman, NIST, the modified Edlén equation; K. P. Birch and M. J. Downs, *Metrologia* 30, 155 (1993) (D11d.9). The road's temperatures are chosen. MIT 8.02 (Lewin), Spring 2002, Lecture 29.
