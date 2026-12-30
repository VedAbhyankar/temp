# Spacetime dynamics

Put an electron at rest between two plates a metre apart with a million volts across them. The field, 1 MV/m, pushes it with the force e E, and Newton's second law gives it the steady acceleration e E/m. It reaches the speed of light in under two nanoseconds, before it has crossed a quarter of the gap, and leaves the far plate at nearly twice that speed. Every clock and ruler of {{ref:ch:24}} forbids such a body: at that speed its factor γ = 1/√(1 − v²/c²) has no real value, and a signal it carried would reach some frames before it left. The second law, the momentum and the energy of the chapters on momentum and on work and energy were all built on m a = F, and some part of them must change. This chapter follows the history where it forced the change and the logic where the logic found it. It opens on Bertozzi's measurement of 1962, which timed fast electrons and weighed their energy as heat, and then derives, from the one demand that every inertial frame agree on what a collision conserves, the momentum and energy that his electrons obey. Mass then turns out to be the energy of a body at rest, no force can act at once, and Newton's mechanics stands as the limit of the new one with an error that can be bounded at every speed. The chapter ends at a clock in orbit whose rate the new mechanics explains in part.

::: sim
The computed numbers of this chapter are read as the book is built from `tools/book_figures/ch24.py`, on the relativity of Tier 13b (`physics/relativity/special/`), the CODATA 2022 record, the records of `simulation/datasets/relativity.py`, `gravity_speed.py` and `sound.py`, and the runs of the presets named in each block.

{{session}}
>>> from book_figures import ch01, ch24
>>> from book_figures.ch0_marks import number
{{/session}}
:::

::: figure chronology
{{svg:ch24.chronology}}
The chapter's chronology, from Laplace's bound on the speed of gravitation of 1805 to the arrival of a merger's gravitational waves and gamma rays together in 2017.
:::

## Electrons that never pass c {#sec:bertozzi}

In 1962 William Bertozzi{{index:Bertozzi, William}} at MIT measured two things at once about fast electrons: how fast they go, and how much energy they carry.[@bertozzi1964speed, 551] {{chronology:bertozzi1962}} {{experiment:bertozzi1962-electrons}} His apparatus is drawn in {{ref:fig:bertozzi-apparatus}}. A Van de Graaff generator accelerated electrons in bursts through a known potential difference, so that the kinetic energy each electron gained was the charge e times the voltage: 0.5, 1.0 and 1.5 MeV in the first three runs. For the two highest energies, 4.5 and 15 MeV, a section of a linear accelerator added energy to the bursts after the generator. The bursts then flew past two pick-ups 8.4 m apart. Each pick-up sent a pulse to an oscilloscope as a burst passed, and the separation of the two pulses on the screen was the time of flight, "with an absolute error of less than 7 × 10⁻¹⁰ sec".[@bertozzi1964speed, 553] At the end of the path the burst stopped in an aluminium disc, and a thermocouple on the disc read how much it warmed: a measure of the energy the electrons had carried, taken without any reference to their speed.

::: figure bertozzi-apparatus
{{svg:ch24.bertozzi_apparatus}}
Bertozzi's apparatus in outline. The Van de Graaff generator accelerates a burst of electrons; the linear accelerator (dashed) adds energy for the two highest settings; the burst crosses the 8.4 m between pick-up A and pick-up B, whose pulses the oscilloscope displays, and stops in an aluminium disc whose warming a thermocouple reads. The drawing is a schematic; only the flight path's length is to scale with its label.
:::

Bertozzi printed the times of flight for the five kinetic energies in his Table I, and the squares of the speed over c that he reduced from them in a table beside his Figure 3.[@bertozzi1964speed, 552–553] The reduction from the time to the speed is one division, v = 8.4 m/t, and the table below repeats it beside his printed figure. The time's bound of 0.7 ns, read as the half-width of a rectangular distribution, gives the standard uncertainty σ_t = 0.7 ns/√3 = {{eval:number(ch24.time_sigma() * 1e9, 3)}} ns (`docs/guides/data.md`, rule 2). Since (v/c)² = (8.4 m/(c t))², a share δt/t of error in the time is a share 2 δt/t in (v/c)², and the last column gives the σ of (v/c)² that follows.

| K, MeV | t, 10⁻⁸ s, printed | (v/c)², printed | (8.4 m/(c t))² | σ of (v/c)² |
| --- | --- | --- | --- | --- |
| 0.5 | 3.23 | 0.752 | {{eval:number(ch24.bertozzi_table()[0][3], 4)}} | {{eval:number(ch24.bertozzi_table()[0][4], 2)}} |
| 1.0 | 3.08 | 0.828 | {{eval:number(ch24.bertozzi_table()[1][3], 4)}} | {{eval:number(ch24.bertozzi_table()[1][4], 2)}} |
| 1.5 | 2.92 | 0.922 | {{eval:number(ch24.bertozzi_table()[2][3], 4)}} | {{eval:number(ch24.bertozzi_table()[2][4], 2)}} |
| 4.5 | 2.84 | 0.974 | {{eval:number(ch24.bertozzi_table()[3][3], 4)}} | {{eval:number(ch24.bertozzi_table()[3][4], 2)}} |
| 15 | 2.80 | 1.0 | {{eval:number(ch24.bertozzi_table()[4][3], 4)}} | {{eval:number(ch24.bertozzi_table()[4][4], 2)}} |

The printed squares are the reduced ones to the third digit; at 15 MeV the reduction gives a square a little above 1, which the time's σ allows, and Bertozzi printed 1.0. From the lowest energy to the highest the energy grew thirty times and the speed by a sixth.

Newton's mechanics says how fast each burst should go. A kinetic energy K = ½ m v² gives (v/c)² = 2K/(m c²). For the electron, whose rest energy m c² is {{eval:number(ch24.electron_rest_energy_mev().value, 10)}} MeV by the CODATA values of 2022, that is {{eval:number(ch24.speeds_squared("0.5")[0].value, 5)}} at 0.5 MeV: faster than light at the lowest energy of the table. {{ref:fig:bertozzi}} sets the five rows against Newton's line and against a curve that this chapter derives in {{ref:sec:energy}}. Newton's line leaves the measurements at once and stays away; the curve bends toward 1 and passes through them.

::: figure bertozzi
{{svg:ch24.bertozzi}}
Bertozzi's electrons against two mechanics: the square of the speed over c against the kinetic energy. The dashed line is Newton's, (v/c)² = 2K/(m c²), which crosses the speed of light (the dotted level line) below 0.3 MeV; the solid curve is equation {{num:eq:bertozzi-curve}}, which approaches 1 from below at every energy; the dots are Bertozzi's printed values, each with the bar of one σ its time allows.
:::

The verdicts are best read on the quantity Bertozzi measured, the time. The first three runs coasted at the generator's energy over the whole path, and each mechanics predicts a time 8.4 m/v. In the two highest runs the energy grew along part of the path, and each mechanics predicts a window of times. At 4.5 MeV the first metre of the linear accelerator added 3 MeV to the generator's 1.5, so the burst crossed that metre no slower than the speed at 1.5 MeV and the other 7.4 m at the speed of 4.5 MeV. At 15 MeV the energy grew over most of the path, so the speed lay between the speeds at 1.5 and 15 MeV.[@bertozzi1964speed, 553–554] The new mechanics' times lie {{eval:number(ch24.bertozzi_verdicts()[0][2], 2)}}σ, {{eval:number(ch24.bertozzi_verdicts()[2][2], 3)}}σ, {{eval:number(ch24.bertozzi_verdicts()[4][2], 2)}}σ, {{eval:number(ch24.bertozzi_verdicts()[6][2], 2)}}σ and {{eval:number(ch24.bertozzi_verdicts()[8][2], 2)}}σ from his five, each within three standard uncertainties: they agree. Newton's lie {{eval:number(ch24.bertozzi_verdicts()[1][2], 3)}}σ, {{eval:number(ch24.bertozzi_verdicts()[3][2], 3)}}σ, {{eval:number(ch24.bertozzi_verdicts()[5][2], 3)}}σ, {{eval:number(ch24.bertozzi_verdicts()[7][2], 3)}}σ and {{eval:number(ch24.bertozzi_verdicts()[9][2], 3)}}σ away, each beyond five: they disagree. The verdicts are statistical, read on the σ the time's printed bound gives.

The disc settled the second question. At the 1.5 and 4.5 MeV settings the galvanometer on the thermocouple swung by 12½ and 36½ divisions, "each division ... equivalent to about 0.80 joules", while the disc collected "a total charge of about 6.1 × 10⁻⁶ coulombs (80 register counts)", 7.6 × 10⁻⁸ C a count.[@bertozzi1964speed, 555] The reduction is two divisions. The heat is {{eval:number(ch24.calorimetry()[0][0][1], 3)}} J and {{eval:number(ch24.calorimetry()[0][1][1], 3)}} J; the number of electrons is the charge over e, 80 × 7.6 × 10⁻⁸ C/(1.602 × 10⁻¹⁹ C) = {{eval:number(ch24.calorimetry()[0][0][2], 3)}}; the energy an electron is {{eval:number(ch24.calorimetry()[0][0][3], 3)}} MeV and {{eval:number(ch24.calorimetry()[0][1][3], 3)}} MeV. Bertozzi printed "about 1.6 and 4.8 MeV", which "agree with the expected energies within the experimental error (about 10%)". Read as one standard uncertainty, that error puts the field's work, 1.5 and 4.5 MeV, at {{eval:number(ch24.calorimetry()[1][0][1], 2)}}σ and {{eval:number(ch24.calorimetry()[1][2][1], 2)}}σ from the heat. Newton's ½ m v² at the timed speed is {{eval:number(ch24.calorimetry()[1][1][0], 3)}} and {{eval:number(ch24.calorimetry()[1][3][0], 3)}} MeV, {{eval:number(ch24.calorimetry()[1][1][1], 2)}}σ and {{eval:number(ch24.calorimetry()[1][3][1], 2)}}σ away. The electrons carry the energy the field gave them, and their speed does not follow from it by Newton's formula.

The timing limited the experiment: 0.7 ns in 30 ns is a share of 2 per cent, and at the higher energies, where the speeds differ by less than that, the times cannot tell the energies apart. The calorimeter's 10 per cent limited the second question, and the calorimeter needs no theory of speed at all: it weighs the energy as heat. The two instruments together show that a fixed amount of work buys less and less speed as the speed nears c, while the energy the body carries keeps growing by the full amount of the work.

::: sim
[Bertozzi's electrons never pass c](preset:ELECTRONS_AT_THE_ULTIMATE_SPEED) runs the five energies and reads each flight over 8.4 m; the 4.5 and 15 MeV runs have windows for their predictions (`simulation/presets/tier13b.py`, `flight_time_windows`). Bertozzi's figures are the records of `simulation/datasets/relativity.py`, the time's bound read as a rectangular distribution, σ = a/√3 (A0.40). The verdicts above are the preset's evidence rows: `python tools/run_preset.py ELECTRONS_AT_THE_ULTIMATE_SPEED`.
:::

## Momentum that every frame conserves {#sec:momentum}

Newton's momentum, m v, is conserved in every collision of the chapter on momentum, and the conservation there rests on Galileo's rule for changing frames: velocities add, so the sum of m v changes by the same amount, (Σ m) times the frame's velocity, before and after, and a conservation law in one frame is a conservation law in all. {{ref:ch:24}} replaced Galileo's rule with the composition of equation {{num:eq:24/compose}}, and with it the argument fails. The failure can be seen in numbers.

Two balls of 1 kg meet head-on at 0.6 c, each moving toward the other in a frame S, and stick. In S the momenta cancel before, and the pair is at rest after. Now look from the frame S′ in which the left ball was at rest before the collision ({{ref:fig:two-frames}}). In S′ the right ball comes in at the composed speed (0.6 + 0.6)/(1 + 0.36) c = {{eval:number(ch24.two_frames()["w"], 4)}} c, and the stuck pair leaves at 0.6 c, the speed of S seen from S′. Newton's sum of m v, in size, is {{eval:number(ch24.two_frames()["newton_before"], 4)}} kg c before and, with the masses adding to 2 kg, {{eval:number(ch24.two_frames()["newton_after"], 3)}} kg c after. The quantity conserved in S is not conserved in S′. Either the laws of collision differ between inertial frames, against the first postulate of {{ref:ch:24}}, or the conserved momentum is another quantity, which reduces to m v at low speed.

::: figure two-frames
{{svg:ch24.two_frames_figure}}
A sticking collision of two 1 kg balls in two frames. Top: in S, the frame of the centre of momentum, the balls approach at 0.6 c each and the pair is at rest after. Bottom: in S′, the frame of the left ball before the collision, the right ball comes in at the composed speed and the pair leaves at 0.6 c. Newton's sum of m v (amber) differs before and after in S′; the sum of γ m v (blue) is the same.
:::

Gilbert Lewis{{index:Lewis, Gilbert N.}} and Richard Tolman{{index:Tolman, Richard C.}} found the replacement in 1909 from a collision chosen so that symmetry does the work.[@lewis1909principle] {{chronology:lewis1909}} Two observers A and B, in systems moving past each other at v, each make a ball of one cubic centimetre of the same material by their own measures and send it at one centimetre a second by their own clocks across the line of the relative motion, toward the other system. The balls meet, glance, and return along their paths. By the symmetry of the arrangement, B's ball changes its velocity in B's frame by the same amount as A's ball in A's. A, treating his own system as at rest, measures B's ball's velocity across the line with his own clock. Distances across the line of motion are the same in both frames, as the mirrors of the light clock showed ({{ref:sec:24/clocks}}), but B's second is longer than A's by γ, so B's ball moves across at √(1 − β²) of A's ball's speed, β = v/c, as A measures it, and its change in the bounce is smaller by the same share ({{ref:fig:lewis-tolman}}). If the momentum across the line is conserved in A's frame, B's ball must make up the share in its mass, and Lewis and Tolman concluded that "the mass of the ball in system b is greater than that of his own in the ratio" 1 : √(1 − β²), and "in general, therefore, we must assume that the mass of a body increases with its velocity". Their equation I is

m/m₀ = 1/√(1 − β²).  {#eq:lewis-tolman}

::: figure lewis-tolman
{{svg:ch24.lewis_tolman_figure}}
Lewis and Tolman's balls, seen from A's frame. A's ball moves across the line of relative motion at 1 cm/s by A's clock; B's ball, carried along at v, moves across at 1 cm/s by B's clock, which A finds running slow by γ, so at √(1 − β²) cm/s by A's. The bounce reverses both motions across the line.
:::

The step from the clock to the share can be derived from the Lorentz transformation of {{ref:ch:24}}. A body moving across the x axis at w in a frame S′, which moves at v along x, covers dy′ = w dt′ across the line in a time dt′. In S the distance across is the same, dy = dy′, and its time is dt = γ (dt′ + v dx′/c²) = γ dt′, since the body has no motion along x in S′. So dy/dt = w/γ: the motion across the line of a body carried along at v is slowed by the factor 1/γ = √(1 − β²), as Lewis and Tolman took it.

Mapped term by term to the modern statement, their "mass of the ball in system b" seen by A is m₀ γ, and their m₀ is the mass the ball has at rest. What carries over unchanged is the quantity conserved in the collision: m₀ γ v, which at low speed is Newton's m v. What was reinterpreted is the place of the factor γ. Lewis and Tolman put it into the mass, and through the first half of the century "relativistic mass", m₀γ, was taught as the mass of a moving body. Lev Okun argued in 1989 that the factor belongs to the velocity: γ v = dx/dτ is the displacement per unit of the body's own time τ, and mass is one number for a body, its rest mass, the same in every frame.[@okun1989mass] The modern form adopts Okun's reading, which this book follows: m means the mass a body has at rest, and

p = γ m v = m u,  u = dx/dτ = γ v.  {#eq:momentum}

The vector u is the {{define:proper velocity}}, the displacement per second of the body's own clock. The evidence settles nothing between the two readings, since they write the same p; the choice is one of economy, and the next paragraphs show what it buys.

The demand that every frame agree on the conservation law can now be met in general. Let a body's world line be its events X = (c t, x), a four-component vector of spacetime whose components change between frames by the Lorentz transformation, equations {{num:eq:24/lorentz-x}} and {{num:eq:24/lorentz-t}}. Its proper time τ is the same in every frame, since c dτ = √(−s²) for the interval s² of equation {{num:eq:24/interval}} between neighbouring events. Dividing a four-vector by an invariant gives a four-vector, so the {{define:four-velocity}}

U = dX/dτ = (γ c, γ v) = (γ c, u)  {#eq:four-velocity}

changes between frames by the same Lorentz transformation as X. Its Minkowski square is the same in every frame,

U · U = −(γ c)² + γ² v · v = −γ² c² (1 − v²/c²) = −c²,  {#eq:u-square}

where U · U means −U₀² + U₁² + U₂² + U₃², the interval's form. Multiply by the mass and define the {{define:four-momentum}} P = m U = (γ m c, γ m v). Suppose the sum of the four-momenta of the bodies in a collision is the same before and after in one frame. A Lorentz transformation Λ is linear, so Λ(Σ P_before) = Σ Λ P_before and the same after, and the sums agree in every frame. Conservation of P is a law that every inertial frame states alike.

Conservation of the space part p = γ m v alone would not be. The transformation along x mixes the parts: with β = v/c and the frame moving at v,

p′_x = γ (p_x − β P₀),  P′₀ = γ (P₀ − β p_x),  {#eq:boost-momentum}

so p′ is conserved in every frame only if P₀ = γ m c is conserved as well. The time part of the four-momentum is the partner of the momentum that the demand brings in. {{ref:sec:energy}} finds that c P₀ is the energy.

The two frames of the collision check every step. In S each ball has γ = {{eval:number(ch24.stuck_balls()[0].value, 3)}}, so its four-momentum, in units of kg c, is (1.25, ±0.75), and the sum is (2.5, 0). In S′ the left ball's is (1, 0) and the right ball's is ({{eval:number(ch24.two_frames()["S'"][1][0], 4)}}, {{eval:number(ch24.two_frames()["S'"][1][1], 4)}}), the sum ({{eval:number(ch24.two_frames()["S'"][2][0], 4)}}, {{eval:number(ch24.two_frames()["S'"][2][1], 4)}}). After the collision the pair moves at −0.6 c in S′ and the sum is the same, if the pair's mass is 2.5 kg: the masses did not add. {{ref:fig:mass-shell}} draws the two frames' sums in the plane of p and P₀. The sum of γ m v is the same before and after in both frames, and Newton's was the same in S alone.

::: figure mass-shell
{{svg:ch24.mass_shell}}
The sticking collision's four-momenta in the plane of the momentum p (across) and P₀ = E/c (up), in units of kg c. Each ball's four-momentum lies on the hyperbola P₀² − p² = (1 kg)² (dotted); the pair's lies on P₀² − p² = (2.5 kg)². In S (blue) the two balls' four-momenta, added head to tail, end at (0, 2.5); in S′ (pink) at the point of the same hyperbola where the pair moves at 0.6 c.
:::

::: sim
`spacetime.FourVector` holds a four-momentum with its time part first; its Euclidean length and dot product are refused, and `spacetime.minkowski` measures it (A13.2). `lorentz.Boost.four_vector` carries a four-momentum between frames, and `collisions.sticking` keeps the total four-momentum of a sticking pair (A13.9). [A fast ball sticks to one at rest](preset:FAST_BALL_STICKS_TO_ONE_AT_REST) runs a collision of the S′ kind at another speed; [Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK) is the collision of {{ref:fig:two-frames}} in S.
:::

## The energy of a moving body {#sec:energy}

A force changes the momentum: the second law takes the form F = dp/dt, with p = γ m v. Newton's form F = m a is its low-speed case, since γ → 1. The work done by the force on the body is defined as in the chapter on work and energy, the line integral of F · dx along its path, and the work-energy theorem of that chapter defines the kinetic energy as the quantity whose change is the work. We can now compute it. Along the path dx = v dt, so the work in a time dt is

dW = F · dx = (dp/dt) · v dt = v · dp = m v · d(γ v).  {#eq:work}

To integrate, differentiate the identity γ² c² − γ² v · v = c², which is equation {{num:eq:u-square}} multiplied through. Its differential is 2 γ c² dγ − 2 (γ v) · d(γ v) = 0, so (γ v) · d(γ v) = c² γ dγ, and dividing by γ,

v · d(γ v) = c² dγ.  {#eq:dgamma}

The work is then dW = m c² dγ, and from rest, where γ = 1, to the speed v the definite integral is

K = ∫ dW = m c² ∫₁^γ dγ′ = (γ − 1) m c².  {#eq:kinetic}

Nothing here assumed the force along the motion, or steady: equation {{num:eq:dgamma}} holds for any change of v, along it or across it. A force across the motion changes the direction of v at fixed speed and does no work, as in Newton's mechanics. Equation {{num:eq:kinetic}} is the kinetic energy at every speed, and it grows without bound as v → c, since γ does.

The energy of the body is its kinetic energy with m c² added,

E = γ m c² = c P₀,  {#eq:energy}

the time part of the four-momentum times c. The constant m c² is the body's energy at rest; {{ref:sec:mass}} shows that it is energy of the same kind as the kinetic part. With E = c P₀ and p the space part of P, equation {{num:eq:u-square}} multiplied by m² gives the combination that every frame agrees on,

E² = (p c)² + (m c²)².  {#eq:energy-momentum}

For speeds far below c, γ − 1 = ½ v²/c² + (3/8) v⁴/c⁴ + …, so K = ½ m v² to the first order: Newton's kinetic energy is the limit of the new one, and {{ref:sec:limit}} bounds the remainder. Bertozzi's curve follows from equation {{num:eq:kinetic}}: the field's work K sets γ = 1 + K/(m c²), and

(v/c)² = 1 − 1/γ² = 1 − 1/(1 + K/(m c²))²,  {#eq:bertozzi-curve}

the solid curve of {{ref:fig:bertozzi}}, which approaches 1 as K grows and stays below it at every K.

Under a steady force F along x from rest, dp/dt = F integrates at once to p = F t, and since p = m u, the proper velocity grows in a straight line, u = (F/m) t, as Newton's velocity did. The speed is u/γ, and γ = √(1 + u²/c²) from equation {{num:eq:u-square}}, so

v = u/√(1 + u²/c²),  u = (F/m) t,  {#eq:steady-force}

which approaches c and stays below it at every time ({{ref:fig:steady-force}}). The electron of the opening, which Newton's law brought to c after {{eval:number(ch24.runaway()[0] * 1e9, 3)}} ns and {{eval:number(ch24.runaway()[1], 2)}} m and sent out of the plates at {{eval:number(ch24.runaway()[2], 3)}} c, gains K = 1 MeV across the metre, the field's work e E × 1 m. Its γ is then 1 + 1/0.511 = {{eval:number(ch24.megavolt()[0].value, 6)}}, its speed {{eval:number(ch24.megavolt()[1].value, 6)}} c, and since p = m c √(γ² − 1) = e E t, it crosses in {{eval:number(ch24.megavolt()[2] * 1e9, 6)}} ns.

::: figure steady-force
{{svg:ch24.steady_force}}
A steady force on a body from rest, in units in which the time c m/F brings the proper velocity to c. The dashed line is Newton's account, the speed growing in proportion to the time; it is the proper velocity u = (F/m) t, which grows so in both mechanics. The solid curve is the speed v = u/√(1 + u²/c²), which approaches c (the dotted level line) and stays below it.
:::

::: sim
A relativistic body (`RelativisticParticle`, `scene.set_relativity(True)`) carries its place, its proper velocity, its rest mass and its own clock; each step moves it along the closed form of the force held through the step (`closed_form.ConstantForce`), so the step adds rounding alone (A13.6, A13.7). The kinetic energy is computed as (u · u/c²)/(γ + 1) m c², which is equation {{num:eq:kinetic}} with γ − 1 written so that no two nearly equal numbers are subtracted (A13.5). [An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT) is the opening's electron; [Galileo's universe](preset:GALILEOS_UNIVERSE) keeps Newton's mechanics at every speed and sends the same electron past c.
:::

## Mass is the energy of a body at rest {#sec:mass}

Einstein{{index:Einstein, Albert}} asked in September 1905, three months after the paper on the electrodynamics of moving bodies, whether "the inertia of a body depends on its energy content".[@einstein1905traegheit] {{chronology:einstein1905-mass}} His argument is a thought experiment with light, told here in his own notation. A body at rest in a frame (x, y, z) sends out two equal quantities of light, each of energy L/2, in opposite directions at an angle φ to the x axis. In a frame (ξ, η, ζ) moving at v along x, the paper of June had shown that a light complex of energy l in the first frame has the energy

l* = l (1 − (v/V) cos φ)/√(1 − (v/V)²),  {#eq:einstein-light}

with V the speed of light. Let E₀ and E₁ be the body's energy in the first frame before and after the emission, and H₀ and H₁ in the second. Energy is conserved in each frame, so

E₀ = E₁ + L/2 + L/2,  H₀ = H₁ + L/√(1 − (v/V)²),  {#eq:einstein-balance}

the two flashes' cosines cancelling in the second sum. The difference H − E is the body's kinetic energy K in the second frame, up to a constant C that the emission does not change: H₀ − E₀ = K₀ + C and H₁ − E₁ = K₁ + C. Subtracting,

K₀ − K₁ = L {1/√(1 − (v/V)²) − 1}.  {#eq:einstein-loss}

The body's speed in the second frame is v before and after, since it sent out equal flashes in opposite directions; yet its kinetic energy fell. To the second order in v/V, K₀ − K₁ = ½ (L/V²) v², and Einstein drew the conclusion: "Gibt ein Körper die Energie L in Form von Strahlung ab, so verkleinert sich seine Masse um L/V²." If a body gives off the energy L in the form of radiation, its mass diminishes by L/V². He added that the mass of a body is a measure of its energy content, that the passage of the energy into radiation plays no part in the argument, and that the result might be tested on bodies "deren Energieinhalt in hohem Maße veränderlich ist (z. B. bei den Radiumsalzen)", whose energy content varies to a high degree, such as the salts of radium.[@einstein1905traegheit]

::: figure flashes
{{svg:ch24.flashes_figure}}
Einstein's flashes. Top: in the body's frame two flashes of energy L/2 leave in opposite directions, and the body stays at rest. Bottom: in a frame where the body moves at v, the flash sent forward carries γ (1 + β) L/2 and the one sent back γ (1 − β) L/2, together γ L, so the body's energy falls by γ L while its speed stays v.
:::

Mapped term by term to the modern form, Einstein's V is c, his L is the energy of the light in the body's frame, his E and H are the body's energies in the two frames, and his K is the kinetic energy. Equation {{num:eq:einstein-light}} is the time part of the light's four-momentum carried to the moving frame by equation {{num:eq:boost-momentum}}, since light of energy l moving at the angle φ has p_x = (l/c) cos φ. What carries over unchanged is the balance of energy in two frames. What the modern form adds is the exact statement. Einstein kept the second order of equation {{num:eq:einstein-loss}} and read off a change of mass; with the energy of equation {{num:eq:energy}}, the body's energy in the second frame is γ M c² before and γ M′ c² after, and equation {{num:eq:einstein-balance}} gives γ (M − M′) c² = γ L exactly, at every speed:

M − M′ = L/c².  {#eq:mass-loss}

The first order is a good guide at moderate speed and no more. At v = 0.6 c the exact loss of kinetic energy over L is γ − 1 = {{eval:number(ch24.flashes("0.6")[0], 3)}}, Einstein's second-order term gives {{eval:number(ch24.flashes("0.6")[1], 3)}}, and the share the expansion leaves out is {{eval:number(ch24.flashes("0.6")[2], 2)}}.

Equation {{num:eq:mass-loss}} works in the other direction for the sticking collision of {{ref:sec:momentum}}. In S the two balls carry the energy 2 × 1.25 kg c² and no momentum; the pair at rest after the collision has the same energy and, by equation {{num:eq:energy-momentum}} with p = 0, the mass E/c² = {{eval:number(ch24.stuck_balls()[1].value, 3)}} kg. The kinetic energy before, {{eval:number(ch24.stuck_balls()[2].value, 4)}} J, is heat in the pair after, and the heat has mass: 0.5 kg of it. In the sticking collision of the chapter on momentum the masses added and the kinetic energy was lost from the account. Here the energy is kept, and the mass of a body is its energy at rest over c²: the mass of a composite body is the energy of its parts, their motion inside it and their binding included, over c².

At the energies of everyday collisions the change is far below any balance. Rainville{{index:Rainville, Simon}} and his colleagues tested equation {{num:eq:mass-loss}} directly in 2005 on two nuclei, silicon and sulphur, which capture a neutron and give off the binding energy as gamma rays.[@rainville2005direct] {{chronology:rainville2005}} They measured the difference of the atomic masses before and after the capture, Δm, and the wavelengths λ of the gamma rays, which give their energy through E = h c/λ. The two tests combined give

1 − Δ(m c²)/E = ({{eval:number(ch24.rainville()[0] * 1e7, 2)}} ± {{eval:number(ch24.rainville()[1] * 1e7, 2)}}) × 10⁻⁷,

read as one standard uncertainty. Equation {{num:eq:mass-loss}} predicts zero, {{eval:number(ch24.rainville()[2], 2)}}σ away: it agrees, to a few parts in ten million.

::: sim
[Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK) keeps the total four-momentum (A13.9) and gives the composite its rest mass from it (A13.8), M c = √(−P · P); `collisions.emit` sends Einstein's two flashes and leaves the body's rest mass smaller by L/c². The separate conservation of mass, the specification's A9, is relaxed here. Rainville's figure is a record of `simulation/datasets/relativity.py`.
:::

## No force acts at once {#sec:no-instant}

Every force in this book so far that acts between separated places acts at once. A rigid body moves its far side in the instant its near side is pushed, a massless spring pushes both its ends in the same instant, and Newton's gravitation turns the moment its source moves (the chapter on universal gravitation). Each is a signal at infinite speed. {{ref:sec:24/barn}} showed that a signal from an event A to an event B faster than light joins a spacelike pair, and that a frame moving at c² Δt/Δx along the signal sees B before A: the effect would precede its cause. The new mechanics admits no such signal, and each idealization must be named with its limit and replaced.

A rigid body is the limit of an infinite speed of sound. A push crosses a thin rod at its bar speed of sound, √(Y/ρ) for a rod of Young's modulus Y and density ρ, {{eval:number(ch24.steel()[0], 2)}} m/s for mild steel by the handbook's figure, read as {{eval:number(ch24.steel()[0], 2)}} ± {{eval:number(ch24.steel()[1], 2)}} m/s from its printed digits. The far end of a kilometre of steel moves {{eval:number(ch24.steel()[3], 4)}} s after the near end is struck; light would have taken {{eval:number(ch24.steel()[4] * 1e6, 4)}} μs. Relativity asks of every material that its speed of sound stay below c, so Y/ρ < c²; steel's ratio c_s/c is {{eval:number(ch24.steel()[2], 3)}}. A chain of masses and springs, whose push crosses at a finite speed, is the rigid body's replacement, and the rigid body is that chain's limit with the error that chapter bounded. A spring is a body with a mass of its own, and with its mass its push crosses at a finite speed too.

Gravitation is the harder case, and its history is older than relativity. Laplace{{index:Laplace, Pierre-Simon}} asked in 1805 what a finite speed of gravitation would do to the Moon.[@laplace1805traite, Livre X, ch. VII, no. 22, 325–326] {{chronology:laplace1805}} He supposed gravitation to be the impulse of a fluid streaming toward the attracting body at a speed c_g. A body moving at v across the stream meets it at the angle v/c_g, as a walker meets falling rain at a slant, so the pull gains a part F v/c_g against the motion: a drag. A drag on the Moon lowers its orbit and quickens it, a slow acceleration of its mean motion in longitude, which astronomers call its secular equation. Laplace set this effect beside the Moon's whole secular equation in a century, 31.424757″ in the centesimal division of the circle he used (400 grades to the circle, so a centesimal second is 0.324″ and the equation is {{eval:number(ch24.laplace()[0], 4)}}″), with the speed of light entering through the aberration of starlight, 62.5″ centesimal ({{eval:number(ch24.laplace()[1], 4)}}″), the ratio of the Earth's speed to light's. Were the whole equation due to the fluid, he found, "on trouve la vitesse du fluide gravifique environ sept millions de fois plus grande que celle de la lumière": the fluid would move about {{eval:number(ch24.laplace()[2], 1)}} times as fast as light. Since the effect falls as 1/c_g, that figure is a lower bound. His own lunar theory gave almost the whole equation to the slow change of the Earth's orbit's eccentricity, and he raised the bound to "au moins cent millions de fois", at least 10⁸ c, and concluded that geometers may take the speed as infinite.

Mapped to the modern account, Laplace's fluid is one model of a pull of finite speed; another is a pull aimed at the place the source had when the news of it left, its {{define:retarded place}} ({{ref:fig:retarded}}). The two give a part F v/c_g across the line of centres of the same size and opposite sign: Laplace's against the motion, the retarded pull with it. The retarded pull can be worked for the Earth. In a frame moving with the Earth's orbit, at the Earth's present place, the Sun has gone on by v d/c since the news left it, so the pull leans by v/c = {{eval:number(ch24.retarded_spiral()[2], 3)}} ahead along the Earth's motion and gains the forward part g v/c, with g = G M/a² = {{eval:number(ch24.retarded_spiral()[0], 3)}} m/s² the Sun's pull at 1 AU and v = {{eval:number(ch24.retarded_spiral()[1], 4)}} m/s. The forward part does work at the rate g v²/c per unit mass. A circular orbit's energy per unit mass is −G M/(2a), whose rate of change is (G M/(2a²)) da/dt = (g/2) da/dt, so

da/dt = 2 v²/c = 2 g a/c.  {#eq:retarded-spiral}

For the Earth da/dt = {{eval:number(ch24.retarded_spiral()[3], 3)}} m/s: the orbit's radius would grow by {{eval:number(ch24.retarded_spiral()[4] * 100, 3)}} per cent in a century and e-fold in c/(2g) = {{eval:number(ch24.retarded_spiral()[5], 3)}} years, an estimate at the start. The year, which grows as the power 3/2 of a, would lengthen by a fifth in a century. The planets keep their orbits over millennia, so a pull of finite speed aimed at the retarded place is excluded by the planets themselves, as Laplace's fluid was.

::: figure retarded
{{svg:ch24.retarded_figure}}
A pull aimed at the retarded place. The source has moved on by v_s d/c since the news left it; the attracted body is pulled along the line to the old place (pink, dashed), which leans by v_s/c from the line to the present place (grey, dotted). The lean gives the pull a part across the line of centres.
:::

Gravitation's changes nonetheless travel at c. General relativity, the theory of the next part, carries them at c and keeps the orbits, because its field of a source in steady motion points at the source's present place, extrapolated from its retarded place and velocity, as the electric field of a steadily moving charge points at the charge's present place ({{ref:ch:20}}).[@carlip2000] For an accelerated source the extrapolation takes in the acceleration as well, the aberration cancels beyond the first order in v/c, and what remains is of the size of the energy carried away by gravitational waves. The speed of those changes was measured in 2017. The gravitational waves of the merging neutron stars of GW170817 and the gamma rays of the merger arrived 1.74 ± 0.05 s apart after travelling for over a hundred million years, and the collaborations bounded the difference of the two speeds at |c_g − c|/c ≤ {{eval:number(ch24.gw170817(), 1)}}.[@abbott2017gw170817] {{chronology:gw170817}} The electric and magnetic forces already travel at c in the retarded fields of {{ref:ch:20}}. Every force of the book now has its speed: contact at the speed of sound, gravitation and electromagnetism at the speed of light.

::: sim
A relativistic scene refuses a rigid body (A7.21, A13.14), a spring, a dashpot and a chain (A13.15), and Newton's gravitation, a planet's pull and a uniform field (A13.16), each with a message that names its replacement. `scene.set_gravity_at_light_speed(True)` pulls each body toward its partner's retarded place, found by bisection with a proven range (`physics/relativity/special/gravity.py`, A13.30). [The Sun moved: the Earth hears it 499 s later](preset:SUNS_MOVE_REACHES_THE_EARTH) and [Newton's Earth hears it at once](preset:SUNS_MOVE_FELT_AT_ONCE) run a sideways move of the Sun side by side; the news crosses one astronomical unit in {{eval:number(ch24.sun_news().value, 9)}} s. [A kilometre of steel pushed at one end](preset:PUSHED_STEEL_ROD) carries the push at the speed of sound. Laplace's bound and the bound of GW170817 are the records of `simulation/datasets/gravity_speed.py`.
:::

## Newton as the slow limit, and its error {#sec:limit}

Newton's mechanics is the new mechanics at low speed, and its error at any speed can be stated exactly. An impulse J on a mass m from rest gives Newton the velocity J/m; the new mechanics gives the momentum J = m u, so Newton's velocity is the proper velocity u, and the two mechanics agree on the momentum and differ on the speed by the share |u|/|v| − 1 = γ − 1. That share reaches one part in a thousand at {{eval:number(ch24.newton_threshold().value, 4)}} c, about 13 000 km/s. Newton's momentum m v leaves out the share 1 − 1/γ of γ m v. His kinetic energy ½ m v² leaves out the share 1 − (γ + 1)/(2γ²) = (2γ + 1)(γ − 1)/(2γ²) of (γ − 1) m c², which at 0.6 c is {{eval:number(ch24.shares("0.6")[2], 2)}}. His one clock for all bodies runs ahead of a moving clock by γ − 1 of its time. {{ref:fig:newton-error}} draws the shares against the speed.

::: figure newton-error
{{svg:ch24.newton_error}}
Newton's shares of error against the speed over c, on logarithmic axes: γ − 1, the share by which his speed and his clock depart (solid), and the share of the kinetic energy his ½ m v² leaves out (dashed). Both fall as β² at low speed. The dots mark a car at 30 m/s, the Earth in its orbit, a GPS satellite (unlabelled, just above the Earth) and the opening's electron at 1 MeV; the dotted level line marks one part in a thousand.
:::

At low speed the shares fall as β², and the remainder can be bounded. Write x = β² = v²/c² and f(x) = (1 − x)^{−1/2} = γ. Taylor's theorem with Lagrange's remainder, proved from Rolle's theorem in the chapter on space, gives for 0 ≤ x < 1 a ξ between 0 and x with

f(x) = f(0) + f′(0) x + ½ f″(ξ) x²,  f′(x) = ½ (1 − x)^{−3/2},  f″(x) = ¾ (1 − x)^{−5/2},

so γ − 1 − ½ β² = (3/8) β⁴ (1 − ξ)^{−5/2}, and since (1 − ξ)^{−5/2} lies between 1 and (1 − x)^{−5/2},

(3/8) β⁴ ≤ γ − 1 − ½ β² ≤ (3/8) β⁴ (1 − β²)^{−5/2}.  {#eq:newton-bound}

Newton's kinetic energy ½ m v² is therefore short of (γ − 1) m c² by at least (3/8) β⁴ m c² and at most that times (1 − β²)^{−5/2}, and its first omitted term is the model error that a Newtonian computation carries. At 0.6 c the bounds are {{eval:number(ch24.kinetic_bounds(0.6)[0], 3)}} and {{eval:number(ch24.kinetic_bounds(0.6)[2], 3)}}, and the remainder itself is {{eval:number(ch24.kinetic_bounds(0.6)[1], 2)}}. For a car at 30 m/s, γ − 1 = {{eval:number(ch24.car_error().value, 3)}}, and Newton's kinetic energy is short by a share of about ¾ β², of the same size. For the Earth in its orbit, at β = {{eval:number(ch24.retarded_spiral()[2], 3)}}, the share is about {{eval:number(0.75 * ch24.retarded_spiral()[2] ** 2, 2)}}. Every Newtonian result of the earlier parts carries this model error, and at the speeds of the earlier parts it is smaller than every printed digit.

::: sim
`limits.speed_error`, `momentum_error`, `kinetic_energy_error` and `clock_error` in `physics/relativity/special/limits.py` give the four shares exactly at every speed, with γ − 1 written so that nothing cancels (A13.13). A Newtonian scene declares each body's model error from its recorded velocities and flags the moment it passes the scene's tolerance, 10⁻³ unless set otherwise (A13.19): [Galileo's universe](preset:GALILEOS_UNIVERSE) flags the opening's electron at 0.08 ns, at 0.0469 c. [Mr Tompkins's town](preset:MR_TOMPKINS_TOWN) sets light's speed to 10 m/s (A13.25), after Gamow's story of 1940, so that every share of {{ref:fig:newton-error}} becomes visible at a cyclist's speed.
:::

## A clock in orbit {#sec:gps}

The new mechanics can be tested on clocks carried at the speeds of aircraft and satellites, where its shares are parts in 10¹² and 10¹⁰ and atomic clocks resolve them. In October 1971 Joseph Hafele{{index:Hafele, Joseph C.}} and Richard Keating{{index:Keating, Richard E.}} flew atomic clocks round the world on commercial flights, once eastward and once westward, and compared them on their return with the clocks of the U.S. Naval Observatory.[@hafele1972observed] {{chronology:hafele1971}} {{experiment:hafele1971-clocks}} The speeds that matter are those in a frame that does not rotate with the Earth, centred on it. The ground clock moves eastward in that frame with the Earth's surface; a clock flown eastward moves faster than the ground clock and should lose time on it; a clock flown westward moves slower and should gain. The speeds alone predicted {{eval:number(ch24.hafele()["east"][3], 3)}} ns for the eastward trip and {{eval:number(ch24.hafele()["west"][3], 2)}} ns for the westward. The clocks gained {{eval:number(ch24.hafele()["east"][0], 2)}} ± {{eval:number(ch24.hafele()["east"][1], 2)}} ns and {{eval:number(ch24.hafele()["west"][0], 3)}} ± {{eval:number(ch24.hafele()["west"][1], 1)}} ns. The speeds' part alone lies {{eval:number(ch24.hafele()["east"][4], 3)}}σ and {{eval:number(ch24.hafele()["west"][4], 3)}}σ from them: it disagrees. Hafele and Keating had predicted a second part, a gain of {{eval:number(ch24.hafele()["east"][2], 3)}} ns and {{eval:number(ch24.hafele()["west"][2], 3)}} ns from the aircraft's height above the ground, and the two parts together, {{eval:number(ch24.HAFELE_PREDICTED["east"][0] * 1e9, 2)}} ± {{eval:number(ch24.HAFELE_PREDICTED["east"][1] * 1e9, 2)}} ns and {{eval:number(ch24.HAFELE_PREDICTED["west"][0] * 1e9, 3)}} ± {{eval:number(ch24.HAFELE_PREDICTED["west"][1] * 1e9, 2)}} ns, lie {{eval:number(ch24.hafele()["east"][5], 2)}}σ and {{eval:number(ch24.hafele()["west"][5], 2)}}σ from the clocks in the combined σ of measurement and prediction.

The same two parts set the clocks of the Global Positioning System. Its satellites carry atomic clocks on orbits of semi-major axis {{eval:number(ch24.record("GPS orbit's semi-major axis").value.value / 1e3, 7)}} km, and a receiver on the ground finds its place from their signals; an error of a microsecond in a clock is an error of 300 m in a place. A satellite on that orbit moves at √(G M/a) = {{eval:number(ch24.gps_loss()[0].value, 6)}} m/s, and its clock, moving, runs slow by the factor 1/γ: it loses v²/(2c²) = G M/(2 a c²) of each second, {{eval:number(ch24.gps_loss()[1].value * 1e6, 5)}} μs a day. That much the mechanics of the last two stretches explains.

It is not what the satellites' clocks do. The first caesium clock in orbit, on the satellite NTS-2 launched in June 1977 at 4.2 Earth radii, was found to run fast of the ground's clocks by {{eval:number(ch24.nts2()[0], 4)}} parts in 10¹², against a prediction of {{eval:number(ch24.nts2()[3], 4)}} from the theory of the next part; its speed alone gives {{eval:number(ch24.nts2()[1], 3)}}, the wrong sign.[@ashby2003gps, sec. 5] {{chronology:nts2-1977}} Ashby prints no uncertainty for the measured rate, and the comparison is undecided in σ; its sign alone shows that a clock in orbit runs fast. Neil Ashby's{{index:Ashby, Neil}} account of the system gives the whole rate.[@ashby2003gps, eqs. 35–36] A GPS clock in orbit gains {{eval:number(ch24.ashby()[2], 5)}} μs a day on a clock on the ground, and the satellites' clocks are set before launch to run slow by that amount, at {{eval:number(ch24.ashby()[3] / 1e6, 13)}} MHz in place of 10.23 MHz. The speed's loss, {{eval:number(ch24.ashby()[0], 5)}} μs a day in Ashby's figures, is one part of it ({{ref:fig:gps}}). The larger part, a gain of {{eval:number(ch24.ashby()[1], 5)}} μs a day, depends on the clock's height in the Earth's gravitation: a clock higher up runs faster.

::: figure gps
{{svg:ch24.gps_budget}}
A GPS clock's rate against a clock on the ground, in microseconds a day, in Ashby's parts: the loss to the satellite's speed (amber), the gain from its height (green), and the whole gain (blue), for which the satellites' clocks are set slow before launch.
:::

::: sim
[A GPS clock loses 7.2 μs a day to its speed](preset:GPS_CLOCK) runs a satellite clock for a day of 86 400 s and reads its lag behind the scene's clock as {{eval:number(ch24.gps_run().value * 1e6, 5)}} ± {{eval:number(ch24.gps_run().radius * 1e6, 2)}} μs, a range that holds the speed's loss, {{eval:number(ch24.gps_loss()[1].value * 1e6, 5)}} μs. The height's part is general relativity's, outside Tier 13b, and the scene names it as left out (A13.29); its evidence rows set NTS-2's rate beside the speed alone, beside the speed with the height's part for a sphere added ({{eval:number(ch24.nts2()[2], 4)}} parts in 10¹²), and beside Ashby's quoted prediction. Hafele and Keating's figures and Ashby's are records of `simulation/datasets/relativity.py`.
:::

::: proof Relativistic work–energy theorem and four-momentum norm
Define the four-velocity u^μ = dx^μ / dτ = (γ c, γ 𝐯) and four-momentum p^μ = m u^μ = (E/c, 𝐩) with E = γ m c² and 𝐩 = γ m 𝐯. Computing the Minkowski inner product immediately yields the invariant mass-shell relation:

p_μ p^μ = −(E/c)² + |𝐩|² = γ² m² (−c² + v²) = −m² c²   ⟹   E² = (p c)² + (m c²)².

To verify directly that F = d𝐩/dt = d(γ m 𝐯)/dt integrates to the relativistic kinetic energy K = (γ − 1) m c², take the dot product of F with 𝐯 along a one-dimensional trajectory starting from rest:

dK/dt = 𝐯 · d(γ m 𝐯)/dt = m [γ v dv/dt + v² (dγ/dv) dv/dt].

Differentiating γ = (1 − v²/c²)^{−1/2} gives dγ/dv = γ³ (v/c²). Substituting yields

dK/dt = m γ v (dv/dt) [1 + γ² v²/c²] = m γ³ v (dv/dt) = m c² dγ/dt,

where we used 1 + γ² β² = γ² (1 − β² + β²) = γ². Integrating from v = 0 (γ = 1) to final speed v gives K = (γ − 1) m c² identically, and taking dE/dp = p c² / E = v recovers Hamilton's canonical velocity relation immediately.
:::

::: example ch25-antiproton-threshold Antiproton production threshold via invariant Mandelstam mass
In 1955 Owen Chamberlain, Emilio Segrè, Clyde Wiegand, and Thomas Ypsilantis discovered the antiproton at the Berkeley Bevatron by smashing accelerated protons into a stationary copper target via p + p → p + p + p + p̄. What is the minimum laboratory kinetic energy K_min of the incident proton?

In the centre-of-momentum (CM) frame, the threshold occurs when all four final nucleons are produced at rest, giving total invariant energy E_CM = 4 m_p c², so the squared invariant mass of the two-body system is s = −P_μ P^μ c² = (4 m_p c²)² = 16 m_p² c⁴.

Evaluate the same Lorentz invariant s in the laboratory frame where proton 1 has four-momentum (E₁/c, 𝐩₁) and target proton 2 sits at rest with (m_p c, 𝟎):

s = −(p₁ + p₂)² c² = (E₁ + m_p c²)² − p₁² c² = (E₁² − p₁² c²) + 2 m_p c² E₁ + m_p² c⁴ = 2 m_p² c⁴ + 2 m_p c² E₁.

Equating the two frames gives 2 m_p² c⁴ + 2 m_p c² E₁ = 16 m_p² c⁴, hence E₁ = 7 m_p c² and

K_min = E₁ − m_p c² = 6 m_p c² = 6 × 938.272 MeV = 5.630 GeV.

Notice the relativistic penalty: creating one proton–antiproton pair costs only 2 m_p c² = 1.88 GeV in rest energy, yet fixed-target momentum conservation forces three times that energy (5.63 GeV) because the final four-nucleon cluster must still carry the beam's forward momentum! That is precisely why the Bevatron was engineered to reach 6.2 GeV—and why modern colliders steer opposing beams head-on so CM energy grows linearly with beam energy rather than as √E_lab.
:::

## Problems

::: problem ch25-p1 derivation
Starting from the relativistic Lagrangian L = −m c² √(1 − v²/c²) − U(𝐫), compute the canonical momentum 𝐩 = ∂L/∂𝐯 and the Hamiltonian H = 𝐩 · 𝐯 − L, proving that H = √((p c)² + (m c²)²) + U(𝐫).
::: shows
Differentiating gives ∂L/∂𝐯 = m 𝐯 / √(1 − v²/c²) = γ m 𝐯 = 𝐩, and 𝐩 · 𝐯 − L = γ m v² + m c²/γ + U = γ m c² (β² + 1 − β²) + U = γ m c² + U = √((p c)² + (m c²)²) + U.
:::

::: problem ch25-p2 derivation
A particle of rest mass M decays at rest into two daughter particles of rest masses m₁ and m₂. Using four-momentum conservation P^μ = p₁^μ + p₂^μ, prove that the exact energies of the two daughters in the parent rest frame are E₁ = (M² + m₁² − m₂²) c² / (2 M) and E₂ = (M² + m₂² − m₁²) c² / (2 M).
::: shows
Rearrange p₂ = P − p₁ and square both sides: −m₂² c² = −M² c² − m₁² c² + 2 M E₁, solving directly for E₁; exchanging 1 ↔ 2 gives E₂.
:::

::: problem ch25-p3 estimate
A charged pion (m_π = 139.57 MeV/c²) decays at rest via π⁺ → μ⁺ + ν_μ into a muon (m_μ = 105.66 MeV/c²) and an essentially massless neutrino (m_ν ≈ 0). Compute the exact kinetic energy and speed β of the outgoing muon using the two-body decay formula.
::: shows
E_μ = (139.57² + 105.66²) / (2 × 139.57) = 109.78 MeV, so K_μ = 4.12 MeV, γ_μ = 1.0390, and β_μ = √(1 − γ_μ⁻²) = 0.2714 c.
:::

::: problem ch25-p4 derivation
Show that under a uniform electric field E along the x axis, the relativistic equation of motion dp/dt = q E for a particle starting from rest at x = 0 yields the hyperbolic world line x(t) = (m c² / (q E)) [√(1 + (q E t / (m c))²) − 1], and verify that its velocity v(t) = dx/dt approaches c asymptotically while its proper acceleration stays constant at q E / m.
::: shows
Integrating dp/dt = q E gives p(t) = q E t, hence v(t) = p c / √(p² + m² c²) = (q E t / m) / √(1 + (q E t/(m c))²); integrating v(t) dt produces the stated square-root hyperbola.
:::

::: problem ch25-p5 derivation
Prove that the electromagnetic field tensor F^{μν} transforms the Lorentz force into the manifestly covariant four-force equation dp^μ/dτ = q F^{μν} u_ν, and verify that its time component (μ = 0) reproduces the power law dE/dt = q 𝐯 · 𝐄 while its spatial components reproduce d𝐩/dt = q (𝐄 + 𝐯 × 𝐁).
::: shows
With u_ν = (−γ c, γ 𝐯) and F^{0i} = E_i/c, F^{ij} = ε_{ijk} B_k, the μ = 0 component gives (γ/c) dE/dt = q (γ/c) 𝐄 · 𝐯, and the μ = i component gives γ dp_i/dt = q γ (E_i + (𝐯 × 𝐁)_i); cancelling γ recovers both equations identically.
:::

Nothing in the clocks and rulers of {{ref:ch:24}}, which concern frames in steady motion, says why height should change the rate of a clock. The equality of the two masses that the chapter on force and mass measured, the inertial mass of {{ref:sec:momentum}} and the gravitational mass of the chapter on universal gravitation, makes a freely falling frame one in which gravitation cannot be felt; Einstein took that equality, in 1907, as the clue that gravitation acts on time.[@einstein1907] How a clock's rate depends on where it stands in a gravitational field, and what that dependence does to the shape of spacetime, is the question that opens the next part.

## Further reading

- W. Bertozzi, "Speed and Kinetic Energy of Relativistic Electrons", *American Journal of Physics* 32 (1964), 551–555, with the film *The Ultimate Speed* (1962).
- G. N. Lewis and R. C. Tolman, "The Principle of Relativity, and Non-Newtonian Mechanics", *Philosophical Magazine*, 6th ser., 18 (1909), 510–523: the balls in two frames.
- A. Einstein, "Ist die Trägheit eines Körpers von seinem Energieinhalt abhängig?", *Annalen der Physik* 18 (1905), 639–641: the flashes and the mass they carry away.
- L. B. Okun, "The Concept of Mass", *Physics Today* 42, no. 6 (1989), 31–36: why mass is the rest mass.
- S. Carlip, "Aberration and the Speed of Gravity", *Physics Letters A* 267 (2000), 81–87: why gravitation's pull points at the present place of a steadily moving source.
- N. Ashby, "Relativity in the Global Positioning System", *Living Reviews in Relativity* 6 (2003): every term of a GPS clock's rate.
- E. F. Taylor and J. A. Wheeler, *Spacetime Physics*, 2nd ed. (Freeman, 1992): momentum and energy as a four-vector, worked at length.
- MIT 8.20 Introduction to Special Relativity: the lectures on relativistic momentum and energy.
