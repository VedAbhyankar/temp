**The question.** The count of molecules in half a box wanders less when the molecules take room. Does the law that governs a plane, ⟨ΔN²⟩ = N p (1 − p) S(0), hold in space, with spheres in place of discs?

**The calculator's answer.** The derivation never used the number of axes: S(0) = 1/[d(ηZ)/dη] for any fluid. For hard spheres Carnahan and Starling's Z = (1 + η + η² − η³)/(1 − η)³ gives, by hand,

    d(ηZ)/dη = (1 + 4η + 4η² − 4η³ + η⁴)/(1 − η)⁴.

400 spheres of diameter 0.34 nm in a cube 5.48 nm a side fill 0.0500 of the whole cube and 0.0606 of the cube their centres reach; S(0) is 0.6733 and 0.6198 at the two, and the half's variance 100 S(0) lies within 64.66 ± 4.7, the range spanning both packings plus 3 percent (A12.93). Independent points would give 100. A cube only 16 diameters wide has a large share of its spheres near a wall, which is why the two packings differ by a fifth.

**In the scene.** 400 argon-like spheres at 273.15 K in the cube, counted in the half with x below 2.74 nm every 20 ps after 0.2 ns; the variance's error by the jackknife over 20 blocks (A12.62). The sandbox draws the spheres' projection on the plane of x and y.

**Look.**

*t = 1.5 ns.* 65 counts: variance 56.3 ± 7.8, agrees with 64.66 ± 4.7; independent points' 100 disagrees.

*t = 3 ns.* 140 counts: mean 200.64, variance 56.1 ± 4.3, agrees; 100 lies 10 standard errors away. The pressure reads Z = 1.2492 ± 0.0013, between Carnahan and Starling's 1.2275 at the whole cube's packing and 1.2836 at the reachable cube's: in a box this small the bulk's packing is itself uncertain at the tenth. The walls' excess taken out to first order (A12.35) gives 1.2259, below the run: in a cube 16 diameters wide the first order overshoots, and the reading carries the shift, 0.058, as its own uncertainty.

**What it shows.** The fluctuation law is one law in every number of axes; only the equation of state changes. Spheres at a packing of 0.05 already cut the count's wandering by a third: each sphere excludes eight times its own volume from the centres of the others, and in space that room is larger, for the same packing, than in a plane.

**Try.** [Molecules in half a box](preset:COUNTS_IN_HALF_A_BOX), discs in a plane; [Brownian grains in three axes](preset:BROWNIAN_GRAINS_IN_SPACE).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("20e-12", SECOND))
side = decimal("5.48e-9", METRE)
scene.add_gas(
    "Spheres, packing 0.05", 400, Vector(side, side, side), decimal("273.15", KELVIN),
    decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=5,
    settle=decimal("0.2e-9", SECOND),
)
scene.set_gas_snapshots("Spheres, packing 0.05", decimal("20e-12", SECOND))
scene.stop_at_time(decimal("3e-9", SECOND))
```

**Sources.** N. F. Carnahan and K. E. Starling, *Journal of Chemical Physics* 51, 635 (1969). L. S. Ornstein and F. Zernike, *Proc. Amsterdam* 17, 793 (1914).
