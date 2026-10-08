**The question.** On a day in 1912 Millikan watched one drop of clock oil, his drop No. 6, for 45 minutes. With the plates off it fell 10.21 mm between two cross-hairs in about 11.88 s. With 5088.8 V across the 16 mm between the plates it rose, in 80.708 s while it carried 18 charges, in 22.366 s after it caught six more. What do the fall and the rise say about the drop and its charge?

**The calculator's answer.** A drop of radius a moving slowly through air of viscosity η feels Stokes's drag, 6π η a v. Where a is not large beside the mean free path l of the air's molecules, the drop slips through the gas, and Cunningham's correction divides the drag by 1 + A l/a (A11.88). Millikan's Table IV prints a = 0.000276 cm, l/a = 0.034, η = 1824 × 10⁻⁷ poise, the oil's density 0.9199 g/cm³, 22.82 °C and 75.62 cm of mercury; his p. 139 gives A = 0.874. So

    ζ = 6π η a/(1 + A l/a) = 6π × 1.824 × 10⁻⁵ Pa s × 2.76 × 10⁻⁶ m / 1.029716 = 9.21547 × 10⁻¹⁰ kg/s.

The drop's mass is (4/3)π a³ σ = 8.10133 × 10⁻¹⁴ kg. The air lifts it by ρ V g, with ρ = 1.2929 kg/m³ × (75.62/76) × (273.15/295.97) = 1.18725 kg/m³ by the gas law from the density of dry air at 0 °C and 76 cm (dataset SOUND). In the Earth's pull at the ground, g = G M/R² = 9.82022 m/s², the weight less the lift is (σ − ρ) V g = **7.94542 × 10⁻¹³ N**. The drop reaches its terminal speed in a few times m/ζ = 87.9 μs, and then falls at 7.94542 × 10⁻¹³ N/ζ = 0.862183 mm/s: 10.21 mm in **11.842 s**. In the plates' field E = 5088.8 V/0.016 m = 318 050 V/m a drop of n e rises at (n e E − 7.94542 × 10⁻¹³ N)/ζ. With the SI's e, 18 e gives a push of 9.17230 × 10⁻¹³ N up and a rise of **76.690 s**; 24 e, **21.961 s**; 21 e, **34.145 s**.

**In the scene.** A flat scene in the Earth's pull, stepped every 0.05 s. One drop at four moments of its 45 minutes stands as four bodies side by side, 0.5 mm apart, their pushes on one another switched off. Each has Millikan's radius, density and drag (`set_stokes_drag`) and the air's lift as a named force. **Drop 6, field off** carries no charge, so that the plates' field does not act on it: it falls as the drop fell with the plates off. **Drop 6 carrying 18 e**, **24 e** and **21 e** rise. A watch on each asks when it has moved 10.21 mm. Within a step every push is constant, so each drop relaxes to its terminal speed exactly (A11.88), and the step can be 570 times m/ζ.

**Look.**

*t = 11.825 ± 0.025 s.* Drop 6, field off, crosses the lower hair: the calculator's 11.842 s lies in the window. Millikan's eighteen readings average 11.8819 s, their standard deviation over √18 is 0.0077 s, and the prediction, 11.842 ± 0.086 s once a runs over the 2.755 to 2.765 μm its three printed figures allow, **agrees**.

*t = 21.975 ± 0.025 s.* The drop carrying 24 e crosses the upper hair, against Millikan's 22.366 s.

*t = 34.125 ± 0.025 s.* The drop carrying 21 e crosses, against 34.748 s.

*t = 76.675 ± 0.025 s.* The drop carrying 18 e crosses, against 80.708 s. At 85 s the falling drop moves at (0.862183 ± 1.9 × 10⁻⁸) mm/s, the calculator's speed.

**What it shows.** The fall measures the drop. The rise measures the difference of two nearly equal forces, n e E and the weight, and so it magnifies every error: the push of 18 e beats the weight by 15% only, and a 1% change in e moves the 18 e rise by 7.5%. The run rises too fast for each charge, by 5.0%, 1.8% and 1.7%. Run with Millikan's own e, 1.592435 × 10⁻¹⁹ C, the same arithmetic gives 80.342 s, 22.349 s and 34.971 s, beside his 80.708 s, 22.366 s and 34.748 s. His viscosity and his e are one consistent set: e comes out of the drop as η^(3/2), and the η he took, 1824 × 10⁻⁷ poise, is the one his e rests on. The SI's e with his η makes the drop rise too fast. Each rise time is printed with no uncertainty, so its comparison is undecided. Millikan bounded four constants at 0.1% each and added them in quadrature for his ±0.009 (p. 140), which he calls an estimated limit of uncertainty (p. 143). Read as a bound a, its σ is a/√3 = 0.0052 × 10⁻¹⁰ esu, and the SI's e lies 5.621σ above his: they disagree (dataset ELECTRON). The scene leaves out the drop's Brownian motion and the Earth's turning, whose part the run names, at most 0.0339 m/s², and its flattening.

**Try.** Set the 18 e drop's charge to 17 e: the push falls to 8.6627 × 10⁻¹³ N and the rise takes 131.17 s, beside Millikan's 140.565 s: the smaller the margin over the weight, the larger the gap. Take the slip away (`set_stokes_drag` with slip None): the drag grows by 2.97% and the fall takes 12.194 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.05", SECOND))
scene.set_planet("earth")
scene.set_electrostatics(False)  # one drop at four moments: no copy pushes another
scene.add_uniform_electric_field("Plates, 5088.8 V across 16 mm", Vector2(
    decimal("0", VOLT_PER_METRE), PLATE_FIELD))  # fmt: skip
copies = [("Drop 6, field off", "0", "0")] + [
    (f"Drop 6 carrying {n} e", n, str(0.0005 * (i + 1))) for i, (n, _) in enumerate(RISES)
]
for name, units, x in copies:
    drop = scene.add_body(name, _flat(x, "0"), _flat("0", "0", MS), DROP_MASS)
    scene.set_charge(drop.id, float(units) * ELEMENTARY_CHARGE)
    scene.set_force(drop.id, "The air's lift", Vector2(
        Quantity(0.0, NEWTON), AIR_DENSITY * DROP_VOLUME * GROUND_PULL))  # fmt: skip
    scene.set_stokes_drag(drop.id, DROP_RADIUS, AIR_VISCOSITY, SLIP)
    scene.watch_arrival(drop.id, (-1.0 if units == "0" else 1.0) * FALL, axis=1)
scene.stop_at_time(decimal("85", SECOND))
```

**Sources.** R. A. Millikan, *Phys. Rev.* (2) 2, 109–143 (1913): eq. (2), Table I p. 114, Table IV p. 124, A = 0.874 p. 139, the final e and its four maxima p. 140 (Internet Archive `sim_physical-review_1913-08_2_2`). G. G. Stokes, *Trans. Camb. Phil. Soc.* 9, 8 (1851). E. Cunningham, *Proc. R. Soc. A* 83, 357 (1910). MIT 8.02, Walter Lewin, Spring 2002: Lecture 1. R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. I, ch. 9 and Vol. II, ch. 29.
