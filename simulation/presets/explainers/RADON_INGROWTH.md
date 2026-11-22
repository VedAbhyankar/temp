### The question

Radium-226 is in every rock, and a radon-222 atom it produces appears in the air of a cellar a few days later. How does a daughter that starts from nothing come to hold its parent's activity? A single half-life cannot say: the daughter's count rises, peaks where its growth and decay balance, and settles. Bateman's solution (1910) gives the count of every member of the chain, for any starting time.

### The calculator's answer

The chain is radium-226 → radon-222 → polonium-218 → lead-214, each member decaying to the next with the branch the table prints (polonium-218's 0.02 per cent beta branch is left out, a labelled estimate of 2 × 10⁻⁴ of its activity). The NUBASE 2020 half-lives, each with its printed standard uncertainty:

- radium-226, 1600 y ± 7 y;
- radon-222, 3.8215 d ± 0.0002 d;
- polonium-218, 185.82 s ± 0.72 s;
- lead-214, 1623.6 s ± 4.2 s (27.06 min).

With one atom of radium at t = 0 and no daughters, the radon count is N_Rn(t) = N_Ra(0) λ_Ra/(λ_Rn − λ_Ra) (e^(−λ_Ra t) − e^(−λ_Rn t)). Its activity, over radium's activity at t = 0, is

A_Rn(t)/A_Ra(0) = λ_Rn/(λ_Rn − λ_Ra) (e^(−λ_Ra t) − e^(−λ_Rn t)).

The factor λ_Rn/(λ_Rn − λ_Ra) = 1 + λ_Ra/λ_Rn + … = 1 + 6.539 × 10⁻⁶ is the radium's own decay over the radon's lifetime. Each range below is first order: the extremes over each half-life moved by its printed σ, one at a time.

Radon's activity over radium's activity at t = 0:

- after one day: 0.165882, range 0.165874 to 0.165890;
- after one radon half-life, 3.8215 days: 0.499999, range 0.499981 to 0.500017;
- after ten radon half-lives, 38.215 days: 0.998985, range 0.998984 to 0.998985.

Polonium-218 and lead-214 at 38.215 days stand at 0.998984 and 0.998979 of radium's initial activity.

Once the chain has grown, the radon's activity over radium's own activity at that time tends to 1 + λ_Ra/λ_Rn: at 100 days it is 1.0000065, range 1.0000065 to 1.0000066. The excess is the lag of the daughter behind the parent, which is slowly decaying. The rounding of each figure is a labelled estimate, the sum of the magnitudes of Bateman's terms times 2⁻⁵³ (A14e.5), carried to the activity over the parent's initial activity: below 2 × 10⁻¹⁶ for every member at the times quoted here (pinned by tests/test_tier14e_chain_presets.py).

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ²²⁶Ra, stands at rest at the origin with the mass of 226 u; nothing moves. The chain's numbers come from `physics/quantum/nuclei/chains.py` and appear in the explainer's code; the scene shows the body alone.

### What it shows

The daughter starts at zero and grows in: radon's activity is half of radium's after 3.8215 days, and 99.9 per cent of it after 38 days. Radium's own activity hardly changes in that time (its half-life is 1600 years), so the daughter's activity is set by the radium alone. In secular equilibrium the radon's activity equals the radium's, and the difference is the 6.5 parts per million above.

The two-member formula above is the exact solution; it is not a fit. The four-member chain is the same Bateman sum with more terms. Polonium-218 and lead-214 follow radon-222 at a lag of their own half-lives, 3.1 minutes and 27 minutes: one day after the start, their activities are 0.165413 and 0.161288 of radium's, against radon's 0.165882.

### Try

Load [Thorium X regrows after separation](preset:THORIUM_X_RECOVERY): the same ingrowth, in a chain whose parent lives 1.9 years and whose daughter takes 3.6 days. The regrowth fraction there is 0.5008 at one half-life, where the naive value is 0.5, because the parent decays a little during the regrowth. The size of that correction is set by the ratio of the two decay constants.

### Build it yourself

```python
import math

from physics.quantum.nuclei import chains
from simulation.datasets.decay_chains import half_life_s

DAY = 86400.0
names = ("Ra-226", "Rn-222", "Po-218", "Pb-214")
lam = [math.log(2.0) / half_life_s(name) for name in names]
for days in (1.0, 3.8215, 38.215):
    act = chains.activities(lam, 1.0, days * DAY)
    print(days, [round(a / lam[0], 6) for a in act])
print("lag", lam[0] / lam[1])
```

### Sources

- H. Bateman, "The solution of a system of differential equations occurring in the theory of radioactive transformations", Proceedings of the Cambridge Philosophical Society 15, 423 (1910): the solution of the chain's equations for any number of members.
- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae: the half-lives of radium-226, radon-222, polonium-218 and lead-214 and their uncertainties, read from the saved table.
- E. Rutherford and F. Soddy, "The cause and nature of radioactivity", Philosophical Magazine (6) 4, 370 (1902), doi:10.1080/14786440209462856: the 1902 measurements of the regrowth of a daughter. Their curves were not reached from this build (see the thorium X explainer), so no figure of theirs is quoted here.
