**The question.** In 1955 Miller and Kusch heated thallium in an oven, let the atoms out through a narrow opening, and measured their speeds behind a selector of helical slots. The atoms inside an oven at temperature T follow Maxwell and Boltzmann's spread. Do the atoms that leave follow it too?

**The calculator's answer.** Inside, in space, the share of atoms with speeds near v goes as v² e^(−m v²/2kT): its peak is √(2kT/m) and its mean √(8kT/πm). An atom crosses an opening in a wall at a rate proportional to its speed along the wall's normal, so a fast atom is the more likely to leave in any second. The atoms that leave carry the flux, weighted by one more factor of v:

  f_out(v) ∝ v³ e^(−m v²/2kT),  peak √(3kT/m),  mean (3√π/4) √(2kT/m).

For thallium, m = 3.3938 × 10⁻²⁵ kg (204.38 u), at 870 K, chosen: inside the peak is 266.1 m/s and the mean 300.2 m/s; through the opening the peak is 325.9 m/s and the mean 353.7 m/s. A selector whose window widens as v passes a further factor of v, v⁴ e^(−m v²/2kT), with its peak at √(4kT/m) = 376.3 m/s: the shape Miller and Kusch compared with their counts.

The opening must be narrower than the free path, so that an atom crosses it without meeting another on the way: then the atoms near it are the oven's own (effusion). Here the free path is about 40 nm and the opening 8 nm.

**In the scene.** Space. The gas **Thallium**: 400 spheres 0.34 nm across, chosen, in a box 20.2 nm on a side, drawn from seed 7 with a Maxwellian spread at 870 K (A12.23). Every wall is thermal at 870 K and sends each atom back with a velocity drawn at that temperature (A12.17). The right wall has an opening 8 nm square at its middle: an atom whose centre reaches the wall there leaves the gas, counted with its speed (A12.34). The sandbox draws the gas on the plane of x and y (A12.30).

**Look.**

*t = 1 ns.* 177 atoms have left. Against the flux, χ² = 5.77 at 10 degrees of freedom, a tail of 0.83: **agrees**. Against the spread inside, χ² = 29.27, a tail of 1.1 × 10⁻³: **in tension**. The atoms still inside read 849 ± 13 K, statistical, and their speeds agree with Maxwell and Boltzmann at that temperature (χ² = 21.17 at 20 degrees).

*t = 2 ns.* 283 have left, 117 remain. Against the flux χ² = 9.96, tail 0.44: **agrees**. Against the spread inside χ² = 52.09, tail 1.1 × 10⁻⁷: **disagrees**. Inside, 865 ± 12 K beside the walls' 870 K. The atoms that left were faster than those inside: the mean of their speeds is 348 m/s, beside the flux's 353.7 and the inside's 300.2.

**What it shows.** A beam is a biased sample of its oven. The bias is kinematic: in a second, an atom reaches the opening from as far away as its speed carries it, so the count through the opening is the density weighted by v. Miller and Kusch found "very good" agreement between their counts and the distribution deduced from a Maxwellian oven and an ideal opening (*Phys. Rev.* 99, 1314 (1955), the abstract). Their points are still to be read from the paper, so this preset sets no comparison with them: the dataset holds only their source (docs/DATA.md).

**Try.** Widen the opening to the whole wall: the gas empties in a few nanoseconds, and the atoms near the wall are no longer the oven's own. Make the walls specular: the oven cools as its fastest atoms leave, since nothing gives back the energy they carry.

**Build it yourself.**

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
low, high = decimal("6.1e-9", METRE), decimal("14.1e-9", METRE)
scene.set_gas_hole("Thallium", "right wall", Vector(low, low), Vector(high, high))
scene.set_gas_snapshots("Thallium", decimal("0.1e-9", SECOND))
scene.stop_at_time(decimal("2e-9", SECOND))
```

**Sources.** R. C. Miller and P. Kusch, "Velocity distributions in potassium and thallium atomic beams", *Phys. Rev.* 99, 1314 (1955); M. Kardar, MIT 8.333, lecture 7.
