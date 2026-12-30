# Clocks in gravity

Two accounts of the world stand side by side at the end of {{ref:part:VI}}, and they do not fit together. Newton's law of gravitation, F = G M m/r², gives the pull on the Moon from the place of the Earth at the same instant. Special relativity allows no influence to travel faster than light, and it gives the phrase "at the same instant", said of two separated places, no meaning that observers in relative motion share. A law that needs the simultaneous places of two bodies has no form that every inertial observer would write alike. Newton himself had called action at a distance through a vacuum an absurdity, and in his law it stayed, because nothing measured in two centuries asked for anything else.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch25.py` on the arithmetic of `physics/relativity/general`, the records of `simulation/datasets/gravity_clocks.py`, `relativity.py` and `mercury_perihelion.py`, and the run of the preset `POUND_REBKA_1960`; the text reads each value from them.

{{session}}
>>> from book_figures import ch25
>>> from book_figures.ch0_marks import number
{{/session}}
:::

The planets asked for something else, and so did a clock. When every pull of every planet had been added, Mercury's perihelion still turned forward by {{eval:number(ch25.clemence_residual().value.value, 4)}} ± {{eval:number(ch25.clemence_residual().sigma.value, 2)}} arcseconds a century, by Gerald Clemence's reduction of 1947, where Newton's law for the Sun and Mercury alone gives an ellipse that closes on itself.[@clemence1947relativity, table 2] And the clocks of the Global Positioning System, which {{ref:part:VI}} left with a question, gain about {{eval:number(ch25.gps_budget()["net"].value, 3)}} microseconds a day on clocks on the ground, while their speed of {{eval:number(ch25.gps_budget()["orbit speed"].value / 1000, 3)}} km/s, by special relativity alone, would make them lose about {{eval:number(-ch25.speed_alone_daily(), 1)}}. This chapter follows the clock. It leads to a principle that Einstein found in 1907 by thinking about a falling man, to a laboratory measurement of a shift of {{eval:number(ch25.one_way().value * 1e15, 2)}} parts in 10¹⁵ in a tower at Harvard, and to the mathematical object that holds the answer to all three questions: the metric.

## A man falling from a roof {#sec:falling-man}

In the autumn of 1907 Johannes Stark, the editor of the *Jahrbuch der Radioaktivität und Elektronik*, asked Einstein, then a technical expert at the patent office in Bern, for a review of the principle of relativity; the review reached the journal on 4 December. In its last part Einstein asked whether the principle could hold for frames that accelerate.[@einstein1907, §17, 454] He later called the thought that answered it the happiest of his life: a man who falls freely from the roof of a house feels no weight.[@pais1982, chap. 9]{{index:Einstein, Albert!equivalence principle}}

The thought rests on a measurement. the chapter on force and mass followed it from Newton's pendulums to the satellite MICROSCOPE: the mass that resists a force and the mass that gravity pulls on are equal, within the bound that MICROSCOPE's η of the chapter on force and mass sets, so every body, whatever it is made of, falls with the same acceleration at the same place. The chapter on force and mass drew the consequence for an elevator whose cable has gone. The passenger, the scale and the keys in the passenger's pocket fall together, the scale reads zero, and the keys, let go, float beside the hand. Inside the falling elevator, the keys move as they would in a box drifting far from any star.

Einstein's step was to take this equality as a principle about everything that happens in the box. He set two frames side by side ({{ref:fig:four-boxes}}). One is accelerated along its x axis at a constant rate γ in a region with no gravity; the other is at rest in a uniform gravitational field that gives every body the acceleration −γ along the same axis. "As far as we know," he wrote, "the physical laws with respect to the first do not differ from those with respect to the second; this rests on the fact that all bodies are equally accelerated in the gravitational field." He would therefore "assume the complete physical equivalence of a gravitational field and a corresponding acceleration of the frame of reference."[@einstein1907, §17, 454] The assumption is the {{define:equivalence principle}}. It goes past the mechanics that Eötvös and MICROSCOPE tested. It says that a clock, a beam of light and a magnet in the box behave, too, as they would in the accelerated frame, and so it carries special relativity, which governs those things in a frame that does not accelerate, into a gravitational field.

::: figure four-boxes
{{svg:ch25.four_boxes}}
The equivalence principle as four boxes. In the first two the ball falls to the floor: in a box at rest on the ground, pulled by the field, and in a box pushed at g through empty space, where the floor rises to meet it. In the last two the ball floats: in a box falling freely near the ground and in a box drifting in empty space. Each pair is one situation to an observer who cannot look outside.
:::

The principle holds in a box small enough, and the size can be stated. The Earth's pull falls off as 1/r², so it is weaker at the ceiling of a tall box than at its floor, and two balls released one above the other in a falling box drift apart. Over the 22.5 m of the tower at the centre of this chapter, the pull at the Earth's mean radius, {{eval:number(ch25.tidal_difference()[0], 4)}} m/s², differs between the foot and the top by 2gh/R = {{eval:number(ch25.tidal_difference()[1], 2)}} m/s², {{eval:number(2 * ch25.uniform_share() * 1e6, 2)}} parts in a million. The uniform field is the limit of the real pull for a box much smaller than the planet, and its error in the potential is bounded between two heights by gh²/R, a share h/R = {{eval:number(ch25.uniform_share(), 2)}} of the difference at the tower. The equivalence principle is a statement about such a box, with this share as its error.

## Light that climbs {#sec:climbing-light}

What the principle says about light can be read off a rocket. A rocket of height h is pushed through empty space at a constant acceleration g. At the moment it is at rest in some inertial frame, a lamp on its floor sends a flash of light, of frequency ν, toward the roof. The light needs a time of about h/c to cross, and in that time the roof gains a speed v = g h/c in the direction the light moves ({{ref:fig:rocket}}). A receiver that moves away from a source at speed v sees the light's frequency lowered by the Doppler factor of {{ref:part:VI}}, √((1 − β)/(1 + β)) with β = v/c, which to first order in β is 1 − β. The roof therefore receives

ν_{roof} = ν (1 − gh/c²),  {#eq:rocket-shift}

to first order in g h/c². The crossing time is fixed exactly by c t₁ = h + ½ g t₁², and carrying the expansion one order further gives a correction of order (g h/c²)², about {{eval:number(ch25.rocket_second_order(), 1)}} for the tower, which no measurement in this chapter could see.

::: figure rocket
{{svg:ch25.rocket_light}}
Light sent up a rocket that is pushed at g, drawn in the inertial frame in which the rocket starts at rest: time across, height up. The two grey curves are the world lines of the floor and the roof, parabolas; the dashed line at slope c is the flash, sent at the floor and received at the roof. By the time it arrives the roof moves at g t ≈ g h/c, the short arrow. The curvature is exaggerated here, drawn with g h/c² = 0.25; in Harvard's tower it is {{eval:number(ch25.one_way().value, 2)}}.
:::

The equivalence principle turns {{ref:eq:rocket-shift}} into a statement about gravity. A rocket at rest on the ground in a field of strength g is one situation with the pushed rocket, so light that climbs a height h in the Earth's field arrives with its frequency lowered by g h/c². Since g h is the rise of the potential, the shift reads, to first order,

Δν/ν = −(Φ_{top} − Φ_{foot})/c²,  {#eq:redshift-first}

with Φ the Newtonian gravitational potential, −G M/r outside a sphere of mass M. This lowering of a frequency in climbing is the {{define:gravitational redshift}}. Light that falls arrives with its frequency raised by the same share.

Einstein gave the shift a second derivation in 1911, which ties it to the kinds of mass.[@einstein1911, §§1–3] Light of energy E has the inertial mass E/c², the result of {{ref:part:VI}}. If inertial and gravitational mass are one, the light also weighs E/c², and in climbing the height h it does work against gravity of (E/c²) g h. Its energy at the top is E(1 − g h/c²), and since the energy of a quantum of light is proportional to its frequency, the frequency falls by the same share. The equality that Newton tested with pendulums of wood and gold reaches here to the energy of light, and Pound and Rebka later called their paper on this shift "Apparent weight of photons".

The shift is a statement about clocks. Nothing piles up between the foot and the top of a tower: in every second, as many crests of light arrive at the top as leave the foot, since the light's path through the tower does not change. If the top clock counts fewer crests in one of its seconds than the foot clock sent in one of its own, then a second of the top clock is longer, in the sense that matters, than a second of the foot clock: the top clock runs fast. Einstein's review of 1907 put it so. A clock at a place of potential Φ runs (1 + Φ/c²) times as fast as one at the origin of the potential, and "every physical process runs the faster, the greater the gravitational potential of the place where it takes place."[@einstein1907, §19, 458–459] Atoms are such clocks, and the lines they emit are their ticks. At the Sun's surface Φ/c² = −G M/(R c²) = {{eval:number(-ch25.sun_surface_ratio(), 3)}}, and Einstein predicted that light from the Sun would arrive with a wavelength "about two millionths" longer than the same light made on Earth. At the Earth's surface a height of 22.5 m changes the rate by a few parts in 10¹⁵. To see so small a shift needed a source of light whose frequency was sharp to better than a part in 10¹²; until 1958 no such source existed.

## The tower at Harvard {#sec:pound-rebka}

In 1958 Rudolf Mössbauer, working for his doctorate in Heidelberg, found that a nucleus bound in a crystal can emit and absorb a γ ray without recoil.[@pound1960apparent, 337 n. 3] A free nucleus of ⁵⁷Fe that emits the 14.4 keV γ ray recoils and carries off a share E/(2 M c²) = {{eval:number(ch25.recoil_share()[0], 3)}} of the energy, with M the nucleus's mass, about 57 daltons; the γ ray then arrives {{eval:number(ch25.recoil_share()[1], 2)}} line widths too low to be absorbed by another nucleus, which must itself recoil. In a crystal the recoil can be taken up by the whole lattice, a mass so large that the share falls to nothing, and a fraction of the emissions come out at the full energy, with a line as narrow as the excited state's lifetime allows. A second crystal of the same iron absorbs them resonantly. Moving the source toward the absorber at a few millimetres a second Doppler-shifts the line off resonance, and the absorption falls.

Robert Pound and Glen Rebka{{index:Pound, Robert V.}}{{index:Rebka, Glen A.}} at Harvard proposed in 1959 to use the line to measure the gravitational shift, and measured its shape: a Lorentzian with a fractional full width at half height of 1.13 × 10⁻¹², from a source "carefully prepared according to a prescription developed from experience."[@pound1960apparent, 337] The shift they sought over their tower was {{eval:number(ch25.one_way().value, 3)}}, {{eval:number(ch25.width_over_shift(), 3)}} times smaller than that width. The measurement asks where the centre of a line lies to a few hundredths of a per cent of its width, and then asks it again with the light going the other way.{{experiment:pound1960-tower}}{{chronology:pound1960}}

The apparatus stood in the tower of the Jefferson Physical Laboratory, a shaft enclosed and isolated from the building ({{ref:fig:tower}}). The source was 0.4 curie of ⁵⁷Co, which decays to the excited state of ⁵⁷Fe, electroplated onto one side of an iron disk 2 inches across and 0.005 inch thick and diffused into it by an hour at 900 to 1000 °C in hydrogen. The absorber was seven units, each about 80 mg of iron enriched to 31.9 % in ⁵⁷Fe, plated onto a beryllium disk 3 inches across and mounted over a sodium iodide scintillator that counted the γ rays which passed. The films absorbed about a third of the recoil-free γ rays. The path between source and absorber was 74 feet, 22.5 m. Air absorbs 14.4 keV γ rays, so most of the path ran through a Mylar bag 16 inches across, filled with helium that flowed through it at 30 litres an hour to sweep out the air that leaked in.[@pound1960apparent, 337–338]

::: figure tower
{{svg:ch25.tower}}
Pound and Rebka's apparatus in the Jefferson tower, as their block diagram and text give it. The source, 0.4 Ci of ⁵⁷Co diffused into an iron disk 2 inches across, sits on a transducer that moves it up and down 10 to 50 times a second; the γ rays of 14.4 keV cross 74 feet (22.5 m), most of it inside a Mylar bag of flowing helium 16 inches across, to an absorber of seven iron films enriched in ⁵⁷Fe, each over a sodium iodide scintillator. A monitor absorber and counter sees the source from 3 feet. A thermocouple with one junction at the source and one at the absorber records their difference of temperature. The height is drawn to scale and the widths are not. Source and absorber were interchanged to send the rays down.
:::

The source was moved up and down sinusoidally by a transducer, 10 to 50 times a second. Counts from the quarter of each cycle in which the source moved fastest toward the absorber went to one counter, and counts from the opposite quarter to another. If the emission and absorption lines were centred on each other, the two counters filled alike; a shift of one line against the other made one counter fill faster. To turn a difference of counts into a shift of frequency, the source was given, a third of the time, a steady extra velocity several times the size of the gravitational effect, by a hydraulic cylinder of large bore driven from a small one on a rack and pinion turned by a clock; runs with the extra velocity in each direction measured the sensitivity directly.[@pound1960apparent, 338–339] The gravitational shift itself corresponds to a velocity of c times {{eval:number(ch25.one_way().value, 3)}}, {{eval:number(ch25.doppler_speed().value * 1e6, 3)}} μm/s, about {{eval:number(ch25.doppler_mm_an_hour(), 2)}} mm an hour.

Two effects larger than the one sought had to be removed, and both were found before the run began. The first is the temperature. The nuclei in a crystal vibrate, and a moving clock runs slow by the factor of {{ref:part:VI}}, so the line of a warm source lies below that of a cool absorber. Brian Josephson{{index:Josephson, Brian D.}} worked it out in a letter printed beside Pound and Rebka's: the mean of v²/2c² over the vibrating nuclei is the kinetic energy per unit mass over c², and in a harmonic lattice the kinetic energy is half the vibrational energy U, so the line shifts by −U/(2c²) and changes with temperature at the rate $c_v$/(2c²), $c_v$ the specific heat per unit mass.[@josephson1960temperature, 341] At room temperature iron's specific heat is close to the value of Dulong and Petit, 3R/M = {{eval:number(ch25.temperature_coefficient()[0], 3)}} J/(kg K), with M = 55.845 g/mol the molar mass of iron by IUPAC's standard atomic weight,[@prohaska2022atomic, table 1] and the shift is {{eval:number(ch25.temperature_coefficient()[1], 3)}} per kelvin. A difference of 1 °C between source and absorber "would produce a shift as large as that sought."[@pound1960apparent, 339] A thermocouple with one junction at the source and the other at the absorber recorded the difference throughout, its mean over each counting period known to 0.03 °C, and each period was corrected by it.

The second effect has no theory. Pound and Rebka found that every pair of source and absorber had a shift of its own: their source against their main absorber showed, at a distance of six inches, a shift about four times the gravitational difference over the tower, and the seven units of the absorber differed among themselves by a factor of three.[@pound1960apparent, 339–340] They read it as differences in the iron's lattice or in the fields at the nucleus, and they made it harmless by turning the path round. They took data with the source at the foot, so that the rays rose, and with the source at the top, so that they fell. A shift that belongs to the pair of iron samples keeps its sign when the path turns round; the gravitational shift changes its sign. The difference of the two directions holds twice the gravitational shift and nothing of the pair's own.

Their Table I prints the first four days of counting, from 5 p.m. on 22 February to 6 p.m. on 25 February 1960, as fractional shifts times 10¹⁵, a negative sign meaning that the γ ray arrives below the absorber's resonance ({{ref:fig:table-i}}). Each row gives the shift observed, the correction for temperature and the net shift with its standard deviation. With the source at the foot the six net shifts run from −19.1 ± 1.3 to −22.3 ± 2.2; with the source at the top the eight run from −12.3 ± 2.1 to −21.4 ± 3.1. The paper reduces each set to a weighted average.[@pound1960apparent, 340]

::: figure table-i
{{svg:ch25.table_i}}
Pound and Rebka's Table I: the net fractional shift, times 10¹⁵, of each counting period of 22 to 25 February 1960, after the correction for temperature, with its standard deviation as an error bar. On the left the source stood at the foot of the tower and the rays rose; on the right it stood at the top and they fell. The shaded bands are the weighted means, one standard deviation either side, worked from the printed rows. Both sets lie far below zero, by the shift that this source and absorber have of their own; gravity is the difference between the two bands.
:::

The weighted average gives a measurement of small uncertainty more say than one of large. For n measurements xᵢ of one quantity with independent standard deviations σᵢ, consider any average with weights wᵢ that sum to one, m = Σ wᵢ xᵢ. Its variance is the sum of the variances of its terms, Σ wᵢ² σᵢ², since the errors are independent. To make that variance least subject to Σ wᵢ = 1, set the derivative of Σ wᵢ² σᵢ² − λ(Σ wᵢ − 1) with respect to each wᵢ to zero: 2 wᵢ σᵢ² = λ, so each weight is proportional to 1/σᵢ². Normalised, and with the variance worked out,

m = (Σ xᵢ/σᵢ²)/(Σ 1/σᵢ²),  σ_m = 1/√(Σ 1/σᵢ²).  {#eq:weighted-mean}

The second derivative of the variance in each weight is 2σᵢ² > 0, so the stationary point is the least. Worked on the printed rows, {{ref:eq:weighted-mean}} gives {{eval:ch25.fixed(ch25.table_reduction()["below"][0])}} ± {{eval:ch25.fixed(ch25.table_reduction()["below"][1])}} with the source at the foot and {{eval:ch25.fixed(ch25.table_reduction()["above"][0])}} ± {{eval:ch25.fixed(ch25.table_reduction()["above"][1])}} with it at the top, against the printed −19.7 ± 0.8 and −15.5 ± 0.8. The second agrees to its last digit. The first differs by 0.3, less than half its standard deviation; the table does not say what weights produced −19.7, and its rows are consistent with themselves, each net shift the sum of the observed shift and its correction to the printed digit. The difference of the two directions, the foot's mean less the top's, is printed as −4.2 ± 1.1, against {{eval:ch25.fixed(ch25.table_reduction()["difference"][0])}} ± {{eval:ch25.fixed(ch25.table_reduction()["difference"][1])}} from the rows; both stand within one standard deviation of the prediction, −4.92.

The table is four days of about ten. All the data taken since the need for the temperature correction was recognized, the paper reports, "yield a net fractional shift, −(5.13 ± 0.51) × 10⁻¹⁵," the uncertainty "the rms statistical deviation including that of independent sensitivity calibrations," and "the shift observed agrees with −4.92 × 10⁻¹⁵, the predicted gravitational shift for this 'two-way' height difference." As a ratio of the measured to the predicted shift,

(Δν)_{exp}/(Δν)_{theor} = +1.05 ± 0.10,  {#eq:pound-rebka}

"where the plus sign indicates that the frequency increases in falling, as expected."[@pound1960apparent, 340–341]

The prediction can be worked from the Earth's G M without the uniform field. A clock held at radius r sits at the potential Φ = −G M/r, and {{ref:eq:redshift-first}} gives one way up the tower the shift (Φ(R + h) − Φ(R))/c² = {{eval:number(ch25.one_way().value, 5)}}, with R the Earth's mean radius and h = 22.5 m. The difference of the two directions is twice that, {{eval:number(ch25.two_way().value, 5)}}, beside Pound and Rebka's 5.13 ± 0.51: a separation of {{eval:number(ch25.verdict_weak().separation, 2)}} standard deviations, and the two agree. Special relativity alone, with clocks whose rates depend on speed and on nothing else, gives zero, {{eval:number(ch25.verdict_flat().separation, 3)}} standard deviations from the measurement: the flat world of {{ref:part:VI}} disagrees with the tower. The ratio of {{ref:eq:pound-rebka}} stands {{eval:number(ch25.ratio_rows()[0][3], 1)}} standard deviations from 1.

What limited the measurement was the count of γ rays. The temperature, read to 0.03 °C, leaves {{eval:number(ch25.temperature_residual(), 2)}} in a period's shift, a share {{eval:number(ch25.temperature_share(), 2)}} of the final uncertainty, about a seventh. Pound returned to the tower with Joseph Snider, and in 1965 they reported the ratio 0.9990 ± 0.0076, the uncertainty the statistical one from the counts, with a systematic limit of 0.010 given beside it.[@pound1965effect]{{experiment:pound1965-tower}}{{chronology:pound1965}} That is {{eval:number(ch25.ratio_rows()[1][3], 2)}} standard deviations from 1, and the gravitational redshift was measured to a per cent.

::: sim
[Pound and Rebka's tower](preset:POUND_REBKA_1960) holds two clocks of no mass at rest 22.5 m apart in a relativistic scene that stands on the Earth, and sets four predictions beside the record `GRAVITY_CLOCKS` (`simulation/datasets/gravity_clocks.py`, which carries Table I row by row). The weak field's shift is `clocks.clock_rate_shift` with its second-order bound `clocks.clock_rate_ratio_bound` (A15a.3), {{eval:number(ch25.one_way_bound(), 2)}} at the tower; the potential is `metric.newtonian_potential` of a fixed mass (A15a.2). The scene's flat clocks, special relativity alone, give zero with the bound of their own clocks, ± {{eval:number(ch25.flat_row()[0], 2)}} on the two-way shift, a range that holds both zero and the weak field's {{eval:number(ch25.preset_rows()[1]["prediction"]["value"], 3)}}. The flat row's zero stands {{eval:number(ch25.flat_row()[1], 3)}}σ from the measurement, and the nearest value its range allows {{eval:number(ch25.flat_row()[2], 2)}}σ, so the row reads "{{eval:ch25.flat_row()[3]}}" and decides nothing; the text above sets the flat model's zero itself against the measurement. The model leaves out the Earth's rotation, whose centrifugal potential lowers g h at Harvard's latitude by about 0.2 %, well inside the measurements' {{eval:number(ch25.ratio_rows()[0][2] * 100, 2)}} % and {{eval:number(ch25.ratio_rows()[1][2] * 100, 2)}} %. `python tools/run_preset.py POUND_REBKA_1960` prints the four verdicts.
:::

## The metric {#sec:metric}

The tower measured a rate. To carry the rate of a clock through a computation, along any path, it needs a rule that turns the coordinates of two nearby events into the time a clock between them counts. Special relativity has such a rule. For two events separated by dt in time and dx in space, in an inertial frame, the interval

ds² = −c² dt² + dx²  {#eq:flat-interval}

is the same in every inertial frame, and a clock that passes through both events counts the time dτ = √(−ds²)/c. A clock at rest has dx = 0 and counts dt; a moving one counts √(1 − v²/c²) dt, the dilated time of {{ref:part:VI}}. The rule is a sum of squares of coordinate differences with fixed coefficients, −c² and 1, and those coefficients are what a gravitational field changes.

A rule that assigns to each pair of nearby events, from their coordinate differences, an interval that is the same for every observer, is a {{define:metric}}. In a weak, static field of potential Φ it reads

ds² = −(1 + 2Φ/c²) c² dt² + (1 − 2Φ/c²) dx²,  {#eq:weak-metric}

to first order in Φ/c². The coefficient of c² dt² carries the clock rate of the equivalence principle: a clock at rest has dx = 0, counts dτ = √(1 + 2Φ/c²) dt, and to first order runs at 1 + Φ/c², the rate of Einstein's review. The coefficient of dx², the share of space, does not follow from the equivalence principle; it comes from Einstein's field equations of 1915, whose first-order solution for a mass at rest he gave in the paper of 1916 that set out the general theory.[@einstein1916grundlage, §22] A clock at rest never sees it. A moving clock sees it at second order in v/c, and light, which moves at c, sees it as much as it sees the time part. It enters this book with Mercury and with light, in the stretches that follow.

The metric gives the redshift exactly in any static field. Draw the two clocks of the tower on a diagram of coordinate time against height ({{ref:fig:world-lines}}). A clock that stays at one height traces a vertical line, its {{define:world line}}, the set of events it passes through. The first crest of light leaves the foot at the coordinate time $t_e$ and reaches the top at $t_e$ + T, where T, the crossing time in the coordinate t, depends on the path the light takes and on the field. Since the metric does not depend on t, the field is the same at every moment, and the second crest, leaving Δt later, crosses in the same T and arrives Δt later. In the coordinate t the crests leave Δt apart and arrive Δt apart. Each clock turns Δt into its own time at its own rate, Δτ₁ = √(1 + 2u₁) Δt at the foot and Δτ₂ = √(1 + 2u₂) Δt at the top, with u = Φ/c². The frequency each clock measures is one over its own interval between crests, so

ν₂/ν₁ = Δτ₁/Δτ₂ = √(1 + 2u₁)/√(1 + 2u₂).  {#eq:redshift-exact}

::: figure world-lines
{{svg:ch25.world_lines}}
Two clocks at rest in a static field, drawn as world lines: height across, the coordinate time t up. Each clock's world line is vertical, since its place does not change. The dashed lines are two crests of light, sent from the foot Δt apart; the field does not change in t, so both take the same time to climb and arrive Δt apart. The bars beside each world line mark the stretch Δt of coordinate time between the crests, the same at both clocks; each clock counts it as √(1 + 2u) Δt of its own time, more at the top, where u = Φ/c² is less negative.
:::

The figure is a change of representation, and it hides one thing and shows another. The tower drawn in space ({{ref:fig:tower}}) shows where the source and the absorber stand and nothing of when; on the world-line diagram time is an axis, the source and the absorber are lines, and the light is a line between them. The shift appears on the diagram as the difference between two lengths of world line: equal in t, unequal in what the clocks count.

The first-order form {{ref:eq:redshift-first}} is the expansion of {{ref:eq:redshift-exact}}, and how far apart the two can be is a question of Taylor's theorem. For a function f with a continuous second derivative between 0 and u, Taylor's theorem with Lagrange's remainder states that

f(u) = f(0) + f′(0) u + ½ f″(ξ) u²  {#eq:taylor-lagrange}

for some ξ between 0 and u. Its proof takes three lines. Choose the number K so that the function g(t) = f(t) + f′(t)(u − t) + ½ K (u − t)² takes the value f(u) at t = 0; it takes the value f(u) at t = u in any case. By Rolle's theorem, a differentiable function that takes equal values at two points has a zero derivative somewhere between them, so g′(ξ) = 0 for some ξ. The terms of g′(t) = f′(t) − f′(t) + f″(t)(u − t) − K (u − t) cancel to (f″(ξ) − K)(u − ξ) at ξ, and since ξ ≠ u, K = f″(ξ). Setting t = 0 in g gives {{ref:eq:taylor-lagrange}}.

For a clock's rate f(u) = √(1 + 2u), with f(0) = 1, f′(0) = 1 and f″(ξ) = $−(1 + 2ξ)^{−3/2}$. On |u| < ½, $(1 + 2ξ)^{−3/2}$ is at most $(1 − 2|u|)^{−3/2}$, so

|√(1 + 2u) − (1 + u)| ≤ ½ u² (1 − 2|u|)^{−3/2}.  {#eq:rate-bound}

At the Earth's surface u = {{eval:number(ch25.surface_ratio()[0].value, 4)}}, and the bound is {{eval:number(ch25.surface_ratio()[1], 2)}}, eleven orders of magnitude below the rate's departure from 1. The ratio of two rates, {{ref:eq:redshift-exact}}, has first-order part 1 − (u₂ − u₁), and two applications of {{ref:eq:rate-bound}}, with the cross term u₁(u₂ − u₁) they leave, bound what it omits; at the tower the bound is {{eval:number(ch25.one_way_bound(), 2)}}, a part in {{eval:f"{round(ch25.shift_over_bound(), -2):.0f}"}} of the shift. The first-order formula is the exact one, at the tower, to far better than any measurement of it. The condition |u| < ½ is part of the result: the expansion, and the weak metric with it, holds in a field where the potential's share of c² is small.

::: sim
`clocks.rate_at_rest`, `clocks.rate_truncation` and `clocks.clock_rate_ratio_bound` in `physics/relativity/general/clocks.py` compute the rate, the bound {{ref:eq:rate-bound}} and the ratio's bound, each moved outward past its own roundings; `metric.weak_field_ratio` refuses a potential whose share |Φ/c²| reaches ½ (A15a.1), and `metric.metric_components` returns the two coefficients of {{ref:eq:weak-metric}}, which are −1 and 1 at Φ = 0, the flat interval of Part IX.
:::

## The exact field of a point mass {#sec:schwarzschild}

The weak metric is the first order of something. In the winter of 1915 to 1916 Karl Schwarzschild{{index:Schwarzschild, Karl}}, serving as an artillery officer on the Russian front, found the exact solution of Einstein's field equations outside a single mass at rest.{{chronology:schwarzschild1916}} He sent it to Einstein, who presented it to the Prussian Academy in January 1916; Schwarzschild died that May, of a disease contracted at the front.[@schwarzschild1916] In his solution a clock held at rest at the radius r runs at

dτ/dt = √(1 − rₛ/r),  rₛ = 2 G M/c²,  {#eq:schwarzschild-rate}

where rₛ is the {{define:Schwarzschild radius}} of the mass. For the Earth rₛ = {{eval:number(ch25.schwarzschild_radii()[0].value * 1000, 3)}} mm; for the Sun, {{eval:number(ch25.schwarzschild_radii()[1].value / 1000, 3)}} km. With Φ = −G M/r, the factor 1 − rₛ/r is 1 + 2Φ/c² exactly, so for a clock at rest the exact field and the weak field give one and the same rate, √(1 + 2Φ/c²), at every radius. The two differ in the share of space, at the order Φ/c² that a clock at rest does not see. {{ref:fig:rate-bound}} sets the first-order rate 1 + Φ/c² beside the exact one from three Schwarzschild radii out to the distance of a GPS satellite and beyond. What the first order leaves out falls as the square of rₛ/r, and the bound {{ref:eq:rate-bound}} lies above it everywhere, close to it where the field is weak.

::: figure rate-bound
{{svg:ch25.rate_bound}}
How much the first-order clock rate 1 + Φ/c² leaves out of the exact rate √(1 − rₛ/r), against the distance in Schwarzschild radii, on logarithmic scales. Left: the solid line is the difference itself, worked without cancellation as u²/(√(1 + 2u) + 1 + u) with u = −rₛ/(2r), and the dashed line is the bound {{ref:eq:rate-bound}}; the two coincide to the eye from a few Schwarzschild radii out. Right: the difference over the bound, which stays below 1 everywhere and rises to 1 as r grows, the bound being exact in the limit. The dotted uprights mark the Earth's surface, {{eval:number(ch25.earth_in_schwarzschild_radii()[0], 2)}} Schwarzschild radii of the Earth from its centre, and a GPS orbit, {{eval:f"{ch25.earth_in_schwarzschild_radii()[1] / 1e9:.1f}"}} × 10⁹.
:::

## A satellite's day {#sec:gps}

A clock that moves through a field counts a time set by both its place and its speed. The metric {{ref:eq:weak-metric}} gives it: along a world line on which the clock is at the place x(t) with the velocity v(t),

τ = ∫ √((1 + 2Φ(x(t))/c²) − (1 − 2Φ(x(t))/c²) v(t)²/c²) dt,  {#eq:proper-time}

the integral running over the coordinate time from the start to the end. The time a clock counts along its own world line is its {{define:proper time}}. Equation {{num:eq:proper-time}} is a line integral along the world line: at each moment the clock's place sets the potential and its velocity the speed, and the integrand is the rate at which the clock runs at that event. With Φ = 0 it is the special relativity of {{ref:part:VI}}; with v = 0 it is the clock at rest of {{ref:sec:metric}}.

A satellite of the Global Positioning System moves on a nearly circular orbit of semi-major axis {{eval:"{:,.2f}".format(ch25.ORBIT.value / 1000).replace(",", " ")}} km, twice round in a sidereal day.[@ashby2003relativity, §9] Drawn in the plane of its orbit, its path is a circle about the Earth; drawn as a world line, its distance along one axis against time, it is a wave that goes twice through its full swing in a day, beside the straight world line of a clock on the ground ({{ref:fig:orbit}}). The circle hides time, which the world line shows on an axis, and the integral {{ref:eq:proper-time}} runs along the world line.

::: figure orbit
{{svg:ch25.orbit_and_world_line}}
A GPS orbit drawn twice. Left: the circular orbit in its plane, {{eval:"{:,.0f}".format(ch25.ORBIT.value / 1000).replace(",", " ")}} km from the Earth's centre, with the Earth to scale; time does not appear. Right: the same motion as a world line over one day, the satellite's x coordinate across and time up, twice round; the dashed line is a clock held on the ground at x = {{eval:number(ch25.EQUATOR.value / 1000, 4)}} km, whose world line is straight.
:::

On a circular orbit at radius a the satellite's speed is √(G M/a) = {{eval:number(ch25.gps_budget()["orbit speed"].value, 4)}} m/s, and both the potential and the speed stay fixed, so the integrand of {{ref:eq:proper-time}} is constant and the integral is the integrand times the day. The ground clock, on the equator at the Earth's equatorial radius {{eval:"{:,.0f}".format(ch25.EQUATOR.value).replace(",", " ")}} m, turns with the Earth at {{eval:number(ch25.gps_budget()["ground speed m/s"].value, 4)}} m/s. {{ref:fig:gps}} splits the satellite clock's gain over the ground clock in a day into its parts. The height, both clocks held at rest at their radii, gains the satellite {{eval:number(ch25.gps_budget()["height"].value, 5)}} μs. The satellite's speed takes back {{eval:number(-ch25.gps_budget()["satellite speed"].value, 4)}} μs, and the ground clock's speed returns {{eval:number(ch25.gps_budget()["ground speed"].value, 3)}} μs to the satellite. The net is {{eval:number(ch25.gps_budget()["net"].value, 5)}} μs a day, the satellite ahead. The speeds alone, the special relativity of {{ref:part:VI}}, would have it {{eval:number(-ch25.speed_alone_daily(), 3)}} μs behind.

::: figure gps
{{svg:ch25.gps_bars}}
A GPS clock's day against a clock on the equator, in microseconds, the satellite ahead to the right. The height gains {{eval:number(ch25.gps_budget()["height"].value, 4)}} μs; the satellite's speed loses {{eval:number(-ch25.gps_budget()["satellite speed"].value, 3)}}; the ground clock's own speed, {{eval:number(ch25.gps_budget()["ground speed m/s"].value, 3)}} m/s with the turning Earth, gives back {{eval:number(ch25.gps_budget()["ground speed"].value, 2)}}; the net, for an Earth taken as a point mass, is {{eval:number(ch25.gps_budget()["net"].value, 4)}}. The last bar is Ashby's rate offset for a clock on the geoid, {{eval:number(ch25.ashby_daily(), 5)}} μs a day, which includes the Earth's flattening.
:::

Neil Ashby's review of relativity in the system gives the offset that the system builds in: the fractional rate of a GPS clock exceeds that of a clock on the geoid by 4.4647 × 10⁻¹⁰, {{eval:number(ch25.ashby_daily(), 5)}} μs a day.[@ashby2003relativity, eq. 35] The point-mass Earth falls short of it by {{eval:number(ch25.ashby_daily() - ch25.gps_budget()["net"].value, 2)}} μs a day, and the shortfall has a name: the Earth is flattened, and the quadrupole term of its potential at the geoid, which Ashby's equation 18 includes and a point mass leaves out, is 3.76 × 10⁻¹³ of c², {{eval:number(ch25.quadrupole_daily(), 3)}} μs a day.[@ashby2003relativity, eq. 18] Ashby's figure carries no stated uncertainty, so the comparison is a check of arithmetic and of the terms included, and it decides nothing statistically. The system answers it in hardware. Each clock's frequency is set before launch to (1 − 4.4647 × 10⁻¹⁰) × 10.23 MHz, {{eval:"{:,.5f}".format(ch25.factory_frequency()).replace(",", " ")}} Hz, so that, once in orbit, it is seen on the ground to tick at 10.23 MHz.[@ashby2003relativity, eq. 36]

The offset was first measured before the system was trusted with it. The satellite NTS-2, launched in 1977 with a cesium clock, flew at about 4.2 Earth radii, and for about twenty days its clock ran without the correction. Its rate exceeded that of clocks on the ground by {{eval:number(ch25.nts2()[0], 4)}} parts in 10¹², against {{eval:number(ch25.nts2()[1], 4)}} predicted, short of it by {{eval:number(ch25.nts2_shortfall() * 100, 1)}} %; Ashby prints no uncertainty for either figure.[@ashby2003relativity, §5]{{experiment:nts2-1977}}{{chronology:nts2-1977}} Six years earlier, in October 1971, Joseph Hafele and Richard Keating had flown four cesium clocks round the world on commercial flights, once eastward and once westward. Against the clocks of the U.S. Naval Observatory the flown clocks lost 59 ± 10 ns going east and gained 273 ± 7 ns going west, against predictions of −40 ± 23 and 275 ± 21 ns, of which the height gave +144 and +179.[@hafele1972observed] The eastward clocks, moving with the Earth's turning, ran slow by their speed more than the westward ones, which moved against it; the height made both run fast.{{experiment:hafele1972-clocks}}{{chronology:hafele1971}}

::: sim
[A GPS clock](preset:GPS_CLOCKS) puts a satellite of 1 kg on its circular orbit at Ashby's semi-major axis under the planet's pull from the record (G M = {{eval:number(ch25.EARTH_GM.value, 10)}} m³/s²), steps it a day by velocity Verlet at 60 s, and holds a clock on the ground. The day's proper times are `clocks.proper_time_along` (A15a.4), Simpson's rule on 64 panels along each world line; the integrand on a circle at constant speed is constant, its second derivative is zero, and the range is proven, the rounding alone. The budget of {{ref:fig:gps}} is the same integral taken four times, with the speeds and the potential switched on and off. A15a.2 fixes the source as a point mass, which leaves out the quadrupole. `python tools/run_preset.py GPS_CLOCKS` prints both rows: the speed alone and the height and speed together, each beside Ashby's offset, "undecided" for want of a stated uncertainty.
:::

::: proof Newtonian equation of motion from extremal proper time in the weak-field metric
Consider a slow test body (v ≪ c) moving in a static weak gravitational field (|Φ|/c² ≪ 1) described by the metric ds² = −(1 + 2 Φ(𝐫)/c²) c² dt² + |d𝐫|². Its proper time along a path 𝐫(t) between fixed endpoints t₁ and t₂ is

τ[𝐫] = ∫_{t₁}^{t₂} √(1 + 2 Φ(𝐫)/c² − v²/c²) dt.

Expand the square root using √(1 + ε) = 1 + ε/2 + O(ε²) with ε = 2 Φ/c² − v²/c²:

τ[𝐫] = ∫_{t₁}^{t₂} [1 − (1/c²)(½ v² − Φ(𝐫)) + O((Φ/c²)², (v/c)⁴)] dt.

Maximizing the elapsed proper time τ[𝐫] is therefore identical, up to a negative multiplicative constant −1/c², to minimizing Hamilton's classical action S[𝐫] = ∫ (½ v² − Φ(𝐫)) dt from Chapter 17! Applying the Euler–Lagrange equation immediately recovers Newton's equation of motion d²𝐫/dt² = −∇Φ(𝐫)—proving that in the slow-motion weak-field limit, Newtonian gravity is entirely encoded in the spatial variation of the time-time metric coefficient g_{00} = −(1 + 2 Φ/c²).
:::

::: example ch26-gps-budget Step-by-step daily relativistic offset of a GPS atomic clock
A GPS satellite orbits in a circular orbit of radius r_s = 26 561.75 km around Earth (G M = 3.9860044 × 10¹⁴ m³/s², equatorial radius R_E = 6378.137 km). Compute the fractional clock rate shift relative to a stationary clock at the equator:

1. *Gravitational blueshift (potential term):* Because the satellite sits higher in Earth's potential well,
(Φ(r_s) − Φ(R_E)) / c² = (G M / c²) (1/R_E − 1/r_s) = (4.4350 × 10⁻³ m) (1.56786 × 10⁻⁷ − 3.7648 × 10⁻⁸) m⁻¹ = +5.284 × 10⁻¹⁰.
Multiplied by 86 400 s/day, the satellite clock gains +45.65 μs/day from altitude alone.

2. *Kinematic time dilation (orbital speed):* The circular orbital speed satisfies v_s² = G M / r_s, so
−v_s² / (2 c²) = −G M / (2 r_s c²) = −0.8349 × 10⁻¹⁰,
costing the satellite −7.21 μs/day relative to a non-rotating clock at infinity.

3. *Equatorial rotation correction:* The ground clock turns eastward at v_E = Ω_E R_E = 465.1 m/s, losing −v_E²/(2 c²) = −1.20 × 10⁻¹² (−0.10 μs/day), which adds +0.10 μs/day to the satellite's lead.

Combining all three terms for a spherical Earth yields +45.65 − 7.21 + 0.10 = +38.54 μs/day (and including Earth's J₂ oblateness at the geoid shifts this to Ashby's built-in 38.57 μs/day). Left uncorrected, 38.5 μs/day multiplied by c would accumulate 11.5 km of positioning drift every single day.
:::

## What the metric holds back {#sec:holds-back}

The clocks have tested one coefficient of the metric, the one in front of c² dt², and they have tested it to first order in Φ/c²: in the tower to a per cent, in the satellites to the tenth of a microsecond in a day that the system needs. The other coefficient has not entered. A clock at rest does not feel the share of space, and a clock on an orbit at {{eval:number(ch25.gps_budget()["orbit speed"].value / 1000, 2)}} km/s feels it at the order v²Φ/c⁴, some {{eval:number(ch25.space_share_on_orbit(), 1)}}. Newton's gravity, read through this metric, is the statement that clocks run at different rates at different heights: the time part of the metric, expanded to first order, gives back the potential Φ, and a body that moves slowly in it, as {{ref:ch:27}} will show, follows Newton's law. The equivalence principle has turned the equality of the two masses into a property of time.

A body that moves fast, or for a long time, sees more. Mercury moves at about {{eval:number(ch25.mercury_speed(), 2)}} km/s, the circular speed √(G M/a) at its mean distance, deep in the Sun's potential, round and round for centuries, and the small terms that the clock at rest never meets add up, orbit after orbit, to a turning of its ellipse. What the same metric does to an orbit, and whether it accounts for Clemence's {{eval:number(ch25.clemence_residual().value.value, 4)}} arcseconds, is the question {{ref:ch:27}} takes up.

## Problems

::: problem ch26-p1 estimate
Optical strontium lattice clocks achieve fractional frequency stability of 10⁻¹⁸. Using Δν/ν = g Δh / c², what minimum vertical height difference Δh on Earth's surface can such a clock resolve as a measurable gravitational redshift?
::: shows
Δh = (c² / g) (Δν/ν) ≈ (8.988 × 10¹⁶ / 9.81) × 10⁻¹⁸ m ≈ 9.2 mm—less than a single centimetre!
:::

::: problem ch26-p2 derivation
Show that for an elliptical orbit of semi-major axis a and eccentricity e in a weak point-mass field, the virial theorem implies that the orbit-averaged fractional rate shift of a satellite clock relative to a stationary clock at infinity is ⟨Δτ/Δt − 1⟩ = −3 G M / (2 a c²), independent of eccentricity e, whereas the instantaneous rate oscillates with period T and peak-to-peak amplitude Δ(dτ/dt) = 4 G M e / [a (1 − e²) c²].
::: shows
Using v² = G M (2/r − 1/a) and ⟨1/r⟩ = 1/a, the time-averaged shift is ⟨−G M/(r c²) − v²/(2 c²)⟩ = −G M/(c²) [2⟨1/r⟩ − 1/(2a)] = −3 G M/(2 a c²). Evaluating at periapsis r_p = a(1 − e) and apoapsis r_a = a(1 + e) gives the stated periodic oscillation (the eccentricity correction built into GPS receiver software).
:::

::: problem ch26-p3 estimate
A white dwarf of mass M = 1.0 M_⊙ and radius R = 6000 km (similar to Sirius B) emits a hydrogen-α spectral line (λ₀ = 656.28 nm) from its photosphere. Compute the exact Schwarzschild gravitational redshift z = (1 − 2 G M / (R c²))^{−1/2} − 1 and the apparent Doppler recession velocity c z in km/s.
::: shows
r_s = 2 G M / c² = 2.953 km, so r_s / R = 4.922 × 10⁻⁴, yielding z = 2.462 × 10⁻⁴ and apparent recession speed c z ≈ 73.8 km/s (Δλ ≈ 0.162 nm).
:::

::: problem ch26-p4 conceptual
Explain why an observer freely falling past a stationary laboratory clock in a uniform gravitational field measures no gravitational redshift over an infinitesimal distance, yet a stationary tower of height h > 0 cannot be transformed into a single global inertial frame across its entire height around a spherical planet.
::: shows
Free fall cancels the local uniform acceleration (first derivatives of g_{μν}), leaving a locally Minkowskian frame; however, across a finite sphere of radius R the radial convergence of gravity produces nonzero tidal accelerations 2 g h / R (second derivatives of g_{μν}, i.e., Riemann curvature), which no coordinate transformation can remove.
:::

## Further reading

- A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen" (1907), Part V, §§17 to 20: the equivalence principle and its first consequences for clocks and light, in eight pages.
- R. V. Pound and G. A. Rebka, "Apparent Weight of Photons" (1960), and B. D. Josephson's letter on the temperature shift printed beside it: the tower, the table and the reduction, in five pages.
- N. Ashby, "Relativity in the Global Positioning System", *Living Reviews in Relativity* (2003): every relativistic term of the system, with the numbers.
- C. M. Will, "The Confrontation between General Relativity and Experiment", *Living Reviews in Relativity* (2014), section 2: the equivalence principle and the redshift tests since Pound and Rebka.
- A. Pais, *'Subtle is the Lord': The Science and the Life of Albert Einstein* (1982), chapters 9 to 11: the road from 1907 to 1915.
