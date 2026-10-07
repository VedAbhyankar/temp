**The question.** Drop a neodymium magnet down a vertical copper pipe and it takes many seconds to come out the bottom. Levin, da Silveira and Rizzato timed one magnet through a pipe 1.7 m long: 22.9 s. What holds it?

**The calculator's answer.** As the magnet falls, each ring of the pipe's wall sees its flux change and carries a current round the pipe; each current pushes the magnet up. In the resistive limit (each ring's L/R short beside the magnet's passage) the push is k v, with k summed over the wall's rings, (45 μ₀² p² σ/1024)(1/3)(a₁⁻³ − a₂⁻³) (A11.29). The magnet falls at the terminal speed W/k. The pipe's figures are Levin's (D11b.7 row of INDUCTION): inner radius 7.85 mm, wall 1.9 mm, resistivity 1.75 × 10⁻⁸ Ω m, a magnet of 6 g. Its moment they do not give in the figures held here; the preset takes 0.832 A m², the moment of a magnet 6.35 mm in radius and 6.35 mm high magnetized to 1.3 T, a chosen value.

**In the scene.** A flat scene, y up, on the Earth. The magnet starts at rest at the origin; the pipe's ring stack is summed when the pipe is added, 4 layers by 600 slices, checked against half as many (A11.29). The scene steps every 0.1 ms and stops at 0.1 s.

**Look.**

*t = 0.005 s.* The magnet falls at 3.469 cm/s, already half its terminal speed, and the rings have made 2.22 μJ of heat.

*t = 0.02 s.* 6.216 cm/s.

*t = 0.1 s.* 6.532 cm/s, its terminal speed: the magnet has fallen 6.1 mm. Every joule the Earth's pull gives it beyond its kinetic energy is heat: 0.347 mJ, equal to the push's work. At this speed the pipe would take 1.7 m/(6.532 cm/s) = 26.0 s, beside Levin's 22.9 s. The verdict reads undecided: their time has no stated uncertainty, and the moment is chosen.

**What it shows.** Copper, which no magnet attracts, holds a magnet to a crawl: the brake is induction alone, and it vanishes when the magnet stops. Switch induction off and the magnet falls at g.

**Try.** Set induction off: in 0.1 s the magnet falls 4.9 cm, and reaches 0.98 m/s. Make the wall thinner: the terminal speed rises in inverse proportion to a₁⁻³ − a₂⁻³.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")
magnet = scene.add_body(
    "Magnet",
    Vector2(0.0 * METRE, 0.0 * METRE),
    Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    decimal("0.006", KILOGRAM),
)
scene.carry_magnet("Magnet", decimal("0.832", AMPERE_METRE_SQUARED), magnet.id)
scene.add_copper_tube(
    "Pipe",
    "Magnet",
    decimal("0.00785", METRE),
    decimal("0.00975", METRE),
    conductivity=1.0 / decimal("1.75e-8", OHM_METRE),
    axis=Vector2(0.0 * METRE, decimal("1", METRE)),
)
scene.stop_at_time(decimal("0.1", SECOND))
```

**Sources.** Y. Levin, F. L. da Silveira and F. B. Rizzato, "Electromagnetic braking: a simple quantitative model", Am. J. Phys. 74, 815 (2006); C. S. MacLatchy, P. Backman and L. Bogan, Am. J. Phys. 61, 1096 (1993) (to read); MIT 8.02 Spring 2002 (W. Lewin), Lecture 17.
