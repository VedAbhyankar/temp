**The question.** 400 argon atoms share a box. At any instant the left half holds about 200 of them, a few more or a few less. If the atoms were points placed independently, the count would wander with a variance of N p (1 − p) = 400 × ½ × ½ = 100. Atoms that take room are not independent. Do they wander less, and by how much?

**The calculator's answer.** For a part of a large system, the grand canonical ensemble gives ⟨ΔN²⟩ = kT ∂⟨N⟩/∂μ, and with Gibbs and Duhem's n dμ = dP at fixed T this is ⟨N⟩ · kT (∂n/∂P)_T = ⟨N⟩ S(0): the gas's compressibility in units of the ideal gas's. With P/(nkT) = Z(η) and η in proportion to n, S(0) = 1/[d(ηZ)/dη]. For Henderson's discs, d(ηZ)/dη = (1 + 3η²/8)/(1 − η)² + 2η(1 + η²/8)/(1 − η)³. Half of a closed box exchanges with the other half, so its count has

    ⟨ΔN²⟩ = N p (1 − p) S(0) = 100 S(0)

of variance (A12.93). The packing of the bulk lies between the whole box's and that of the box the centres reach, a radius in from each wall: 0.0200 to 0.0203 in the dilute box, S(0) = 0.9226 to 0.9213; 0.1500 to 0.1568 in the crowded one, S(0) = 0.5303 to 0.5144. The predictions span both ends, plus 3 percent for the formula: 92.20 ± 2.8 and 52.24 ± 2.4.

**In the scene.** Two square boxes of 400 argon-like discs at 273.15 K: 42.6 nm a side (packing 0.02) and 15.56 nm (0.15). Every 20 ps after 0.2 ns the run counts the centres in the left half. Successive counts are correlated, since a disc takes many collisions to cross from one half to the other; the variance's error is the jackknife's over 20 blocks of the run (A12.62).

**Look.**

*t = 1.5 ns.* 65 counts each. Dilute: variance 58.7 ± 15 against 92.2, agrees at 2.2 standard errors: few independent blocks yet. Crowded: 53.8 ± 8.9 against 52.2, agrees; the independent points' 100 lies 5.2 standard errors away, disagrees.

*t = 3 ns.* 140 counts each. Dilute: mean 199.93, variance 92.2 ± 19 against 92.20, agrees. Crowded: mean 202.13, variance 52.5 ± 8.3 against 52.24, agrees; independent points' 100 disagrees, 5.7 standard errors away. Crowding halves the wandering.

**What it shows.** A gas that resists compression resists fluctuation by the same factor: S(0) is both. A disc in the left half excludes others from the room around it, so a surplus on one side is opposed by the crowding it causes. The same law makes a fluid near its critical point, where S(0) grows without bound, scatter light strongly and turn milky: critical opalescence, which Einstein explained this way in 1910. The crowded box also shows a limit of its walls: its pressure reads Z = 1.3928 ± 0.0030, beside Henderson's 1.4107 at the packing of the box the centres reach and 1.3880 at the whole box's. In a box 46 diameters wide the choice of packing matters at the second decimal, and the count's prediction carries that choice in its range. The gap is the discs that crowd the walls (A12.35): with the walls' excess taken out to first order, Henderson's Z is 1.3877, 1.7 standard errors from the run.

**Try.** [Molecules in half a box, in space](preset:COUNTS_IN_SPACE); [fluctuations shrink as one over root N](preset:FLUCTUATIONS_SHRINK).

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("20e-12", SECOND))
for name, side, corner in (("Dilute, packing 0.02", "42.6e-9", "0"),
                           ("Crowded, packing 0.15", "15.56e-9", "50e-9")):
    size = decimal(side, METRE)
    scene.add_gas(
        name, 400, Vector(size, size), decimal("273.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=4,
        low=Vector(decimal(corner, METRE), 0.0 * METRE), settle=decimal("0.2e-9", SECOND),
    )
    scene.set_gas_snapshots(name, decimal("20e-12", SECOND))
scene.stop_at_time(decimal("3e-9", SECOND))
```

**Sources.** L. S. Ornstein and F. Zernike, *Proc. Amsterdam* 17, 793 (1914). A. Einstein, *Annalen der Physik* 33, 1275 (1910). D. Henderson, *Molecular Physics* 30, 971 (1975). MIT 8.333 Statistical Mechanics I (Kardar), the grand canonical ensemble.
