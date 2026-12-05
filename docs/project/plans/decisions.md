# Decisions on the plans

Taken 2026-10-06 by the coordinating session, on the owner's instruction: "for all questions at all tiers do what
you think is best". Each plan's own decisions table holds the questions in full. This record says which
recommendation stands and where it is overridden, and why.

## The rule

The owner accepts each recommendation in the decisions table of each plan, except where a line below says otherwise.
Where two plans disagree, the line below settles it.

## Cross-cutting decisions

1. Measured figures printed without an uncertainty (Tier 8 Q9, Tier 9 Q7, Tier 11 Q11.4, 11a Q4, 11b Q5, 11d Q4, Tier 12
   Q2). `docs/guides/data.md` as corrected (commit 0cb17eb) governs: `quoted()` alone is never used for a historical
   measurement. Its σ comes from the source, from repeated readings, or from the scatter about a model, with a label. A
   σ from the scatter about a model tests no claim of that model. If not, the comparison does not decide. Overrides Tier
   8 Q9 and Tier 12 Q2, which kept `quoted()` in the dataset.

   The pattern of the residuals of Boyle's table, and an alternative law, judge the table. Its lesson tells why printed
   digits do not measure precision.
2. An input from a handbook (a speed of sound, a density; Tier 9 Q7) can carry its printed precision. Its flag is
   "precision as printed". A test against such a figure uses the spread of independent sources as a Type B uncertainty
   (σ = a/√3). Where only one source exists, the test has the label "optimistic".
3. A third kind of uncertainty, a stated maximum (Tier 9 Q6): σ = a/√3, JCGM 100:2008 §4.3.7. Accepted, a Tier 0
   re-opening amending A0.40.
4. Upper limits (Tier 11a Q5, Tier 13b Q7): one implementation, `simulation.data.upper_limit`, with the verdicts
   "allowed" and "excluded". The two plans' names refer to it.
5. Tracing the sources no fetch reached (Tier 8 Q8, Tier 9 Q15, Tier 10 Q12, Tier 11 Q11.5, Tier 12 Q13, Tier 13b Q9).
   Before a tier's first commit, an agent traces its register's "to read" rows by web search and fetch. A figure it
   cannot read stays out of the datasets, listed in `docs/project/sources/TO_READ.md`. The owner can put scans or PDFs
   in `docs/project/sources/` (local files, as the owner's directive on assets says). The agents read them there.

   The owner's own measurements (a phone's inclinometer, a filmed pendulum) are welcome as datasets with their protocol
   as the source. No tier waits for them.
6. The run-time budget (overview D18, Tier 8 Q1, Tier 10 Q2, Tier 11 Q11.6, Tier 12 Q16): under 2 minutes per
   preset by `tools/run_preset.py`. A heavier run ships as a precomputed run with its seed and is re-run by a test
   marked slow.
7. Position correction at Tier 8 (overview D6 against Tier 8 Q3): projection. The plan of Tier 8 uses this name and
   corrects the word "split impulses" of the overview. Positions moved by the projection with the distance declared,
   velocities untouched. Baumgarte's bias as the "what if" with its energy gain measured.
8. Proven bounds for nonlinear motion (overview D8): no validated Taylor-model integrator now. Richardson
   estimates, registered as estimates, with closed forms as checks; revisited if a scene's verdict turns on it.
9. The planet does not turn (Tier 10 Q7): named in each ground preset's assumptions with its bound, the ranges
   unchanged. Where a preset compares a run with real data, the bound of the turning joins the range of the prediction.
   So no comparison claims more than the model holds.
10. One CODATA edition (Tier 11 Q11.2, 11a Q3): CODATA 2018 throughout until one re-opening moves every
    constant.
11. The Newtonian bound in every scene with a mass (Tier 13b Q1): accepted; one multiplication a body a step.
12. Temperature (overview D14, Tier 12 Q14): the kelvin as a fifth base dimension, k_B exact (SI 2019).
13. Statistical verdicts (Tier 12 Q1): the 3σ and 5σ of A0.40 are tail probabilities everywhere. So each verdict in the
    project reads the same way.
14. The split of Tier 11 and A5 relaxed for electromagnetism (overview D1, D2, D10): accepted, as the owner approved.
    The spec's text amended as the overview's section 4 gives it.
15. Beyond Tier 13 (`archive/beyond_tier_13.md`, all five): adopted as a proposal amending the spec. The quantum line
    opens on the classical atom's collapse, the black body as its first data preset. Grids in floats with error declared
    at checkpoints. Outcomes drawn from recorded seeds. Stop after 14c and 15c in full, with 14d, 15d and 16 as data
    comparisons and sketches.

16. After Tier 13b (the owner, 2026-10-07; `archive/after_tier_13.md`): the line goes on past quantum mechanics, all in
    full. It goes through operators and symmetry (14e), relativistic quantum mechanics, quantized fields, QED and the
    gauge principle. Then come non-abelian gauge theories, symmetry breaking and the renormalization group (16a to 16g).
    Overrides decision 15's stop after 14c and 15c and its Tier 16 sketch. The book gains Parts X to XII.

## Order of building

Tier 8 next, by `tier8.md`, then 9, 10, 11a, and from there 11b to 11d beside 12, then 13b, as the overview's
dependency graph gives it. Each tier's source tracing (decision 5) runs first, in parallel with the tier before.
