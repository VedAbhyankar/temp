**The question.** In 1785 Coulomb hung a light needle from a silver wire 28 pouces long, a pith ball at the needle's end, and set a second ball beside it. He touched the pair with a charged pin, and the two balls, which share their charge, sprang 36° apart. To bring them to 18° he turned the wire's top through 126°, and to 8½° through 567°. The twist on the wire was then 36°, 144° and 575½°. What twists does the inverse square require of this balance?

**The calculator's answer.** Two equal balls that touch take half their total charge each (A11.89). The needle's ball sits on a circle of radius ℓ about the wire. At an angle θ from the fixed ball the two are a chord 2ℓ sin(θ/2) apart, and the push along the chord turns the needle with an arm factor cos(θ/2). The wire's twist τ balances that turn:

    κ τ = ℓ cos(θ/2) k q²/(2ℓ sin(θ/2))²,  so  τ ∝ cos(θ/2)/sin²(θ/2).

Scaled to read 36° at 36°, the law asks for **36°, 145.887° and 656.340°**. Coulomb read the angle itself as the distance and compared his 576° with the 576° of 1/θ² at 9°.

The scale of the balance is printed too (p. 573): 36° of twist balances 1/3400 grain at a lever of 4 pouces. With the Paris grain at 0.053115 g, the pouce at 2.7069 cm (Martínez 2006) and the Earth's pull at the ground, G M/R² = 9.82022 m/s², the push across the arm at 36° is 1/3400 × 5.3115 × 10⁻⁵ kg × 9.82022 m/s² = **1.53412 × 10⁻⁷ N**. Reading the lever as the needle's arm, ℓ = 10.8276 cm, the chord at 36° is 6.6918 cm, and each ball's charge is chord × √(F/(k cos 18°)) = **2.83498 × 10⁻¹⁰ C**: the pin gave the pair 5.66996 × 10⁻¹⁰ C.

**In the scene.** A flat scene with three balances, one for each trial, 100 m apart, each a fixed ball at (ℓ, 0) from its wire and a needle's ball on the circle of radius ℓ at 36°, 18° or 8½°. The fixed ball takes the pin's charge, the needle's ball none; `share_charge` gives each 2.83498 × 10⁻¹⁰ C. Each ball has a mass of 10⁶ kg, so that it stays where the balance holds it for the run's ten steps of 1 μs: the scene reads the push the wire must answer. The needle and the wire are not stepped; the twist is read from the push.

**Look.**

*t = 0.* Each needle's ball carries (2.83498 ± 0.00000002) × 10⁻¹⁰ C. The push across the arm, here the y part of the push since the chord at θ points at 90° + θ/2, reads 1.53412 × 10⁻⁷ N at 36°, 6.21689 × 10⁻⁷ N at 18° and 2.79696 × 10⁻⁶ N at 8½°. Over the first they are 4.05242 and 18.2317, so the twists are 145.887° and 656.340°. The balls 100 m away change these figures in the seventh place.

*t = 10 μs.* The needle's ball of trial 3 has moved at 2.79696 × 10⁻¹⁷ m/s, and the fixed ball the other way: the pairs keep their momentum, and the system's energy holds at 7.71999 × 10⁻⁸ J.

**What it shows.** Trial 2 reads 144° against the law's 145.887°, 1.3% short. Trial 3 reads 575½° against 656.340°, 12.3% short. Coulomb wrote that the chord and the cosine of the half angle compensate each other "en quelque façon", and below 25 to 30° that is so: at 18° the two factors move the twist by 1.3%. At 8½° they do not, and his agreement came from reading angles as distances. The memoir prints no uncertainty, so the trials as printed give no verdict. The dataset INVERSE_SQUARE also holds each trial with a σ from the three trials' scatter about this law, 7.24%, and with the law scaled to trial 1, trial 3 lies 1.94σ low. That σ was fitted to the same law, with two degrees of freedom left, so it measures how well three trials share one scale and cannot test the law; the preset's evidence sets only the printed trials beside the law (DATA.md, rule 3). Coulomb's second remark gives the cause he named: at 30° under 50° of twist the balls closed by one degree in three minutes, and the three trials took two. A charge leaking at that rate keeps 0.947 of itself over two minutes; trial 3 needs 0.9364 of its charge, √(575.5/656.34), to read as it does. The torsion fibre and the swinging needle are Tier 9's and Tier 6's, and a charge on a spring is refused (A11.15): this scene holds the balls where the balance held them.

**Try.** Bend Coulomb's exponent to 2 + δ with `bend("A11.3", ...)` and read the pushes again: δ = −0.0921 brings the third trial's twist, over the first's, to 575½°: a bend 4.6 times Cavendish's bound of 1/50.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-6", SECOND))
q = _ball_charge()
for n, degrees in enumerate(SEPARATIONS):
    centre = 100.0 * n  # each trial its own balance, 100 m from the next
    fixed = scene.add_body(f"Fixed ball, trial {n + 1}",
                           _flat(str(centre), "0") + Vector2(ARM, 0.0 * ARM),
                           _flat("0", "0", MS), decimal("1e6", KILOGRAM))  # fmt: skip
    needle = scene.add_body(f"Needle's ball at {degrees}°, trial {n + 1}",
                            _flat(str(centre), "0") + _on_circle(degrees),
                            _flat("0", "0", MS), decimal("1e6", KILOGRAM))  # fmt: skip
    scene.set_charge(fixed.id, 2.0 * q)  # the pin's charge, given to the fixed ball
    scene.set_charge(needle.id, 0.0 * q)
    scene.share_charge(fixed.id, needle.id)  # A11.89: the balls touch, and take q each
scene.stop_at_time(decimal("1e-5", SECOND))
```

**Sources.** C.-A. Coulomb, "Premier mémoire sur l'électricité et le magnétisme", *Mémoires de l'Académie Royale des Sciences*, année 1785 (1788), pp. 569–577: p. 573 the wire, the calibration and the trials, p. 574 the totals, p. 575 the leak (Internet Archive `histoiredelacad85hist`). A. A. Martínez, *Arch. Hist. Exact Sci.* 60, 517–563 (2006), pp. 519 and 535. MIT 8.02, Walter Lewin, Spring 2002: Lecture 1. R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 4.
