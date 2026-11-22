### The question

Barium-140 is a fission product with a half-life of 12.75 days. It decays to lanthanum-140, which lives only 40.3 hours. When the two are left together, does the lanthanum's activity keep rising, fall with the barium's, or settle? Bateman's solution answers it: the daughter's activity overtakes the parent's and then holds a fixed ratio to it, the transient equilibrium.

### The calculator's answer

The chain is barium-140 → lanthanum-140, the parent decaying with its branch as printed (100 per cent β⁻). The NUBASE 2020 half-lives:

- barium-140, 12.7534 d ± 0.0021 d;
- lanthanum-140, 40.289 h ± 0.004 h, that is 1.67871 d.

Barium alone is present at t = 0, with one atom. Lanthanum's activity over barium's activity at t, from Bateman's solution, is

A_La(t)/A_Ba(t) = λ_La/(λ_La − λ_Ba) (1 − e^(−(λ_La − λ_Ba) t)).

Bateman's sum gives the same ratio in code. Its long-time limit, the transient ratio, is λ_La/(λ_La − λ_Ba) = 1.151581, range 1.151552 to 1.151609. The ratio is 1 (the activities equal) at t = ln(λ_La/λ_Ba)/(λ_La − λ_Ba) = 5.6554 days, about 136 hours. The ratio, with its first-order ranges (the extremes over each half-life moved by its printed σ, one at a time):

- after one day: 0.346988, range 0.346961 to 0.347016;
- after 5.6554 days: 1.000 (the crossing);
- after 10 days: 1.119657, range 1.119632 to 1.119682;
- after 20 days: 1.150696;
- after 40 days: 1.151580.

The rounding of each figure is a labelled estimate, the sum of the magnitudes of Bateman's terms times 2⁻⁵³ (A14e.5), carried to the activity over the parent's initial activity: below 2 × 10⁻¹⁶ for every member at the times quoted here (pinned by tests/test_tier14e_chain_presets.py).

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ¹⁴⁰Ba, stands at rest at the origin with the mass of 140 u; nothing moves. The ratios come from `physics/quantum/nuclei/chains.py`, as the explainer's code shows.

### What it shows

Lanthanum's activity is 35 per cent of barium's after one day and passes barium's at 5.66 days. The ratio then keeps climbing and settles at 1.1516, where it stays while the barium decays. The two activities fall together, and the lanthanum is 15 per cent more active than its parent for as long as the parent lasts.

This is transient equilibrium, which differs from secular equilibrium. Secular equilibrium, in which the activities are equal, needs the daughter's constant to be much smaller than the parent's (the radon ingrowth explainer). Here the daughter's constant is the larger, so the activities are equal only at the crossing, and the ratio tends to λ_La/(λ_La − λ_Ba) and not to one. The factor is the one the chain's Bateman sum gives in its long-time limit, and the transient-equilibrium ratio is 1.151581, with a range of ±3 × 10⁻⁵ from the printed half-lives.

### Try

Load [Radium's daughters: radon-222 grows in](preset:RADON_INGROWTH): the other kind of equilibrium, where the daughter is the shorter-lived and its activity equals the parent's. Load [Uranium-238 and thorium-234](preset:URANIUM_238_EARLY_CHAIN) to see a daughter whose activity approaches its parent's in a chain whose parent lives billions of years.

### Build it yourself

```python
import math

from physics.quantum.nuclei import chains
from simulation.datasets.decay_chains import half_life_s

DAY = 86400.0
lam = [math.log(2.0) / half_life_s(name) for name in ("Ba-140", "La-140")]
print("limit", chains.transient_ratio(lam[0], lam[1]))
for days in (1.0, 10.0, 40.0):
    barium, lanthanum = chains.activities(lam, 1.0, days * DAY)
    print(days, round(lanthanum / barium, 6))
print("crossing days", math.log(lam[1] / lam[0]) / (lam[1] - lam[0]) / DAY)
```

### Sources

- H. Bateman, "The solution of a system of differential equations occurring in the theory of radioactive transformations", Proceedings of the Cambridge Philosophical Society 15, 423 (1910): the solution for a daughter with the parent alive, from which the transient ratio follows.
- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae: the half-lives of barium-140 and lanthanum-140 and their uncertainties, read from the saved table.
