# The Millennium Bridge as a world: the pilot's design

Live plan. Part of `worlds.md` (section 6, rules 1 and 2; section 4, W1). Written on 2026-10-12 by a sprint session
(one 5-to-10-minute sprint). It records a design and the one Scene addition it needs. No code was built in this
sprint, because the walkers as phase oscillators need a capability the Scene does not have. The Tier 9 plan accepts
walkers as phase oscillators as a stretch (`tier9.md`, Q10).

## 1. What was opened, and what was not

- Abdulrehem and Ott, "Low Dimensional Description of Pedestrian-Induced Oscillation of the Millennium Bridge",
  arXiv:0809.0358 (2008). Opened in full. Sections II and III give the model of Eckhardt et al. (2007) as the
  pedestrian-bridge equations, the nominal walker parameters, the linear threshold and the saturated state. The
  equations below are read from it. The garbled text of the PDF extraction was checked by the closed forms it prints.
- Strogatz, Abrams, McRobie, Eckhardt and Ott, "Crowd synchrony on the Millennium Bridge", Nature 438, 43 (2005).
  Not read beyond the abstract: the article is behind a paywall, and no preprint of it was found on arXiv through the
  proxy. Every equation below is therefore unverified against the letter itself. Eckhardt et al. (Phys. Rev. E 75,
  021110, 2007) was listed but not reached.
- Dallard et al. (2001): the south span's figures come from `simulation/datasets/oscillators.py` by page, as the
  existing presets read them.

## 2. The world

Deck (the south span's first lateral mode, one modal coordinate y):

    M ÿ + 2 M ε ẏ + M Ω² y = Σᵢ F cos θᵢ                                   (1)

Walker i (a phase oscillator; its lateral push is F cos θᵢ; its phase is pulled by the deck's acceleration):

    θ̇ᵢ = ωᵢ − β ÿ cos θᵢ                                                  (2)

Walker frequencies ωᵢ from a Lorentzian of mean ω̄ and half-width ∆ (Abdulrehem and Ott, eq. 13). The Lorentzian is
the distribution in which the Ott–Antonsen reduction closes. It has no finite mean or variance, so a sampled crowd
is a truncation, and the owner must choose it (section 6).

Nominal walker constants from the same source: F = 25 N and β = 1.75 s/m, "only an order of magnitude estimate" from
Eckhardt et al.; ∆/Ω = 0.072 and ε/Ω = 0.0075 for the north span's comparison (their Ω/2π = 1.03 Hz, M = 1.13 × 10⁵ kg).

In this model a walker has no mass and no position of its own: it is a phase that pushes the deck. The brief's
"body on its own lateral line" would add N degrees of freedom that equations (1) and (2) do not contain, so the
design drops it (section 6).

## 3. The threshold, by the closed forms it prints

With the normalisations β̃ = β N F /(M Ω), ∆̃ = ∆/Ω, ε̃ = ε/Ω and µ̃ = ω̄/Ω − 1, the linear mode obeys

    (σ + ∆̃ − i µ̃)(σ + ε̃) = β̃ / 8                                        (3)

with the critical coupling, for µ̃ small,

    β̃_c = 8 ∆̃ ε̃ [1 + (µ̃ / (∆̃ + ε̃))²]                                  (4)

and the critical crowd N_c = M Ω β̃_c / (F β), (Abdulrehem and Ott, eqs. 19, 20, 23). Below N_c the sway dies; above it
grows; at saturation the order parameter is r = 1 − N_c/N and the amplitude is A = N F r /(2 M ε Ω) (eqs. 25, 26).
The arithmetic, done in this sprint:

| Case | N_c | Dashpot model's N_L (Dallard, 300 N s/m) |
| --- | --- | --- |
| Paper's north span check, µ = 0 (M = 1.13 × 10⁵ kg, 1.03 Hz, ∆/Ω = 0.072, ε/Ω = 0.0075) | 72.2 (the paper prints 73) | — |
| South span, 0.80 Hz, 160 t, ζ = 0.6%, µ = 0 | 63.5 | 64.3 |
| South span, 0.80 Hz, 160 t, ζ = 0.8%, µ = 0 | 84.7 | 85.8 |
| South span, walkers' mean 1.0 Hz (µ̃ = 0.25), ζ = 0.6% | 716 | — |
| South span, walkers' mean 1.0 Hz (µ̃ = 0.25), ζ = 0.8% | 912 | — |

Two results follow. First, the dashpot model is the phase model's Lorentzian average; it is the same model, averaged: the
phase model gives a per-walker damping F β / (2 ∆̃) = 303.8 N s/m, which is Dallard's 300 N s/m. The dashpot's N_L and
the phase model's N_c then agree within 2% at µ = 0, and that agreement is the check the owner asked for. Second, the
threshold is sensitive to tuning: a walker mean 25% above the deck's frequency raises N_c to 716 and 912. The opening-day
crowd of 562 to 648 would not have swayed on that tuning. Equation (4) was derived for µ̃ small, so the µ̃ = 0.25 rows
are an extrapolation of the paper's formula and are marked so in any preset.

The saturation bound: equation (2) needs β |ÿ| ≪ ω. At 0.80 Hz, ω/β = 2.87 m/s² (0.29 g), and the displacement at
that acceleration is A = ω/(β Ω²) = 0.114 m. The saturated amplitude at 648 walkers, from eq. (26), is 0.30 m, beyond
the bound. Dallard et al. give the maximum lateral acceleration as 200 to 250 milli-g (p. 21), which is 2.0 to 2.5 m/s²,
inside the bound but close. A world that runs past the bound must state it, and the phase model's record must show
where the reduction stops holding.

## 4. The Scene addition needed

The Scene integrates bodies only: positions and velocities, with the stepper's accelerations from the springs,
dashpots, forces and constraints. Equation (2) is a first-order equation for a scalar state θᵢ per walker, and no
existing Scene object carries one:

- A rigid body's orientation (Tier 6) is a state, but its torque is set by `set_torque(object_id, name, torque)`
  (`simulation/scene.py`, A6.10): a constant value that cannot depend on the orientation or on the deck's
  acceleration. A rotor cannot carry equation (2).
- A dashpot or a spring takes a constant or a scheduled coefficient. The walkers' feedback needs the deck's
  acceleration at the step, and the lateral force F cos θᵢ needs θᵢ.

The minimal addition, which is one new kind of state in the stepper:

1. Walker phases: a named set of N scalar states θᵢ with per-walker ωᵢ and β, F, a deck it acts on and its lateral
   axis. The stepper integrates θᵢ with the bodies at the same clock, with rate eq. (2), and adds F cos θᵢ to the
   deck's force at each step.
2. Readings: the order parameter r(t) = |Σᵢ e^{iθᵢ}| / N, and each walker's phase, so the sandbox can plot them.
3. An assumption id for the phase reduction (A9.x, to be appended to `docs/ASSUMPTIONS.md` at the tier's re-opening),
   enforced on its line in the check: β |ÿ| / ω must stay below 1 at each step, else the step fails with a
   `ValidationError`, as the other assumption checks do.
4. Its timing: velocity Verlet needs ÿ(t) before the phase update. The phase update reads the deck's acceleration at
   the start of the step, which is the stepper's own a(t). The error of that explicit choice is O((ω dt)²) ≈ 2.5 × 10⁻³
   at dt = 0.01 s, and it must be stated as a truncation with its range.

Estimated size: about 150 lines in `simulation/oscillation.py` and the stepper, plus the readings and the tests. It is
a Tier 9 re-opening, logged as such in the commit, because the phase oscillator is Tier 9's accepted stretch (Q10).

## 5. The test the pilot must pass, once built

- N = 60 walkers at µ = 0, ζ = 0.6%: the sway dies, with its e-folding time 1/(ζΩ) = 33 s, and r stays near its
  incoherent value.
- N = 70 walkers: above N_c = 63.5, the sway grows and r rises; at N = 648 the predicted r is 1 − 63.5/648 = 0.90,
  until the bound of section 3 stops the reduction at 0.114 m.
- Beside each run, the dashpot model's N_L (64.3, 85.8) and the emergent N_c (63.5, 84.7), each with its
  difference, so the reader sees the two models agree on the threshold and differ in what they show.
- The walker mean moved to 1.0 Hz: the threshold moves to 716, and the run at 648 walkers does not sway.

## 6. Decisions for the owner (rule 9)

1. Accept the Scene addition as a Tier 9 re-opening (Q10 is a stretch the plan accepts), or defer walkers as phase
   oscillators to a later tier.
2. The walkers' distribution: the Lorentzian of eq. (13), where the Ott–Antonsen reduction closes but has no mean, or a
   Gaussian of the same half-width, which needs a numerical check of the threshold.
3. The walker mean: the north span's 1.03 Hz, the Eckhardt choice, or 1.0 Hz for the south span, which gives the
   threshold of 716.
4. Whether each walker keeps its own lateral body, as the brief asks. The model's equations do not contain one.
5. The constants F and β are order-of-magnitude figures from Eckhardt et al.; the Nature letter and Eckhardt's paper are
   to be read before they are cited as data.
