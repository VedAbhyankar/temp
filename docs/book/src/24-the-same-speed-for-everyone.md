# The same speed for everyone

Two measurements close the classical account, and neither fits it. The gas of {{ref:ch:23}} holds electrons at 10⁹ K, and Maxwell's distribution, built on Newton's mechanics, sends more than a tenth of them faster than light; nothing in that mechanics forbids it. And the interferometer that {{ref:ch:21}} left unexplained, turned on its slab of stone in Cleveland in July 1887, showed no sign of the Earth's motion through the medium light was thought to travel in. Both concern the speed of light. The first asks what keeps a body below it, the second what light's speed is measured against. This chapter takes up the second, which turns out to be a question about clocks and rulers; the next, {{ref:ch:25}}, takes up the first, which turns out to be a question about energy and momentum. The order here is the order in which the answer was forced: the experiment, the two postulates that account for it, and then what the postulates do to time, to length and to the simultaneity of events, each consequence tested against a measurement of its own. The passage prepares the rest of the book: the spacetime of this chapter is the stage on which gravity becomes geometry and on which the quantum fields of the last parts move.

::: sim
The computed numbers of this chapter are read as the book is built from `tools/book_figures/ch23.py`, on the relativity of Tier 13b (`physics/relativity/special/`) and the records of `simulation/datasets/relativity.py` and `particles.py`.

{{session}}
>>> from book_figures import ch01, ch23
>>> from book_figures.ch0_marks import number, power_of_ten
{{/session}}
:::

## The interferometer of 1887 {#sec:michelson}

By 1880 light was a wave, Maxwell's wave of {{ref:ch:20}}, and a wave was taken to need a medium. The *ether* filled space, and light ran through it at c = 299 792 458 m/s, as sound runs through still air at its own speed. The Earth moves round the Sun at about 30 km/s, one ten-thousandth of c, and must therefore move through the ether, as a cyclist moves through still air and feels a wind. Albert Michelson{{index:Michelson, Albert A.}} set out to feel that wind with light itself, first in Potsdam in 1881 and then, with Edward Morley{{index:Morley, Edward W.}}, in Cleveland in 1887.[@michelson1887relative]

The instrument splits one beam of light in two at a half-silvered plate, sends the halves down two arms at right angles, returns each from a mirror at the arm's end, and brings them together again in a telescope, where they make fringes, bands of light and dark set by the difference of the two paths in wavelengths ({{ref:fig:mm-apparatus}}). To make the paths long the 1887 instrument folded each arm by mirrors, back and forth across a slab of stone, to about 11 m: "The distance D was about eleven meters, or 2 × 10⁷ wave-lengths of yellow light."[@michelson1887relative] The slab floated on mercury, so that it could be turned slowly and steadily through a whole turn while one observer walked round with it and read the fringes at each of sixteen marks.

::: figure mm-apparatus
{{svg:ch23.mm_apparatus}}
Michelson and Morley's interferometer of 1887 in outline. The lamp's beam meets the half-silvered plate at the centre, which sends half along arm 1 and half along arm 2, at right angles; mirrors fold each arm back and forth to about 11 m of path; the two returning beams meet in the telescope, where their fringes are read. The whole rests on a stone slab floating on mercury, so that it can be turned. The drawing is a schematic; the zigzag lines stand for the folded paths.
:::

The ether theory predicts how far the fringes move when the instrument turns. Let the instrument move through the ether at a speed v along arm 1, and let each arm's path be D. Along arm 1 the light runs out against the wind at c − v and back with it at c + v, taking

D/(c − v) + D/(c + v) = (2D/c) × 1/(1 − v²/c²);  {#eq:along}

across the wind, on arm 2, the light must aim upwind to reach the mirror, and covers a diagonal at c while the mirror moves on at v, so that each leg takes D/√(c² − v²) and the round trip

2D/√(c² − v²) = (2D/c) × 1/√(1 − v²/c²).  {#eq:across}

The along trip is the longer, by a factor that differs from 1 by about ½ v²/c². In light's path the difference is about D v²/c², and turning the instrument through a right angle swaps the roles of the arms, so the fringes should move by twice that in wavelengths λ: 2 (D/λ)(v/c)². With D/λ = 2 × 10⁷ and v/c = 10⁻⁴ this is {{eval:number(ch23.mm_expected()[0], 2)}} of a fringe, Michelson and Morley's "displacement to be expected"; the exact form of the two times gives {{eval:number(ch23.mm_expected()[1], 9)}}.[@michelson1887relative]

They read the fringes at noon and in the evening on July 8, 9, 11 and 12, each reading the mean of six. {{ref:fig:mm-readings}} draws their readings reduced: each day's seventeen readings corrected for the steady drift between the first and the last mark, the three days averaged, and the result set in wavelengths, one division of the micrometer being 0.02 of a wavelength. The ether's prediction, drawn beside them, swings by 0.2 wavelength either way twice in each turn. The readings wander by a few hundredths. Fitted with a swing of the predicted period, they give an amplitude of {{eval:number(ch23.mm_amplitude()[0], 2)}} wavelength at noon and {{eval:number(ch23.mm_amplitude()[1], 2)}} in the evening, against the ether's 0.2. Michelson and Morley put their own reduction in words: "The actual displacement was certainly less than the twentieth part of this, and probably less than the fortieth part."[@michelson1887relative] The wind the theory required was not there.

::: figure mm-readings
{{svg:ch23.mm_readings}}
Michelson and Morley's readings of July 1887 beside the ether's prediction. The two lines with dots are the noon and evening readings at each of the sixteen marks of a turn and the return to the first, each corrected for drift and averaged over three days, in wavelengths. The dashed curve is the shift the ether predicts at the Earth's orbital speed, 0.2 wavelength either way, twice a turn. The readings stay within a few hundredths of a wavelength.
:::

::: sim
The readings are `MICHELSON_MORLEY_NOON` and `MICHELSON_MORLEY_EVENING` in `simulation/datasets/relativity.py`, as the paper's tables print them; the bound "certainly less than the twentieth part" is the record's `upper_limit`. `ch23.mm_reduced` and `ch23.mm_amplitude` make the simple reduction drawn here, which differs from the authors' in its detail and agrees in its conclusion. [Michelson and Morley's interferometer](preset:MICHELSON_AND_MORLEY) builds the two arms as light clocks moving at {{eval:power_of_ten(ch23.mm_preset()["wind"])}} c, the Earth's orbital speed over light's as the paper takes it (A13.28): the arm the ether theory assumed shifts the fringes by {{eval:f'{ch23.mm_preset()["rigid"]:.5f}'}} ± {{eval:number(ch23.mm_preset()["rigid radius"], 2)}}, {{eval:ch23.mm_preset()["rigid verdict"]}} against the bound, and the contracted arm of the next sections by zero within |x| ≤ {{eval:number(ch23.mm_preset()["contracted bound"], 2)}}, {{eval:ch23.mm_preset()["contracted verdict"]}}.
:::

What limited the experiment was its sensitivity, a few hundredths of a fringe, and the possibility, which Michelson and Morley considered, that the Earth dragged the ether along with it at its surface. What the null result demanded of the theory was harder. George FitzGerald{{index:FitzGerald, George Francis}} in 1889 and Hendrik Lorentz{{index:Lorentz, Hendrik Antoon}} in 1892 proposed that a body moving through the ether shortens along its motion by exactly the factor √(1 − v²/c²) that equations {{num:eq:along}} and {{num:eq:across}} differ by, so that the two arms always return their light together. The proposal kept the ether and explained the experiment, and it explained nothing else: a shortening invented for one result, with no reason for its size.

## Two postulates {#sec:postulates}

Albert Einstein{{index:Einstein, Albert}} took the opposite course in 1905. He did not explain the null result; he made it a principle. His paper "On the electrodynamics of moving bodies" begins from two postulates.[@einstein1905elektrodynamik, 891–892] The first is Galileo's principle of relativity, the chapter on space's ship, extended from mechanics to all of physics: the laws of physics take the same form in every frame that moves steadily, every inertial frame of the chapter on force and mass. The second gives light a speed of its own: light in empty space moves at c in every inertial frame, whatever the motion of its source.

The second postulate can be tested directly, by timing light from a fast source. In 1964 Torleif Alväger{{index:Alväger, Torleif}} and his colleagues at CERN timed the gamma rays from neutral pions moving at 0.99975 c and found them moving at (2.9977 ± 0.0004) × 10⁸ m/s, the speed of light from a source at rest; a source's speed added to its light, as Galileo's rule would add it, is excluded by thousands of standard uncertainties.[@alvager1964second, 260]

The two postulates together forbid Galileo's rule for adding velocities. A flash sent forward from a train moving at 0.5 c would move at 1.5 c by that rule, against the second postulate. The rule came from the Galilean transformation of the ship of the chapter on space, x′ = x − v t with one clock t′ = t for every frame, so something in it must change. The postulates say what, one quantity at a time, beginning with the clock.

## A moving clock runs slow {#sec:clocks}

A *light clock* is two mirrors a distance L apart with a pulse of light running between them; it ticks each time the pulse returns, every 2L/c. Set it moving at v across the line of its mirrors ({{ref:fig:light-clock}}). In the frame in which it moves, the pulse runs along a diagonal: in half a tick, Δt/2, it covers c Δt/2 along the diagonal while the clock moves on v Δt/2, and the mirrors are still L apart, since the motion is across their line. By Pythagoras,

(c Δt/2)² = L² + (v Δt/2)²,  so  Δt = (2L/c) × 1/√(1 − v²/c²) = γ (2L/c),  {#eq:dilation}

with γ = 1/√(1 − β²) and β = v/c. The second postulate entered when the pulse was given the speed c along the diagonal in the frame where the clock moves. The moving clock ticks more slowly, by the factor γ, which is {{eval:ch01.written(ch23.gamma("0.6"), "g")}} at 0.6 c: a clock of mirrors 1 m apart ticks every {{eval:ch01.written(ch23.tick("0"), ".8g")}} at rest and every {{eval:ch01.written(ch23.tick("0.6"), ".8g")}} at 0.6 c.

::: figure light-clock
{{svg:ch23.light_clock}}
A light clock at rest and the same clock moving. Left: mirrors L apart at rest, the pulse running straight up and back, a tick of 2L/c. Right: the clock moving at v across the line of its mirrors, drawn at three moments; the pulse runs along the diagonal, c Δt/2 long in half a tick, while the clock moves v Δt/2, and the mirrors stay L apart. The right triangle gives equation {{num:eq:dilation}}.
:::

The first postulate carries the result from the light clock to every clock. A watch carried beside the light clock must keep pace with it, or a passenger could tell the frame's speed by comparing them, which the first postulate forbids. Every process carried with the clock runs slow by γ in the frame where it moves: the decay of an unstable particle among them. The time a body's own clock shows is its *proper time* τ, and it advances by dτ = dt/γ.

The muon is such a clock. At rest it lives on average 2.1969803 μs, by the MuLan collaboration's measurement of 2013.[^mulan] In 1977 J. Bailey{{index:Bailey, J.}} and his colleagues stored muons moving at γ = 29.33 in a ring 14 m across at CERN and timed their decays: the positive muons lived {{eval:number(ch23.ring()[2].value * 1e6, 5)}} ± {{eval:number(ch23.ring()[3].value * 1e6, 2)}} μs.[@bailey1977muons, 301] Equation {{num:eq:dilation}} predicts γ τ₀ = {{eval:number(ch23.ring()[1].value * 1e6, 6)}} μs, {{eval:number(abs(ch23.ring()[1].value - ch23.ring()[2].value) / ch23.ring()[3].value, 2)}}σ from the measurement: they agree. A single clock for every frame predicts 2.197 μs, more than a thousand standard uncertainties away.

[^mulan]: 2 196 980.3 ± 2.2 ps, the MuLan collaboration's result for the positive muon, the record `PARTICLES` in `simulation/datasets/particles.py`.

::: sim
`LightClock` in `physics/relativity/special/light_clock.py` takes its mirrors at any angle to their motion (A13.28); `scene.add_light_clock` makes the two mirrors bodies of a scene, and a clock whose mirrors part is refused. [Two light clocks, one moving](preset:LIGHT_CLOCK) runs the 1 m clock at rest beside one at 0.6 c; [Muons at γ = 29.33 live 29 times longer](preset:MUONS_AT_GAMMA_29) runs Bailey's muons. A body's clock advances by dt/γ (A13.10).
:::

## A moving length shortens {#sec:lengths}

The muons that reach sea level tell the same story from the other side. In 1963 David Frisch{{index:Frisch, David H.}} and James Smith{{index:Smith, James H.}} counted muons on the summit of Mount Washington, 1907 m above their second station at sea level, choosing those moving at 0.9952 c: 563 ± 10 an hour on the summit and 408 ± 9 at sea level.[@frisch1963muons, 348] The fall takes {{eval:number(ch23.mount_washington()[1].value * 1e6, 6)}} μs by the ground's clocks, nearly three mean lives, and a single clock for all frames would leave e^(−{{eval:number(ch23.mount_washington()[1].value * 1e6, 3)}}/{{eval:number(ch23.muon_life().value * 1e6, 4)}}) = {{eval:number(ch23.mount_washington()[4].value, 3)}} of the muons. The muon's own clock, running slow by γ = {{eval:number(ch23.mount_washington()[0].value, 6)}}, reads {{eval:number(ch23.mount_washington()[2].value * 1e6, 5)}} μs for the fall, and leaves {{eval:number(ch23.mount_washington()[3].value, 3)}} of them. Frisch and Smith's counts, less their accidental coincidences, give 0.722 ± 0.021: the slow clock agrees with them, the single clock is excluded by some thirty standard uncertainties.

In the muon's frame the muon is at rest and the mountain rises past it at 0.9952 c. Its clock is not slow in its own frame, and it lives its {{eval:number(ch23.mount_washington()[2].value * 1e6, 2)}} μs; in that time the sea comes up {{eval:number(ch23.mount_washington()[2].value * 0.9952 * 299792458, 4)}} m. In the muon's frame the mountain is 1907 m/γ high. A length along the motion is shorter, in the frame where it moves, by the factor γ: the FitzGerald–Lorentz contraction, now a consequence of the postulates and no longer an invention. A length across the motion is unchanged, as the light clock's mirrors were.

The contraction is what Michelson and Morley's instrument needed. Its arm along the motion is shorter by γ, so equation {{num:eq:along}}'s trip becomes (2D/(c γ)) × γ² = γ (2D/c), the same as the arm across the motion: the two arms return their light together, and turning the instrument moves nothing. In the instrument's own frame there is no wind at all, and the arms are equal because they are at rest.

::: sim
[Muons from Mount Washington reach the sea](preset:MOUNT_WASHINGTON_MUONS) reads the fall in both frames; Frisch and Smith's counts, backgrounds and dilation factor {{eval:number(ch23.frisch_smith().value.value, 2)}} ± {{eval:number(ch23.frisch_smith().sigma.value, 1)}} are records in `simulation/datasets/relativity.py`.
:::

## Simultaneity depends on the frame {#sec:simultaneity}

Lengths are measured between two ends at one moment, so a contraction of lengths is a statement about moments, and the postulates change what "one moment" means. Put a flash at the middle of a train 300 m long, moving at 0.6 c. In the train's frame the light runs 150 m each way at c and reaches both ends at once, after {{eval:number(ch23.train_flash()[0].value * 1e6, 6)}} μs. In the ground's frame the rear runs toward the light and the front runs away from it, and the light, still at c, reaches the rear first, at {{eval:number(ch23.train_flash()[1].value * 1e6, 6)}} μs, and the front at {{eval:number(ch23.train_flash()[2].value * 1e6, 6)}} μs. Two events one frame calls simultaneous, another frame does not ({{ref:fig:simultaneity}}).

::: figure simultaneity
{{svg:ch23.simultaneity}}
One flash, two lines of equal time, drawn on a spacetime diagram: the ground's distance x across, the time as the distance light covers, ct, up. The three steep lines are the world lines of the train's rear, middle and front, moving at 0.6 c. The flash leaves the middle at the origin, and its two rays, at 45°, meet the rear first and the front later in the ground's frame. The dashed line through the two lightings is the train's line of equal time, tilted; the dotted level line is the ground's line of equal time through the rear's lighting, which the front reaches long after.
:::

The diagram is a change of representation of its own kind: time drawn as a length, ct, so that light moves at 45° and a body's history is a line, its *world line*. Each frame draws its own lines of equal time. The ground's are level; the train's are tilted toward the light's lines, by the angle whose tangent is v/c. Neither frame is wrong. Each is right about its own simultaneity, and the error is the assumption, built into the single clock t′ = t, that both share one.

The rules that carry an event from one frame to the other follow now. Let the second frame move at v along x. A ruler at rest in the second frame and x′ long is x′/γ long in the first, so an event at x′ in the second frame lies at x = v t + x′/γ in the first, or

x′ = γ (x − v t).  {#eq:lorentz-x}

The first frame moves at −v in the second, and the same argument gives x = γ (x′ + v t′). Putting the first into the second and solving for t′,

t′ = γ (t − v x/c²).  {#eq:lorentz-t}

Equations {{num:eq:lorentz-x}} and {{num:eq:lorentz-t}}, with y′ = y and z′ = z, are the *Lorentz transformation*, and a flash with x = c t has x′ = c t′ in the second frame, as the second postulate asks. At speeds far below c, γ is 1 to within ½ v²/c² and v x/c² is a time too small to see, and the transformation becomes Galileo's: the old law is the limit of the new one, with its error bounded by the size of v²/c². Two events at one moment t and Δx apart in the first frame lie Δt′ = −γ v Δx/c² apart in time in the second: for the train's two lightings, which are 300 m apart in the train's frame, that is the {{eval:number((ch23.train_flash()[2].value - ch23.train_flash()[1].value) * 1e6, 6)}} μs of the ground's account.

## A pole, a barn and a rigid body {#sec:barn}

A pole of rest length 20 m runs at γ = 2, 0.866 c, into a barn 10 m long. In the barn's frame the pole is 10 m long and fits: there is a moment when its front reaches the far door just as its rear passes the near one, and both doors can be shut at that moment on the pole inside. In the pole's frame the barn is 5 m long and the pole 20 m, and the pole cannot fit. Both accounts are right. The two door-shuttings are simultaneous in the barn's frame and 20 m apart along the pole; in the pole's frame, by equation {{num:eq:lorentz-t}}, they are γ v (10 m)/c² = {{eval:number(ch23.barn_gap()[1].value * 1e9, 3)}} ns apart: the far door shuts on the front, and the barn runs on along the pole for {{eval:number(ch23.barn_gap()[1].value * 1e9, 3)}} ns before the near door shuts behind the rear.

Suppose the far door stays shut, and the front stops against it. The rear cannot learn of it before a signal from the front reaches it, and no signal moves faster than light, so the rear runs on at 0.866 c and the pole is crushed. A perfectly rigid pole would stop its rear the instant its front stopped: a signal through it at infinite speed. Such a signal joins two events whose interval allows no light between them, and in a frame moving fast enough the rear would stop before the front was struck. The rigid body, which moves as one, is an idealization with a limit, the infinite speed of sound; the postulates set that speed below c, and a rigid body has no place in relativity. A real pole carries the stop down its length at the speed of sound in its material, as a chain of masses and springs carries a push.

::: sim
[A 20 m pole inside a 10 m barn](preset:BARN_AND_POLE) builds the pole from its two ends; `scene.events(v)` reads the door-shuttings in the pole's frame, and `scene.order` marks their order as depending on the frame (A13.21, A13.22). `add_rigid_body` in a relativistic scene is refused, naming A13.14.
:::

## The twins {#sec:twins}

One twin flies 4 light-years out at 0.8 c and back; the other stays home. By the home clock the trip takes 10 years. The traveller's clock runs slow by γ = 5/3 while coasting, and with a turnaround lasting 0.1 year of the home clock at a steady acceleration, it advances {{eval:number(ch23.twins_ages()[0].value, 4)}} year in the turn and reads {{eval:number(ch23.twins_ages()[1].value, 5)}} years at the meeting. The twins meet with different ages ({{ref:fig:twins}}).

::: figure twins
{{svg:ch23.twins}}
The twins' world lines on a spacetime diagram, distance across in light-years and time up in years. Home's world line runs straight up, with a mark at each year of its clock, ten in all. The traveller's runs out at 0.8 c to the turnaround at 4 light-years and back, with a mark at each year of its own clock, six in all. The straight world line between the two meetings is the longer in proper time.
:::

The two are not in the same situation, and that is the resolution. The home twin stays in one inertial frame; the traveller turns round, and an accelerometer on board reads it. A clock's proper time is the length of its world line, ∫ dt/γ, and between two events the straight world line, the one a free body follows, is the longest. The traveller's account of the home clock uses the traveller's own lines of equal time, which swing round during the turnaround and sweep the home clock forward by more than six years at once; signals need no such lines, and flashes sent once a year by each twin arrive, by the Doppler factor, so that both count the same birthdays.

::: sim
[The twins](preset:TWIN_PARADOX) runs the trip with its turnaround at a steady proper acceleration (A13.27); the run reads {{eval:number(ch23.twin_clocks()[0].value, 6)}} ± {{eval:number(ch23.twin_clocks()[0].radius, 2)}} s for the traveller and {{eval:number(ch23.twin_clocks()[1].value, 6)}} ± {{eval:number(ch23.twin_clocks()[1].radius, 2)}} s for home, and `readings.simultaneous_reading` gives the traveller's lines of equal time.
:::

## The interval, and velocities that compose below c {#sec:interval}

One combination of an event's coordinates is the same in every frame. Between two events Δt and Δx apart,

s² = −(c Δt)² + Δx²  {#eq:interval}

takes the same value in both frames of equations {{num:eq:lorentz-x}} and {{num:eq:lorentz-t}}, as substituting and expanding shows: the cross terms in Δx Δt cancel, and γ²(1 − v²/c²) = 1. It is the *interval*. Negative, the two events can be joined by a body, and their order is the same in every frame: they are *timelike*. Zero, by light: *lightlike*. Positive, by nothing, and their order depends on the frame: *spacelike*. The door-shuttings of the barn are spacelike; the twins' parting and meeting are timelike, and the proper time between them is √(−s²)/c along the straight line.

A ball thrown forward at u from a train moving at v moves, by the Lorentz transformation differentiated,

w = (u + v)/(1 + u v/c²),  {#eq:compose}

which keeps every sum of speeds below c: 0.5 c on a train at 0.5 c gives {{eval:ch01.written(ch23.composed("0.5", "0.5"), ".6g")}} c, and light on any train gives c. Ten boosts of 0.5 c, each from the last frame, reach {{eval:number(ch23.ten_boosts()[1].value, 6)}} c: a quantity called the *rapidity*, φ = atanh(v/c), adds along a line as Galileo's speeds did, and the speed is c tanh φ, below c however many boosts are added.

::: sim
`lorentz.Boost`, `add_velocities` and `rapidity` in `physics/relativity/special/lorentz.py` carry events and velocities between frames with their ranges; the interval is `spacetime.minkowski`, of signature (−, +, +, +) (A13.2), and a Euclidean length of an event is refused. [Galileo's universe](preset:GALILEOS_UNIVERSE) keeps Galileo's rule at every speed, and its ether shift of {{eval:f'{ch23.galileo_shift()[0]:.2f}'}} fringe stands {{eval:ch23.galileo_shift()[1]}} beside Michelson and Morley's bound.
:::

::: proof Exact derivation of the Lorentz boost, interval invariance, and velocity composition
1. *Linearity and boost matrix.* Homogeneity of space and time requires that uniform motion in S map to uniform motion in S', so the transformation (x, t) ↦ (x', t') must be linear. Taking the origin of S' at x = v t fixes x' = γ (x − v t) for a speed-dependent scale factor γ(v). By reciprocity and spatial isotropy, reversing the relative velocity gives x = γ (x' + v t') with the same even function γ(v) = γ(−v).
2. *Invariance of light speed.* A light pulse emitted at the common origin travels along x = c t in S and x' = c t' in S'. Substituting both into the two relations yields c t' = γ (c − v) t and c t = γ (c + v) t'. Multiplying the two equations and cancelling c² t t' > 0 gives

c² = γ² (c² − v²)   ⟹   γ = (1 − v²/c²)^{−1/2}.

Solving x = γ (x' + v t') = γ² (x − v t) + γ v t' for t' using γ² − 1 = γ² v²/c² yields t' = γ (t − v x/c²).
3. *Interval invariance and velocity composition.* Squaring and subtracting directly gives

−(c Δt')² + (Δx')² = γ² [−(c Δt − β Δx)² + (Δx − β c Δt)²] = γ² (1 − β²) [−(c Δt)² + (Δx)²] = −(c Δt)² + (Δx)².

Taking differentials dx = γ (dx' + v dt') and dt = γ (dt' + (v/c²) dx') and dividing dx/dt with u = dx'/dt' immediately produces

w = dx/dt = (dx'/dt' + v) / (1 + (v/c²) dx'/dt') = (u + v) / (1 + u v/c²).

Setting u/c = tanh φ₁ and v/c = tanh φ₂ turns this into tanh(φ₁ + φ₂) = (tanh φ₁ + tanh φ₂)/(1 + tanh φ₁ tanh φ₂), proving that rapidities add linearly under collinear boosts.
:::

::: example ch24-doppler-muon Longitudinal relativistic Doppler shift and cosmic-ray muons
Suppose a receding galaxy emits the hydrogen-α line (rest wavelength λ₀ = 656.28 nm) while moving away along the line of sight at speed v = 0.60 c (β = 0.60, γ = 1.25). Wave crests are emitted at proper interval τ₀ = 1/ν₀ in the source frame. In the observer's frame, time dilation stretches the emission interval to Δt_emit = γ τ₀, and during that interval the source recedes by Δx = v Δt_emit = β c γ τ₀, adding an extra light-travel time Δt_travel = Δx/c = β γ τ₀ before the next crest reaches the telescope. The observed period is therefore

T_obs = Δt_emit + Δt_travel = γ (1 + β) τ₀ = τ₀ √((1 + β)/(1 − β)),

so λ_obs = λ₀ √((1 + 0.60)/(1 − 0.60)) = λ₀ √(1.60/0.40) = 2.00 λ₀ = 1312.56 nm—shifted completely out of the visible red into the near infrared (redshift z = (λ_obs − λ₀)/λ₀ = 1.00).

For a cosmic-ray muon produced at altitude H = 10 km travelling straight downward at β = 0.995 (γ = 1/√(1 − 0.995²) = 10.013), the coordinate flight time is Δt = H/(β c) = 33.52 μs, whereas the muon's proper flight time is Δτ = Δt/γ = 3.348 μs—just 1.52 mean lives (τ_μ = 2.197 μs), allowing e^{−1.52} ≈ 22 per cent to reach sea level instead of the Newtonian e^{−15.26} ≈ 2.4 × 10⁻⁷.
:::

The postulates have now remade the clock, the ruler and the moment, and every measurement of them agrees. They have not yet touched the laws of motion. Newton's second law, given a steady force, still sends the electron of the opening past c, since nothing in m a = F knows of the speed of light. William Bertozzi{{index:Bertozzi, William}} timed electrons over 8.4 m in 1962 and found that thirty times the energy, 15 MeV against 0.5 MeV, raised v²/c² only from 0.752 to 1.0.[@bertozzi1964speed, 552–553] What momentum and energy must become, so that every frame agrees on their conservation and no body is pushed past c, is the question of {{ref:ch:25}}.

## Problems

::: problem ch24-p1 derivation
Show that two consecutive Lorentz boosts along the x axis with rapidities φ₁ and φ₂ combine into a single boost of rapidity φ₁ + φ₂ by multiplying the two 2 × 2 matrices [[cosh φ, −sinh φ], [−sinh φ, cosh φ]] acting on (c t, x)ᵀ.
::: shows
Direct matrix multiplication yields cosh φ₁ cosh φ₂ + sinh φ₁ sinh φ₂ = cosh(φ₁ + φ₂) on the diagonal and −(sinh φ₁ cosh φ₂ + cosh φ₁ sinh φ₂) = −sinh(φ₁ + φ₂) off the diagonal, establishing the one-parameter hyperbolic rotation group SO⁺(1, 1).
:::

::: problem ch24-p2 derivation
Derive the relativistic transverse Doppler shift for a source moving strictly perpendicular to the line of sight in the receiver's frame (cos θ_obs = 0), and verify that the received frequency is strictly redshifted by ν_obs = ν₀ / γ even though the radial velocity is zero.
::: shows
Because the source distance is stationary at closest approach, successive wavefronts travel equal distances to the receiver, so the arrival interval equals the dilated emission interval γ τ₀, giving ν_obs = ν₀ / γ = ν₀ √(1 − β²).
:::

::: problem ch24-p3 conceptual
Two events occur at (c t₁, x₁) = (0, 0) and (c t₂, x₂) = (3 m, 5 m) in frame S. Compute the spacetime interval s² between them, find the boost velocity v/c of an inertial frame S' in which both events are simultaneous, and determine their spatial separation Δx' in S'.
::: shows
s² = −3² + 5² = +16 m² > 0 (spacelike). Setting Δt' = γ(Δt − v Δx/c²) = 0 gives v/c = (c Δt)/Δx = 3/5 = 0.60 c, with γ = 5/4 and Δx' = √s² = 4 m.
:::

::: problem ch24-p4 derivation
A star lies at polar angle θ from the direction of motion of a spacecraft moving at speed β = v/c relative to the star's rest frame. Transform the null wave four-vector (ω/c, k cos θ, k sin θ, 0) to prove the relativistic aberration formula cos θ' = (cos θ − β) / (1 − β cos θ), and show that as β → 1 nearly the entire celestial sphere crowds into a narrow forward cone of half-angle ~ 1/γ (relativistic beaming).
::: shows
Transforming k'_x = γ(k_x − β ω/c) and ω'/c = γ(ω/c − β k_x) with ω = c k gives cos θ' = k'_x / (ω'/c) = (cos θ − β)/(1 − β cos θ). For θ = π/2 (the hemisphere boundary), cos θ' = −β gives sin θ' = 1/γ, so half the sky collapses inside opening angle ~ 1/γ.
:::

::: problem ch24-p5 estimate
A spaceship accelerates from rest with constant proper acceleration a₀ = g = 9.81 m/s² (feeling comfortable Earth gravity on board). Show that its rapidity grows linearly with proper time as φ(τ) = a₀ τ / c, its coordinate time is t(τ) = (c/a₀) sinh(a₀ τ/c), and its distance travelled is x(τ) = (c²/a₀) [cosh(a₀ τ/c) − 1]. How far does it travel in τ = 10 years of shipboard proper time?
::: shows
In the instantaneous rest frame dφ = dv'/c = (a₀/c) dτ, so φ = a₀ τ/c; integrating dt = cosh φ dτ and dx = c sinh φ dτ gives the stated formulas. With c/a₀ ≈ 0.969 yr and a₀ τ/c ≈ 10.32, cosh(10.32) ≈ 15 150, yielding x ≈ 14 700 light-years!
:::

## Further reading

- A. A. Michelson and E. W. Morley, "On the Relative Motion of the Earth and the Luminiferous Ether", *American Journal of Science* 34 (1887), 333–345: the instrument, the readings and the conclusion.
- A. Einstein, "Zur Elektrodynamik bewegter Körper", *Annalen der Physik* 17 (1905), 891–921: the two postulates and their consequences, in English as "On the Electrodynamics of Moving Bodies".
- D. H. Frisch and J. H. Smith, "Measurement of the Relativistic Time Dilation Using μ-Mesons", *American Journal of Physics* 31 (1963), 342–355: the muons of Mount Washington, with every count.
- J. Bailey and others, "Measurements of Relativistic Time Dilatation for Positive and Negative Muons in a Circular Orbit", *Nature* 268 (1977), 301–305.
- E. F. Taylor and J. A. Wheeler, *Spacetime Physics* (2nd ed., Freeman, 1992): the spacetime diagram, the interval and the twins worked at length.
