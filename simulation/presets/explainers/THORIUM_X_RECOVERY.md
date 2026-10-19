### The question

Thorium-228 gives radium-224, which Rutherford and Soddy called thorium X in 1902. If thorium X is separated from its parent, how does its activity come back, and how close does it come to the parent's activity?

### The calculator's answer

The Bateman solution with the parent's constant (thorium-228, half-life 1.9125 years, A14e.4) gives radium-224's activity as a fraction of the parent's: 1 − e^(−λ_ThX t) to within the parent's decay, which over weeks is negligible. Radium-224 has a half-life of 3.6316 days, so it regrows to half of the parent's activity in one half-life.

It does not regrow to exactly the parent's activity. Because radium-224 is shorter-lived than thorium-228, transient equilibrium holds: its activity settles at λ_ThX / (λ_ThX − λ_Th) = 1.00523 of the parent's.

### In the scene

The calculator is the thorium-228 atom at rest for one second, the chain's daughter starting at zero, from the NUBASE 2020 constants. Nothing moves; the readings are the chain's.

### Look

At t = 1.0000 day, the radium-224 activity is 0.173840 of the thorium's, against 0.173756 from 1 − e^(−λt) alone: the difference, 8 × 10⁻⁵, is the parent's decay.

At t = 3.6316 days, one half-life, it is 0.500799 of the parent's.

At t = 10.0000 days it is 0.854685 of the parent's.

At t = 40.0000 days it is 1.004720 of the parent's: above one, and still approaching the transient limit of 1.005226.

### What it shows

The regrowth is a single exponential with the daughter's half-life, and the parent's has no part in it. The 1902 measurements of Rutherford and Soddy were of this regrowth, but their text was not reached on 2026-10-19 (docs/sources/TO_READ.md), so no measured curve is held or compared. The one-half at one daughter half-life is the calculator's prediction; the 0.5 % excess over the parent is the transient equilibrium of the chain, a prediction of this solution that no record here tests.

### Try

[Radium's daughters growing in](preset:RADON_INGROWTH); [barium-140 and lanthanum-140 in transient equilibrium](preset:BARIUM_LANTHANUM_TRANSIENT).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
