### The question

In 1955 Miller and Kusch let thallium atoms out of an oven through a slit and counted them behind a rotating cylinder with helical slots, which passes the atoms of one speed at a time. The oven holds the spread of speeds Maxwell and Boltzmann found. Do the counts, set against the speed, follow the curve that spread predicts for atoms leaving by a slit and crossing the selector?

### The calculator's answer

Inside the oven, in space, the share of atoms with speeds near v goes as v² e^(−m v²/2kT). An atom reaches an opening at a rate proportional to its speed along the wall's normal, so the atoms that leave carry one more factor of v, the flux:

  f(v) ∝ v³ e^(−m v²/2kT),  peak √(3kT/m).

The selector's window of speeds widens in proportion to the speed it selects (A12.39, an assumption of constant fractional resolution). Its counts then carry one further factor of v:

  I(v) ∝ v⁴ e^(−m v²/2kT),  peak √(4kT/m).

The figure plots intensity against a reduced velocity V whose maximum sits at 1.0, with the intensity scaled to 20 there. The paper's definition of V is unread (docs/project/sources/TO_READ.md); V is read here as the speed in units of the speed of the intensity maximum (A12.40). Writing v = V v_peak, the temperature leaves the formula and the curve reads

  I(V) = 20 V⁴ e^(2(1 − V²)),

against 20 V³ e^(3(1 − V²)/2) for the beam with no selector. Both scales, the 20 and the unit of V, are read from the figure. Putting each curve's peak at V = 1 fixes its oven temperature from the data, and the v³ curve's at 4/3 of the v⁴ curve's, so the comparison tests the shape alone and leaves the oven's temperature untested. For thallium, m = 3.3938 × 10⁻²⁵ kg (204.38 u), at 870 K (chosen: the oven's temperature in the paper is unread), the peaks are 266.1 m/s inside, 325.9 m/s through the slit and 376.3 m/s behind the selector. The slit must be narrower than the free path, so that an atom crosses it without meeting another: here the path is 38.1 nm and the slit 4 nm, a ratio of 9.5 (A12.39).

### In the scene

Space. The gas Thallium: 400 spheres 0.34 nm across, chosen, in a box 20.2 nm on a side, drawn from seed 7 with a Maxwellian spread at 870 K (A12.23). Every wall is thermal at 870 K (A12.17). The right wall has a slit 4 nm by 16 nm: an atom whose centre reaches the wall there leaves the gas, counted with its speed (A12.34). The sandbox draws the gas on the plane of x and y (A12.30).

The evidence rows read the gas's own mass and temperature and set the engine's density of the beam's speeds beside seven of the 24 points of run 99 in Miller and Kusch's figure, chosen by hand to span the steep rise to the tail. All 51 points are summarised under What it shows.

### Look

At t = 1 ns. 169 atoms have left. Against the flux, χ² = 25.29 at 10 degrees of freedom, a tail of 0.0048: agrees. Against the spread inside, χ² = 53.28, a tail of 6.6 × 10⁻⁸: disagrees.

At t = 2 ns. 271 have left. Against the flux χ² = 21.29, tail 0.019: agrees. Against the spread inside χ² = 76.09, tail 2.9 × 10⁻¹²: disagrees. The atoms still inside read 864.1 ± 9.2 K beside the walls' 870 K.

The evidence panel sets two curves beside run 99. With the selector's factor v, the seven rows lie 0.79, 0.37, 0.06, 2.03, 1.00, 0.59 and 0.78 standard uncertainties from the points, at V = 0.484, 0.619, 0.823, 1.226, 1.411, 1.613 and 1.781: all agree. Without it the rows lie 8.38, 5.57, 2.23, 1.13, 5.49, 8.15 and 6.83 away, and five disagree.

### What it shows

A beam is a biased sample of its oven, and the selector biases it once more. The gas core's atoms that leave follow v³ e^(−m v²/2kT); the figure of 1955 follows v⁴ e^(−m v²/2kT) because its instrument adds a factor of v. Over all 51 digitised points, none lies beyond 3 standard uncertainties of the v⁴ curve and the rms difference is 0.30, 1.5% of the maximum. Against v³, 35 points lie beyond 3 standard uncertainties and the rms difference is 1.52. The counts hold for a smooth curve of degree 5, 7 or 8 in place of 6: none and 35.

The agreement is not exact. Averaged over the 20 points below V = 0.9 the data lie 0.26 under the curve, and over the 21 above V = 1.2 they lie 0.27 over it, while the 10 between agree to 0.001. Miller and Kusch remark the same on their figure, as the secondary source quotes them: "the largest discrepancies occur on the high velocity side of the maximum, where there is a small excess of atoms in the experimental distribution. It should be noted that the experimental points could be plotted with the high velocity side matched to the theoretical curve. The intensities at the maximum velocity would no longer coincide and the experimental distribution would then appear to be deficient of atoms on the low velocity side." Here both curves are matched at the maximum, and the pattern is that deficiency below it and excess above. The paper's cause for it, and any account of collisions near the slit, are unread (docs/project/sources/TO_READ.md), and this scene gives none: its slit is ideal.

The copy read has no error bars, so each sigma, 0.21 to 0.32 in the figure's units, is the scatter of the 51 points about a smooth curve of degree 6 (0.198), with the reading error of each point added: a stated maximum of 0.010 in V and 0.10 in intensity, so σ = a/√3 (docs/guides/data.md). The smooth curve is no theory of the beam, and the two theories are tested against that scatter.

### Try

Put the same 400 atoms in a box 9.4 nm on a side, with a slit 4 nm by 8 nm: the free path falls to 3.62 nm, below the slit, and the evidence refuses, since the atoms have met on the way out (A12.39). Raise the oven's temperature: the peaks move as √T, and the curves in V stay where they are, since V takes the peak's speed as its unit.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("50e-12", SECOND))
side = decimal("20.2e-9", METRE)
scene.add_gas(
    "Thallium", 400, Vector(side, side, side), decimal("870", KELVIN),
    decimal("3.3938e-25", KILOGRAM), decimal("0.34e-9", METRE), seed=7,
    walls_kind="thermal", wall_temperature=decimal("870", KELVIN),
    settle=decimal("0.1e-9", SECOND),
)
scene.set_gas_hole(
    "Thallium", "right wall",
    Vector(decimal("8.1e-9", METRE), decimal("2.1e-9", METRE)),
    Vector(decimal("12.1e-9", METRE), decimal("18.1e-9", METRE)),
)
scene.set_gas_snapshots("Thallium", decimal("0.1e-9", SECOND))
scene.stop_at_time(decimal("2e-9", SECOND))
```

### Sources

R. C. Miller and P. Kusch, "Velocity Distributions in Potassium and Thallium Atomic Beams", Physical Review 99, 1314 (1955), read through its figure as reproduced in P. J. Llanos, J. K. Miller and G. R. Hintz, "Trajectory Dynamics of Gas Molecules and Galaxy Formation", arXiv:1312.0166 (2013), Figure 6, top (a secondary source, digitised: simulation/datasets/miller_kusch.py).
