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
  start each second, one value per 0.1 ms step: 0.1 % of the start in each step. The rate has a floor. The model's
  threshold itself rises about 0.9 times a second at ½ s, so a pull rising more slowly than that
  would never reach the threshold before the rest age had grown past it, and the sled would not
  start at all.
- The start is read from the constraints' log: the first step whose friction reached its
  ceiling, μ_s(t) N, and did not hold the pull (A8.1, A8.2). The start lies between that step's
  pull and the pull of the step before, which held. A watch shows each sled as it reaches 1 mm/s.
- The model's start is μ_s(t) N at the rest age, from the saturating law of A8.24, with
  μ_0 = μ_k = 0.108, μ_∞ = 0.4647, τ = 0.943 s (the notes, Coulomb's repose).

## The numbers, from `python3 tools/run_preset.py COULOMBS_REPOSE`

Each start in newtons; σ is Coulomb's last printed livre, in the same unit (the dataset's σ on μ
times the load). Verdicts are (value − Coulomb) / σ.

| Rest | Rest at the start | Last pull held | Run | Coulomb | σ | Model | Run, σ | Model, σ |
|---|---|---|---|---|---|---|---|---|
| ½ s | 0.5002 s | 3030.1 N | 3033.1 N | 2817 N | 4.9 N | 3030.1 N | +44 | +43 |
| 2 s | 2.0002 s | 5017.7 N | 5022.7 N | 5317 N | 5.3 N | 5017.7 N | −56 | −57 |
| 1 min | 60.0002 s | 5526.4 N | 5532.0 N | 5365 N | 5.3 N | 5526.4 N | +32 | +31 |
| 2 h | 7200.0002 s | 5526.4 N | 5532.0 N | 5365 N | 5.3 N | 5526.4 N | +32 | +31 |

Each sled starts in the third step. Its start lies between the last pull held and the run's pull,
0.1 % of the start apart, and the model's start lies within that bracket, at its lower end. The run
reproduces the model to one step of the pull, and the model reproduces neither Coulomb's ½ s nor
his 2 s start.

The two last rows are one number. The law at 60 s and at 7200 s differs by e^(−60/0.943) ≈ 10⁻²⁸,
so the run's 2 h sled is the same sled at its one-minute start. Coulomb printed one figure for both,
1116 livres, and the dataset keeps them so.

The table is the preset's own readout (`coulomb_starts` in `simulation/presets/tier8.py`) applied
to the run: each sled's step at its friction's ceiling, the pulls on either side, and Coulomb's and
the model's figures beside them. The report above gives the watches' windows, each validated.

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

The run's start is known to one step of the pull, 0.1 % of the force. The run's own ceiling in the
step that slipped is above the model's start by the rest's growth over the two steps before it,
0.53 N at ½ s and less at the longer rests.

Coulomb's σ is his printed precision, one livre. The reproducibility of his starts is not printed
and is likely larger: he neglects the pulley's friction, about 1/150 of the sled's (art. 10, note),
some 7 livres at 1116. The verdicts are in units of the printed precision.

The livre is taken as 0.4895 kg, two marcs of 244.75 g, a conventional factor. The dataset does
not trace the factor to a page, and the Zupko (1978) source was not verified in this run. The factor does not
enter μ, but it sets the load, the pull and the forces in newtons.

Both laws of conservation of momentum and energy are marked as changing: the pull is a named
force acting from outside the sleds, and the report marks them.
