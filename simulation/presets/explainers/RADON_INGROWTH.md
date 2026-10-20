### The question

Radium-226 decays to radon-222, which decays to polonium-218 and then to lead-214. Radium's half-life is 1600 years and radon's is 3.8215 days. If there is no radon at the start, how does radon's activity grow, and how long does it take to equal radium's?

### The calculator's answer

The Bateman solution (A14e.4) for the chain of four members gives, for one atom of radium at the start and its daughters at zero, radon's atoms N_Rn(t) and its activity λ_Rn N_Rn(t). Its ratio to radium's activity is 1 − e^(−λ_Rn t) to within the radium's decay, which is negligible over days. In ten radon half-lives, 38.2 days, radon's activity is 1 − 2⁻¹⁰ = 0.99903 of radium's. Half of equilibrium is reached at one radon half-life, 3.82 days.

The single half-life that Tier 14e gives cannot say any of this: it has no daughter to grow.

### In the scene

The calculator is the radium-226 atom at rest for one second, with the three daughters' constants from the NUBASE 2020 table (decay_chains.py). Nothing moves; the readings are the chain's, computed from the same constants.

### Look

At t = 3.8215 days (one radon half-life), the radon activity is 0.500001 of radium's. Polonium-218 is at 0.499719 and lead-214 at 0.497247 of radium's activity: the shorter-lived daughters lag the radon by their own half-lives.

At t = 11.47 days (three radon half-lives), the radon activity is 0.875004 of radium's.

At t = 38.22 days (ten radon half-lives), radon is at 0.999030 of radium's activity, polonium at 0.999029, lead at 0.999025. The chain is in secular equilibrium.

At t = 40 days, radon holds 6.534 × 10⁻⁶ atoms for each radium atom, and the activity ratio is 0.99930. The rounding of each member's sum is about 10⁻¹⁶ atoms, a labelled estimate of the binary64 cancellation (A14e.5); the chain agrees with a Runge–Kutta integration to 2 × 10⁻¹³ relative.

### What it shows

Radon is missing at the start and grows in, as radium's decay supplies it; it does not reach radium's activity at once, but after ten of its own half-lives it does. The shorter-lived members follow the radon, each lagging it by its own half-life, so the whole series sits at radium's activity in secular equilibrium. This is why radium's daughters are present in any sample of old radium.

### Try

[Thorium X regrowing after separation](preset:THORIUM_X_RECOVERY); [barium-140 and lanthanum-140 in transient equilibrium](preset:BARIUM_LANTHANUM_TRANSIENT).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
