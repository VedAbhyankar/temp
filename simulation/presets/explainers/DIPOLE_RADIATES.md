### The question

Two charges, +0.1 μC and −0.1 μC, swing 5 mm either side of their places, 1 cm apart, in opposite phases at 100 MHz: a dipole of 1 nC m. A watcher with a charge of 1 nC stands 10 m away, across the dipole's axis. How strong a push does it feel, and how much energy has the dipole sent out?

### The calculator's answer

Averaged over a period, the dipole p₀ cos ωt radiates ⟨S⟩ = μ₀ p₀² ω⁴ sin²θ / (32 π² c R²) at distance R and angle θ to its axis (Hertz, 1889; Larmor, 1897), strongest across the dipole and zero along it. With p₀ = 1 nC m, ω = 2π × 10⁸ s⁻¹, θ = 90° and R = 10 m: μ₀ p₀² ω⁴ = 1.2566 × 10⁻⁶ × 10⁻¹⁸ × 1.5585 × 10³⁵ = 1.9585 × 10¹¹, and 32 π² c R² = 9.4683 × 10¹², so ⟨S⟩ = 20.685 mW/m². A wave of height E₀ has ⟨S⟩ = E₀² / (2 μ₀ c), so E₀ = √(2 × 0.020685 × 376.730) = 3.948 V/m, and the push on 1 nC is 3.948 nN. The total over all directions is p₀² ω⁴ / (12π ε₀ c³) = 17.329 W.

### In the scene

The field is retarded: the grid is left out and each charge's field is the Liénard–Wiechert field at the retarded time (A11.43, A11.49). Both charges and the watcher are driven: their motion is given, and the forces on them are read (A11.53). The dipole has swung at all times, so the watcher's push is periodic from the start; its phase lags the dipole's by 10 m / c = 33.356 ns, 3.3356 periods. The charges stand 1 cm apart along y so that they never meet: two opposite charges swinging through one place have no finite field there. The scene steps at 0.25 ns, 40 steps a period, and stops at 50 ns.

### Look

At t = 0 s, the push on the watcher is (−2.18029, 0.01794, 0) nN: 2.18 nN along the dipole's axis, and 18 pN along y, the constant pull of the two charges' offset, a static dipole.

At t = 2.5 ns, 3.5 ns, +3.28551 nN and +3.93960 nN, the push climbing to its largest. The same values with the opposite sign stand half a period later, at 7.5 ns and 8.5 ns: F(t + 5 ns) = −F(t), a sinusoid of period 10 ns.

#### The amplitude

Fitted to the 40 values of one period, the push along x has amplitude 3.9431 nN, so E₀ = 3.9431 V/m, 0.12% below the far zone's 3.948 V/m. The gap is the near field. Across the axis the dipole's full field has amplitude (k p₀ / R³) √((1 − x²)² + x²) with x = ωR / c = 20.9585, smaller than the far zone's k p₀ x² / R³ by about 1 / (2 x²) = 0.114%: 3.9434 V/m by hand, against the run's 3.9431. Read as a plane wave, E₀² / (2 μ₀ c) gives 20.64 mW/m², 0.23% below 20.685 mW/m²; the mean Poynting flux itself does not fall short, since the near field's E and B are a quarter period apart and carry no energy out on average, and 20.685 mW/m² holds at every R.

### What it shows

An accelerated charge sends a field that falls as 1/R, so that the flux through a sphere is the same at every radius: energy leaves for good. The dipole's pattern is sin²θ; the ω⁴ is why the sky is blue. [The antenna on a plane](preset:RADIO_ANTENNA_RADIATES) shows the same wave on a grid, a line of current whose wave falls as 1/√r. The drivers pay for the radiation: their push on the charges is booked as work from outside (A11.53), and radiation reaction, the loss the charge's own field would take from it, is left out (A11.46).

### Try

Move the watcher to (10, 0), along the dipole's axis: sin 0° = 0 and the radiation vanishes, leaving the field along the axis, of amplitude 2 k p₀ √(1 + (ω R / c)²) / R³ = 2 × 8.98755 × 10⁹ × 10⁻⁹ × 20.98 / 10³ = 0.377 V/m (worked by hand), a tenth of the broadside push. Move it to 20 m: the radiation's push halves. Double the frequency: the radiation's push grows fourfold, ω² in the field and ω⁴ in the flux.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00000000025", SECOND))
scene.set_field_formulation("retarded")
omega = 2.0 * math.pi * 1e8
scene.add_driven_charge(
    "upper", decimal("0.0000001", COULOMB), Oscillating((0.0, 0.005, 0.0), (0.005, 0.0, 0.0), omega)
)
scene.add_driven_charge(
    "lower", decimal("-0.0000001", COULOMB), Oscillating((0.0, -0.005, 0.0), (-0.005, 0.0, 0.0), omega)
)
scene.add_driven_charge("watcher", decimal("0.000000001", COULOMB), Rest((0.0, 10.0, 0.0)))
```

### Sources

H. Hertz, "Die Kräfte electrischer Schwingungen, behandelt nach der Maxwell'schen Theorie", *Annalen der Physik* 272, 1 (1889); J. Larmor, *Phil. Mag.* 44, 503 (1897); J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §9.2 and §14.2; R. Feynman, *Lectures on Physics* Vol. I, chapter 32 (radiation, and the blue of the sky).
