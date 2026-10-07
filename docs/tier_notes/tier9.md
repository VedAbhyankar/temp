# Tier 9: the spring, the swing, and a push that takes time

Tier 8's joint holds a block rigidly, and every body from Tier 6 on passes a push from one end to the other within the step the push is applied. A real block bounces on a spring, and a real slinky let go at its top keeps its bottom still for about 0.3 s, until the news of the release arrives (R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051, 2012). Tier 9 adds the spring as a force between bodies, Hooke's law, the first term of any smooth potential near its minimum; damping by a force against the velocity; a driving force and resonance; and a chain of masses on springs, which carries a push at a finite speed, the speed of sound of the continuum it approaches. With the chain the engine can say what a rigid body is: the limit of an elastic body whose speed of sound is infinite.

This lesson is the tier's first: each preset below with the law it shows and the numbers its run gives. The derivations, the register of measured data and the error the integrator leaves are set out in `docs/plans/tier9.md`, sections "The physics, and why each law must be so", "The mathematics" and "Numerical methods and their declared error".

## Scope

**In.** A spring between two bodies or a body and an anchor, F = −k x along the line between them; a dashpot, F = −c v; a driving force F₀ cos Ωt; a chain of masses joined by springs; contact by a spring (Hooke's law) or by Hertz's law, F ∝ x^(3/2).

**Trigger to leave.** The trigger is set out in `docs/plans/tier9.md`, section "The trigger, against what was measured".

## The lesson

**The spring.** A 1 kg block hung from a 100 N/m spring in the Earth's pull rests where the spring's pull meets its weight. Pulled 0.1 m below that place and let go, it swings about it as x = −0.1 cos ω t m, with ω = √(k/m) = 10 rad/s and a period 2π/ω = 0.62832 s: the weight moves the centre of the swing and leaves its period as it was. [A block bounces on a spring](preset:SPRING_AND_MASS) runs it beside its closed form.

**Damping.** A dashpot's force −c v takes energy at the rate c v². With m = 1 kg and k = 100 N/m the swing's fate turns on c against 2√(k m) = 20 kg/s. At c = 4 kg/s the block rings down inside the envelope e^(−c t / 2m) = e^(−2t); at c = 20 kg/s, critical damping, it returns as fast as it can with no overshoot; at c = 50 kg/s it creeps back. [Damped three ways](preset:DAMPED_THREE_WAYS) runs the three side by side.

**Resonance.** A force F₀ cos Ωt at the block's own frequency, Ω = ω = 10 rad/s, does work on every swing, in step with the velocity, and the swing grows without bound in the undamped spring, by F₀ / (2 m ω) = 1 / 20 = 0.05 m each second. Off resonance, at Ω = 8 rad/s, the drive and the swing drift in and out of step: the swing beats, within 2 F₀ / (m (ω² − Ω²)) = 2/36 = 0.0556 m, once every 2π / (ω − Ω) = π s. [Driven at its own frequency](preset:RESONANCE) runs both.

**A push takes time.** A chain of masses on springs carries a push from one end to the other at a finite speed. For masses m at spacing a joined by springs of stiffness k, the continuum's speed of sound is v = a √(k / m) = √(k a / μ), with μ = m / a the mass per length. [A pulse along a chain](preset:CHAIN_WAVE_SPEED) builds chains of 10 and 25 masses over 5 m with k a = 25 N and μ = 1 kg/m: the push crosses at nearly 5 m/s, closer to it the finer the chain.

**The falling slinky.** A 0.25 kg slinky of stiffness 1 N/m hung from its top and let go: its centre of mass falls at g from the first instant, while its bottom hangs still, held by the spring above it, until the collapsing top arrives, after 0.2887 s in the continuum. A rigid body's bottom would fall at once. [The falling slinky](preset:FALLING_SLINKY) runs the chain beside the rigid body.

**The rigid body as a limit.** Sound crosses a bar of mild steel at about 5200 m/s. [A steel bar pushed at one end](preset:STEEL_ROD_PUSHED) builds a 1 m, 1 kg bar of 20 masses and pushes one end with 1000 N: its far end waits about 192 μs for the push, then keeps within 24.65 μm of a rigid bar pushed the same way. The rigid body of Tiers 6 to 8 is this bar with its speed of sound made infinite, and its error is the distance sound has not yet covered.

**Contact by a spring.** Tier 7's impulse acts in no time; a real contact is a stiff spring that pushes for a while. In [A Newton's cradle on springs](preset:SPRINGY_NEWTONS_CRADLE) balls that touch pass a push through contact springs: two balls exchange their velocities exactly, but three part at (−0.130, 0.150, 0.980) v under Hooke's law and (−0.071, 0.076, 0.995) v under Hertz's, where Tier 7's instant impulses send the last ball off at v and leave the others still. In [A ball on a soft floor](preset:SOFT_FLOOR) a 1 kg ball dropped 0.5 m onto a floor of 1000 N/m stays in contact for 0.1056 s, 6.3% longer than half a swing on the floor alone, π √(m/k) = 0.0994 s, its weight holding it down; the instant bounce of Tier 7 is the limit of a floor whose stiffness has no bound.

**A string.** A string under tension is the chain's continuum, a field with a state of its own, stepped on a grid beside the bodies. Plucked at a point and let go, its shape is a sum of harmonics sin(n π x / L), each with the weight sin(n π p / L) / n² for a pluck at p. In [A string plucked at a fifth](preset:PLUCKED_AT_A_FIFTH) a 0.65 m string is plucked at p = L/5: its 5th, 10th and 15th harmonics are silent, since sin(n π / 5) = 0 for them. At a Courant number r = c Δt / Δx of exactly 1 the grid's scheme is exact on its nodes, and every node keeps to d'Alembert's solution, two copies of the pluck travelling apart.

**Two bridges.** A span's sideways swing is a mode with a frequency and a damping, and a force in step with the motion adds to the damping or takes from it. On London's Millennium Bridge a walker's step feeds the sway like a damping of −300 N s/m, so the crowd's total pushes against the span's own loss. [The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD) sets a 0.77 Hz mode beside 120 walkers, whose sum leaves the net damping positive and the sway dying, and 200 walkers, whose sum makes it negative and the sway grows; the threshold lies near 161 walkers, beside the about 165 that Strogatz and colleagues report from the bridge's tests, a figure printed without an uncertainty and unverified, read only as summarised (D9.14 in docs/sources/TO_READ.md), while the threshold itself rests on a modal mass and damping chosen here. The Tacoma Narrows bridge's twist has a mode of 0.2 Hz. [Tacoma Narrows twists](preset:TACOMA_TWIST) drives it at the 1 Hz of the vortices the wind shed, which moves it by 1/24 of its static twist, and then feeds it by a wind moment in step with the twist's rate, its angular velocity, a damping below zero: the moment does positive work each cycle, so the twist grows by a fixed factor each period without a drive at its frequency; with damping added the twist dies.

## Literature

- MIT 8.01 Fall 1999 (W. Lewin), Lecture 10: Hooke's law, springs, pendulums, simple harmonic motion.
- MIT 8.03 Fall 2004 (W. Lewin): damped and driven oscillations, resonance, waves on a chain and the speed of sound.
- R. Hooke, "Lectures de Potentia Restitutiva, or of Spring" (London, 1678).
- R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051 (2012).

## Re-openings

Tier 9 is closed. Each change made to it since is logged here.

1. **One result on every interpreter (2026-10-07, with Tier 0's re-opening 11).** Python's builtin `sum()` of floats is compensated on CPython from 3.12 and plain on PyPy 3.11, so a run gave different last bits on the two. Every float sum in this tier now goes through Tier 0's `compensated_sum`: the modal weight and amplitude of `chain.py` (2 calls) and of `simulation/oscillation.py` (1), and the string's energy and sine modes in `string.py` (3). The string also measured each step's rounding with `math.fma`, which PyPy 3.11 lacks, so `PLUCKED_AT_A_FIFTH` could not step there and three of its tests skipped; it now calls Tier 0's `fma`, `math.fma` where it exists and elsewhere a fallback proven correctly rounded for factors between 2⁻⁴⁵⁰ and 2⁴⁵⁰ (the string's Courant number and its Laplacians lie there, or are zero, in every preset), which refuses a factor outside, naming A0.45. The skips are gone, and the tests run on both. On CPython `compensated_sum` is the builtin itself, so no CPython result changed; on PyPy it is CPython 3.13's sum written out, and the two interpreters give the same bits (A0.44).
