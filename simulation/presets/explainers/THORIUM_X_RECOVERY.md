### The question

In 1902 Rutherford and Soddy separated thorium X from thorium and watched the activity of the separated substance fall, while the activity of what was left grew back. Thorium X is radium-224, and thorium is thorium-228, whose half-life is about two years. Does the regrowth of a daughter that is separated at t = 0 follow the Bateman solution, and how much of the parent's equilibrium activity does it reach in one half-life?

### The calculator's answer

The chain is thorium-228 → radium-224, the parent alpha-decaying with its branch as printed (100 per cent). The NUBASE 2020 half-lives:

- thorium-228, 1.9125 y ± 0.0007 y;
- radium-224, 3.6316 d ± 0.0014 d.

Separated at t = 0 the daughter has no atoms. Its activity over the parent's activity at t is, with the parent's decay included,

A_Ra(t)/A_Th(t) = λ_Ra/(λ_Ra − λ_Th) (1 − e^(−(λ_Ra − λ_Th) t)).

The factor λ_Ra/(λ_Ra − λ_Th) = 1 + λ_Th/λ_Ra + … = 1.005226 is the parent's decay over the daughter's lifetime; λ_Th/λ_Ra = 0.005199. The regrowth fraction, with the ranges (first order: the extremes over each half-life moved by its printed σ, one at a time):

- after one day: 0.173840, range 0.173779 to 0.173901;
- after one half-life, 3.6316 days: 0.500799, range 0.500665 to 0.500932;
- after twice that, 7.2632 days: 0.752102, range 0.751968 to 0.752236;
- after 12.1 days: 0.904188, range 0.904099 to 0.904276.

The rounding of each figure is a labelled estimate, the sum of the magnitudes of Bateman's terms times 2⁻⁵³ (A14e.5), carried to the activity over the parent's initial activity: below 2 × 10⁻¹⁶ for every member at the times quoted here (pinned by tests/test_tier14e_chain_presets.py).

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ²²⁸Th, stands at rest at the origin with the mass of 228 u; nothing moves. The numbers come from `physics/quantum/nuclei/chains.py`, as the explainer's code shows.

### What it shows

The regrowth is half complete after one half-life of the daughter, 3.6316 days. The naive value would be exactly 0.5; the computed value is 0.5008. The excess of 0.0008 is the parent's decay over the regrowth, which is set by the ratio λ_Th/λ_Ra = 0.52 per cent. The range on that figure, 0.500665 to 0.500932, comes from the two printed uncertainties of 0.04 per cent each, the daughter's and the parent's.

The regrowth approaches thorium-228's equilibrium: 0.904 after 12.1 days and 0.983 after 20 days. The 1902 apparatus is not read. The curves of Rutherford and Soddy's paper were not reached from this build (the Taylor and Francis page of the paper returns 403 Forbidden, and no scan of the Philosophical Magazine volume was found), so no figure of theirs is held, and the curve above is the modern solution alone. A comparison with their 1902 points would need their numbers and their least counts, which are not in the record.

### Try

Load [Radium's daughters: radon-222 grows in](preset:RADON_INGROWTH): the same growth of a daughter from nothing, with a parent that lives 1600 years and a daughter of 3.8 days. There the fraction at one half-life is 0.500001, against 0.500799 here, because the parent's share of the decay is smaller.

### Build it yourself

```python
import math

from physics.quantum.nuclei import chains
from simulation.datasets.decay_chains import half_life_s

DAY = 86400.0
lam = [math.log(2.0) / half_life_s(name) for name in ("Th-228", "Ra-224")]
for days in (1.0, 3.6316, 7.2632, 12.1):
    thorium, radium = chains.activities(lam, 1.0, days * DAY)
    print(days, round(radium / thorium, 6))
print("parent share", lam[0] / lam[1])
```

### Sources

- E. Rutherford and F. Soddy, "The cause and nature of radioactivity", Philosophical Magazine (6) 4, 370 (1902), doi:10.1080/14786440209462856, and part II, pp. 569 to 585, doi:10.1080/14786440209462881: the thorium X regrowth and decay curves of 1902. Not read: the page returned 403 Forbidden from this build, and no scan was reached. Reprinted in The Collected Papers of Lord Rutherford of Nelson, volume 1 (Allen and Unwin, 1962), pp. 472 to 494 (not reached).
- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae: the half-lives of thorium-228 and radium-224 and their uncertainties, read from the saved table.
- H. Bateman, Proceedings of the Cambridge Philosophical Society 15, 423 (1910): the solution for the daughter with the parent alive.
