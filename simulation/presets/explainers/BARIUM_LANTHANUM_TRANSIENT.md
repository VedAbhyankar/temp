### The question

Barium-140 decays to lanthanum-140. The barium lives 12.75 days and the lanthanum 40.29 hours, so the parent outlasts the daughter. What does the daughter's activity do, and where does it settle relative to the parent's?

### The calculator's answer

The daughter's decay constant is the larger, so the Bateman solution (A14e.4) gives transient equilibrium: the daughter's activity, as a fraction of the parent's, tends to λ_La / (λ_La − λ_Ba) = 1.151581, and stays at that ratio while the parent decays. The uncertainty this carries from the NUBASE half-lives is 3 × 10⁻⁵ (the half-life uncertainties 0.0021 days and 0.004 hours, propagated).

Secular equilibrium, in which the activities would be equal, needs a parent far longer-lived than its daughter. Here the parent is only about 7.6 times longer-lived, so the ratio stops at 1.15 and is never one.

### In the scene

The calculator is the barium-140 atom at rest for one second, its daughter at zero, from the NUBASE 2020 constants (decay_chains.py). Nothing moves; the readings are the chain's.

### Look

At t = 1 day, the lanthanum activity is 0.346988 of the barium's. The daughter is growing in from nothing.

At t = 3 days, it is 0.758810 of the barium's.

At t = 5 days, it is 0.959845 of the barium's, close to equal.

At t = 10 days, it is 1.119657 of the barium's: the daughter now exceeds the parent.

At t = 40 days, it is 1.151580 of the barium's, the transient limit, reached within 10⁻⁶ of it.

### What it shows

The daughter's activity overtakes the parent's and settles above it, at 1.15 of it. The transient equilibrium is the chain's asymptote, the limit that its Bateman solution gives, and it is the reason a barium-lanthanum source reads higher in lanthanum after a few weeks than in barium. Had the daughter been the longer-lived member, the ratio would climb toward one, the secular case of radium's daughters. The breakdown is here: the secular limit fails for this pair, and the transient one replaces it.

### Try

[Radium's daughters growing in](preset:RADON_INGROWTH); [thorium X regrowing after separation](preset:THORIUM_X_RECOVERY).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```
