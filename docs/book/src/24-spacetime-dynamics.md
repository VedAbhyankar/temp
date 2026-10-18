# Spacetime dynamics

{{ref:ch:23}} remade the clock, the ruler and the moment, and left the laws of motion as Newton wrote them. They cannot stay so. Put an electron at rest between two plates a metre apart with 1 MV across them. Newton's second law gives it a steady acceleration, e E/m, and it reaches the speed of light after under two nanoseconds, a quarter of the way across, and leaves the far plate at nearly twice that speed. Every clock and ruler of the last stretch forbids such a body: its γ would be imaginary. Something in m a = F must change, and with it the momentum and the energy of {{ref:ch:5}} and {{ref:ch:6}}, which were built from it. This stretch finds what they become: first from an experiment that measured both the speed and the energy of fast electrons, then from the demand that every inertial frame agree on what a collision conserves. The new mechanics then says what mass is, why no force acts at once, and how small Newton's error is at everyday speeds; it ends at a clock in orbit whose rate it cannot fully explain.

::: sim
The computed numbers of this stretch are read as the book is built from `tools/book_figures/ch24.py`, on the relativity of Tier 13b (`engine/tier13b_relativity/`), the CODATA 2022 record and the records of `simulation/datasets/relativity.py`.

{{session}}
>>> from book_figures import ch01, ch24
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Electrons that never pass c {#sec:bertozzi}

In 1962 William Bertozzi{{index:Bertozzi, William}} at MIT accelerated bursts of electrons to five kinetic energies, from 0.5 to 15 MeV, and timed each burst over a flight path of 8.4 m ({{ref:fig:bertozzi-apparatus}}).[@bertozzi1964speed, 551–553] A Van de Graaff generator gave the three lower energies; for the two highest a linear accelerator added energy along part of the path. A pick-up at each end of the path sent a pulse to an oscilloscope as the burst passed, and the separation of the two pulses was the time of flight, "with an absolute error of less than 7 × 10⁻¹⁰ sec". At the end of the path the burst stopped in an aluminium disc, and a thermocouple read how much the disc warmed: a direct measure of the energy the electrons carried.

::: figure bertozzi-apparatus
{{svg:ch24.bertozzi_apparatus}}
Bertozzi's apparatus in outline. The Van de Graaff generator accelerates a burst of electrons, the linear accelerator (dashed) adds energy for the two highest settings, and the burst crosses 8.4 m between pick-up A and pick-up B, whose pulses an oscilloscope displays; it stops in an aluminium disc whose warming a thermocouple reads. The drawing is a schematic, not to scale.
:::

Newton's mechanics says how fast each burst should go. A kinetic energy K = ½ m v² gives (v/c)² = 2K/(m c²), and for an electron, whose rest energy m c² is {{eval:number(ch24.electron_rest_energy_mev().value, 10)}} MeV by the CODATA values of 2022, that is {{eval:number(ch24.bertozzi_rows()[0][1].value, 5)}} at 0.5 MeV: faster than light already at the lowest energy. Bertozzi's printed (v/c)² was 0.752. {{ref:fig:bertozzi}} sets all five against the two mechanics. The speed rose by about a sixth from the lowest energy to the highest, thirty times as much; Newton's line leaves the measurements at once and never returns, and the curve that bends toward 1 passes through them.

::: figure bertozzi
{{svg:ch24.bertozzi}}
Bertozzi's electrons against two mechanics: the square of the speed over c against the kinetic energy. The dashed line is Newton's, (v/c)² = 2K/(m c²), which crosses the speed of light (the dotted level line) below 0.3 MeV; the solid curve is the one this stretch derives, (v/c)² = 1 − 1/(1 + K/(m c²))², which approaches 1 and never reaches it; the dots are Bertozzi's five values as he printed them.
:::

The three coasting runs can be judged by their times, the quantity Bertozzi measured. His bound of 0.7 ns read as the half-width of an even spread gives a standard uncertainty of {{eval:number(ch24.bertozzi_rows()[0][6].value * 1e9, 3)}} ns. At 0.5, 1.0 and 1.5 MeV the curve's times over 8.4 m lie {{eval:number(ch24.bertozzi_rows()[0][7], 2)}}σ, {{eval:number(ch24.bertozzi_rows()[1][7], 3)}}σ and {{eval:number(ch24.bertozzi_rows()[2][7], 2)}}σ from his: they agree. Newton's lie {{eval:number(ch24.bertozzi_rows()[0][8], 3)}}σ, {{eval:number(ch24.bertozzi_rows()[1][8], 3)}}σ and {{eval:number(ch24.bertozzi_rows()[2][8], 3)}}σ away. The disc settled the second question. At the 1.5 MeV setting it measured about 1.6 MeV an electron, at 4.5 MeV about 4.8, each "within the experimental error (about 10%)" of the energy the field had given; Newton's ½ m v² at the measured speed gives a sixth of that. The field's work is the electrons' energy, and their speed does not follow from it as Newton's formula says.[@bertozzi1964speed, 555]

::: sim
[Bertozzi's electrons never pass c](preset:ELECTRONS_AT_THE_ULTIMATE_SPEED) runs the five energies and reads each flight over 8.4 m; the 4.5 and 15 MeV runs, which did not coast, have windows for their predictions. Bertozzi's figures are the records of `simulation/datasets/relativity.py`, the time bound read as a rectangular distribution, σ = a/√3 (A0.40).
:::

## Momentum that every frame conserves {#sec:momentum}

The new mechanics can be found from one demand. A collision of {{ref:ch:6}} conserves the total momentum m v of the bodies; seen from a moving frame, every velocity changes by the rule of {{ref:sec:23/interval}}, and the sum of m v before and after no longer agrees. The momentum every frame conserves is

p = γ m v = m u,  {#eq:momentum}

where u = γ v is the *proper velocity*, the displacement per unit of the body's own clock. A force changes it at the rate F = dp/dt. Its partner is the energy

E = γ m c²,  {#eq:energy}

and together they make a four-component quantity, (E/c, p), which a change of frame carries by the Lorentz transformation of the event (c t, x), so that a conservation law of both in one frame is a conservation law of both in every frame. The combination that every frame agrees on, as the interval was for events, is

E² = (p c)² + (m c²)².  {#eq:energy-momentum}

The kinetic energy is the energy less its value at rest, K = (γ − 1) m c², and for speeds far below c, γ − 1 = ½ v²/c² + …, so K = ½ m v² to the first order: Newton's energy is the limit of the new one. Bertozzi's curve follows at once: γ = 1 + K/(m c²) and (v/c)² = 1 − 1/γ².

Under a steady force the proper velocity grows as Newton's velocity did, u = (F/m) t, and the speed v = u/√(1 + u²/c²) approaches c and never reaches it ({{ref:fig:steady-force}}). The electron of the opening gains 1 MeV across the metre and leaves with γ = {{eval:number(ch24.megavolt()[0].value, 6)}} at {{eval:number(ch24.megavolt()[1].value, 6)}} c.

::: figure steady-force
{{svg:ch24.steady_force}}
A steady force on a body from rest, in units in which the time c m/F brings the proper velocity to c. The dashed line is Newton's account, the speed growing in proportion to the time; it is the proper velocity u = (F/m) t, which does grow so. The solid curve is the speed v = u/√(1 + u²/c²), which approaches c (the dotted level line) and stays below it.
:::

::: sim
A relativistic body (`RelativisticParticle`, `scene.set_relativity(True)`) carries its place, its proper velocity, its rest mass and its own clock; each step moves it along the closed form of the force held through the step (`closed_form.ConstantForce`), so the step adds rounding alone (A13.6, A13.7). The kinetic energy is computed as (u · u/c²)/(γ + 1) m c², so no two nearly equal numbers are subtracted (A13.5). [An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT) is the opening's electron.
:::

## Mass is the energy of a body at rest {#sec:mass}

Two balls of 1 kg meet head-on at 0.6 c and stick. Their momenta cancel, and the energy of each is γ m c² with γ = {{eval:number(ch24.stuck_balls()[0].value, 3)}}, so the pair, at rest after the collision, has the energy 2.5 kg × c². By equation {{num:eq:energy-momentum}} a body at rest with that energy has the mass E/c² = {{eval:number(ch24.stuck_balls()[1].value, 3)}} kg. The kinetic energy before the collision, {{eval:number(ch24.stuck_balls()[2], 4)}} J, is heat in the pair after it, and the heat weighs. In {{ref:ch:6}}'s sticking collision the masses added and the kinetic energy was lost; here neither is lost, because mass and energy are one quantity, E = m c² for a body at rest. A body that sends out light loses mass with it: two equal flashes of 0.05 c² J each, sent in opposite directions, leave a body of 1 kg at rest with 0.9 kg. That was Einstein's own argument of 1905 for the equivalence.

::: sim
[Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK) keeps the total 4-momentum (A13.9) and gives the composite its rest mass from it (A13.8); `collisions.emit` sends the two flashes. The separate conservation of mass, the specification's A9, is relaxed here.
:::

## No force acts at once {#sec:no-instant}

Every force in this book so far that acts between separated places acts at once: a rigid body moves its far side when its near side is pushed, a massless spring pushes both ends together, and Newton's gravity turns the moment its source moves. Each is a signal at infinite speed. {{ref:sec:23/barn}} showed that a signal faster than light joins two events whose order depends on the frame, so that in some frame the effect would come before its cause. Relativity therefore admits none of them, and each idealization is now named with its limit and replaced.

A rigid body is the limit of an infinite speed of sound. A push crosses a thin steel rod at its bar speed of sound, about 5200 m/s, and relativity asks of every material that this speed stay below c, as it does for steel by a factor of 10⁵; the chain of masses of {{ref:ch:14}}, whose push crosses at a finite speed, is the rigid body's replacement. A spring is a body with a mass of its own, and with that mass its push, too, crosses at a finite speed.

Gravity's changes travel at c. Move the Sun sideways, and the Earth, one astronomical unit away, cannot feel it until the news has crossed the gap, {{eval:number(ch24.sun_news().value, 9)}} s later. A pull aimed at where the source was when the news left it is the simplest such law, and it fails in an orbit: each body is pulled toward where its partner was, a little behind it, and the pair spirals outward, by a large amount over a few centuries for the Earth and Sun. The planets keep their orbits, so gravity is no such pull. General relativity carries gravity's changes at c and keeps the orbits, because its field of a moving source points, to a high order, at the source's present place; and the speed was measured in 2017, when the gravitational waves of the merging neutron stars of GW170817 and the gamma rays of the merger arrived 1.74 ± 0.05 s apart after travelling for some 130 million years, so that the two speeds differ by at most a few parts in 10¹⁵.[@abbott2017gw170817; @carlip2000] The electric and magnetic forces already travel at c, in the retarded fields of {{ref:ch:19}}. Every force in the book now has its speed: contact at the speed of sound, gravity and electromagnetism at the speed of light.

::: sim
A relativistic scene refuses a rigid body (A7.21, A13.14), a spring, a dashpot and a chain (A13.15), and Newton's gravitation, a planet's pull and a uniform field (A13.16); `scene.set_gravity_at_light_speed(True)` pulls each body toward its partner's retarded place, found by bisection with a proven range (`engine/tier13b_relativity/gravity.py`, A13.30). [The Sun moved: the Earth hears it 499 s later](preset:SUNS_MOVE_REACHES_THE_EARTH) and [Newton's Earth hears it at once](preset:SUNS_MOVE_FELT_AT_ONCE) run the move side by side; [A kilometre of steel pushed at one end](preset:PUSHED_STEEL_ROD) carries the push at the speed of sound.
:::

## Newton as the slow limit, and its error {#sec:limit}

Newton's mechanics is the new mechanics at low speed, and its error at any speed is exact. An impulse J on a mass m gives Newton the velocity J/m, which is the new mechanics' proper velocity u; the two agree on the momentum and differ on the speed by the share γ − 1. That share reaches one part in a thousand at {{eval:number(ch24.newton_threshold().value, 4)}} c, about 13 000 km/s; for a car at 30 m/s it is {{eval:number(ch24.car_error().value, 2)}}, far below any digit a measurement of a car could print. Newton's momentum m v leaves out 1 − 1/γ of γ m v, and his kinetic energy ½ m v² leaves out more, 0.28 of the true kinetic energy at 0.6 c. Every Newtonian result of the earlier parts carries this as its model error, and at the speeds of the earlier parts the model error is smaller than every printed digit.

::: sim
`limits.speed_error`, `momentum_error`, `kinetic_energy_error` and `clock_error` in `engine/tier13b_relativity/limits.py` give the four shares exactly at every speed (A13.13); a Newtonian scene declares each body's model error from its recorded velocities and flags the moment it passes the scene's tolerance, 10⁻³ unless set otherwise (A13.19). [Galileo's universe](preset:GALILEOS_UNIVERSE) flags the opening's electron at 0.08 ns, at 0.0469 c. [Mr Tompkins's town](preset:MR_TOMPKINS_TOWN) sets light's speed to 10 m/s (A13.25), after Gamow's story of 1940, so that a cyclist at 5 m/s is 13.4 % shorter.
:::

## A clock in orbit {#sec:gps}

The satellites of the Global Positioning System carry atomic clocks on orbits of radius about 26 562 km, and the receivers on the ground find their place from the clocks' signals; an error of a microsecond in a clock is an error of 300 m in a place. A satellite on that orbit moves at {{eval:number(ch24.gps_loss()[0].value, 6)}} m/s, and its clock, moving, runs slow by the factor γ: it loses v²/(2c²) of each second, {{eval:number(ch24.gps_loss()[1].value * 1e6, 5)}} μs a day. This much the mechanics of the last two stretches explains.

It is not what the clocks do. Neil Ashby's account of the system gives the whole rate: the clock in orbit gains 38.6 μs a day on a clock on the ground, and the satellites' clocks are set before launch to run slow by that amount, at 10.22999999543 MHz in place of 10.23 MHz.[@ashby2003gps] The speed's loss is one part of it, with the sign of a loss. The larger part, a gain of 45.8 μs a day, depends on the clock's height in the Earth's gravity: a clock higher up runs faster. Nothing in the clocks and rulers of {{ref:ch:23}}, which concern frames in steady motion, says why height should change the rate of a clock. That gravity alters time, and that a freely falling frame is the one in which the laws take their simplest form, was Einstein's next step, taken from the equality of the two masses that {{ref:ch:4}} measured to fifteen figures; it is where the next part of the book begins.

::: sim
[A GPS clock loses 7.2 μs a day to its speed](preset:GPS_CLOCK) runs the satellite and reads 7.2104 ± 0.0031 μs, a range that holds the speed's loss; the height's part is general relativity's, outside Tier 13b, and the scene names it as left out (A13.29).
:::

## Further reading

- W. Bertozzi, "Speed and Kinetic Energy of Relativistic Electrons", *American Journal of Physics* 32 (1964), 551–555, with the film *The Ultimate Speed* (1962).
- A. Einstein, "Ist die Trägheit eines Körpers von seinem Energieinhalt abhängig?", *Annalen der Physik* 18 (1905), 639–641: the flashes and the mass they carry away.
- N. Ashby, "Relativity in the Global Positioning System", *Living Reviews in Relativity* 6 (2003): every term of a GPS clock's rate.
- S. Carlip, "Aberration and the Speed of Gravity", *Physics Letters A* 267 (2000): why gravity's pull points at the present place of a steadily moving source.
- E. F. Taylor and J. A. Wheeler, *Spacetime Physics* (2nd ed., Freeman, 1992): momentum and energy as a four-vector, worked at length.
