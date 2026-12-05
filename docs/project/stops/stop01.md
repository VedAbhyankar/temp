# Worklist: tiers 0, 1

Presets in the engine: 558. Night log: night_20261025_135246. Language coverage: docs/lab/language_coverage.tsv.
Section 4 is a heuristic: it reads the lesson's text for a displayed equation or the words Example or experiment, and looks for a figure within five lines.

## Tier 0, scalar kinematics

### 1. Bare math calls: 0 inside a proven bound, 3 plain floats
#### Inside a proven bound (0)
#### A plain float (3)
- `physics/kinematics/rate_law.py:42` `math.ceil` in `_exp_point`
- `physics/kinematics/rate_law.py:42` `math.log2` in `_exp_point`
- `physics/kinematics/rate_law.py:48` `math.factorial` in `_exp_point`

### 2. Docstrings past six lines: 10
- `physics/assumptions/tier0.py:1` <module>, 7 lines
- `physics/kinematics/line_closed_form.py:1` <module>, 10 lines
- `physics/kinematics/line_closed_form.py:87` _real_roots, 8 lines
- `physics/kinematics/line_particle.py:20` Particle1D, 9 lines
- `physics/kinematics/line_particle.py:62` step, 8 lines
- `physics/kinematics/rate_law.py:1` <module>, 8 lines
- `physics/kinematics/rate_law.py:96` step, 7 lines
- `physics/kinematics/records.py:1` <module>, 12 lines
- `simulation/presets/tier0_history.py:1` <module>, 11 lines
- `simulation/presets/tier0_thought.py:1` <module>, 9 lines

### 3. Presets: 22 in the tier
#### Explainers missing a template section (0)
#### No moment line (0)
#### A literal 9.8 or 9.81 (1)
- `LEDGE_THROW`
#### Not linked from the lesson (0)

### 4. Lesson passages with no figure (heuristic): 18
- `tier0.md:15`: $$ v = \mathrm{d}x/\mathrm{d}t, a = \mathrm{d}v/\mathrm{d}t. $$ {#eq:rates}
- `tier0.md:19`: $$ v(t) = \lim_{\Delta{}t\to 0} (x(t + \Delta{}t) - x(t))/\Delta{}t. $$ {#eq:limit}
- `tier0.md:29`: $$ S_n = T_0 (1 + r + r^2 + \ldots + r^{n-1}). $$ {#eq:partial}
- `tier0.md:33`: $$ S_n = T_0 (1 - r^n)/(1 - r). $$ {#eq:geometric}
- `tier0.md:58`: $$ v(t) = v_0 + a t. $$ {#eq:velocity}
- `tier0.md:62`: $$ x(t) = x_0 + v_0t + \frac{1}{2}at^2. $$ {#eq:position}
- `tier0.md:66`: $$ v^2 = v_0^2 + 2a(x - x_0). $$ {#eq:timeless}
- `tier0.md:83`: $$ \mathrm{d}x/\mathrm{d}t = k x, $$ {#eq:proportional}
- `tier0.md:97`: In 1632 Galileo asked his reader to shut himself below decks in a large ship with some flies, butterflies and a bowl of fish, and to watch them while the ship s
- `tier0.md:103`: $$ x' = x - u t, t' = t. $$ {#eq:galilean}
- `tier0.md:107`: $$ v' = v - u, a' = a. $$ {#eq:galilean-rates}
- `tier0.md:127`: Suppose velocities did not add, and the deck mouse ran at 2 m/s along the quay as well as along the deck. Then the mast, at 5 m/s, would leave it behind at 3 m/
- `tier0.md:137`: $$ x_1 - x_2 = (x_{10} - x_{20}) + (v_{10} - v_{20}) t, $$ {#eq:gap}
- `tier0.md:158`: x ← x + v dt, v ← v + a dt. {#eq:euler}
- `tier0.md:162`: $\frac{1}{2} a \mathrm{d}t^2$ {#eq:truncation}
- `tier0.md:166`: $$ 0 + 1 + \ldots + (n - 1) = n(n - 1)/2, $$
- `tier0.md:170`: $$ x_n = x_0 + \Sigma_{k=0}^{n-1} (v_0 + a k \mathrm{d}t) \mathrm{d}t = x_0 + v_0t_n + \frac{1}{2}at_n^2 - \frac{1}{2}at_n \mathrm{d}t. $$ {#eq:euler-n}
- `tier0.md:532`: 1. Two arithmetic defects, found by the correctness guide's differential tests (2026-10-06). - Results below the normal range. Below $2^{-1022} \mathrm{binary}6

### 5. Rigour backlog items naming the tier: 3
- Jupiter's −24.79 m/s² in the Tier 0 thought presets waits for a Jupiter record read from its source.
- Every tier's audit gains the question of `discrete_to_continuous.md` section 2 (owner item 86): each passage from discrete to continuous named as an assumption, its criterion computed on the line of its check, its model error carried. On ma
- Explainers on main whose "At t =" lines fail the phrasing check: NEWTONS_DROPS, NEWTONS_BLADDERS, SKYDIVER; and a Tier 0 explainer's "At t = 3.001 s" against a run that notices the return at 2.995 s.

### 6. Failing tests known: 0 files (night night_20261025_135246)

### 7. Scene language coverage: whole 17, partly 5, does not compile 0, writer fails 0 (of 22 presets)

## Tier 1, vector kinematics

### 1. Bare math calls: 0 inside a proven bound, 0 plain floats
#### Inside a proven bound (0)
#### A plain float (0)

### 2. Docstrings past six lines: 16
- `physics/kinematics/curvilinear.py:1` <module>, 17 lines
- `physics/kinematics/curvilinear.py:94` circle, 7 lines
- `physics/kinematics/curvilinear.py:160` cycloid, 8 lines
- `physics/kinematics/curvilinear.py:220` Intrinsic, 7 lines
- `physics/kinematics/curvilinear.py:268` _meet, 8 lines
- `physics/kinematics/curvilinear.py:287` polar_split, 8 lines
- `physics/kinematics/curvilinear.py:325` sampled_velocity, 7 lines
- `physics/kinematics/galilean.py:1` <module>, 27 lines
- `physics/kinematics/galilean.py:33` galilean_model_error, 7 lines
- `physics/kinematics/helix.py:1` <module>, 17 lines
- `physics/kinematics/polygon.py:1` <module>, 11 lines
- `physics/kinematics/vector_closed_form.py:1` <module>, 10 lines
- `physics/kinematics/vector_particle.py:30` Particle, 9 lines
- `simulation/presets/tier1_curvilinear.py:1` <module>, 8 lines
- `simulation/presets/tier1_folio.py:1` <module>, 21 lines
- `simulation/presets/tier1_thought.py:1` <module>, 12 lines

### 3. Presets: 38 in the tier
#### Explainers missing a template section (0)
#### No moment line (0)
#### A literal 9.8 or 9.81 (1)
- `BALL_FROM_A_MOVING_CART`
#### Not linked from the lesson (0)

### 4. Lesson passages with no figure (heuristic): 36
- `tier1.md:15`: $$ a + b = (a_x + b_x, a_y + b_y), s a = (s a_x, s a_y). $$ {#eq:vector-sum}
- `tier1.md:19`: $$ |a| = \sqrt{a_x^2 + a_y^2}. $$ {#eq:length}
- `tier1.md:33`: $$ \Delta{}t = 1 \mathrm{s}, (14.142, 8.752) m/\mathrm{s} $$
- `tier1.md:52`: $$ v(t) = v_0 + a t, x(t) = x_0 + v_0t + \frac{1}{2}at^2. $$ {#eq:motion}
- `tier1.md:60`: $$ v_0 = (v \cos \theta, v \sin \theta), $$ {#eq:launch}
- `tier1.md:64`: $$ x(t) = v \cos \theta t, y(t) = v \sin \theta t - \frac{1}{2}gt^2. $$ {#eq:projectile}
- `tier1.md:68`: $$ T = 2v \sin \theta / g. $$ {#eq:flight}
- `tier1.md:72`: $$ v \cos \theta T = 2v^2 \sin \theta \cos \theta / g, $$
- `tier1.md:78`: $$ R = v^2 \sin 2\theta / g. $$ {#eq:range}
- `tier1.md:82`: $$ H = v^2 \sin^2\theta / (2\mathrm{g}). $$ {#eq:height}
- `tier1.md:128`: Galileo's *Dialogue* (1632) shuts the reader below decks in a large ship, with flies, butterflies, a bowl of fish and a bottle dripping into a vessel beneath it
- `tier1.md:134`: $$ x' = x - u t, t' = t $$ {#eq:galilean}
- `tier1.md:138`: $$ v' = v - u, a' = a. $$ {#eq:galilean-rates}
- `tier1.md:207`: $$ v(t) = \lim_{h\to 0} (r(t + h) - r(t)) / h = \mathrm{d}r/\mathrm{d}t, $$ {#eq:velocity-limit}
- `tier1.md:211`: $$ d\hat{e}_r/\mathrm{d}t = \dot{\theta} \hat{e}_\theta, d\hat{e}_\theta /\mathrm{d}t = -\dot{\theta} \hat{e}_r, $$ {#eq:turning-basis}
- `tier1.md:219`: $$ T = (1/v) v, v = |v|, $$ {#eq:tangent}
- `tier1.md:225`: $$ \mathrm{d}s)(\mathrm{d}s/\mathrm{d}t) = \kappa v N = (v/\rho) N, $$ {#eq:frenet}
- `tier1.md:229`: $$ a = (\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N. $$ {#eq:intrinsic}
- `tier1.md:235`: $$ \mathrm{d}v/\mathrm{d}t = a \cdot T, v^2/\rho = |v \times a| / v, \kappa = |v \times a| / v^3, N = (1/(v^2/\rho)) (a - (\mathrm{d}v/\mathrm{d}t) T). $$ {#eq:
- `tier1.md:239`: $$ v \times a = v T \times ((\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N) = (v^3/\rho) T \times N, $$
- `tier1.md:249`: $$ a = (v^2/R) N = \omega^2R N. $$ {#eq:centripetal}
- `tier1.md:253`: $$ \mathrm{d}v/\mathrm{d}t = 0 \pm 3.4e-15 \mathrm{m}/\mathrm{s}^2, v^2/\rho = 18 \pm 3.4e-14 \mathrm{m}/\mathrm{s}^2, \rho = 2 \pm 8.7e-15 \mathrm{m}. $$
- `tier1.md:265`: $$ |v \times a|/v = g v_x/v = g \cos \theta: $$
- `tier1.md:269`: $$ \mathrm{d}v/\mathrm{d}t = -g \sin \theta, v^2/\rho = g \cos \theta, \rho = v^2/(g \cos \theta). $$ {#eq:projectile-split}
- `tier1.md:285`: v = ṙ $\hat{e}_r + r \dot{\theta} \hat{e}_\theta, a = (\ddot{r} - r \dot{\theta}^2) \hat{e}_r + (r \ddot{\theta} + 2$ ṙ $\dot{\theta}) \hat{e}_\theta$. {#eq:pol
- `tier1.md:293`: $$ v \approx (r(t + h) - r(t - h)) / 2h, |\mathrm{error}| \le M_3 h^2/6, a \approx (r(t + h) - 2 r(t) + r(t - h)) / h^2, |\mathrm{error}| \le M_4 h^2/12, $$ {#e
- `tier1.md:313`: $$ \rho = (1 + y'^2)^{3/2} / |y''|, $$ {#eq:huygens-rho}
- `tier1.md:367`: $$ r(t) = (R \cos \omega{}t, R \sin \omega{}t, c t), $$
- `tier1.md:373`: $$ v = (-R\omega \sin \omega{}t, R\omega \cos \omega{}t, c), a = (-R\omega^2 \cos \omega{}t, -R\omega^2 \sin \omega{}t, 0) $$
- `tier1.md:379`: $$ j = (R\omega^3 \sin \omega{}t, -R\omega^3 \cos \omega{}t, 0). $$
- `tier1.md:399`: $\sin x = \Sigma_{k=0}^{\infty } (-1)^k x^{2k+1}/(2k+1)$!, $\cos x = \Sigma_{k=0}^{\infty } (-1)^k x^{2k}/(2k)$!. {#eq:series}
- `tier1.md:403`: $|R_n(x)| \le |x|^{n+1}/(n+1)$!. {#eq:remainder}
- `tier1.md:438`: $$ y_n = v_y t_n - \frac{1}{2} g t_n (t_n - \mathrm{d}t). $$ {#eq:euler-y}
- `tier1.md:470`: v_{ba} $= v_b - v_a$, {#eq:relative}
- `tier1.md:686`: | Concept | Formal role | Code (layer) | |---|---|---| | A vector | one quantity per axis, of one dimension; adds and scales (A1.1) | `tier1_vectors.vector.Vect
- `tier1.md:749`: The work-energy theorem holds for one norm only. With m dv/dt = F, d(½ m v · v)/dt = m v · dv/dt = F · v, the power, so ½ m v · v changes by the work done. For 

### 5. Rigour backlog items naming the tier: 3
- Tier 1's sine of an interval: over [1.0135, 1.7948] it returns a range reaching 1.454, sound but loose. Clamp to [−1,
  1] and use the function's monotone pieces (found in the review of 17d.2).
- `tests/test_tier11d_bench_presets.py::test_a_charge_at_eight_tenths_c_in_n_2_leaves_a_cone_and_at_four_tenths_none` fails on main (found in Tier 1 P12's run).
- tests/test_tier1_families.py fails on main: docs/notes/tier_notes/tier1.md names CANNON_RANGE_TABLE, and no such preset exists. Build the preset the notes describe, or correct the notes to the preset that shows it (the review of P12, 2026-1

### 6. Failing tests known: 0 files (night night_20261025_135246)

### 7. Scene language coverage: whole 23, partly 15, does not compile 0, writer fails 0 (of 38 presets)
