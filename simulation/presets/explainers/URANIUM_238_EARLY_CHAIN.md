### The question

Uranium-238 is four and a half billion years old and decays by alpha emission, but its first daughter, thorium-234, lives only 24 days. A uranium mineral that is some years old should therefore carry thorium-234 in the same activity as its parent. How long does the daughter take to reach the parent's activity, and how long does the next daughter, uranium-234, take, when it lives a quarter of a million years?

### The calculator's answer

The head of the uranium series: uranium-238 → thorium-234 → uranium-234 → thorium-230 → radium-226. Each member decays to the next with the branch the table prints, 100 per cent. The NUBASE 2020 half-lives, each with its printed standard uncertainty:

- uranium-238, 4.463 Gy ± 0.003 Gy;
- thorium-234, 24.107 d ± 0.024 d;
- uranium-234, 245.5 ky ± 0.6 ky;
- thorium-230, 75.4 ky ± 0.3 ky;
- radium-226, 1600 y ± 7 y.

The isomer protactinium-234m, 1.159 minutes ± 0.011 minutes as NUBASE 2020 prints its row, is left out of the chain: its branch to uranium-234 is the one that matters, and it is not in the five-member chain the code holds. Adding it, with its 0.16 per cent isomeric branch taken into protactinium-234's 6.70 hours, changes every ratio quoted here by less than 10⁻¹¹ (computed for the six-member chain, A14e.4).

Starting from one atom of uranium-238 with no daughters, each member's activity over uranium-238's activity at the same time is given by Bateman's solution (A14e.4). The ranges are first order: the extremes over each half-life moved by its printed σ, one at a time.

After half a year (182.625 days):

- thorium-234: 0.994758, range 0.994730 to 0.994785. The closed form 1 − 2^(−t/T) gives the same 0.994758 with uranium's decay negligible at this age.

After 0.1 million years: uranium-234 0.245985 (range 0.245466 to 0.246507), thorium-230 0.088528 (range 0.088271 to 0.088787), radium-226 0.085222 (range 0.084973 to 0.085472).

After one million years:

- thorium-234: 1 + 1.5 × 10⁻¹¹ (the parent's share, λ_U/λ_Th);
- uranium-234: 0.940639, range 0.940229 to 0.941049;
- thorium-230: 0.914364, range 0.913865 to 0.914863;
- radium-226: 0.913803, range 0.913302 to 0.914304.

The rounding of each figure is a labelled estimate, the sum of the magnitudes of Bateman's terms times 2⁻⁵³ (A14e.5), carried to the activity over the parent's initial activity: below 2 × 10⁻¹⁶ for every member at the times quoted here (pinned by tests/test_tier14e_chain_presets.py).

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ²³⁸U, stands at rest at the origin with the mass of 238 u; nothing moves. The ratios come from `physics/quantum/nuclei/chains.py`, as the explainer's code shows.

### What it shows

Thorium-234 is in secular equilibrium with uranium-238 in less than a year: 99.5 per cent of the parent's activity after half a year, and 1 + 1.5 × 10⁻¹¹ at a million years. Half a year is 7.6 of thorium-234's half-lives, and 1 − 2^(−7.6) = 0.9948: the daughter's approach has the same form as the radon ingrowth, and the parent's decay, of order 10⁻⁵ over that time, is too small to change the figure at its printed precision.

Uranium-234 approaches the parent's activity far more slowly: 24.6 per cent of it after one hundred thousand years, and 94.1 per cent after a million. The thorium-230 and radium-226 that follow it reach 91 per cent of the parent's activity at a million years, and their activities are still rising.

### Try

Load [Radium's daughters: radon-222 grows in](preset:RADON_INGROWTH): the same approach to secular equilibrium for a daughter with a short life, from a radium that is the tail of this chain. Load [Barium-140 and lanthanum-140](preset:BARIUM_LANTHANUM_TRANSIENT) to see a daughter whose activity settles above its parent's.

### Build it yourself

```python
import math

from physics.quantum.nuclei import chains
from simulation.datasets.decay_chains import half_life_s

DAY = 86400.0
YEAR = 365.25 * DAY
names = ("U-238", "Th-234", "U-234", "Th-230", "Ra-226")
lam = [math.log(2.0) / half_life_s(name) for name in names]
for label, t in (("182.625 d", 182.625 * DAY), ("0.1 My", 1e5 * YEAR), ("1 My", 1e6 * YEAR)):
    activity = chains.activities(lam, 1.0, t)
    print(label, [round(a / activity[0], 6) for a in activity])
```

### Sources

- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae: the half-lives of the five members and their uncertainties, read from the saved table (uranium-238 printed as 4.463 Gy ± 0.003 Gy).
- H. Bateman, "The solution of a system of differential equations occurring in the theory of radioactive transformations", Proceedings of the Cambridge Philosophical Society 15, 423 (1910): the solution of the chain.
