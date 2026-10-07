**The question.** Two charges of 1 μC are driven at half the speed of light, one along x through (−1, 0), the other along y through the origin, so that at t = 0 they are 1 m apart and moving at right angles. Each pushes the other through its field. Are the two pushes equal and opposite, as Newton's third law asks? And if they are not, where does the momentum go?

**The calculator's answer.** A charge in uniform motion makes Heaviside's field, pointing from where the charge is now and squashed across its motion (A11.48): E = k q (1 − β²) R / (R³ (1 − β² sin² ψ)^(3/2)), and B = v × E / c². At t = 0 charge two sits on charge one's line of motion, ψ = 0, where the field is weakened to (1 − β²) = 0.75 of Coulomb's: 6.74066 mN along x on charge two, with no magnetic push: one's field there points along one's velocity, so B = v × E / c² is zero. Charge one sits across charge two's motion, ψ = 90°, where the field is strengthened to γ = 1.1547 times Coulomb's, and charge two's B pushes on one's velocity: (−10.37793, −2.59448) mN. The sum is (−3.63727, −2.59448) mN. The third law in its strong form, equal and opposite pushes along the line between the bodies, fails.

Momentum still holds. The field carries momentum, ε₀ E × B in every cubic metre (A11.44). Each charge's own share moves with it unchanged, but the cross term ε₀ ∫ (E₁ × B₂ + E₂ × B₁) dV changes as the charges pass. Poynting's theorem for momentum says it changes at minus the forces' sum: what the field gives the charges, it loses. The drivers hold the charges' speeds fixed, so they supply the sum from outside (A11.53), and that is where the field's new momentum comes from.

**In the scene.** The field is the retarded formulation's, computed from each charge's past (A11.43, A11.49). The two charges are driven, their motion given: their forces are read, and their drivers hold them to their paths. The bodies **Charge one** and **Charge two** mark them. The cross term is integrated over all space by Gauss and Legendre's rule in spherical coordinates about each charge, a partition of unity giving each its half of space, and its rate is a centred difference in time; its error is estimated by refinement, as the grid's truncation is (A11.38), and not proven. What is proven is the momentum theorem's rate: from Maxwell's equations, which Heaviside's fields obey exactly, the field's momentum changes at exactly minus the forces' sum, and the forces carry proven ranges, so the reading's `field_rate_proven` is a proven range and matter's momentum plus the field's is conserved within it (A11.45). The quadrature is the independent check, and why its range is not proven is counted in the lesson's "The momentum enclosure".

**Look.**

*t = 0.* The forces on one and two are (−10.37793, −2.59448) mN and (6.74066, 0) mN; their sum (−3.63727, −2.59448) mN. The field's interaction momentum changes at (3.63729, 2.59450) mN, estimated within 0.0001 mN: minus the sum, as momentum counting the field's requires.

*t = 1 ns.* Charge one has moved to (−0.850104, 0) m and charge two to (0, 0.149896) m. The forces are (−13.51158, −5.76035) mN and (9.40756, 1.58877) mN, summing to (−4.10402, −4.17158) mN; the field's momentum changes at (4.10404, 4.17160) mN, within 0.00014 mN.

**What it shows.** Between moving charges the pushes are not equal and opposite, and the bodies' momentum alone is not kept. The field is a third party to every exchange, with momentum of its own, and counting it saves the law that matters: the total momentum of everything is conserved. The strong third law was Newton's way of saying it for bodies that act at once across empty space; once influence travels, the space between holds what is in transit (Feynman, Lectures Vol. II, §26-2 and §27-6).

**Try.** Switch the formulation to instantaneous: each charge feels Coulomb's field from the other's present place, the forces are equal and opposite, and the field holds no momentum to pay. Drive them at 0.1 c: the sum falls with the square of the speed, the field's share of the exchange with it.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0000000001", SECOND))
scene.set_field_formulation("retarded")
half_c = 0.5 * LIGHT  # m/s
scene.add_driven_charge(
    "one", decimal("0.000001", COULOMB), Uniform((-1.0, 0.0, 0.0), (half_c, 0.0, 0.0))
)
scene.add_driven_charge(
    "two", decimal("0.000001", COULOMB), Uniform((0.0, 0.0, 0.0), (0.0, half_c, 0.0))
)
```

**Sources.** R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, §26-2 (the field of a charge moving with constant velocity) and ch. 27 (field energy and field momentum); J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §6.7 (Poynting's theorem and the conservation of momentum); O. Heaviside, *Phil. Mag.* 27, 324 (1889).
