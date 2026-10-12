# Tier 9: the spring, the swing, and a push that takes time

Tier 8's joint holds a block rigidly, and every body from Tier 6 on passes a push from one end to the other within the step the push is applied. A real block bounces on a spring, and a real slinky let go at its top keeps its bottom still for about a quarter of a second, until the news of the release arrives: 0.27 ± 0.01 s for the slinky Cross and Wheatland filmed (R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051, 2012). Tier 9 adds the spring as a force between bodies, Hooke's law, the first term of any smooth potential near its minimum; damping by a force against the velocity; a driving force, resonance, and resonance's counterfeit, self-excitation; a chain of masses on springs, which carries a push at a finite speed, the speed of sound of the continuum it approaches; and a string, the first field with a state of its own. With the chain the engine can say what a rigid body is: the limit of an elastic body whose speed of sound grows without bound, and how far the limit is from the truth.

## Scope

In. A spring between two bodies or a body and a fixed point, F = −k (ℓ − ℓ₀) along the line between them, with a cubic term where a scene asks; a dashpot, F = −b v along its line, and drag, −b v on a body; a driving force F₀ cos(Ωt + φ); a chain of masses joined by springs, with its normal modes as its calculator; an ideal slinky; contact by a spring, by Hooke's law or Hertz's, F ∝ x^(3/2); a string on a grid, stepped by leapfrog; a body's material, its bar speed of sound and the rigid limit's band; the arithmetic-geometric mean and the exact period of a finite swing.

Out, until a later tier. The double pendulum's equations, which need both rods' tensions as unknowns (Tier 10's Lagrangian, the trigger below); a gas's stiffness and the ratio of its heat capacities (Tier 12); a speed of sound bounded by the speed of light from relativity (Tier 13b; Tier 9 enforces the bound as A9.26 and lets a scene bend it).

## The lesson

### Units

A stiffness k is a force per metre of stretch, N/m = kg/s². A damping coefficient b is a force per unit of velocity, N s/m = kg/s. An angular frequency ω is in rad/s, which is 1/s, and a frequency f = ω/(2π) in Hz. The combination √(k/m) has the unit √((kg/s²)/kg) = 1/s: a spring and a mass make a clock, and nothing else in the pair has a time in it.

### Why Hooke's law is everywhere

Take any body at rest in balance, a block on a spring, a bob below its pivot, an atom in a crystal. Its potential energy U(x) has a minimum at the balance x₀, so U′(x₀) = 0 and U″(x₀) ≥ 0. Taylor's theorem with the remainder gives, for a displacement δ = x − x₀,

U(x) = U(x₀) + ½ U″(x₀) δ² + R, |R| ≤ max|U‴| |δ|³ / 6,

and the force −U′(x) = −U″(x₀) δ + R′ with |R′| ≤ ½ max|U‴| δ². Near any minimum, every force is Hooke's, with k = U″(x₀), and the error of Hooke's law grows as the square of the displacement. That is why one law describes springs, pendulums, bridges and molecules: it is what every smooth potential looks like near its bottom (A9.1, A9.23).

A spring F = −k x − c x³ with k = 100 N/m and c = 10⁴ N/m³ shows the limit fail. The cubic term is 10⁻⁴ of Hooke's at 1 mm and equals it at 10 cm. Its exact period, by the arithmetic-geometric mean below, is 3.75 × 10⁻⁵ shorter than the harmonic 0.628319 s at 1 mm, and 24.1% shorter at 10 cm.

What breaks without it. With k below zero the balance is a maximum, and a body nudged off it leaves as cosh √(|k|/m) t. In a universe that allows it ([Springs that push away](preset:NEGATIVE_STIFFNESS)) a 1 kg block on −100 N/m nudged 1 mm is 74.2099 mm out at 0.5 s, its energy kept at −5 × 10⁻⁵ J the whole way. Matter that holds a shape sits at minima of its energy, so its springs pull back.

A negative mass on a positive spring has the same k / m below zero. In [A negative mass on a spring runs away](preset:NEGATIVE_MASS_ON_A_SPRING), a universe that bends A2.2, a −1 kg block on 100 N/m let go 1 mm out runs away as 1 mm cosh 10t, 74.2 mm by 0.5 s, its kinetic energy −0.275 J beside the spring's +0.275 J, the sum kept at 5 × 10⁻⁵ J. ω₀ = √(k / m) has no real value, so the scene gives it no calculator.

### The spring

A 1 kg block hung from a 100 N/m spring in the Earth's pull rests where the spring's pull meets its weight. Pulled 0.1 m below that place and let go, it swings about it as x = −0.1 cos ωt m, with ω = √(k/m) = 10 rad/s and a period 2π/ω = 0.62832 s: the weight moves the centre of the swing and leaves its period as it was, since a constant force shifts the minimum of ½ k x² − m g x and leaves its curvature alone. [A block bounces on a spring](preset:SPRING_AND_MASS) runs it beside its closed form, checked every step (A9.25).

### Damping

A dashpot's force −b v takes energy at the rate b v². Newton's second law, m ẍ = −k x − b ẋ, with γ = b/(2m) and ω₀ = √(k/m), has the solutions e^(λt) with λ = −γ ± √(γ² − ω₀²). Three regimes follow. Below critical, γ < ω₀, the block rings down at ω_d = √(ω₀² − γ²) inside the envelope e^(−γt). At γ = ω₀ the two roots meet, and the motion is (x₀ + (v₀ + γ x₀) t) e^(−γt), the fastest return with no overshoot. Above it, both roots are real and negative, and the block creeps back. The engine decides the regime on the range of γ − ω₀, and where that range holds zero it uses the series in (γ² − ω₀²) t² that is valid on both sides (A9.15).

With m = 1 kg and k = 100 N/m the critical damping is 2√(k m) = 20 kg/s. [Damped three ways](preset:DAMPED_THREE_WAYS) runs 4, 20 and 50 kg/s side by side: the first rings down inside e^(−2t), the second returns with no overshoot, the third creeps. The heat the dashpots make, summed by the trapezoid over each step, balances the energy the blocks lose (A9.18).

### Driving and resonance

A force F₀ cos Ωt at the block's own frequency, Ω = ω₀ = 10 rad/s, does work on every swing, in step with the velocity. The undamped swing grows without bound, x = (F₀/(2mω₀)) t sin ω₀t, by F₀/(2mω₀) = 0.05 m each second. Off resonance, at Ω = 8 rad/s, the drive and the swing drift in and out of step: the swing beats, within 2F₀/(m(ω₀² − Ω²)) = 0.0556 m, once every 2π/(ω₀ − Ω) = π s. [Driven at its own frequency](preset:RESONANCE) runs both; the drives' work and the blocks' energy agree within their ranges (A9.4, A9.18).

### Resonance's counterfeit

Two famous bridges are told as resonance and were something else. On 10 June 2000 the Millennium Bridge in London swayed sideways under its opening crowd. Its south span's first lateral mode, as measured, is at 0.80 Hz (Dallard et al., 2001, p. 33). Arup's tests found that each walker on a swaying deck pushes sideways in step with the deck's velocity, a damping of −300 N s/m per walker (Dallard et al., p. 27). With N walkers standing at the mode's antinode the net damping is c − N c_w, and the sway grows from any small start once N passes 2ζωM / c_w; Dallard's N_L = 8πfMζ/k (pp. 27–28), for walkers spread evenly over a sinusoidal mode, is twice that. No outside rhythm drives it: the deck feeds itself through the walkers, and its growth is exponential, where a drive at resonance grows a swing linearly. [The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD) runs 120 walkers, below the model's threshold of 161, and 200 above it: the first sway dies to 4.76 mm in 60 s, the second grows to 20.1 mm. [The Millennium Bridge as measured](preset:MILLENNIUM_BRIDGE_AS_MEASURED) takes Dallard et al.'s south span instead, at 0.80 Hz, 160 t and 0.6 to 0.8% damping: their limiting number is 64 to 86 walkers, and the opening day's 1.3 to 1.5 walkers per m² over the span, if spread evenly, was 6.5 to 10 times that.

The Tacoma Narrows bridge twisted itself apart on 7 November 1940, its twist timed by Farquharson at 12 cycles a minute, 0.2 Hz. The vortices a steady wind sheds came at about 1 Hz, five times the mode's frequency, and a drive at 5ω₀ moves a mode by F₀/k × 1/(1 − 25), a twenty-fourth of its static twist. What fed the twist was the wind's push in step with the twisting rate itself, a damping below zero: flutter (Billah and Scanlan, 1991). [Tacoma Narrows twists](preset:TACOMA_TWIST) runs the three cases: the vortex-driven deck barely moves, the wind-fed one grows by e^(0.0187 t), and one damped eight times harder dies. The engine allows a damping below zero only where the scene names the outside source that feeds it, and the Laws table flags the energy as fed from outside (A9.3).

### Why the period does not care, and when it does

A pendulum of length L obeys θ̈ = −(g/L) sin θ. Its period depends on L and g alone by dimensions: the only time they make is √(L/g). For small swings sin θ ≈ θ and T₀ = 2π √(L/g) whatever the arc, Galileo's isochronism. For a finite swing the energy gives the exact period,

T = (2T₀/π) K(sin(θ₀/2)),

with K the complete elliptic integral of the first kind. Gauss's arithmetic-geometric mean computes it: start with a₀ = 1 and b₀ = cos(θ₀/2), and step a₍ₙ₊₁₎ = (aₙ + bₙ)/2, b₍ₙ₊₁₎ = √(aₙ bₙ). Every bₙ is at most the mean M and every aₙ at least it, and the gap squares each step, so in five or six steps the bracket [bₙ, aₙ] is narrower than a double's rounding. Then T/T₀ = 1/M(1, cos(θ₀/2)) exactly, with the bracket as its range (A9.23, engine/tier9_oscillation/elliptic.py).

| θ₀ | T / T₀ |
|---|---|
| 2° | 1.00008 |
| 30° | 1.01741 |
| 80° | 1.13749 |

Galileo wrote that two pendulums of one length, swung through 80° and through a few degrees, keep the same count (Discorsi, 1638; Drake, Isis 66, 1975). [Galileo's pendulums at 80 and 2 degrees](preset:GALILEO_AT_EIGHTY_DEGREES) runs both on stiff cords in the Earth's pull, g = 9.82022 m/s². The wide bob's crossings give a period of 2.2810 ± 0.0005 s, holding the exact 2.28070 s; the narrow bob's give 2.0055 ± 0.0005 s, holding the exact 2.00518 s and the harmonic 2.00502 s alike. The wide pendulum falls a whole swing behind after 7.28 swings. Every check in Tier 9 that sets a linear frequency beside a finite swing states its amplitude correction, exact by the mean where it applies (A9.23).

### Waves, from Newton's second law

N equal masses m, a apart, joined by springs of stiffness k. Newton's second law on mass j, for displacements uⱼ along the line, is

m üⱼ = k (uⱼ₊₁ − uⱼ) − k (uⱼ − uⱼ₋₁).

Try uⱼ = A cos(q j a − ωt): the law gives m ω² = 2k (1 − cos qa) = 4k sin²(qa/2), so

ω(q) = 2 √(k/m) |sin(qa/2)|,

the chain's dispersion relation. For waves long beside the spacing, qa ≪ 1, sin(qa/2) ≈ qa/2 and ω = a √(k/m) q: every long wave travels at one speed, v = a √(k/m). A pulse travels at the group speed dω/dq = a √(k/m) cos(qa/2), which falls short of v by at most (qa)²/8 of itself, since 1 − cos x ≤ x²/2. No wave travels above ω_max = 2√(k/m), which is also the bound on Verlet's step: ω_max dt < 2 (A9.7).

Fixed walls or free ends pick out standing waves, the normal modes. With both ends free, ω_n = 2√(k/m) sin(nπ/(2N)), with shapes cos(nπ(2j − 1)/(2N)); with both fixed, ω_n = 2√(k/m) sin(nπ/(2(N + 1))). The shapes are orthogonal, so a state's share in each mode is its projection, and the sum of the modes, each a harmonic closed form, is the chain's calculator (A9.16).

A thin bar is such a chain with k a = E A and m/a = ρ A, so its sound travels at v = √(E/ρ), the bar speed: 5200 ± 50 m/s for mild steel (CRC Handbook, V_ext, its printed precision read as a rectangular bound, σ = 28.9 m/s). [A pulse along a chain](preset:CHAIN_WAVE_SPEED) builds chains of 10 and 25 masses over 5 m with k a = 25 N and μ = 1 kg/m: the push crosses at 5.34 and 5.04 m/s, nearer the continuum's 5 m/s the finer the chain. [How many beads make a bar](preset:A_MILLION_BEADS) asks the same of a steel bar's note: 6 beads ring at 2570.40 Hz, 24 at 2598.14 Hz, against c/(2L) = 2600 Hz, the shortfall at most (π/(2N))²/6. A million beads would miss by 4.11 × 10⁻¹³, and stepping them through one ring would take 1,270 years at the engine's speed: the continuum is the calculator for a chain too fine to step.

### A push takes time

A push on one end of a chain reaches mass j near j a / v. A rigid body, as Tiers 6 to 8 build it, passes the push to every point within the step: its speed of sound is infinite (A6.14, A7.21). Tier 9 simulates both and can say how far apart they are.

The falling slinky. A slinky hung from its top carries, at a point with a mass fraction ξ of the slinky below it, a tension M g ξ. Let go, the top falls and the turns collapse onto it, but below the collapse front the tension is still the weight below, so every turn there is in balance and stays still. For an ideal slinky, of zero rest length, the lump at the front carries the whole weight's impulse, M g t, and the front reaches the bottom at t_c = √(M/(3k)). [The falling slinky](preset:FALLING_SLINKY): 0.25 kg and 1 N/m, the bottom still until 0.2885 ± 0.0005 s against the continuum's 0.2887 s, while a rigid body's bottom falls 0.409 m in that time.

The time does not depend on g. The pull stretches the slinky in proportion to g and drives the front's lump in proportion to g, and the two cancel. With the slinky's lowest period hanging, T₀ = 4√(M/k), the collapse time is T₀/√48. [A slinky dropped on the Moon](preset:SLINKY_ON_THE_MOON) takes Cross and Wheatland's plastic slinky, 48.7 g with T₀ = 1.77 s, to the Moon: it hangs a sixth as long as on the Earth, and its bottom waits 0.25525 ± 0.00025 s, holding T₀/√48 = 0.255477 s, against the 0.27 ± 0.01 s filmed on the Earth, 1.45 σ apart: they agree.

The rigid body as a limit, with its error proven. Take a uniform bar of length L, mass M, sound speed c, and the crossing time τ = L/c. Its displacement u(s, t) obeys the wave equation u_tt = c² u_ss, free at the far end.

Pushed from rest by a steady force F at one end, so that the rigid bar would move as ½ a t², a = F/M: write u = ½ a t² + φ(s) + w(s, t). The quasi-static profile φ carries the push, φ″ = a/c² with φ′(0) = −aL/c² and φ′(L) = 0, so φ = a(s − L)²/(2c²) less its mean, and max|φ| = aL²/(3c²). The rest, w, starts at −φ and at rest, with free ends; by d'Alembert's formula it is the mean of two copies of its start running apart, reflected at the ends, so it never leaves the range of −φ. Then every point stays within 2 max|φ| = (2/3) a τ² of the rigid motion, and its velocity within c max|φ′| = a τ. (The two ranges are lopsided, φ from −aτ²/6 to aτ²/3, and a sharper count gives ½ a τ²; the engine declares the simpler (2/3) a τ², which holds both.)

Struck by a blow that gives the bar the velocity Δv: the blow's velocity pulse crosses the bar and reflects, and each point's displacement from the rigid motion is the running integral of the pulse less Δv, a sawtooth within the pulse's area over the bar, Δv τ. Every point stays within Δv τ of the rigid motion (A9.14).

As c grows without bound both bands vanish as τ²  and τ: the rigid body is the limit, and the error of the limit is proven for a bar. Set beside a step: the steady push's band (2/3) a τ² is below forward Euler's own truncation ½ a dt² when τ < (√3/2) dt. At dt = 1 ms in mild steel, a body shorter than 0.87 c dt = 4.5 m is rigid within the integrator's error; a slinky is rigid at no usable step. [A steel bar pushed at one end](preset:STEEL_ROD_PUSHED) builds a 1 m, 1 kg bar of 20 cells of 5 cm, a 50 g mass at each cell's centre joined by springs of k = E A/a, and pushes one end with 1000 N: its far mass, 2.5 cm short of the end, moves its first micrometre at 188.5 ± 1.9 µs, as sound reaches it at 187.5 µs, and every mass keeps within 17.68 µm of the rigid bar, inside ½ a τ² = 18.49 µm and the proven 24.65 µm. A body given a material in the Scene carries τ and, after each contact, the band Δv τ in its record; a body with no material is flagged rigid by assumption (A9.20, A7.21).

What breaks without the bound c. In our universe no speed of sound reaches the speed of light (A9.26): the fastest in the engine's dataset, aluminium's bulk wave at 6420 m/s, is 2.1 × 10⁻⁵ c. [A rod to the Moon, its sound faster than light](preset:SOUND_FASTER_THAN_LIGHT) bends the bound: a rod of 384,400 km carrying sound at 10 c, struck at one end, moves its far end at 0.1235 ± 0.0005 s, while light takes 1.28 s and the sound of steel 20.5 hours. Newton's laws are all kept. A frame moving along the rod faster than c²/u = 0.1 c sees the far end move before the strike, at t′ = γ L (1/u − w/c²): −0.592 s at w = 0.5 c. Causes would follow their effects. The rigid bodies of Tiers 6 to 8 are this rod at u without bound, harmless in Newton's world and forbidden in Einstein's.

### A collision that takes time

Tier 7's impulse acts in no time. A real contact is a stiff spring that pushes for a while and cannot pull (A9.12). Two elastic spheres press on each other by Hertz's law, F = (4/3) E* √R x^(3/2), and a Hooke contact by F = k x. With no other force a Hooke contact lasts π√(m*/k), half a swing of the reduced mass. In a pull g, a body arriving at v is in harmonic motion about the place where the spring holds its weight, and the contact lasts (π + 2 atan(g/(ωv)))/ω, ω = √(k/m*). [A ball on a soft floor](preset:SOFT_FLOOR): 1 kg dropped 0.5 m onto 1000 N/m stays in contact 0.1056 s, 6.3% longer than π√(m/k) = 0.0994 s. The instant bounce is the limit of a floor whose stiffness has no bound, and during the contact the ball moves at most |v|τ and other forces change its velocity by at most |a|τ: the error Tier 4's and Tier 7's instant impulses leave out (A4.5, A7.5).

Two equal balls exchange their velocities exactly, whatever the law of their contact: in one dimension, momentum and kinetic energy kept leave no other answer. Three do not: the push reaches the far ball as a wave whose tail drags the middle ball along. [A Newton's cradle on springs](preset:SPRINGY_NEWTONS_CRADLE): three balls part at (−0.130, 0.150, 0.980) v under Hooke's law and (−0.071, 0.076, 0.995) v under Hertz's, whose stiffening contact keeps the pulse compact.

Collisions that take time. A rigid collision is one impulse in no time; a real one is a force spread over a contact time, and the rigid answer holds when the contact outlasts sound's crossing of the bodies. In [Rigid against deformable](preset:RIGID_AGAINST_DEFORMABLE) two 25 mm steel balls meet at 1 m/s through Hertz's contact: it lasts t_c = 2.94324 d_max / u = 76.7 µs, peaks at 1540 N, and the balls leave with the rigid velocities, the struck ball trailing a rigid one by 38.1 µm, within the bound u t_c. A short steel bar striking a bar twice its length, the contact as stiff as the bars, lasts as long as sound takes to cross the striker and back: the striker's centre of mass leaves at −0.038 m/s where rigid bars give −1/3 m/s, and 46% of the energy stays in the bars as vibration, Saint-Venant's half for continuous bars.

A cradle of steel. In [A cradle of steel balls](preset:STEEL_CRADLE) five 25 mm steel balls struck at 0.5 m/s with Hertz's contacts and 0.1 mm gaps pass the blow as four clean exchanges of 88 µs each, the last ball leaving at 0.499999 m/s, as rigid balls do. Touching, they share it: (−0.0711, −0.0303, −0.0145, 0.127, 0.9888) u, ball 5 carrying 97.77% of the energy, the spread that makes a real cradle's row swing together after a minute.

A stack of balls. In [A tennis ball on a basketball](preset:BALL_STACK) the pair falls 1 m. Apart, so that they meet after the basketball's bounce, the tennis ball rises 6.04 m above its release, the rigid order's (3 m₁ − m₂)² / (m₁ + m₂)² = 7.04 m above their meeting place less the pull's share during the contacts. Touching, the floor's 9.9 ms contact and the balls' 5.1 ms contact overlap and it gains 1.46 m; with the balls' contact a hundred times stiffer the stack bounces as one body and the tennis ball gains 5.2 mm. Every contact is elastic: the ratio of contact times alone shares the energy.

A crumple zone. The wall's impulse on a car is fixed by its momentum; its front sets the time. In [A crumple zone](preset:CRUMPLE_ZONE) a 1500 kg car at 56 km/h meets a wall through an elastic front: one of 3.6 × 10⁷ N/m crushes 0.100411 m and peaks at 245.7 g, one of 10⁶ N/m crushes 0.602464 m over 61 ms and peaks at 40.96 g, a_max = u² / d_max. A front that holds a constant force over the same crush would give u² / (2d) = 20.5 g. The plastic crush of a real front, which keeps the energy, is left out: the elastic fronts give it back.

### Drag that grows as the square of the speed

A small sphere crawling through oil feels Stokes's drag, proportional to its speed; a globe falling 220 ft through air, a bladder or a skydiver does not. Their drag grows as the square of the speed, and a dashpot's −b v gives the wrong terminal speed for any b that serves two weights. Newton found this himself: in Book II of the *Principia* he set the resistance of a globe in a fluid proportional to the fluid's density, the globe's cross-section and the square of its speed, and tested it by dropping glass globes and bladders from the dome of St Paul's in 1710 and 1719.

The force. Air that moves past a body pushes on every patch of its surface, with a pressure and a shear; the drag is their sum over the surface, an integral over a continuum of air. That model holds while the mean free path of air's molecules, about 68 nm, is small beside the body: for a globe 5 inches across the ratio, the Knudsen number, is 5 × 10⁻⁷. Dimensional analysis fixes the form. The drag can depend on the air's density ρ, its viscosity μ, the speed v and the body's size L; the one combination with the units of a force that does not involve μ is ρ v² L², and μ enters through a single pure number, the Reynolds number Re = ρ v L/μ. So F = ½ ρ v² A C_d(Re), with A the cross-section and C_d a pure number for each shape. Its direction is against the motion, so as a vector

    F = −½ ρ C_d A |v| v = −κ |v| v,    κ = ½ ρ C_d A,

a scalar, −κ |v|, times the velocity vector (A9.27). Its power is F · v = −κ |v|³, always below zero: the drag turns the motion's energy to heat, and the Scene books that heat (A9.18).

The regime. For a smooth sphere C_d is a measured function of Re. Below Re ≈ 1 it is Stokes's 24/Re and the drag is linear; between about 10³ and 2 × 10⁵, the Newton regime, it stays within 0.39 to 0.48 (Morrison's correlation of Schlichting's data), and holding it constant is A9.27's idealization; near 3 × 10⁵ the boundary layer turns turbulent, the wake narrows and C_d falls to about 0.1, the drag crisis. Outside the span the run flags the span with its Reynolds numbers and keeps the constant C_d it was given (A9.28).

The fall. Under a steady pull W (the weight, less the air's lift ρ V g where the scene names it), with mass m, Newton's second law along the fall is m dv/dt = W − κ v². The right side is zero at the terminal speed v_t = √(W/κ), for a weight m g with no lift v_t = √(2 m g/(ρ C_d A)). With a₀ = W/m and s = a₀ t/v_t, separating the variables,

    dv/(v_t² − v²) = (a₀/v_t²) dt,   (1/v_t) artanh(v/v_t) = a₀ t/v_t²,   v = v_t tanh(s),

and integrating tanh, x = (v_t²/a₀) ln cosh(s). The time to fall h from rest inverts the second: t = (v_t/a₀) arccosh(e^u) with u = a₀ h/v_t² = κ h/m. For s ≫ 1, ln cosh s = s − ln 2 + O(e^(−2s)), so x = v_t t − (v_t²/a₀) ln 2: the terminal speed's distance less a fixed lead, which is Newton's own rule ("subduct 1,3863 F", with F = v_t²/(2a₀)). In the run the body is stepped by Tier 9's world under velocity Verlet, the drag at the step's end taken at a predicted velocity, and the reading sets its speed beside v_t tanh(s) at every moment, over every value the planet's pull took on the way down. The closed form's ranges are carried through the corners of its inputs, since the time grows with κ and m and shrinks with W.

Newton's C_d. His Prop. 38 gives a globe in a continuous fluid a resistance equal to the force that would take away its motion while it moves 8/3 of its diameter, scaled by the fluid's density over the globe's: F = ρ (π d²/16) v², which is C_d = ½. A smooth sphere in the Newton regime has 0.4 to 0.5. [Newton's globes](preset:NEWTONS_DROPS_FROM_ST_PAULS) sets his reduction of 1710 beside the run: the air globes' lags behind their quicksilver partners, 4.0 to 4.5 s, agree with his C_d = ½ in five pairs of six (the third in tension at 3.0001σ, on the line) and ask a C_d of 0.52 to 0.55; a smooth sphere's 0.39 to 0.42 falls 0.7 s short, and no drag 4 s short. [Desaguliers's bladders](preset:NEWTONS_BLADDERS_FROM_THE_LANTERN) agree with Newton's theory for four of five, the fifth the wrinkled one he says was retarded. σ there comes from Newton's stated timing and is used with caution: the table's release and the bladders' flutter only lengthen the times, by amounts nobody recorded. [A skydiver](preset:SKYDIVER_REACHES_TERMINAL_SPEED) nears 55 m/s within 15 s, beside the same jumper in a vacuum at 196 m/s after 20 s.

### The string

A string under tension T with mass per length μ is the chain's continuum: u_tt = c² u_xx with c = √(T/μ). On a grid of spacing Δx stepped at Δt, the leapfrog scheme u₍ⱼ₎ⁿ⁺¹ = 2u₍ⱼ₎ⁿ − u₍ⱼ₎ⁿ⁻¹ + r²(u₍ⱼ₊₁₎ⁿ − 2u₍ⱼ₎ⁿ + u₍ⱼ₋₁₎ⁿ) is stable for the Courant number r = c Δt/Δx at most 1, and at r = 1 it is d'Alembert's solution on the nodes exactly: u₍ⱼ₎ⁿ⁺¹ = u₍ⱼ₊₁₎ⁿ + u₍ⱼ₋₁₎ⁿ − u₍ⱼ₎ⁿ⁻¹, two copies of the start running apart one node a step (A9.8, A9.9). The string's displacements are floats with one rounding radius, which at r = 1 grows by at most one rounding a step. Plucked at p, its shape is a sum of harmonics sin(nπx/L), each with the weight sin(nπp/L)/n². [A string plucked at a fifth](preset:PLUCKED_AT_A_FIFTH): a 0.65 m string plucked at L/5 keeps its 5th, 10th and 15th harmonics silent, and every node keeps to d'Alembert's solution. Its slopes are read every step, and outside |∂u/∂x| ≤ 0.1 the linear wave equation is flagged (A9.11).

## The simulation

A spring, a dashpot, drag or a drive acts on point bodies with a mass, named, added or taken away at any moment; each change begins a new stretch for the laws and the closed forms (A9.17). The bodies they hold are stepped together by Tier 9's world under the scene's integrator. A body held alone on one line by springs and dashpots to fixed points carries the damped, driven oscillator's closed form, checked every step against its ranges (A9.25). A chain carries its normal modes, read by Scene.chain_modes. A string steps on the scene's clock, whose step must be its own (A9.8). A wave's arrival is a watch on a body's displacement (A9.22). The energy account books the springs' stored energy, the heat of dashpots, drag and meetings, and the drives' work (A9.18).

In the sandbox the Springs page lists every spring's stiffness, rest length, length, stretch, tension, energy and provenance, each chain's lowest modes and each string's Courant number and energy; its controls add a spring between two bodies and take one away. The plane and solid views draw every spring as a coil, blue while it pulls and red while it pushes, contact springs dashed, and every string through its nodes.

### Every scenario, and the preset that shows it

| Scenario | Preset |
|---|---|
| A block on a spring beside its closed form | SPRING_AND_MASS |
| Under, critical and over damping | DAMPED_THREE_WAYS |
| Resonance and beats | RESONANCE |
| A pulse's speed on chains of two spacings | CHAIN_WAVE_SPEED |
| A chain's lowest note against the bar's | A_MILLION_BEADS |
| The falling slinky | FALLING_SLINKY |
| The falling slinky on the Moon, against the film | SLINKY_ON_THE_MOON |
| A steel bar against the rigid body | STEEL_ROD_PUSHED |
| Contact springs, Hooke's and Hertz's | SPRINGY_NEWTONS_CRADLE |
| A contact that takes time | SOFT_FLOOR |
| Rigid against deformable: Hertz's balls, Saint-Venant's bars | RIGID_AGAINST_DEFORMABLE |
| A cradle of steel balls, rigid, with gaps and touching | STEEL_CRADLE |
| A tennis ball on a basketball, the contacts' timing | BALL_STACK |
| A crumple zone: the front sets the time | CRUMPLE_ZONE |
| A string at r = 1 | PLUCKED_AT_A_FIFTH |
| The exact period of a finite swing | GALILEO_AT_EIGHTY_DEGREES |
| Self-excitation by walkers | MILLENNIUM_BRIDGE_CROWD |
| Flutter against vortex resonance | TACOMA_TWIST |
| A stiffness below zero (A9.1 bent) | NEGATIVE_STIFFNESS |
| A speed of sound above c (A9.26 bent) | SOUND_FASTER_THAN_LIGHT |

## Assumptions

Engine: A9.27 air drag as the square of the speed, a smooth sphere's C_d held constant between Re = 10³ and 2 × 10⁵ (a re-opening, below); A9.1 Hooke's law, its stiffness surely positive in our universe and bendable to either sign; A9.2 a spring has no mass; A9.3 damping is linear, below zero only where the scene names its source; A9.4 a drive comes from outside; A9.5 exp and log with proven ranges; A9.6 a linear oscillator's truncation proven; A9.7 a step past the stable limit refused; A9.8 the string a field with a state of its own; A9.9 the Courant number at most 1; A9.10 a string's ends fixed, free or joined; A9.11 small slopes; A9.12 a contact spring pushes and cannot pull; A9.13 masses that meet stick; A9.14 the rigid body the limit of an elastic one; A9.15 damping's regime decided on ranges; A9.16 a chain's normal modes its calculator; A9.23 the linear model the small-amplitude limit.

Simulation: A9.28 a drag outside its regime flagged, and the run going on; A9.17 springs named and changed at any moment; A9.18 the springs' energy account; A9.19 a string's energy read; A9.20 a body's material gives its speed of sound; A9.21 a parameter measured with its source, or labelled chosen; A9.22 a wave's arrival a watch; A9.24 a harmonic closed form only where the law is linear, so that no finite swing is checked against a linear formula (a cubic spring has none; the planned widening of a harmonic stretch by its amplitude correction is not built, since no stretch needs it); A9.25 a body on springs on a line keeps to the oscillator's closed form; A9.26 a speed of sound below the speed of light, bendable.

Each is cited on the line of its check, and tests/test_tier9_assumptions.py and tests/test_tier9_scene.py find every citation.

## Measured and logged

### Measured data

| Figure | Value | Source | Used by |
|---|---|---|---|
| Mild steel's bar speed | 5200 ± 50 m/s (bound), σ = 28.9 m/s | CRC Handbook, "Speed of sound in various media", V_ext | STEEL_ROD_PUSHED, A_MILLION_BEADS, SOUND_FASTER_THAN_LIGHT |
| Slinky B's mass, period, collapse time | 48.7 g; 1.77 s; 0.27 ± 0.01 s | Cross and Wheatland (2012), Tables I and III, section IV C | SLINKY_ON_THE_MOON |
| Millennium Bridge, lateral modes (centre, south, north) | 0.48, 0.80, 1.03 Hz (no uncertainty printed); damping 0.6 to 0.8% measured, 0.5% assumed in design | Dallard et al. (2001), Table 3, p. 33; p. 21 | MILLENNIUM_BRIDGE_CROWD |
| Damping per walker | −300 N s/m | Dallard et al. (2001), p. 27 | MILLENNIUM_BRIDGE_CROWD |
| Tacoma Narrows, twist | 0.2 Hz, 12 a minute by stopwatch | Farquharson (1949), via Olson et al. (2015) | TACOMA_TWIST |

A figure printed with no uncertainty decides nothing against a model (A0.40): the bridges' frequencies are set beside their models, and the verdict is "undecided"; the comparison that carries weight is the kind of growth. The slinky's collapse time is the one figure here with a standard uncertainty, and the model agrees with it at 1.45 σ.

### Logged

The integrator's error stays below every quoted figure: symplectic Euler's phase error on SPRING_AND_MASS at dt = 1 ms is (ωdt)²/24 = 4 × 10⁻⁶ of a swing, and the proven line bound (A9.6) widens each closed form's body by it. In NEGATIVE_STIFFNESS the run falls short of cosh 10t by at most 1.5 × 10⁻⁸ m at 0.5 s.

## Deliberately left out

The double pendulum's equations, joint by joint (Tier 10). A ring's normal modes, which a bell would need: a closed loop of beads has modes the chain module does not yet carry. A phase-plane view and a space-time view of a chain in the sandbox. Air's sound speed from its stiffness, which needs γ = c_p/c_v (Tier 12). An escapement for Huygens's clocks.

## Departures from the spec

A6.14, "a rigid body passes a push across itself at once", was planned for Tier 13b by the overview; it is registered at Tier 6 and bounded here, because Tier 9's chain is the first class in the engine that carries a push at a finite speed (CLAUDE.md, rule 8). The bound c on a speed of sound, also 13b's in the overview, is enforced here as A9.26 on chains, since the chain is where a speed of sound first exists in code; Tier 13b supplies the reason.

## The trigger to leave

tests/test_tier9_double_pendulum.py builds two 1 kg disc bobs on Tier 8's distance joints of 1 m, in the Earth's pull, released in the slow normal mode, θ₁ = 2° and θ₂ = √2 × 2°. It asks for the energy kept within 10⁻⁹ of the 0.023928 J above rest over 20 s, each joint's length within 10⁻⁹ m, and the first bob's angular frequency within 2 × 10⁻⁴ of the slow mode's √((2 − √2) g/L) = 2.39845 rad/s; the exact solution at 2° swings at 2.39820 rad/s, 1.04 × 10⁻⁴ below it, inside that tolerance (A9.23). Tier 8's joints hold each length by correcting the velocities and moving the bodies back by projection, and each correction moves the energy: the joints leak, and the test is a strict expected failure. Writing the double pendulum's equations by hand needs both rods' tensions as unknowns, and a third link triples the work. Tier 10 gives the equations of any such system from one function, L = T − U, and passes the same scene.

## Concepts and code

| Concept | Code |
|---|---|
| A spring, a dashpot, drag, a contact spring | engine/tier9_oscillation/spring.py |
| The oscillator's closed forms, the slinky's collapse, the cubic clock | engine/tier9_oscillation/closed_form.py |
| The arithmetic-geometric mean and the exact period | engine/tier9_oscillation/elliptic.py |
| exp and log with ranges | engine/tier9_oscillation/functions.py |
| Bodies stepped together on springs | engine/tier9_oscillation/system.py, stepping.py |
| The proven bound for a linear oscillator | engine/tier9_oscillation/linear.py |
| A chain's modes, dispersion and impedance | engine/tier9_oscillation/chain.py |
| The string | engine/tier9_oscillation/string.py |
| The rigid limit's bounds | engine/tier9_oscillation/rigid_limit.py |
| Springs in the Scene, chains, slinkies, strings, the bends | simulation/oscillation.py, simulation/oscillator.py |
| A body's material | simulation/rigidity.py |
| The Springs page and the coils drawn | viz/springs_panel.py, viz/spring_overlay.py |

### The Millennium Bridge: a crowd that falls into step

This is the pilot of the worlds' rule (`docs/plans/worlds.md`, section 6, rule 3): the lesson built around its runs. Its presets form a family, and each figure below is read from a run, with the closed form beside it.

#### The phenomenon and its history

On 10 June 2000, the opening day of London's Millennium Bridge, the south span began to sway sideways under the crowd on it, enough that people held the rails. Dallard et al. (2001) and the bridge's designers measured the span: its first lateral mode is at 0.80 Hz, with a modal mass of 160 t, and its damping was 0.6 to 0.8% of critical (pp. 21 and 33). Arup's tests found that each walker's sideways push acts, on average, like a damping of −300 N s/m over the range 0.5 to 1.0 Hz (p. 27). Dallard et al. give the limiting number of walkers, for walkers spread over a sinusoidal mode, as N_L = 8πfMζ/c_w (p. 28): 64.3 at 0.6% damping and 85.8 at 0.8%. The opening-day density was 1.3 to 1.5 people per square metre, and as many as 2000 people were on the three spans at once, over the south span's 108 m by 4 m (p. 20; p. 17). Spread evenly, that is 562 to 648 walkers on the south span: six to ten times N_L.

Strogatz et al. (2005, Nature 438, 43) explained the mechanism as synchrony: the walkers' phases fall into step with the deck, and their pushes add. The letter was read in its abstract only, and Eckhardt et al. (2007, Phys. Rev. E 75, 021110) in Abdulrehem and Ott's (arXiv:0809.0358) account, which is the model used below.

#### The model, derived

The deck is one mode, with coordinate y and frequency Ω:

    M y'' + 2 M ε y' + M Ω² y = Σᵢ F cos θᵢ

with ε = ζΩ. Each walker i is a phase, with its own frequency ωᵢ. Its lateral push is F cos θᵢ, and its phase is pulled by the deck's acceleration:

    θᵢ' = ωᵢ − β y'' cos θᵢ

The frequencies ωᵢ are drawn from a Lorentzian of centre ω̄ and half-width Δ. The Lorentzian is the distribution in which the Ott–Antonsen reduction closes. It has no finite mean, so a sampled crowd is a truncation.

The linear mode obeys (σ + Δ̃ − iμ̃)(σ + ε̃) = β̃/8, with the normalisations β̃ = βNF/(MΩ), Δ̃ = Δ/Ω, ε̃ = ε/Ω and μ̃ = ω̄/Ω − 1. Below the critical crowd the sway dies; above it grows. For μ̃ small,

    β̃_c = 8 Δ̃ ε̃ [1 + (μ̃/(Δ̃ + ε̃))²],    N_c = MΩβ̃_c/(Fβ)

With F = 25 N, β = 1.75 s/m and Δ̃ = 0.072 (Abdulrehem and Ott's values, the constants of the phase model), and µ̃ = 0, N_c = 63.5 at 0.6% damping and 84.7 at 0.8%.

The reduction to the dashpot is the average over the walkers' frequencies. The phase model's damping per walker is Fβ/(2Δ̃) = 303.8 N s/m, which is Dallard's 300 N s/m. The dashpot's N_L and the phase model's N_c therefore differ by 1.3% at 0.6% damping (64.34 and 63.5) and by 1.3% at 0.8% (85.8 and 84.7). The two thresholds agree because the phase model averaged is the dashpot model. They differ in what they show: the dashpot cannot show the walkers falling into step, and the phase model can.

The reduction holds while β|y''| < ω̄. With |y''| = Ω²A, this bounds the deck's amplitude: A < ω̄/(βΩ²) = 0.114 m.

#### The family, and what each run shows

Each preset is a world with its closed-form check. The runs are stepped every 10 ms by velocity Verlet, on a deck of the south span's figures.

[The crowd grows and the bridge sways](preset:MILLENNIUM_BRIDGE_CROWD_GROWS). Walkers step on at 5 a second from t = 0 toward the opening-day upper density of 648, and the run stops at 80 s with 401 on.
- 10 s: 51 walkers, sway 7.35 mm, order r = 0.12, the value for random phases.
- 20 s: 101 walkers, sway 7.42 mm, r = 0.16. The critical 63.5 was passed at 12.7 s, and the sway has not yet grown.
- 40 s: 201 walkers, sway 14.6 mm, r = 0.37.
- 60 s: 301 walkers, sway 40.4 mm, r = 0.66.
- 80 s: 401 walkers, sway 87.1 mm, r = 0.85.
- 90 s: 451 walkers, sway 112.5 mm, r = 0.88. The bound A < 0.114 m is crossed between 90 and 100 s, and the Scene refuses the run beyond it.

The sway and the order grow together, as the mechanism says.

[Forty walkers, and the sway dies](preset:MILLENNIUM_BRIDGE_BELOW_CRITICAL). Forty walkers on at once: at 60 s the sway is 6.49 mm (from 10 mm), and r = 0.155, the value for random phases. The bare decay alone would bring the deck to 1.6 mm, so the walkers' random pushes keep the sway above the envelope. Nothing grows.

[The retrofit, and the same crowd](preset:MILLENNIUM_BRIDGE_RETROFIT). The same opening-day crowd, stepping on at the same rate, on the span with its dampers. The dampers take the total damping to 20% of critical, the design aim Dallard et al. give in their synopsis, "in excess of 20% of critical". The closed form puts N_c at 63.5 × 20/0.6 = 2117 walkers, against 648 on the span; the dashpot form gives 2144. At 80 s, with the same 401 walkers on as the crowd that grows, the sway is 0.38 mm from its 10 mm start, and the order is r = 0.059, about 1/√401 = 0.050 for random phases. The threshold is 2117 walkers, so the opening crowd of 648 sits at a third of it.

[The Millennium Bridge as measured](preset:MILLENNIUM_BRIDGE_AS_MEASURED). The closed-form check: three decks, empty and with the two crowds at the measured damping, each beside its exact solution. Empty, the sway dies with e-folding time 33 s; with the walkers' dashpot it grows, at σ = 0.233 and 0.264 per second.

[The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD). The walkers as a single constant dashpot of −300 N s/m each, on a 500 t mode at 0.77 Hz with 1% damping: 120 walkers, and the sway dies; 200, and it grows. Its threshold, 161 walkers, is the antinode form of the dashpot, with its chosen 500 t and 1%; it idealises the same model and describes the measured bridge only as far as its chosen mass and damping allow. It has no phase, so it cannot show the crowd falling into step.

#### Where the model fails

- The bound. Past A = 0.114 m the phase reduction does not hold, and the run is refused (A9.29). Dallard et al. give the bridge's maximum lateral acceleration as 200 to 250 milli-g, 1.96 to 2.45 m/s² (p. 21), which lies under the bound's ω̄/β = 2.87 m/s²; a run at that acceleration is inside the reduction, and the Scene shows the refusal and does not extrapolate beyond it.
- The walkers' constants. F = 25 N and β = 1.75 s/m are order-of-magnitude figures from Eckhardt et al. (2007), as Abdulrehem and Ott print them. They are not measured here, and the threshold scales with them.
- The distribution. The Lorentzian has no mean and no variance; a sample of 648 is truncated at 20 half-widths, and the threshold is for the infinite crowd.
- The walker's body. A walker here has no mass and no place on the deck. The model leaves out the walker's foot, the second harmonic of the deck's motion, and the gait's variation from step to step.
- The closed form for µ̃ = 0.25. Equation (4) is derived for small µ̃; the threshold of 716 at µ̃ = 0.25 is an extrapolation.
- Not read: Strogatz et al. (2005) beyond its abstract, and Eckhardt et al. (2007).

What the next tier needs: the walkers' bodies and where they step, a distribution with a finite variance, and the bound's breakdown, which is a tier of its own.

### Two bridges

The Millennium Bridge's crowd is told in full in its own section above, as the pilot of the worlds' rule 3. The Tacoma Narrows bridge's twist has a mode of 0.2 Hz. [Tacoma Narrows twists](preset:TACOMA_TWIST) drives it at the 1 Hz of the vortices the wind shed, which moves it by 1/24 of its static twist, and then feeds it by a wind moment in step with the twist's rate, its angular velocity, a damping below zero: the moment does positive work each cycle, so the twist grows by a fixed factor each period without a drive at its frequency; with damping added the twist dies.

## Literature

- MIT 8.01 Fall 1999 (W. Lewin), Lecture 10: Hooke's law, springs, pendulums, simple harmonic motion.
- MIT 8.03 Fall 2004 (W. Lewin), Lectures 1 to 7: damped and driven oscillations, resonance, coupled oscillators, normal modes, waves on a chain and on a string.
- A. P. French, Vibrations and Waves (Norton, 1971), chapters 3 to 6.
- R. Hooke, "Lectures de Potentia Restitutiva, or of Spring" (London, 1678).
- G. Galileo, Discorsi e dimostrazioni matematiche intorno a due nuove scienze (Leiden, 1638), First Day; S. Drake, "New light on a Galilean claim about pendulums", Isis 66, 92 (1975).
- L. Brillouin, Wave Propagation in Periodic Structures (McGraw-Hill, 1946), chapter 1.
- R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051 (2012); M. G. Calkin, "Motion of a falling spring", Am. J. Phys. 61, 261 (1993).
- P. Dallard et al., "The London Millennium Footbridge", The Structural Engineer 79(22) (2001); S. H. Strogatz et al., "Crowd synchrony on the Millennium Bridge", Nature 438, 43 (2005); I. Belykh et al., Nature Communications 12, 7223 (2021).
- K. Y. Billah and R. H. Scanlan, "Resonance, Tacoma Narrows bridge failure, and undergraduate physics textbooks", Am. J. Phys. 59, 118 (1991); D. W. Olson, S. F. Wolf and J. M. Hook, Physics Today 68(11), 64 (2015).
- H. Hertz, "Über die Berührung fester elastischer Körper", J. reine angew. Math. 92, 156 (1882).
- I. Newton, Principia, Book II, Props. 35 to 40 and the Scholium to Prop. 40, Exper. 13 and 14 (3rd ed. 1726; tr. A. Motte, 1729): the resistance of globes, and the drops from St Paul's.
- MIT 8.01 Fall 1999 (W. Lewin), Lecture 12: resistive forces, air drag as the square of the speed, terminal speed.
- F. A. Morrison, "Data Correlation for Drag Coefficient for Sphere" (Michigan Technological University, 2013); H. Schlichting, Boundary-Layer Theory (McGraw-Hill, 1955), the sphere's C_d against Re.
- R. C. Tolman, The Theory of the Relativity of Motion (1917), pp. 54 to 55: a signal faster than light and the order of cause and effect.

## Re-openings

- Tier 0: a stated maximum uncertainty becomes a standard uncertainty, a/√3 (the handbook's sound speeds), and a figure printed with none is undecided.
- Tier 1: angles reduced by whole turns before their series (an oscillator's phase passes 8 rad within a second).
- Tier 6: A6.14, a rigid body passes a push across itself at once, stated and cited where a rigid body moves.
- Tier 7: A7.21, the rigid limit's band in a contact's record for a body with a material.
- Tier 9 itself (2026-10-09): A9.27, air drag that grows as the square of the speed, beside A9.3's linear drag. A falling globe in air moves at Re of 10⁴ to 10⁵, where no constant b gives the terminal speeds of two weights. `air_drag.AirDrag` holds the law; `SpringSystem.forces` adds −κ |v| v, a scalar times the velocity, on the line that cites A9.27; the Scene's `set_air_drag`, `air_drag_reading` and `air_drag_flags` and the Springs page's air drag row are its controls (A9.28). A9.3 is unchanged: linear drag stays linear where a scene sets it.

The velocity-dependent forces and the springs' energy account, which the plan set as re-openings of Tiers 5 and 3, live in Tier 9's own world (engine/tier9_oscillation/stepping.py) and the Scene's ledger (A9.18): Tier 5's World and Tier 3's account are unchanged, and a body a spring holds leaves Tier 5's World (A9.17).

- Tier 9, the walkers (the stretch Q10; A9.29), a logged re-opening in two steps: walkers as phase oscillators on a deck, then walkers arriving over a run (`add_walkers(..., arrival=rate)`, walker i steps on at i / rate), so that a crowd can rise past N_c during a run. The phase reduction's bound (β|y''| < ω̄) is unchanged; the run is refused where it fails. The earlier dashpot presets are kept as the idealised model.
