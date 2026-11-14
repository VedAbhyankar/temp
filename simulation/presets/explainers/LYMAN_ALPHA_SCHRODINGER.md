### The question

Hydrogen's first line, the 1s – 2p transition, is the Lyman-alpha line. The Schrödinger atom, with the reduced mass of the electron and the proton, gives it at one wavelength. How far is that wavelength from NIST's measured line, in the measurement's own standard uncertainty, and what closes the gap?

### The calculator's answer

With the reduced mass R_M = 10 967 758.3 m⁻¹, the line is 1/λ = (3/4) R_M, so λ = 121.568446 nm in vacuum. NIST's observed wavelength is 121.56699 nm, with a standard uncertainty of 0.00020 nm (the ASD's printed uncertainty, read 2026-10-19). The separation is 0.001456 nm, 7.28 standard uncertainties: beyond the 5σ that counts as a disagreement.

The first omitted term of the Schrödinger line is Dirac's α² shift, which moves the centre of the 1s – 2p line by +1.247 cm⁻¹, or 0.00184 nm. It is a labelled estimate of the model error, sized by Dirac's formula and not a measurement (A14b.7). With it carried in quadrature with the measured σ, the combined standard uncertainty is 0.00185 nm and the separation is 0.79σ: agreement.

### In the scene

The atom is a body at rest at the origin, on a plane, for one second. Nothing moves; the readings are the evidence rows the sandbox shows beside the line.

### Look

At t = 1.000 s, the Schrödinger line is 121.568446 nm and the measured line 121.56699 nm, a difference of 0.00146 nm.

At t = 1.000 s, with the first omitted term, the measured line lies 0.79σ from the prediction, inside the 3σ band.

The measured σ, 0.00020 nm, is 0.135 cm⁻¹ at this wavelength: the Dirac term is about nine times larger than the measurement's own uncertainty, which is why the first comparison fails.

### What it shows

The Schrödinger atom misses the Lyman-alpha line by 7σ, and the miss is the size of the relativistic correction the atom leaves out. The comparison with the correction carried as the model error agrees. The leftover is −0.27 cm⁻¹ (about 8 GHz) between the Dirac centre and the centre of NIST's Ritz doublet: that is the order of the 1s Lamb shift, which no figure in the record holds, so the comparison is not closed beyond that order.

The reduced-mass shift itself is the difference between R_M and the infinite-nucleus Rydberg: it moves the line by 1/1836 of its wavenumber, which the comparison already includes.

### Try

[The H-alpha components against the Schrödinger line](preset:HALPHA_ALLOWED_COMPONENTS); [the run's levels for every l below n](preset:HYDROGEN_LEVELS_BY_L).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
