### The question

In 1908 Jean Perrin drew the place of a gamboge grain, 0.367 µm in radius, every 30 seconds under his microscope, for grain after grain, and set 500 of the displacements from one origin. If the grain is pushed about by the water's molecules, the points must scatter as shots round a target, and their spread must count the molecules in a mole. Do they, and how many?

### The calculator's answer

A grain of radius a moving slowly through water of viscosity η is dragged by Stokes's force ζ v, ζ = 6π η a (A12.85). Einstein (1905) saw that the kicks that make it wander and the drag that slows it are the same molecules: in equilibrium D = k T / ζ (A12.86). Over a time t many times the grain's memory τ = m/ζ, here 3.6 × 10⁻⁸ s, each axis takes an independent Gaussian step of mean square 2 D t (A12.87). With η = 1.0 × 10⁻³ Pa s, Perrin's water, and T = 293.15 K, chosen:

    ζ = 6π (1.0 × 10⁻³)(0.367 × 10⁻⁶) = 6.918 × 10⁻⁹ kg/s,
    D = (1.380649 × 10⁻²³ × 293.15) / 6.918 × 10⁻⁹ = 5.851 × 10⁻¹³ m²/s,
    ⟨x²⟩ = 2 D t = 35.10 µm² an axis, ⟨r²⟩ = 4 D t = 70.21 µm² in the plane, e = 8.38 µm.

The length r of a plane displacement then has the share 1 − e^(−R²/e²) within R, so rings e/4 wide hold 6.1, 16.1, 20.9, 20.2, ... percent of the points; and the mean length is √π/2 = 0.8862 of the root mean square. Read backwards, Einstein's relation counts the atoms: N_A = R T t / (3π η a ⟨x²⟩).

### In the scene

500 grains start at one origin and are marked every 30 s for 300 s (A12.89). The upper plot is the mean square distance from the start, rising in a straight line, 4 D t; the lower, N_A read from every displacement so far, in units of 10²³.

### Look

At t = 30 s, one displacement per grain, 500 in all, as Perrin had. The mean square projection is 37.76 ± 1.7 µm² against Einstein's 35.10: 1.55 standard errors, agrees. The rings hold 28, 73, 103, 100, 73, 64, 27, 18 and 14 points against 30.3, 80.3, 104.5, 101.0, 79.1, 52.1, 29.3, 14.2 and 9.2 expected: chi-squared 7.80 on 8 degrees, agrees. N_A read back is 5.60 ± 0.25 × 10²³.

At t = 300 s, 5000 displacements: ⟨x²⟩ = 35.63 ± 0.52 µm², 1.01 standard errors from 35.10, and N_A = 5.93 ± 0.086 × 10²³, 1.03 from the SI's 6.02214076 × 10²³. The rings: chi-squared 6.62 on 8 degrees.

#### Perrin's own points

His 500 displacements, e = 7.84 µm, fall in his rings as 34, 78, 106, 103, 75, 49, 30, 17, 9; Gauss's law with his e gives 30.3, 80.3, 104.5, 101.0, 79.1, 52.1, 29.3, 14.2 and 9.2: chi-squared 1.54 on 7 degrees, agrees. His 1909 set of 365, read by the same test, has a mean of 0.8939 ± 0.0071 of its root mean square against √π/2 = 0.8862: 1.08 standard errors, agrees.

### What it shows

The grain's wandering is a sum of independent kicks, with Gauss's spread, and its size is fixed by k T and the drag alone: so the size counts the molecules. Perrin's count from these grains, series VII of his table, was 6.88 × 10²³; Perrin states no uncertainty, and the floor counting sets, 0.18 × 10²³ (N/√1500, an estimate), puts it 4.8 standard errors above today's N_A, in tension, and no closer than 3.4 were his displacements projections on one axis; the mean of his seven series, 6.97 ± 0.32 × 10²³, lies 2.95 standard errors above it and agrees. His grains' radius, found from their fall through water, and the viscosity of his emulsions carry errors his counts do not show. In the run the radius, the viscosity and the temperature are exact, and the count of atoms comes back within its counting error. A displacement of 8.38 µm in 30 s is a count of 6.02 × 10²³ a mole; Perrin's 7.84 µm says 6.88, since N_A is inversely proportional to e².

### Try

[Chaudesaigues's grains on one axis](preset:CHAUDESAIGUES_ON_A_LINE); [the same grains in space](preset:BROWNIAN_GRAINS_IN_SPACE); [grains no molecule kicks](preset:GRAINS_NO_MOLECULE_KICKS).

### Build it yourself

```python
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Gamboge, 0.367 um", 500, decimal("0.367e-6", METRE),
                          decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                          INTERVAL, axes=2, seed=1)
scene.stop_at_time(decimal("300", SECOND))
```

with `INTERVAL = decimal("30", SECOND)`.

### Sources

A. Einstein, *Annalen der Physik* 17, 549 (1905). J. Perrin, *Annales de chimie et de physique* (8) 18, 5 (1909), translated by F. Soddy as *Brownian Movement and Molecular Reality* (1910), §30 and §31, pp. 64 to 68; J. Perrin, *Atoms*, translated by D. Ll. Hammick (1916), §73 and §75, pp. 116 to 123. L. S. Ornstein, *Proc. Amsterdam* 21, 96 (1919). Feynman, *Lectures on Physics* I, ch. 41 (the Brownian movement).
