# The black body at FIRAS's temperature

### The question

COBE's FIRAS instrument measured the cosmic microwave background as a black body at T = 2.72548 K (Fixsen 2009). Planck's spectrum at that temperature gives a peak, and a total energy. Do they agree with the measured temperature, and how wide are they? Tier 14d's photon gas answers from the Bose occupation of each mode, and from a T⁴ for the total.

### The calculator's answer

Planck's law gives the energy density per unit frequency, u(ν, T) = 8πhν³/c³ · 1/(e^x − 1), with x = hν/kT. Its peak lies at x satisfying 3(1 − e^(−x)) = x, so x = 2.821439 and ν_peak = 2.821439 kT/h. At T = 2.72548 K the peak is at 160.229 GHz. The temperature's range, three standard uncertainties either side (A0.40), carries to the peak: 160.128 to 160.329 GHz.

Rayleigh and Jeans's line, 8πν²kT/c³, has no peak: it rises with the square of the frequency. The total energy density is a T⁴, with a = 8π⁵k⁴/(15h³c³) = 7.5657 × 10⁻¹⁶ J m⁻³ K⁻⁴. At FIRAS's temperature it is 4.1747 × 10⁻¹⁴ J/m³, with the range 4.1642 to 4.1852 × 10⁻¹⁴ J/m³.

### In the scene

The scene holds one body, the cavity wall, at rest with no acceleration, so that the sandbox has something to show. The spectrum is a closed form, and the wall's motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Cavity wall, 2.72548 K", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

Planck's curve and Rayleigh and Jeans's line at the same temperature part company. At 10 GHz the classical line is 1.093 times Planck's value. At the peak it is 5.60 times. At 1 THz it is 2.5 × 10⁶ times. The classical line keeps climbing with frequency, and Planck's curve does not (no FIRAS spectral point is in the record, so neither is compared with a measured spectrum here): the occupation 1/(e^x − 1) tends to 1/x − 1/2 at low x, which gives the classical kT per mode (A12.1) and no more.

### Try

The peak frequency is proportional to the temperature: 58.79 GHz for each kelvin. Change the temperature in the code above, and the peak moves by that much. At 3 K it is at 176 GHz; the ranges move with it.

### Build it yourself

The closed forms are in `physics/quantum/statistics/photons.py`: `peak_frequency(temperature)` gives the peak with its range, `planck_density(nu, t)` and `rayleigh_jeans_density(nu, t)` give the two spectra, and `photon_energy_density(temperature)` gives a T⁴.

### Sources

- Fixsen, D. J. (2009), The Astrophysical Journal 707, 916 (doi:10.1088/0004-637X/707/2/916); the figure and its record are in `docs/guides/data.md`, section "Tier 14d: the photon gas".
- Planck's law and Bose's count are the subject of `docs/notes/tier_notes/tier14d.md`, cited there by their titles.
