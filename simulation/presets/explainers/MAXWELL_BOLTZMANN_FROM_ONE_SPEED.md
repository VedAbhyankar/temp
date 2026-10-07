**The question.** 400 argon-like discs start in a box 42.6 nm square, every one at the same speed, 337.198 m/s, each in its own direction. Nothing in the scene draws a speed at random after the start: the discs meet, each meeting is Tier 4's elastic collision, and the energy stays where it began. Do the speeds stay alike, or do they spread, and into what shape?

**The calculator's answer.** The speed is chosen so that the temperature is 273.15 K exactly. In a plane each disc has two axes, and each axis holds ½ k T on average (A12.1), so ½ m v² = k T and

  v = √(2 k T / m) = √(2 × 1.380649 × 10⁻²³ J/K × 273.15 K / 6.6335 × 10⁻²⁶ kg) = 337.198 m/s.

The energy is kept, so this temperature is proven for the whole run. Collisions share the energy out. Every way of sharing the same energy among the 400 discs is equally likely (A12.9), and the share one disc holds then follows the shell of fixed energy: its speed has the cumulative I_u(1, 399), u = m V² / 2E, which is 1 − (1 − u)³⁹⁹ in a plane. For a gas of many discs this tends to Maxwell and Boltzmann's distribution, P(v < V) = 1 − e^(−m V²/2kT), whose density m v/kT · e^(−m v²/2kT) peaks at √(kT/m) = 238.4 m/s and has its mean at √(π kT/2m) = 298.8 m/s. With 400 discs the two densities differ by 0.13% at m v²/2kT = 1 and by 1.8% far in the tail, at m v²/2kT = 6, too little for this run to tell apart.

The discs meet about once every 15.8 ps: kinetic theory's free path at a packing fraction of 0.02, 4.72 nm, over the mean speed. The speeds are counted every 48 ps, three times that, so that each count is close to independent of the last (A12.8), from 96 ps on, when each disc has met others about six times.

**In the scene.** A plane. The gas **Argon**: 400 discs of 6.6335 × 10⁻²⁶ kg, 0.34 nm across, drawn from seed 1 into a box 42.6 nm square with specular walls (A12.23). Their centres reach a box 42.26 nm square, 0.17 nm in from each wall, and they cover 2.03% of it (A12.33). The scene's clock steps every 10 ps; between steps the gas takes every collision at its own moment.

**Look.**

*t = 0.1 ns.* 1745 events so far, 6.7 meetings per disc. The temperature reads 273.15 K, proven, and the computed energy has drifted by 4.9 × 10⁻¹⁵ of itself, the rounding of binary64 over 1745 events. The pressure is still a few dozen kicks: Z = 1.17 ± 0.33.

*t = 0.3 ns.* 20 meetings per disc, and five snapshots of 400 speeds, 2000 speeds in 21 bins of equal expected share. Against the shell χ² = 22.98 at 20 degrees of freedom, a tail of 0.29: **agrees**. Against Maxwell and Boltzmann χ² = 22.72, tail 0.30: **agrees**. The threshold of agreement at 20 degrees is χ² = 42.08, the tail of 3σ.

*t = 1 ns.* 17166 events, 66.6 meetings per disc, 19 snapshots, 7600 speeds. Against the shell χ² = 31.68, tail 0.047; against Maxwell and Boltzmann χ² = 30.54, tail 0.062: both **agree**. The walls' pressure, 8.833 × 10⁻⁴ ± 0.18 × 10⁻⁴ N/m, gives Z = P V/(N k T) = 1.046 ± 0.021 beside Henderson's 1.0420 for hard discs at this packing; the meetings' virial gives 1.0418. The energy's drift is 4.2 × 10⁻¹⁵.

**What it shows.** A spread of speeds is what collisions make of a single speed, and it is reached in a handful of collisions per disc. No rule in the engine draws a speed: each meeting keeps momentum and energy, and the spread is the share of energy that nearly every arrangement of the discs gives one of them. The temperature is the energy per axis, and it was fixed by the start; the spread follows from it.

**Try.** Start the gas "maxwellian" in place of "one speed": the spread is there from the first snapshot. Run the gas in ranges (the Gas panel's Arithmetic): the share of proven places falls to zero within about ten meetings per disc, while the temperature stays proven. Make the walls thermal at 400 K: the gas warms, and the shell no longer applies, since the energy is no longer fixed.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
side = decimal("42.6e-9", METRE)
scene.add_gas(
    "Argon", 400, Vector(side, side), decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM),
    decimal("0.34e-9", METRE), seed=1, start="one speed", settle=decimal("96e-12", SECOND),
)
scene.set_gas_snapshots("Argon", decimal("48e-12", SECOND))
scene.stop_at_time(decimal("1e-9", SECOND))
```

**Sources.** J. C. Maxwell, "Illustrations of the dynamical theory of gases", *Phil. Mag.* (4) 19, 19 (1860); L. Boltzmann, "Weitere Studien über das Wärmegleichgewicht unter Gasmolekülen", *Sitzungsber. Akad. Wiss. Wien* 66, 275 (1872); B. J. Alder and T. E. Wainwright, *J. Chem. Phys.* 31, 459 (1959); D. Henderson, *Mol. Phys.* 30, 971 (1975); M. Kardar, MIT 8.333, lectures 7 and 8.
