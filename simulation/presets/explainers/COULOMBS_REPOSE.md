# Coulomb's oak sleds, after their rests

Coulomb (1785, arts. 9, 10, 19) loaded a sled of 2474 livres of weight onto oak, let it stand for a
rest, and then pulled. The start force, the pull at which the sled first moved, grew with the rest:
586 livres after ½ s, 1106 after 2 s, 1116 after a minute and again after two hours. This preset
starts four such sleds, each at its own rest age, and pulls them.

## What the preset does

- The floor is oak, 40 m long. Each sled is 1 m by 0.2 m and weighs 2474 livres: 1211.0 kg, with
  the planet's pull, `scene.set_planet("earth")`, at 9.82022 m/s² at the ground, so 11 892 N.
- The rest age is set at the start with `scene.set_rest_age` (A8.24): each sled is in contact with
  the floor and has already rested ½ s, 2 s, 60 s or 7200 s. Nothing rests in the run itself. The
  counter runs on from that age while the sled sticks, and stops when it slides.
- The pull begins at 99.9 % of the model's start at the sled's rest age. It rises ten times that
  start each second: 0.1 % of the start in each 0.1 ms step. The rate has a floor. The model's
  threshold itself rises about 0.9 times a second at ½ s, so a pull rising more slowly than that
  would never reach the threshold before the rest age had grown past it, and the sled would not
  start at all.
- The start is read from the sled's velocity: a watch notes the moment the sled reaches 1 mm/s.
  The run then steps back to the start along the sled's acceleration after it, a = (F − μ_k N) / m,
  with μ_k = 0.108 (A8.1, A8.2). The correction is 0.25 to 0.7 ms.
- The model's start is μ_s(t) N at the rest age, from the saturating law of A8.24, with
  μ_0 = μ_k = 0.108, μ_∞ = 0.4647, τ = 0.943 s (the notes, Coulomb's repose).

## The numbers, from `python3 tools/run_preset.py COULOMBS_REPOSE`

Each start in newtons; σ is Coulomb's last printed livre, in the same unit (the dataset's σ on μ
times the load). Verdicts are (value − Coulomb) / σ.

| Rest | Rest at the start | Run | Coulomb | σ | Model | Run, σ | Model, σ |
|---|---|---|---|---|---|---|---|
| ½ s | 0.5004 s | 3039 N | 2817 N | 4.9 N | 3030 N | +45 | +43 |
| 2 s | 2.0003 s | 5028 N | 5317 N | 5.3 N | 5018 N | −55 | −57 |
| 1 min | 60.0003 s | 5538 N | 5365 N | 5.3 N | 5526 N | +33 | +31 |
| 2 h | 7200.0003 s | 5538 N | 5365 N | 5.3 N | 5526 N | +33 | +31 |

The run's start for each sled lies within 0.3 % of the model's start (9 N, 10 N, 11 N, and 0 N
for the two equal entries at one minute and at two hours). The run reproduces the model, and the
model reproduces neither Coulomb's ½ s nor his 2 s start.

The two last rows are one number. The law at 60 s and at 7200 s differs by e^(−60/0.943) ≈ 10⁻²⁸,
so the run's 2 h sled is the same sled at its one-minute start. Coulomb printed one figure for both,
1116 livres, and the dataset keeps them so.

The table is the preset's own readout (`coulomb_starts` in `simulation/presets/tier8.py`) applied
to the run: each sled's watch moment and velocity, the correction above, and Coulomb's and the
model's figures beside them. The report above gives the watch's windows, each validated.

## Where the model agrees, and where it fails

It agrees at a minute: the model's limit, 0.4647 of the weight, is what the 874-livre sled gave
(0.4645, within 0.2σ of its own σ in the dataset), and the run holds it.

It fails at the short rests. At ½ s the model is 43σ above Coulomb's start: it has the coefficient
0.255 where Coulomb has 0.237. At 2 s it is 57σ below: 0.422 where he has 0.447. The single time
scale cannot give both a fast rise in the first seconds and a slow creep after; the notes' two
time scales are the re-opening that the data call for, left for a later commit.

## What the run cannot say

The start is a threshold. In the model the start depends on the rest age alone: the sled starts
at μ_s(t) N whatever the rate of the pull, so the run tests the law and the scene's steps. Coulomb's
printed figures give no rate of pull; the rise above is a choice of this preset, stated above.

The run's uncertainties are the scene's, read to the watch's step, about 0.1 ms: 0.1 % of the force
at ½ s. The 0.3 % difference between the run and the model is larger than that and is not yet
explained; the scene's normal force at the sled's centre may carry it.

The livre is the conventional 0.4895 kg, two marcs of 244.75 g. The dataset does not trace the
factor to a page, and the Zupko (1978) source was not verified in this run. The factor does not
enter μ, but it sets the load, the pull and the forces in newtons.

Both laws of conservation of momentum and energy are marked as changing: the pull is a named
force acting from outside the sleds, and the report marks them.
