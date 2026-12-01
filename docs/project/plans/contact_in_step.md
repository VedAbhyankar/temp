# A contact decided inside the step (Tier 4 re-opened, A4.4, A4.9, A5.47)

## The defect

A body that falls onto a sphere under the sphere's pull is refused before its contact is decided. In
Newton's cannon (Earth of radius 6371 km, a shot of 0.1 m fired level at 3 km/s from 100 km up, step 0.5 s,
velocity Verlet, `set_collisions("stick")`) the shot reaches the surface at about t = 156 s, moving about 640 m
a step. The World's step puts the shot's end place inside the Earth's radius, Verlet's second kick reads the
pull there, and A5.47 refuses the run (`Gravitation._outside`): 0 collisions. The contact code (`_collide`,
`_contact_plan`, `_restepped`) runs after the step, so it is not reached.

## The design

1. The trial step. `Scene.step` takes the World's step as now. Where A5.47 refuses it for a pair the
   scene collides (both bodies with a mass and a radius, collisions "elastic" or "stick"), the refusal is the
   sign of a contact within the step. The World is restored to its state at the step's start and the step is
   taken again as a contact step. Where collisions are off, or the pair does not collide, the refusal stands.
2. The contact step. Each World body moves from its start (x₀, v₀) under an acceleration held as a range
   over the step, `a ∈ [-B, B]` on each axis, with
   `B_i = Σ_j G m_j / s_ij²`. For the colliding pair `s_ij` is the sum of the radii: before the contact the
   centres are no nearer. For every other pair `s_ij = |d₀|/2`, and the step is refused unless
   `|d₀| - |v_i - v_j| T - ½ (B_i + B_j) T² ≥ |d₀|/2` with T = 2 dt, which proves the bound by continuity: the
   separation cannot reach `|d₀|/2` within two steps, as far as a covering contact reaches. Since a(s) lies in the convex box for every s before the contact,
   `x(t) ∈ x₀ + v₀ t + ½ t² [-B, B]` and `v(t) ∈ v₀ + t [-B, B]` exactly, with no truncation term. The pull is
   never read inside a radius: only its bound at the contact distance is.
3. The moment. The step's end state is that enclosure at t = dt. `_contact_plan` decides the contact on it
   as for any body: the end lies inside, so the pair surely touches, and the moment's range τ before the end
   is bracketed by `_closing_time` with the held pull's bound. Where the ranges leave the contact open, the
   existing halving re-steps the pair at dt/2^k from `_step_starts`, its cap derived by `_halving_cap` from the
   same held acceleration.
4. The place. Each body's place at the moment of contact is `x₀ + v₀ s + ½ s² [-B, B]` over
   `s ∈ dt - τ`, logged in `Collision.places` with its range.
5. A stuck pair rests. After a "stick", the pair moves as one body (A4.9). The mutual pull and the
   surface's push cancel on each body, so the field omits the pair's mutual pull and its A5.47 check
   (`Gravitation.by_stuck_pairs`), and each member takes the pair's mass-weighted acceleration from every other
   force: the joint carries the difference. `_collide` passes a stuck pair by. The shot rests on the surface
   under the pull and is not refused at the next step.
6. The place after a World step. The World's step keeps no start (x₀, v₀): a contact decided after it
   (the cannon's 6 km/s shot, decided "covering" in the film's four-shot run, its moment 224.53 to
   225.56 s) logged no place. Each body's place is then taken back from the step's end (x, v) over the
   moment's range τ, `x - v τ + ½ τ² a`, exact while the acceleration over the window lies in `a`'s
   range: the acceleration `_contact_plan` brackets the moment by, so the place has the moment's own
   standing. τ may lie below zero (a covering contact ahead); τ² is taken as the range's product, which
   holds it. A contact step's place is taken from the start as before (the 3 km/s landing bit for bit).
7. A joined World seeds no start. A stuck pair rests, and the World is made afresh with the joint. Its
   sensitivity seeded every start range wider than 2^-40 of its value (A5.23): in the film's run, 20
   places and velocities, plus G, 21 inputs, and each kick took one curvature (a nested-dual
   evaluation of the law) per pair of inputs, 231 a step against 2 for a free step: 15.5 s a step
   against 1.1 s under cProfile, measured at t = 158 s (the cost the scout saw, 2.4 s against 0.25 s a
   step). No step was retaken, nor the bound B recomputed, nor A5.47 caught again: the resting pair's
   mutual pull is not read (item 5). A joined World now holds its start's ranges in the sensitivity's
   enclosure, unseeded (`Sensitivity(starts, seed=False)`): the shears carry that box with the slopes
   over its whole extent (A5.24), proven as the seeded columns are, its second order not split from the
   remainder, so a range may come out wider. Each kick then takes the curvatures of the law's own
   inputs alone, as a free step does. A World with no joined pair seeds as before.

## The reason

The defect is the order of two checks: A5.47 is decided at the step's end, the contact after it. Deciding the
contact first, from a state the pull never reaches inside, keeps A5.47 whole (it still refuses wherever no
contact can stop the body) and reuses Tier 4's contact plan unchanged. The held box is the simplest proven
enclosure: it needs no derivative of the pull and no chord's sagitta, and its width, ½ B dt² (1.2 m on the
cannon's shot), is of the order of the World's own range there (about 2 m). A narrower box, the start's pull
widened by the tidal bound `2 G M L / ρ³`, is left until a run needs it.

## Excluded

A body inside a sphere's radius with collisions off stays refused (A5.47). A pair that collides "elastic"
bounces as before and is not joined. Rolling, friction and the spin a glancing stick would give are not
modelled: Tier 4's stick sets one common velocity. A stuck pair never parts.
