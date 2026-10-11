### The question

Einstein wrote in 1905 that a small body among molecules wanders, and that the size of its wandering is fixed by the drag it feels when pushed: D = μ k T, μ the speed a steady force gives it per unit of force. The kicks that make it wander and the friction that slows it come from the same meetings with the same molecules. Can a gas of hard discs, nothing in it but Newton's laws and elastic meetings, show the two measured apart and agreeing?

### The calculator's answer

A disc of mass M = 6.6335 × 10⁻²⁵ kg (ten argon masses) and radius R = 0.85 nm among argon-like discs of m = 6.6335 × 10⁻²⁶ kg and radius r = 0.17 nm, n = 1.10195 × 10¹⁸ per square metre (packing 0.100), at 273.15 K, so k T = 3.7712 × 10⁻²¹ J. Epstein's drag for a disc in a thin gas, derived in the Tier 12 notes, with a = R + r = 1.02 nm:

    ζ = 2 √(2π) n a √(m k T) = 5.0133 × 1.10195e18 × 1.02e-9 × 1.5817e-23
      = 8.912 × 10⁻¹⁴ kg/s,

so D = k T/ζ = 4.231 × 10⁻⁸ m²/s, μ = 1/ζ = 1.122 × 10¹³ s/kg, a drift of 67.3 m/s under 6 pN, and a memory M/ζ = 7.44 ps. These are estimates (A12.104): the light discs' free path, 0.944 nm, is about a, and a molecule can meet the disc twice. Einstein's relation itself makes no such assumption: whatever ζ is, D/(μ k T) = 1 for a small force (A12.102). At a drift V the drag rises by V²/(8 s²), s = √(kT/m) = 238.4 m/s: at 67 m/s, 0.0099, so the force is small enough for a test at the percent level.

### In the scene

A box 24 nm by 19.7 nm of 521 light discs and one heavy disc, all drawn at 273.15 K with no rescaling, so that the runs together are the canonical ensemble (A12.103). The scene runs 120 pairs. In each pair one run lets the heavy disc wander free; the other pushes it with 6 pN along the first axis, as an impulse of 6 × 10⁻²⁴ N s at the middle of every picosecond (A12.101). Each run settles for 10 ps and then marks the heavy disc's displacement every picosecond for 60 ps. D is the slope of the mean squared displacement from 20 ps to 60 ps over 2d, from both axes of the free runs and the cross axis of the driven ones; μ is the slope of the mean drift over the same window, over F. The errors come from the jackknife over pairs. The heavy disc starts about 3.6 of its 60 ps spreads from every wall, and a run in which it met a wall would be refused (A12.102): none did. The 120 pairs take half an hour, so the preset replays them from a run saved with its seed by `tools/long_runs.py einstein`, and a slow test runs two of them again.

### Look

At t = 0.21 ns, 3 pairs, D/(μ k T) = 1.07 ± 1.07: three pairs say almost nothing.

At t = 0.7 ns, 10 pairs, D = 7.86 ± 1.6 × 10⁻⁸ m²/s, μ = 1.32 ± 0.29 × 10¹³ s/kg, and the ratio 1.58 ± 0.33, 1.76 standard errors from 1: agrees, and shows how far a few pairs can stray.

At t = 2.8 ns, 40 pairs, D/(μ k T) = 1.146 ± 0.213, 0.69 standard errors from 1.

At t = 8.4 ns, all 120 pairs, D = 5.189 ± 0.39 × 10⁻⁸ m²/s, μ = 1.2997 ± 0.078 × 10¹³ s/kg, and

    D/(μ k T) = 1.059 ± 0.099,

0.59 standard errors from Einstein's 1: agrees. The drag, 1/μ = 7.69 ± 0.46 × 10⁻¹⁴ kg/s, is 0.863 of Epstein's estimate, 2.6 standard errors below it, and D is 1.226 of Epstein's. The drift, 78.0 m/s, raises the drag by 0.013 by the V²/8s² series, a fifth of the run's 6 percent error on μ. The memory M μ = 8.6 ps puts the window's start past two memories.

### What it shows

The heavy disc's wandering and its drag were measured in different runs, one with no force and one with a force, and they agree through k T alone. Epstein's formula misses the drag by 14 percent: a light disc that has struck the heavy one may strike it again before the gas forgets, the free path is no longer than the disc, and the heavy disc weighs only ten masses. The last has a closed form, the reduced mass in place of m, which lowers Epstein's drag by √(M/(M + m)) = 0.953; the run's drag is 0.905 of that, 1.7 standard errors below, and the rest is an open finding. The relation does not depend on any of that. Whatever the drag turns out to be, the same meetings make the wandering, and D/μ is k T. This is the fluctuation-dissipation theorem in its first instance: the response to a push is the equilibrium's own fluctuation, read through the temperature.

The plane has a limit of its own. In two axes a disc's velocity keeps a memory that decays only as 1/t (Alder and Wainwright, 1970), so D grows slowly with the window and the box; the relation holds at any window, since both slopes share one integral of the correlation, and the D quoted belongs to the window from 20 ps to 60 ps.

### Try

[Perrin's grains, marked every 30 s](preset:PERRINS_RINGS) uses the relation the other way round, D = k T/(6π η a) put in to count molecules; [heat across a gas](preset:FOURIERS_LAW) is the same gas carrying energy across a box.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("70e-12", SECOND))
scene.add_einstein_pairs(
    "Heavy disc", 521, Vector(decimal("24e-9", METRE), decimal("19.7e-9", METRE)),
    decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE),
    decimal("6.6335e-25", KILOGRAM), decimal("1.7e-9", METRE), decimal("6e-12", NEWTON),
    step=decimal("1e-12", SECOND), settle=decimal("10e-12", SECOND),
    duration=decimal("60e-12", SECOND),
    start=Vector(decimal("9.9e-9", METRE), decimal("9.85e-9", METRE)),
    pairs=120, seed=1, stored="einstein_relation_seed1",
)
scene.stop_at_time(decimal("70e-12", SECOND) * 120)
```

### Sources

A. Einstein, "Über die von der molekularkinetischen Theorie der Wärme geforderte Bewegung von in ruhenden Flüssigkeiten suspendierten Teilchen", *Annalen der Physik* 17, 549–560 (1905). P. S. Epstein, "On the resistance experienced by spheres in their motion through gases", *Physical Review* 23, 710 (1924). R. Kubo, "The fluctuation-dissipation theorem", *Reports on Progress in Physics* 29, 255 (1966). B. J. Alder and T. E. Wainwright, *Physical Review A* 1, 18 (1970), the long tail in a plane. MIT 8.333 Statistical Mechanics I (Kardar), the Langevin equation and the fluctuation-dissipation relation.
