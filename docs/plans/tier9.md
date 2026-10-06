# Plan: Tier 9, oscillation and waves

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier9_oscillation/`.

## In one paragraph

A joint holds a block rigidly; a spring lets it bounce. Tier 9 adds the spring as a force of the environment, Hooke's
law earned as the first term of any smooth potential near its minimum, then damping, a driving force and
resonance, coupled oscillators and their normal modes, a chain of masses carrying a wave, and the first field with a
state of its own: a string on a grid, stepped on the scene's clock beside the bodies. For linear systems the
integrator's error is proven, since the exact motion keeps the energy norm; at a Courant number of exactly 1 the
string's scheme is exact on its nodes.

## The trigger

`tests/test_tier8_hung_from_a_spring.py::test_a_block_pulled_down_and_released_bounces_with_a_period_of_0_628_s`,
written in Tier 8's vocabulary (`scene.add_distance_joint`): a 1 kg block hung by a joint where a 100 N/m spring would
hang, pulled down 5 cm and released. The test asserts that its height changes by more than 4 cm within 0.32 s, half
the spring's period 2π√(m/k) = 0.62832 s. The joint holds it still, and Tier 8 forbids soft constraints.

## The physics, and why each law must be so

**Why Hooke's law is everywhere.** Any smooth potential U(x) near a minimum x₀ has U′(x₀) = 0, so its Taylor series
starts U(x₀) + ½ U″(x₀)(x − x₀)² + …: near its minimum every potential is a parabola, and every force is
−U″(x₀)(x − x₀). A pendulum, a molecule's bond, a ruler twanged on a desk and a bridge all oscillate for this reason
alone, with k = U″(x₀). Hooke's law is the first term of a series, true where the next term is small (section on
limits).

**Why the period does not depend on the amplitude, and when it does.** Under F = −kx, doubling the amplitude doubles
the force at every point, so the motion is the same motion scaled: x(t) = A cos(ωt + φ) with ω = √(k/m) for every A.
That scaling holds for the parabola alone. Under F = −k x³ the force at twice the distance is eight times larger and
the period halves when the amplitude doubles (ANHARMONIC_CLOCK). Galileo's chandelier kept time because its swing was
small.

**Damping.** A force against the velocity, −b v, takes energy at the rate b v². The motion m ẍ + b ẋ + k x = 0 has
the characteristic roots −γ ± √(γ² − ω₀²), γ = b/2m: two complex roots (the swing decays inside the envelope e^(−γt)),
one double root (critical: the quickest return with no overshoot), two real roots (a slow creep back).

**Resonance.** A drive F₀ cos Ωt in step with the motion pushes the swing at the right moment every cycle: at Ω = ω₀
with no damping the amplitude grows as F₀ t/(2 m ω₀) and nothing stops it. Off resonance the drive alternately adds
and takes energy, and the motion beats.

**Normal modes, from symmetry.** Two equal pendulums joined by a spring are unchanged when the two are swapped. Under
that swap a motion is either symmetric (both swing together, the spring never stretched: ω₁ = √(g/L)) or
antisymmetric (they swing opposite, the spring adds 2k/m: ω₂ = √(g/L + 2k/m)). Every motion is a sum of the two; when
one pendulum starts alone the sum beats, and the swing passes back and forth at the difference frequency.

**Waves, from Newton's second law.** In a chain of masses m joined by springs k at spacing a, each mass obeys
m ẍ_j = k(x_(j+1) − 2x_j + x_(j−1)). As a → 0 with k a and m/a held, the right side becomes k a² ∂²x/∂s², and the
chain obeys the wave equation ∂²x/∂t² = v² ∂²x/∂s² with v = a√(k/m). Why that speed: the only speed made from a
spring constant per length (newtons) and a mass per length (kg/m) is their ratio's root.

**Why a pulse reflects upright from a free end and inverted from a fixed end.** At a fixed end the displacement is
always zero; the wave equation's solution that keeps it zero is the incoming pulse plus an inverted image arriving
from beyond the end. At a free end the slope is always zero; the image is upright. Energy has nowhere else to go, so
the whole pulse comes back.

**Why discreteness slows short waves.** The chain's modes satisfy ω = 2√(k/m) sin(qa/2): long waves travel at
a√(k/m), short ones slower, and no wave oscillates faster than 2√(k/m). A crystal has a highest frequency for this
reason.

**What breaks without it.** A cubic spring: clocks that run fast when wound hard. No damping at resonance: the
amplitude grows until something breaks (WINE_GLASS_BREAKS). A spring stiffer along x than y: its pull no longer
points at the anchor, angular momentum is lost (ANISOTROPIC_SPRING, the thread's rotation row).

## The mathematics

- **exp and log with proven ranges** (`functions.py`): exp by range reduction x = n ln 2 + r, |r| ≤ ½ ln 2, its
  Taylor series summed until the next term is below 10⁻²⁰, the remainder bounded by the next term over (1 − |r|),
  ln 2's range carried n times; log by atanh's series in (x − 1)/(x + 1). Needed for e^(−γt).
- **Closed forms** (`closed_form.py`): the harmonic, damped (three regimes) and driven oscillator, including the
  growth at exact resonance, t sin ω₀t; the steady-state amplitude F₀/(m √((ω₀² − Ω²)² + (2γΩ)²)).
- **Normal modes of a chain with fixed ends**: ω_n = 2√(k/m) sin(nπ/(2(N + 1))), shapes sin(n j π/(N + 1)): the
  chain's calculator, exact, its ranges from Tier 1's sines.
- **Mode amplitudes** of any state, by projection on the shapes (`chain.mode_amplitudes`).
- **The string**: d'Alembert's solution f(s − vt) + g(s + vt); the leapfrog scheme u_j^(n+1) = 2u_j^n − u_j^(n−1)
  + r²(u_(j+1)^n − 2u_j^n + u_(j−1)^n), r = v dt/ds, the Courant number. At r = 1 it reads
  u_j^(n+1) = u_(j+1)^n + u_(j−1)^n − u_j^(n−1), which every f(s − vt) + g(s + vt) sampled at the nodes satisfies
  exactly: one step moves each sampled wave one node. Below 1, each Fourier mode e^(i(ks − ωt)) obeys
  sin(ω dt/2) = r sin(k ds/2): the scheme's exact phase error, mode by mode.
- **The proven bound for a linear system** (`linear_bound.py`). Write a state as y = (x, v) and its energy norm
  ‖y‖_E = √(vᵀ M v + xᵀ K x). The exact motion keeps ‖·‖_E. Let Φ be one step of the integrator and φ the exact motion
  over dt. The global error obeys e_(n+1) = φ(e_n) + (Φ − φ)(y_n), so ‖e_(n+1)‖_E ≤ ‖e_n‖_E + ‖(Φ − φ) y_n‖_E. For
  velocity Verlet the entries of Φ − φ are series in ω dt with alternating, shrinking terms; for ω dt ≤ 1,
  ‖(Φ − φ) y‖_E ≤ (ω dt)³/6 ‖y‖_E, at the system's highest ω, which Gershgorin's theorem bounds by
  ω_max² ≤ max_i Σ_j |K_ij|/m_i (4k/m for the chain). y_n is the run's own state, with its range: the bound is computed
  from the run, step by step, and proven. With damping the exact motion shrinks ‖·‖_E, and the same sum still bounds
  the error.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| A mass on a spring; a chain; damped or driven linear systems | velocity Verlet (Tier 5) | proven: the sum of local bounds above, in the energy norm, turned into ranges on x and v |
| Stability | ω_max dt < 2 for Verlet | refused otherwise, the refusal naming A9.7 |
| Nonlinear springs (cubic, the elastic pendulum) | velocity Verlet | estimated by the half-step shadow, Richardson's 4/3 (A5.6) |
| The string at r = 1 | leapfrog | exact on the nodes; ranges from rounding alone |
| The string at r < 1 | leapfrog | estimated by a run at half ds and half dt; beside it, the dispersion relation's exact phase error for the pulse's dominant wavenumber |
| The string's small slopes | — | the largest |∂u/∂s| read each step; the linear wave equation is flagged outside its domain above 0.1 (A9.11) |

## Engine additions

`engine/tier9_oscillation/`:

- `functions.py`: `exp`, `log`.
- `spring.py`: `Spring(first, second, stiffness, rest_length, anchors, cubic=0)` (the cubic term for the "what if"
  and for Tier 12's chain), `force_on(first)`, `energy()`; `SpringField(Field)`, Tier 5's environment field whose
  members are pairs, in either formulation (the force as Hooke's law, or as −∇ of ½ k (ℓ − ℓ₀)²); `Dashpot(first,
  second, damping)`; `drag(body, b)`.
- `driving.py`: `DrivingForce(amplitude, angular_frequency, phase)`, a force that depends on time.
- `closed_form.py`: `harmonic`, `damped`, `driven_steady`, `resonant_growth`.
- `chain.py`: `Chain(count, mass, stiffness, spacing, ends)`, `normal_modes()`, `mode_amplitudes(state)`,
  `chain_state(t)` (the calculator).
- `string.py`: `String(cells, length, speed, ends)`, the first field with a state: displacements on the nodes as a list
  of floats with one rounding radius for the whole string; `step(dt)`, `courant(dt)`, `dispersion(k, dt)`,
  `pluck(at, width, height)`, `energy()`.
- `linear_bound.py`: `energy_norm`, `verlet_local_bound(omega_max, dt, state)`, `highest_frequency(stiffness, masses)`.
- `assumptions.py`.

**Excluded:** membranes and grids in two axes (11c's Yee grid is the next grid, forced there); absorbing ends for the
string (fixed, free and periodic are enough for Tier 9's scenarios); torsion springs; nonlinear wave equations beyond
the cubic spring; electromagnetic waves (11c).

## Re-openings this tier forces

| Earlier tier | What | Why | Commit |
|---|---|---|---|
| 1 | `reduced(angle)` moves from `tier6_rotation/body.py` to `tier1_vectors/angles.py`; Tier 6 imports it from there | an oscillator's phase ωt passes Tier 1's ±8 rad limit in under a second at ω = 10 rad/s; reduction by whole turns is Tier 1's mathematics | `tier1: angles reduced by whole turns before their series` |
| 5 | `integrators.Law.accelerations` may take the velocities; `World` passes them; A5.5 and A5.6 reworded | drag and dashpots depend on velocity | `tier5: a law of motion may depend on the bodies' velocities` |

## Older models kept as limits

- **Hooke's law** as the small-amplitude limit of a smooth potential: |U(x) − ½ U″(x₀)(x − x₀)²| ≤ max|U‴| |x − x₀|³/6
  over the visited range. For the cubic spring the harmonic calculator's place is widened by this; in ANHARMONIC_CLOCK
  the harmonic calculator fails at 10 cm and passes at 1 mm.
- **The rigid joint** (Tier 8) as the limit k → ∞ of a spring: the static stretch m g/k, 0.98 mm for 1 kg on
  10⁴ N/m, bounds the joint's length error; RIGID_ROD_FROM_A_SPRING runs a spring pendulum beside Tier 8's joint
  pendulum, agreeing within the bound at 10⁴ N/m and failing at 100 N/m (9.8 cm).
- **The point contact** (Tiers 4 and 7) as the limit of a stiff contact spring: the contact lasts τ = π√(m*/k), during
  which the body moves at most |v| τ and other forces change its velocity by at most |a| τ. SOFT_FLOOR: a 1 kg ball on a
  floor of 1000 N/m stays in contact 0.0993 s, and the impulse model's bounce time misses by that much; a floor of
  10⁷ N/m, 1 ms, is within the run's range.
- **The continuum wave speed** as the long-wave limit of the chain: the group speed is a√(k/m) cos(qa/2), so the
  relative error is at most (qa)²/8; DISPERSION_RACE shows it fail for a pulse two masses wide.

## Assumptions to register

Engine:

- **A9.1** Hooke's law: a spring pulls its two ends along the line between them with k(ℓ − ℓ₀), equal and opposite.
- **A9.2** A spring has no mass and stores ½ k (ℓ − ℓ₀)² (plus ¼ c (ℓ − ℓ₀)⁴ with a cubic term).
- **A9.3** Damping is linear: a dashpot's force is −b times the relative velocity along its line; drag is −b v.
- **A9.4** A driving force F₀ cos(Ωt + φ) depends on time, so energy is not promised while it acts.
- **A9.5** exp and log carry proven ranges.
- **A9.6** A linear system's truncation is proven: the exact motion keeps the energy norm, so the global error is at
  most the sum of each step's local bound.
- **A9.7** Verlet is stable for ω_max dt < 2, ω_max bounded by Gershgorin's theorem; a larger step is refused.
- **A9.8** The string is a field with a state of its own, displacements on N + 1 nodes, stepped by leapfrog on the
  scene's clock.
- **A9.9** The Courant number r = v dt/ds is surely at most 1; at exactly 1 the scheme is exact on the nodes.
- **A9.10** A string's ends are fixed (u = 0), free (∂u/∂s = 0, by a mirrored node) or joined (periodic).
- **A9.11** Small slopes: the string's tension is constant; outside |∂u/∂s| ≤ 0.1 the linear wave equation is flagged.

Simulation:

- **A9.12** Springs, dashpots and drives are named and change at any moment, each change a new stretch.
- **A9.13** A spring between two bodies is internal: it promises momentum and angular momentum, and energy unless a
  dashpot or a drive acts; a spring to a fixed point promises energy alone.
- **A9.14** A string's energy, ½ Σ μ ds u̇² + ½ Σ T (Δu)²/ds, is read and checked each step.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `add_spring(name, first_id, second_id, stiffness, rest_length=None, anchor_first=None, anchor_second=None, cubic=0)` | Spring tool: click two bodies, or a body and empty space; the stiffness and rest length in the Springs panel |
| `add_dashpot(name, first_id, second_id, damping)`, `set_drag(object_id, damping)` | Springs panel; Inspector, Drag |
| `set_driving_force(object_id, name, amplitude, angular_frequency, phase=0)` | Inspector, Forces: a "Driving" kind beside the constant ones |
| `add_chain(name, count, start, end, mass, stiffness, ends)` | Objects panel: "Add a chain", with its count, length, masses, stiffness and ends |
| `add_string(name, length, cells, wave_speed, ends, courant=1)`, `pluck(name, at, width, height)`, `set_string_ends(name, left, right)` | Objects panel: "Add a string"; Pluck tool: drag the string into a shape; the ends in its group |
| `resonance_curve(object_id, frequencies)` (copies run as `compare_step_sizes` runs them) | Graphs: a Resonance tab |

Views: springs drawn as coils whose turns spread with the stretch; the string as a curve with its nodes; the chain
coloured by each mass's displacement; a bar chart of the energy in each normal mode; the phase plane (x against v),
where a harmonic motion is an ellipse and a damped one a spiral, the view Tier 10 builds on; the energy graph with the
spring's energy beside the kinetic.

## Presets

### The spec's acceptance scenarios

| Key | Scene | What it shows |
|---|---|---|
| SPRING_AND_MASS | 1 kg on 100 N/m, pulled 0.1 m | x(t) = 0.1 cos 10t m, period 0.62832 s, validated every step against the calculator under symplectic Euler and Verlet |
| DAMPED_THREE_WAYS | three copies with b = 4, 20, 50 kg/s | under-damped (γ = 2/s, ω_d = 9.79796 rad/s, inside e^(−2t)), critical, over-damped (roots −2.0871/s and −47.913/s) |
| RESONANCE | 1 N at Ω = 10 rad/s on the undamped spring, beside Ω = 8 rad/s | the first grows by 0.05 m each second; the second beats within 2F₀/(m|ω₀² − Ω²|) = 0.0556 m |
| CHAIN_WAVE_SPEED | chains of 10, 25, 50 and 100 masses over 5 m, k a = 25 N and m/a = 1 kg/m | a Gaussian pulse's speed, measured by watches at two masses, approaches 5 m/s as the masses multiply, each within (qa)²/8 |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| PULSE_REFLECTS | a chain of 100 masses fixed at the left end and free at the right: a pulse comes back upright from the free end and inverted from the fixed end, the images of the lesson made visible |
| PENDULUM_WAVE | fifteen pendulums of 0.3443 m down to 0.2120 m, swinging 51 to 65 times in 60 s: travelling waves, standing patterns, chaos to the eye, and at 60 s every bob in a line again. A second run with the small-angle lengths at 15° fails to realign; a third with lengths from the exact period (Tier 8's AGM) realigns |
| ELASTIC_PENDULUM_SWAP | a 1 kg bob on a spring of 39.28 N/m and rest length 0.75 m, so the spring's frequency is twice the swing's: it starts bouncing and turns to swinging, then back, energy passing between two motions with no outside help |
| COUPLED_PENDULUM_BEATS | two 1 m pendulums joined by a 0.5 N/m spring: one starts alone, and its whole swing passes to the other in 20.2 s and comes back at 40.4 s |
| PLUCKED_AT_A_FIFTH | a string plucked at a fifth of its length: the mode bars show the 5th and 10th harmonics silent (Thomas Young, 1800) |
| WINE_GLASS_BREAKS | a spring with a breaking stretch of 5 cm, driven at resonance by 1 N: a watch on its stretch predicts the break at t = 2 m ω₀ x/F₀ = 1.0 s, and it breaks |
| ANHARMONIC_CLOCK | a "what if": Hooke's law made cubic, F = −c x³. Two clocks wound to 1 cm and 2 cm: the second runs twice as fast |
| DISPERSION_RACE | the same sharp pulse on a 20-mass chain and on a Courant-1 string: on the string it keeps its shape exactly; on the chain it spreads into a ringing tail, the short waves lagging |
| ANISOTROPIC_SPRING | a mass on springs of 100 N/m along x and 64 N/m along y draws a Lissajous figure; the Laws table shows angular momentum changing, with the symmetry that is broken named |
| RIGID_ROD_FROM_A_SPRING | the joint as the stiff limit (above) |
| SOFT_FLOOR | the contact impulse as the stiff limit (above) |
| HUYGENS_CLOCKS (stretch) | two pendulums hung from one cart free to slide fall into opposite step, as Huygens saw in 1665 |

## The lesson

- **The story.** Tier 8's block hangs still on its joint. Where does the bounce come from, and why does every
  bounce in the world look the same?
- **Why it must be so.** Every minimum is a parabola. Scaling makes the period independent of the amplitude for
  that parabola alone. Damping's three regimes are the three cases of a quadratic's roots. Symmetry picks the normal
  modes. The wave equation is Newton's second law for a chain in the limit; its speed is the only speed its two
  constants make; the reflections are images.
- **What if.** A cubic spring; resonance with no damping; a stiffer spring along one axis; a chain too coarse for its
  pulse.
- **The numbers.** 0.62832 s; the envelope e^(−2t); 0.05 m a second at resonance; 5 m/s on the chain; 20.2 s for the
  swing to pass between the pendulums.
- **Guide page.** `docs/guide/pages/tier9_waves.html`, "From a chain of masses to the wave equation, and the step that
  makes the scheme exact": the chain's dispersion curve beside the string's, the proof that r = 1 is exact, the
  images at the two ends, and the energy-norm argument for the proven bound.
- **Literature.** MIT 8.01 Fall 1999 (Lewin), Lecture 10 (Hooke's law, springs, pendulums, simple harmonic motion).
  MIT 8.03 Fall 2004 (Lewin), Lectures 1 (periodic oscillations), 2 (beats, damped free oscillations, Q), 3 and 4
  (driven oscillations, resonance), 5 to 7 (coupled oscillators, the wave equation), 11 (Fourier analysis), 12
  (dispersion). MIT 18.03 Spring 2010 (Mattuck), Lectures 9 and 10 (second-order linear equations, damped
  oscillations) and 14 (resonance). MIT 18.085 Fall 2008 (Strang), Lectures 8 (springs and masses) and 9
  (oscillation). MIT 18.303 Fall 2006 notes (the wave equation, finite differences). D. Shiffman, *The Nature of Code*,
  ch. 3. R. Courant, K. Friedrichs and H. Lewy, Math. Ann. 100, 32 (1928). T. Young, Phil. Trans. 90, 106 (1800).
  E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, ch. I (the harmonic oscillator under
  Störmer–Verlet).

## Commits, in order

1. The trigger exists (Tier 8's last commit).
2. `tier1: angles reduced by whole turns before their series` (re-opening).
3. `tier9: a spring, Hooke's law, as a field of the environment` — the trigger test passes with a spring in place of
   the joint; SHM against the closed form.
4. `tier9: exp and log with proven ranges`.
5. `tier9: the oscillator's closed forms, and a proven bound for linear systems`.
6. `tier5: a law of motion may depend on the bodies' velocities` (re-opening).
7. `tier9: damping and driving` — the three regimes; resonance.
8. `tier9: a chain of masses and its normal modes`.
9. `tier9: the string, a field with a state of its own` — the Courant-1 exactness test.
10. `tier9: the engine's assumptions A9.1 to A9.11`.
11. `tier9: springs, dashpots, drives, chains and strings in the Scene`, A9.12 to A9.14, readings.
12. `tier9: the sandbox's spring tool, strings, mode bars and the phase plane`.
13. `tier9: the spec's presets`; then the wacky presets, two or three a commit, each with its explainer.
14. `tier9: the notes`, `tier9: the walkthrough`, `tier9: a guide to the chain, the string and the exact step`.
15. `tier9: a double pendulum's joints leak` — Tier 10's trigger, a strict xfail.

## Risks, and questions for the owner

- **The proven linear bound's constant.** The (ω dt)³/6 constant must be derived term by term for each integrator the
  scene offers and checked against the closed form in a test; symplectic Euler's is first order, ½ (ω dt)². Question
  1: offer the proven bound for symplectic Euler and Verlet alone, forward Euler keeping its own?
- **The string's float storage.** One rounding radius for the whole string, grown each step by the scheme's bound,
  keeps it fast (the engine's arithmetic in plain floats is about 50 times faster than Quantities per cell). Question
  2: accept, as for 11c's grid (decision D11)?
- **Huygens's clocks** depend on friction at the cart and are sensitive. Question 3: keep it as a stretch.

## The trigger to leave

`tests/test_tier9_double_pendulum.py::test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode`.
Two 1 kg disc bobs on distance joints of 1 m (pivot to the first, the first to the second), in the Earth's pull,
released in the slow normal mode, θ₁ = 2°, θ₂ = √2 × 2°. The test asserts: energy kept within 10⁻⁹ of its start over
20 s; each joint's length within 10⁻⁹ m; the first bob's angular frequency, from its crossings, agreeing with
√((2 − √2) g/L) = 2.39845 rad/s. The joint solver's residual and its position correction exceed the first two by
orders of magnitude; the measured numbers are logged in Tier 9's notes. Deriving the double pendulum's equations by
hand, joint by joint, is the error-prone route the spec names; a triple pendulum does not scale (spec, Tier 9).
