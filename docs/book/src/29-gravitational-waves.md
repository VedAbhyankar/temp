# Gravitational waves

::: sim
The numbers of this chapter are worked out as the book is built, by the functions of `tools/book_figures/ch28.py` on `physics/relativity/general` and the record `HULSE_TAYLOR` (`simulation/datasets/hulse_taylor.py`, Weisberg and Huang 2016); the verdicts are the preset's own.

{{session}}
>>> import math
>>> from book_figures import ch28
>>> from book_figures.ch0_marks import number
>>> from physics.relativity.general import inspiral
{{/session}}
:::

A pulsar is a clock. PSR B1913+16 sends a pulse every 59 milliseconds, and it goes round a companion star once in {{eval:f"{ch28.PERIOD.value / 3600:.2f}"}} hours. Kepler's third law ties the period of an orbit to its size, and Newton's law of gravitation keeps both fixed: two bodies alone, with no friction and nothing to collide with, return to the same orbit for ever (the chapter on universal gravitation). The orbit of this pair is getting shorter. Each year it takes {{eval:f"{-ch28.period_loss_per_year():.1f}"}} microseconds less to go round, and the two stars come {{eval:f"{-ch28.shrink_per_year():.1f}"}} metres closer. The energy the orbit loses leaves the system as gravitational waves, a disturbance of the metric that travels outward at the speed of light. This chapter follows the history first, from Einstein's papers of 1916 and 1918 through forty years of doubt over whether the waves are real, to the pulsar that settled the matter; then it derives, in logical order, the power a moving mass radiates, the decay of an elliptic orbit, and the comparison with the pulsar's record. The history comes first because the derivation's approximations are the ones the doubters attacked, and each is easier to judge once the reader knows what was at stake.

## A clock in an orbit {#sec:discovery}

Russell Hulse was a graduate student of Joseph Taylor's, running a search for new pulsars with the 1000-foot radio telescope at Arecibo in Puerto Rico while Taylor worked from Amherst. In data taken on 2 July 1974 the search found a pulsar at the position of PSR 1913+16; the search's output gave its period as about 53 ms, and Hulse corrected it by hand, with the search's standard factor of 1.1112, to 59 ms.[@hulse1993nobel, 61–62] On 25 August he tried the standard measurement of a better period: two short observations near the start and the end of the two-hour window in which the pulsar crossed the telescope's beam, each folded to give a period, the two compared before the phase was connected between them. The two periods, corrected for the Earth's motion, should have agreed to within the measurement's small error. They differed by 27 microseconds.[@hulse1993nobel, 62] A second attempt two days later disagreed by more.

Hulse suspected his instruments. The pulsar was the fastest he had seen, and the 10 ms sampling of the search resolved its pulses poorly, so he set up a special observation at higher time resolution. The data of 1 and 2 September showed the period falling steadily through each two-hour run, too fast for the Earth's Doppler shift to explain. The two days' curves had the same shape, and they matched when one was shifted by 45 minutes.[@hulse1993nobel, 63–64] A pulse period that repeats its pattern on a cycle a little shorter than the day is the signature of a clock moving round an orbit: the period is Doppler-shifted, longer as the pulsar recedes and shorter as it approaches. Hulse set himself a test before announcing anything: if the pulsar were in an orbit, its period would have to stop falling, reach a minimum and rise again. The data of 16 September showed the minimum. On 18 September he wrote to Taylor that the pulsar was in a high-velocity binary orbit with a period of about eight hours.[@hulse1993nobel, 64] Hulse and Taylor's letter reached the Astrophysical Journal on 18 October 1974 and appeared in January 1975. From about 200 observations of five minutes each it reported a pulse period varying between 0.058967 and 0.059045 s over a cycle of 0.3230 d, an orbital period of 27 908 ± 7 s and an eccentricity of 0.615 ± 0.010, and it concluded that the unseen companion is a compact object, "probably a neutron star or a black hole".[@hulse1975discovery, L51–L52] It closed on what the clock would measure: the relativistic Doppler shift and the gravitational redshift "will be easily measurable", and the periastron "should amount to about 4° per year".[@hulse1975discovery, L53] Today's period and eccentricity lie {{eval:f"{ch28.ht1975_against_today()[0][4]:.2f}"}} and {{eval:f"{ch28.ht1975_against_today()[1][4]:.2f}"}} of the 1975 uncertainties from those first figures.{{index:Hulse, Russell A.}}

The orbit's period is now known as {{eval:f"{ch28.PERIOD.value:.6f}"}} s, {{eval:f"{ch28.PERIOD.value / 3600:.2f}"}} hours, with a projected orbital velocity of 300 km/s.[@weisberg2010timing, 1] The companion, subsequent studies showed, is also a neutron star, so neither body has a surface the other can raise a large tide on, and the pair is two compact masses in an orbit of eccentricity {{eval:f"{ch28.ECCENTRICITY.value:.7f}"}}.[@weisberg2010timing, 1; @weisberg2016relativistic, table 2] Two consequences of general relativity were measured first: the periastron advances at {{eval:f"{ch28.HULSE_TAYLOR['periastron advance ω̇'].value.value:.6f}"}} degrees a year, some 35 000 times Mercury's rate (Taylor and others, 1976), and the pulses arrive with the Einstein delay γ, the combined effect of the pulsar's clock running at a varying rate as its speed and depth in the companion's field change round the orbit.[@weisberg2010timing, 1; @weisberg2016relativistic, table 2]

The third consequence is the decay. Write P_b for the orbital period and Ṗ_b = dP_b/dt for its rate of change, a pure number (seconds per second). Timing at Arecibo from 1981 to 2012 gives the observed rate as Ṗ_b = {{eval:ch28.fixed(ch28.OBSERVED.value.value * 1e12, 3)}} ± {{eval:f"{ch28.OBSERVED.sigma.value * 1e12:.3f}"}} × 10⁻¹².[@weisberg2016relativistic, table 2] Part of it is an effect of where we watch from: the pulsar and the Sun move in the Galaxy's field at different accelerations, and the changing Doppler factor between them shortens the apparent period at Ṗ_b^gal = {{eval:ch28.fixed(ch28.GALACTIC.value.value * 1e12, 3)}} ± {{eval:f"{ch28.GALACTIC.sigma.value * 1e12:.3f}"}} × 10⁻¹², computed from the Galaxy's rotation and the pulsar's distance and proper motion; the distance sets its error.[@weisberg2016relativistic, §4.1] The difference is the intrinsic rate,

Ṗ_b = (−2.398 ± 0.004) × 10⁻¹².  {#eq:measured}

Newton's law predicts zero for it. The energy of a bound pair is E = −GMμ/(2a), with M = m_p + m_c the total mass, μ = m_p m_c/M the reduced mass and a the semi-major axis (the chapter on universal gravitation); a conserved E fixes a, and a fixed a fixes P_b by Kepler's third law. The measured rate, set beside zero, stands {{eval:f"{ch28.verdict_kepler().separation:.1f}"}} standard deviations away. The orbit loses energy, and the two bodies have nothing to lose it to except the field between them.

::: sim
The preset [The Hulse-Taylor pulsar's orbit shrinks](preset:HULSE_TAYLOR_DECAY) runs the two stars, of the masses and orbit of the record `HULSE_TAYLOR`, under Newton's gravity for one orbit at a step of 120 s, and sets two predictions beside the intrinsic rate. Its first row reads "{{eval:ch28.preset_evidence()[0][0]}}": {{eval:f"{ch28.preset_evidence()[0][1]:.2f}"}} σ, "{{eval:ch28.preset_evidence()[0][2]}}" (A0.40). The run also prints the sizes of what Newton's law leaves out, estimated at the stars' places: (v/c)² = 2.3 × 10⁻⁶ and GM/(rc²) = 5.53 × 10⁻⁶; and it flags assumption A5.1, that gravity acts at once, since light takes 2.521 s to cross the orbit, 0.00299 of the time in which the bodies move appreciably (A11.52). A pull aimed at the companion's retarded place, the kind of retarded pull Laplace considered in 1776, would widen the orbit by about 0.0188 of its size every orbit, the run estimates; the measured decay changes a by a part in 10¹² an orbit. Gravity's finite speed shows itself through a mechanism far subtler than a delayed pull.[@kennefick1997controversies, 5]
:::

## Einstein's waves, 1916 and 1918 {#sec:einstein}

Einstein proposed gravitational radiation in 1916, in a paper exploring the consequences of his field equations of November 1915; it gave the first concrete description of such waves in a relativistic field theory.[@einstein1916naeherung; @kennefick1997controversies, 4]{{index:Einstein, Albert!gravitational waves}} The idea was older. Laplace had considered in 1776 whether a finite speed of gravity could damp an orbit, hoping to explain the decrease of the Moon's orbital period that ancient eclipses showed, and concluded in 1825 that the lunar effect had conservative causes and that propagation times had no observable effect in real systems. Poincaré suggested in 1908 that planetary orbits should lose energy to waves in the gravitational field, too slowly to matter for Mercury.[@kennefick1997controversies, 5]

Einstein worked in the linearised theory: the metric written as the flat metric of special relativity plus a small correction, with the field equations kept to first order in the correction. The equations then take the form of Maxwell's equations for potentials, and their solutions include waves moving at c. The 1916 paper carried errors, among them the conclusion that a spherically symmetric motion of matter could radiate.[@kennefick1997controversies, 24 n. 17] In the paper of 1918, "Über Gravitationswellen", Einstein corrected them and computed the flux of energy the waves carry far from their source; by conservation of energy he assigned an equal loss to the source.[@einstein1918wellen; @kennefick1997controversies, 4] The flux depends on the changing mass quadrupole moment of the source, and the result became known as the quadrupole formula.{{index:quadrupole formula}}

The analogy with electromagnetism that made the calculation possible also marks the difference. An accelerated charge radiates through its changing dipole moment. The gravitational dipole moment of an isolated system is its mass times the place of its centre of mass, and the centre of mass of an isolated system moves uniformly, so the dipole's second derivative vanishes and the lowest order of gravitational radiation is the quadrupole.[@kennefick1997controversies, 4]

Arthur Eddington took the calculation up in 1922. Hermann Weyl (1921) and Einstein had classified the linearised waves into three kinds, transverse-transverse, transverse-longitudinal and longitudinal-longitudinal; Eddington showed that the last two are artefacts of the coordinates, which "propagate with the speed of thought", any speed the choice of coordinates gives them. The transverse-transverse waves carry energy; Eddington reproduced Einstein's quadrupole formula and corrected a factor of two in it, and he noted that the linearised theory does not apply to sources held together by their own gravitation, such as binary stars.[@eddington1922propagation; @kennefick1997controversies, 5–6] That remark is the seed of the next forty years' doubt: the formula was derived for masses moved by some other force, and the only systems massive and fast enough to radiate detectably are held together by gravity itself.

## Do the waves carry energy? {#sec:doubt}

In 1936 Einstein and Nathan Rosen set out to find exact wave solutions of the full field equations. They could not construct a plane wave without singularities in the components of the metric, and concluded that regular periodic waves were impossible. The journal to which Einstein first sent the paper had it refereed, and the anonymous referee observed that in cylindrical coordinates the difficulty disappears and the metric describes cylindrical waves; Einstein sent the paper to another journal. Howard Percy Robertson, back in Princeton that summer, went through the argument with Leopold Infeld and found the error, and Einstein changed the paper in proof; it appeared in the Journal of the Franklin Institute in 1937 describing cylindrical waves.[@kennefick1997controversies, 3] Robertson wrote in February 1937 to Tate, whose journal had refereed it, that the paper "when it came back in galley proofs was completely revised because I had been able to convince him in the meantime that it proved the opposite of what he thought."[@kennefick1997controversies, 3] Rosen continued to argue that plane waves were impossible, in 1937 and again in 1955.[@kennefick1997controversies, 3–4]

The doubt took a second form after the war. A charge radiates when it is accelerated. A body in free fall follows a geodesic and feels no force; in the local sense of the equivalence principle the body held still in a hand is the accelerated one. Infeld and Scheidegger's calculations of the motion of such bodies found that two masses on geodesics, as the stars of a binary are, radiate nothing.[@kennefick1997controversies, 11]

The conference on the role of gravitation in physics at Chapel Hill, North Carolina, from 18 to 23 January 1957, met with the question open.[@kennefick1997controversies, 28; @rickles2011chapelhill]{{index:Chapel Hill conference (1957)}} Hermann Bondi distinguished two masses waved about at the ends of someone's arms, which do not follow geodesics and plainly radiate, from the two stars of a binary.[@kennefick1997controversies, 11] In the session on waves, discussing a cylindrically symmetric example, he said the waves "carry no energy with them": the mass of the source falls while the wave goes out and returns to its original value as the wave dies down. "To my mind the electromagnetic field is like money spent. I do not get it back unless someone is very charitable. The gravitational field is more like my breathlessness when I do my exercise. When I stop, I regain my breath."[@marder2011waves] Felix Pirani presented the tool that settled the question. He took the Riemann curvature tensor, which no choice of coordinates can remove, and showed through the equation of geodesic deviation how a passing wave moves neighbouring free particles relative to one another.[@kennefick1997controversies, 12]

Later, in the session on the quantization of gravity, Rosenfeld remarked that "the question of the existence and absorption of waves is crucial for the question whether there is any meaning in quantizing gravitation." Bondi agreed: "this vexed question of the existence of gravitation waves does become more important for this reason."[@rickles2011quantization] Richard Feynman answered with an argument from Pirani's equation, which he wrote out in a supplement distributed to the participants:{{index:Feynman, Richard P.!sticky bead}}

> I think it is easy to see that if gravitational waves can be created they can carry energy and can do work. Suppose we have a transverse-transverse wave generated by impinging on two masses close together. … I think I can show that the second in accelerating up and down will rub the stick, and therefore by friction make heat. … Hence it rubs the stick, and generates heat.[@feynman2011reality]

Two masses lie close together, one fixed to a stick and one free to slide along it. A passing wave moves the free mass back and forth relative to the other, by the geodesic deviation Pirani had computed; the sliding mass rubs the stick, friction makes heat, and the heat is energy taken from the wave. Whatever can absorb a wave can emit one. The argument became known, in later retelling, as the sticky bead. In 1957 Bondi published a version of it in Nature, and Joseph Weber and John Wheeler another; Weber went on, within a few years, to build large resonant metal bars to detect the waves.[@bondi1957plane; @kennefick1997controversies, 12–13] Feynman later wrote to Victor Weisskopf that he had been "surprised to find a whole day at the conference devoted to this question".[@kennefick1997controversies, 14]

Whether a binary held together by its own gravity loses energy at the quadrupole formula's rate stayed in dispute. In the 1970s Peter Havas, Arnold Rosenblum and Jürgen Ehlers warned that the formula was being used where no derivation from the full theory supported it.[@kennefick1997controversies, 16] Hulse and Taylor's pulsar turned the argument into a measurement. Taylor and his colleagues detected the decay in 1979, and in 1980 Taylor and McCulloch announced an orbital period decrease agreeing with the quadrupole formula to about 20 per cent.[@weisberg2010timing, 1; @kennefick1997controversies, 16] The theoretical work of the following decade, by approaches more varied and more detailed than before, mostly vindicated the formula, and the agreement of the data, sharpened by Taylor and Weisberg's analyses of 1982 and 1989, ended the public controversy for most relativists.[@kennefick1997controversies, 16–19]

| Year | Position | Source |
| --- | --- | --- |
| 1916 | Linearised waves exist; spherical motions radiate (an error) | Einstein, through Kennefick |
| 1918 | The quadrupole formula; the source loses the energy the waves carry | Einstein, through Kennefick |
| 1922 | Two of the three kinds of wave are coordinate artefacts; the formula holds for sources moved by other forces | Eddington, through Kennefick |
| 1936–1937 | No regular plane waves; then cylindrical waves | Einstein and Rosen, Robertson |
| 1957 | The wave's energy returns to the source; the sticky bead takes energy from the wave | Bondi; Feynman, Bondi, Weber and Wheeler |
| 1976–1980 | The formula unproven for self-gravitating binaries; the pulsar's decay agrees at 20 per cent | Ehlers, Rosenblum and Havas; Taylor and McCulloch |

## The linearised field and its waves {#sec:linearised}

We now derive the quadrupole formula. The derivation follows Einstein's route, in the linearised theory, with each approximation named where it enters and its size for the pulsar beside it. The signature of the metric is (−, +, +, +), indices run over 0 to 3 for spacetime and 1 to 3 for space, and a repeated index is summed.

Write the metric as the flat metric η_μν plus a small correction:

g_μν = η_μν + h_μν,  |h_μν| ≪ 1.  {#eq:weak}

The first approximation is the weak field. Near a mass M at distance r the correction has the size GM/(rc²) ({{ref:ch:26}}); for the pulsar's orbit, GM/(ac²) = {{eval:ch28.sci(ch28.compactness(), 3)}}, so the terms of second order in h, which the linear equations drop, are smaller than the first by about that factor. Define the trace-reversed field ψ_μν = h_μν − ½ η_μν h, with h = η^{αβ} h_αβ. The coordinates can be chosen (the Lorenz gauge, ∂^μ ψ_μν = 0) so that Einstein's field equations, kept to first order in h, become one wave equation for each component:

□ψ_μν = −(16πG/c⁴) T_μν,  {#eq:linear-field}

where □ = −∂²/(c²∂t²) + ∇² is the wave operator of {{ref:ch:20}} and T_μν the stress-energy tensor of the matter. The coefficient is fixed by the Newtonian limit, and the check is short. For a static source of mass density ρ, T_00 = ρc² and the other components are negligible; {{ref:eq:linear-field}} reads ∇²ψ_00 = −16πGρ/c², and Poisson's equation ∇²Φ = 4πGρ gives ψ_00 = −4Φ/c². The trace is ψ = η^{00}ψ_00 = 4Φ/c², and undoing the trace reversal, h_00 = ψ_00 − ½η_00 ψ = −2Φ/c² and h_ij = ψ_ij − ½δ_ij ψ = −2Φ δ_ij/c². These are the metric of a weak static field that {{ref:ch:26}} measured with clocks and {{ref:ch:28}} with light, γ = 1 included. Equation {{num:eq:linear-field}} therefore contains Newton's law, and it adds what Newton's law lacks: a change in the source reaches a distant point at speed c.

The wave equation's solution that carries signals outward is the retarded one, built as {{ref:ch:20}} built the retarded potentials of a moving charge:

ψ_μν(t, x) = (4G/c⁴) ∫ T_μν(t − |x − x′|/c, x′)/|x − x′| d³x′.  {#eq:retarded}

The source here is a density, a field T_μν spread over space, while the pulsar and its companion are two bodies. The passage from bodies to a density is the one made for the Newtonian potential of many masses: a body of mass m at x_a contributes m δ³(x − x_a) to the mass density, and the integral over a sum of such terms becomes a sum over the bodies. The continuous form is wanted because the conservation law used below is a differential equation, ∂_μ T^{μν} = 0, which has a meaning for a field; for point bodies it holds in the sense of distributions and returns the bodies' equations of motion. The point-mass model is licensed by the bodies' sizes: a star's own shape enters the orbit through tides, at relative order (R/a)⁵ for a star of radius R, so any star smaller than a thousandth of the separation, {{eval:f"{ch28.semi_major_axis() * 1e-3 / 1e3:.0f}"}} km, leaves a term below 10⁻¹⁵ of the leading one. Two neutron stars are far inside that bound.

Far from the source, at a distance r much greater than the source's size and its wavelength, the denominator |x − x′| can be replaced by r, and the retarded time t − |x − x′|/c by t − r/c + n·x′/c, with n the unit vector toward the field point. The term n·x′/c is the time light takes to cross the source; it is small beside the period of the motion when the source's speeds are small beside c. That is the second approximation, slow motion. For the pulsar, the speed at periastron is v/c = {{eval:f"{ch28.speeds()[0]:.4f}"}}, and the wave's reduced wavelength at periastron is {{eval:f"{ch28.wavelength_over_size():.0f}"}} times the orbit's size there. Dropping n·x′/c leaves

ψ_ij = (4G/(c⁴r)) ∫ T^{ij}(t − r/c, x′) d³x′.  {#eq:far}

The space components of T are stresses and momentum flows, hard to know inside a star. The conservation law trades them for the mass density, which is known. In flat spacetime ∂_μ T^{μν} = 0 has two parts, ∂_0 T^{00} + ∂_k T^{k0} = 0 and ∂_0 T^{0i} + ∂_k T^{ki} = 0, with x⁰ = ct. Differentiating the first by x⁰ and using the second gives ∂_0∂_0 T^{00} = ∂_k∂_l T^{kl}. Multiply by x^i x^j and integrate over a region enclosing the source. Integrating by parts twice moves the derivatives onto x^i x^j, the surface terms vanishing outside the source, and ∂_k∂_l(x^i x^j) = δ_k^i δ_l^j + δ_l^i δ_k^j; so

∫ T^{ij} d³x = (1/(2c²)) d²/dt² ∫ T^{00} x^i x^j d³x.  {#eq:virial}

For slow motion T^{00} = ρc² to leading order, the integral on the right is the second moment of the mass, I_ij = ∫ ρ x_i x_j d³x, which for point bodies is Σ_a m_a x_ai x_aj, and

ψ_ij = (2G/(c⁴r)) d²I_ij/dt² (t − r/c).  {#eq:far-field}

The third approximation sits in {{ref:eq:virial}}. It used the conservation law of flat spacetime, which ignores the gravitational field's own stresses. For a binary held by gravity those stresses are of the same order as the kinetic terms in T^{ij}, so the step is Eddington's objection of 1922 in a precise form. The full treatment carries the field's stresses in the source and arrives at the same leading term; that derivation, through the field equations to second order, is taken up in {{ref:ch:IF}}, and the pulsar's agreement below is the measurement that tests it.

Of the six components of ψ_ij, a gauge transformation removes all but two: in the wave zone the physical part is transverse to n and traceless. With the projector P_ij = δ_ij − n_i n_j, the transverse-traceless part of a symmetric tensor A is A^TT_ij = Λ_ij,kl A_kl, Λ_ij,kl = P_ik P_jl − ½ P_ij P_kl. The trace of I_ij projects out entirely, so it can be removed first: the quadrupole moment is

Q_ij = I_ij − ⅓ δ_ij I_kk,  h^TT_ij = (2G/(c⁴r)) Λ_ij,kl d²Q_kl/dt².  {#eq:tt}

The energy the wave carries through a surface, averaged over several wavelengths, is

dE/(dt dA) = (c³/(32πG)) ⟨∂_t h^TT_ij ∂_t h^TT_ij⟩.  {#eq:isaacson}

This flux cannot be read off the linear equations: energy is quadratic in the field, and the linear theory has no expression for it. It comes from the field equations to second order in h, averaged over a region larger than a wavelength, and its derivation belongs with the curvature of {{ref:ch:IF}}. The power through a sphere of radius r is r² times the flux integrated over directions. The only directional factor is Λ, and

Λ_ij,kl Q_ij Q_kl = Q_ij Q_ij − 2 n_i Q_ij Q_jk n_k + ½ (n_i Q_ij n_j)²,  {#eq:lambda}

as follows from multiplying out the projectors with Q traceless. The averages of products of n over the sphere are fixed by symmetry: the average of n_i n_j is δ_ij/3, and the average of n_i n_j n_k n_l is (δ_ij δ_kl + δ_ik δ_jl + δ_il δ_jk)/15. The second term of {{ref:eq:lambda}} averages to −(2/3) Q_ij Q_ij. The third averages to (1/30)(Q_ii Q_kk + 2 Q_ij Q_ij) = (1/15) Q_ij Q_ij, the trace vanishing. The sum is (1 − 2/3 + 1/15) Q_ij Q_ij = (2/5) Q_ij Q_ij, and over the whole sphere

∮ Λ_ij,kl Q_ij Q_kl dΩ = (8π/5) Q_ij Q_ij.  {#eq:sky}

Putting {{ref:eq:tt}}, {{ref:eq:isaacson}} and {{ref:eq:sky}} together, the factors of r cancel, (c³/(32πG)) (4G²/c⁸) (8π/5) = G/(5c⁵), and the power radiated is the quadrupole formula:{{index:quadrupole formula!derived}}

P = (G/(5c⁵)) ⟨d³Q_ij/dt³ d³Q_ij/dt³⟩.  {#eq:quadrupole}

The factor G/c⁵ = 1/({{eval:ch28.sci(ch28.c5_over_g())}} W) explains why no laboratory source radiates measurably: the power is the square of the quadrupole's third derivative divided by c⁵/G, which for a binary is (v/c)¹⁰ times c⁵/G within factors of order one.

::: sim
`ch28.sky_average` integrates {{ref:eq:sky}} over the sphere for one traceless Q, with five Gauss-Legendre nodes in cos ϑ and 48 equal steps in φ, both exact for an integrand of degree four: it returns {{eval:f"{ch28.sky_average():.15f}"}} against 8π/5 = {{eval:f"{8 * math.pi / 5:.15f}"}}, equal to the float's rounding.
:::

The approximations have now all entered, and each has a first omitted term. The weak field drops terms of relative order GM/(ac²) = {{eval:ch28.sci(ch28.compactness())}}; slow motion drops the next multipoles, the mass octupole and the current quadrupole, whose power is of relative order (v/c)², at most {{eval:ch28.sci(ch28.speeds()[0] ** 2)}} at periastron; the flat-space conservation law drops the field's own stresses, of the same order GM/(ac²) by the virial theorem. Together these are the first post-Newtonian correction to the power, a relative term of order 10⁻⁵ for the pulsar, its coefficient an estimate of order ten. The measurement {{ref:eq:measured}} has a relative standard uncertainty of {{eval:f"{ch28.MEASURED.sigma.value / -ch28.MEASURED.value.value * 100:.2f}"}} per cent, so the formula's model error lies two orders of magnitude below the measured σ.

## The power of a Kepler ellipse {#sec:peters}

P. C. Peters and J. Mathews applied the quadrupole formula in 1963 to two point masses on a Kepler orbit, and Peters in 1964 derived how the orbit's size and shape change.[@peters1963radiation; @peters1964radiation]{{index:Peters, P. C.}} We derive their result here from {{ref:eq:quadrupole}}.

Place the origin at the centre of mass. The two bodies are at x m_c/M and −x m_p/M, with x the relative position, so I_ij = μ x_i x_j. Newton's law gives the relative acceleration d²x/dt² = −GMx/r³, and differentiating once more gives d³x/dt³ = −GM(v/r³ − 3ṙx/r⁴), with v = dx/dt and ṙ = dr/dt. The third derivative of a product of two factors has four terms, x_i (d³x_j/dt³) + 3 v_i (d²x_j/dt²) + 3 (d²x_i/dt²) v_j + (d³x_i/dt³) x_j, and with the accelerations substituted they collect into

d³I_ij/dt³ = −(2GMμ/r³) [2(x_i v_j + x_j v_i) − 3(ṙ/r) x_i x_j].  {#eq:third}

Its trace, with x·v = rṙ, is −(2GMμ/r³) rṙ. Contracting {{ref:eq:third}} with itself gives (2GMμ/r³)² r² (8v² − 7ṙ²), and subtracting a third of the trace squared, as Q_ij Q_ij = I_ij I_ij − ⅓ (I_kk)² requires, leaves (2GMμ/r³)² r² (8v² − 22ṙ²/3). With {{ref:eq:quadrupole}}, the power at any instant is

P = (8/15) (G³M²μ²/(c⁵r⁴)) (12v² − 11ṙ²).  {#eq:pm-instant}

::: sim
`ch28.third_derivative_check` takes d³I_ij/dt³ along an exact Kepler orbit of the pulsar's eccentricity by the central difference [f(t + 2h) − 2f(t + h) + 2f(t − h) − f(t − 2h)]/(2h³), in units with GM = a = 1, and sets (1/5) Q_ij Q_ij beside {{ref:eq:pm-instant}} at twelve times round the orbit. The largest relative difference is {{eval:ch28.sci(ch28.third_derivative_check(h=1e-2))}} at h = 0.01 and {{eval:ch28.sci(ch28.third_derivative_check(h=5e-3))}} at h = 0.005: a quarter for half the step, the difference formula's error of order h², and no sign of a discrepancy in the closed form.
:::

On the ellipse r = p/(1 + e cos θ), with p = a(1 − e²) the semi-latus rectum and θ the true anomaly measured from periastron, the speeds are known from the chapter on universal gravitation: v² = (GM/p)(1 + 2e cos θ + e²) and ṙ = √(GM/p) e sin θ. Then 12v² − 11ṙ² = (GM/p)[12(1 + e cos θ)² + e² sin² θ], the e² cos² θ and e² sin² θ terms combining through cos² + sin² = 1, and

P(θ) = (8/15) (G⁴M³μ²/(c⁵p⁵)) (1 + e cos θ)⁴ [12(1 + e cos θ)² + e² sin² θ].  {#eq:pm-theta}

The factor (1 + e cos θ)⁶ makes the power at periastron much larger than at apastron. For the pulsar's orbit the power at periastron is {{eval:f"{ch28.peak_over_mean():.1f}"}} times the orbit's average and the power at apastron {{eval:f"{ch28.apastron_over_mean():.4f}"}} times it; half of each orbit's energy leaves in the {{eval:f"{ch28.half_energy_fraction() * 100:.1f}"}} per cent of the period nearest periastron ({{ref:fig:burst}}).

::: figure burst
{{svg:ch28.power_along_orbit}}
The power the pulsar's orbit radiates, as a multiple of its average over the orbit, against the time from periastron in units of the period, from {{ref:eq:pm-theta}} with θ found from Kepler's equation at each time. The radiation comes in a burst at each periastron, of {{eval:f"{ch28.peak_over_mean():.1f}"}} times the average; the dashed line is the average.
:::

What changes the orbit is the energy lost per orbit, the time average of P over a period T. The average is an integral, (1/T)∫P dt, and its evaluation passes from the instants of the orbit to a continuous sum over them. In θ, Kepler's second law gives dt = r² dθ/√(GMp), and with T = 2π√(a³/(GM)) the factor (1/T)(r²/√(GMp)) is (1 − e²)^{3/2}/(2π) times 1/(1 + e cos θ)². Two powers of (1 + e cos θ) cancel, and the averages over θ needed are those of (1 + e cos θ)⁴ and (1 + e cos θ)² sin² θ. Expanding in powers of cos θ, whose odd powers average to zero and whose even powers average to ½ and ⅜:

⟨(1 + e cos θ)⁴⟩ = 1 + 3e² + (3/8)e⁴,  ⟨(1 + e cos θ)² sin² θ⟩ = ½ + e²/8.  {#eq:theta-averages}

The bracket of {{ref:eq:pm-theta}} averages to 12 + 36e² + (9/2)e⁴ + e²/2 + e⁴/8 = 12[1 + (73/24)e² + (37/96)e⁴], and with p = a(1 − e²) the average power is

⟨P⟩ = (32/5) (G⁴μ²M³/(c⁵a⁵)) f(e),  f(e) = [1 + (73/24)e² + (37/96)e⁴]/(1 − e²)^{7/2}.  {#eq:pm-mean}

This is Peters and Mathews's result.[@peters1963radiation] The circular orbit has f(0) = 1; at the pulsar's eccentricity f = {{eval:f"{ch28.enhancement(ch28.ECCENTRICITY.value):.3f}"}}, so the elliptic orbit radiates nearly twelve times what a circular orbit of the same size and masses would ({{ref:fig:enhancement}}).{{index:Peters and Mathews's f(e)}}

::: figure enhancement
{{svg:ch28.enhancement_curve}}
Peters and Mathews's eccentricity factor f(e), {{ref:eq:pm-mean}}, on a logarithmic axis. It doubles by e = 0.3 and grows without bound as e approaches 1, where the periastron distance shrinks to nothing at a fixed semi-major axis. The orange point is PSR B1913+16, at e = {{eval:f"{ch28.ECCENTRICITY.value:.4f}"}}.
:::

The same average can be taken as a sum over equal intervals of time, the way a step-by-step integration of the orbit would take it: divide the period into N equal steps, read the power at the middle of each, and average. The sum tends to the integral as N grows, and how fast it does is the question every numerical average must answer. The table gives the sum for the pulsar's orbit against f(e).

| Steps N | The sum | Relative difference from f(e) |
| --- | --- | --- |
| 4 | {{eval:f"{ch28.average_table()[0][1]:.6f}"}} | {{eval:ch28.sci(ch28.average_table()[0][2])}} |
| 8 | {{eval:f"{ch28.average_table()[1][1]:.6f}"}} | {{eval:ch28.sci(ch28.average_table()[1][2])}} |
| 16 | {{eval:f"{ch28.average_table()[2][1]:.6f}"}} | {{eval:ch28.sci(ch28.average_table()[2][2])}} |
| 32 | {{eval:f"{ch28.average_table()[3][1]:.6f}"}} | {{eval:ch28.sci(ch28.average_table()[3][2])}} |
| 64 | {{eval:f"{ch28.average_table()[4][1]:.6f}"}} | {{eval:ch28.sci(ch28.average_table()[4][2])}} |

Four or eight steps miss the burst at periastron almost entirely, since none of their instants falls in the few per cent of the period where half the energy leaves. Once the steps resolve the burst, the error falls by a large factor at each doubling: the integrand is smooth and periodic, and for such a function the equal-step sum converges faster than any power of 1/N (the trapezoidal rule's property on periodic functions, {{ref:ch:ID}}). At 64 steps the sum agrees with {{ref:eq:pm-mean}} to {{eval:ch28.sci(abs(ch28.average_table()[-1][2]), 1)}}. The integral is the true average and the sum its approximation; here the continuous form is the exact one, since the orbit is a continuous curve and the average is defined on it.

Energy balance turns the power into a decay. The orbit's energy is E = −GMμ/(2a), so dE/dt = (GMμ/(2a²)) da/dt, and setting dE/dt = −⟨P⟩,

da/dt = −(64/5) (G³μM²/(c⁵a³)) f(e).  {#eq:adot}

This assumes the orbit changes slowly enough to be a Kepler ellipse over each period, with a and e drifting from one orbit to the next: the fourth approximation, the average over one orbit. Its size is the fractional change of a in one period, |ȧ|P_b/a = {{eval:ch28.sci(ch28.orbit_change_per_period())}} for the pulsar. Kepler's third law, P_b² ∝ a³, gives Ṗ_b/P_b = (3/2) ȧ/a. Eliminating a with a³ = GM(P_b/2π)², and collecting the masses into the chirp mass 𝓜 = μ^{3/5} M^{2/5} = (m_p m_c)^{3/5}/M^{1/5}, gives

Ṗ_b = −(192π/5) (2πG𝓜/(c³P_b))^{5/3} f(e).  {#eq:pdot}

The masses enter only through 𝓜. The orbit's eccentricity also changes, since the burst at periastron removes angular momentum along with energy; Peters derived the rate de/dt from the angular momentum the waves carry,[@peters1964radiation] and it appears in the second half of this chapter with the inspiral it drives.

## The pulsar's decay against the prediction {#sec:verdict}

Equation {{num:eq:pdot}} needs the two masses, and timing gives them. Two of general relativity's corrections to the pulsar's orbit, the periastron advance ω̇ and the Einstein delay γ, depend on the masses in different combinations: ω̇ fixes the total mass M, and γ then fixes m_c.[@weisberg2016relativistic, eqs. 16–17] From ω̇ = {{eval:f"{ch28.HULSE_TAYLOR['periastron advance ω̇'].value.value:.6f}"}} ± {{eval:f"{ch28.HULSE_TAYLOR['periastron advance ω̇'].sigma.value:.6f}"}} degrees a year and γ = {{eval:f"{ch28.HULSE_TAYLOR['Einstein delay γ'].value.value * 1e3:.3f}"}} ± {{eval:f"{ch28.HULSE_TAYLOR['Einstein delay γ'].sigma.value * 1e3:.3f}"}} ms, the masses are m_p = {{eval:f"{ch28.masses()[0]:.5f}"}} and m_c = {{eval:f"{ch28.masses()[1]:.5f}"}} solar masses, the chirp mass {{eval:f"{inspiral.chirp_mass(*ch28.masses()):.5f}"}} solar masses, and the semi-major axis of the relative orbit {{eval:f"{ch28.semi_major_axis() / 1e9:.4f}"}} × 10⁹ m. The masses' errors are equal and opposite, since M is fixed far better than the split; Ṗ_b depends on m_p m_c at fixed M, which an opposite shift of the two changes little, so the prediction is more precise than the masses.

With the four measured quantities ω̇, γ, P_b and e propagated to first order, {{ref:eq:pdot}} predicts Ṗ_b = ({{eval:ch28.fixed(ch28.prediction().value * 1e12, 5)}} ± {{eval:f"{ch28.prediction().radius / 3 * 1e12:.5f}"}}) × 10⁻¹²,{{index:Hulse-Taylor pulsar!period decay}} the uncertainty one standard deviation, an estimate that takes the four as independent since their covariances are not printed. Weisberg and Huang print −2.40263 ± 0.00005 from a Monte Carlo over the covariances.[@weisberg2016relativistic, §5, eq. 22] Set beside the measurement {{ref:eq:measured}}, the prediction stands {{eval:f"{ch28.verdict_quadrupole().separation:.2f}"}} combined standard deviations away, within three: the quadrupole formula agrees with the pulsar. The ratio of measured to predicted decay is {{eval:f"{ch28.ratio()[0]:.4f}"}} ± {{eval:f"{ch28.ratio()[1]:.4f}"}}; Weisberg and Huang give 0.9983 ± 0.0016.[@weisberg2016relativistic, abstract] Six years earlier, with data to 2006, Weisberg, Nice and Taylor found a ratio of {{eval:f"{ch28.WNT2010_RATIO[0]:.3f}"}} ± {{eval:f"{ch28.WNT2010_RATIO[1]:.3f}"}}.[@weisberg2010timing, eq. 6] Their Galactic correction, {{eval:ch28.fixed(ch28.WNT2010_GALACTIC[0] * 1e12, 3)}} ± {{eval:f"{ch28.WNT2010_GALACTIC[1] * 1e12:.3f}"}} × 10⁻¹², limited the comparison then as it does now: the measured rate of the orbit is known to a part in 2400 before the correction, and the correction's error, set by the pulsar's distance, carries most of the final σ.[@weisberg2010timing, eq. 5; @weisberg2016relativistic, §4.1]

The two predictions, set against the measurement in combined standard uncertainties:

| Theory | Ṗ_b (10⁻¹²) | Separation from the measurement | Verdict (A0.40) |
| --- | --- | --- | --- |
| Newton and Kepler: energy conserved | 0 | {{eval:f"{ch28.verdict_kepler().separation:.1f}"}} σ | {{eval:ch28.verdict_kepler().verdict}} |
| The quadrupole formula, {{ref:eq:pdot}} | {{eval:ch28.fixed(ch28.prediction().value * 1e12, 5)}} | {{eval:f"{ch28.verdict_quadrupole().separation:.2f}"}} σ | {{eval:ch28.verdict_quadrupole().verdict}} |

The comparison is statistical; the measurement is ({{eval:ch28.fixed(ch28.MEASURED.value.value * 1e12, 3)}} ± {{eval:f"{ch28.MEASURED.sigma.value * 1e12:.3f}"}}) × 10⁻¹².

The energy leaving the pair is ⟨P⟩ = {{eval:ch28.sci(ch28.luminosity())}} W, carried off by a disturbance of the metric whose strain at the Earth is far too small for any instrument; it is measured through the orbit it leaves behind.

::: sim
`inspiral.timing_period_derivative` takes ω̇, γ, P_b and e from the record `HULSE_TAYLOR`, finds the masses with `masses_from_timing` (A15d.2), evaluates {{ref:eq:pdot}} with `period_derivative` (A15d.1: positive masses, a bound orbit, GM/(ac²) below 0.1), and propagates each measurable's standard uncertainty by a central difference; its range is three of them. The preset [The Hulse-Taylor pulsar's orbit shrinks](preset:HULSE_TAYLOR_DECAY) prints its second row as "{{eval:ch28.preset_evidence()[1][0]}}": {{eval:f"{ch28.preset_evidence()[1][1]:.2f}"}} σ, "{{eval:ch28.preset_evidence()[1][2]}}".
:::

## The orbit becomes round {#sec:edot}

The burst at periastron removes angular momentum as well as energy, and the two losses change the orbit's shape. The waves carry angular momentum at the rate

dL_i/dt = −(2G/(5c⁵)) ε_ijk ⟨d²Q_ja/dt² d³Q_ka/dt³⟩,  {#eq:ldot}

which comes, like the energy flux {{ref:eq:isaacson}}, from the field's second-order stresses, and whose derivation belongs with them in {{ref:ch:IF}}. One check fixes its coefficient against {{ref:eq:quadrupole}}. On a circular orbit the energy and angular momentum of the orbit change together, dE = ω dL, with ω the orbit's angular speed, since E = −GMμ/(2r) and L = μ√(GMr) give dE/dr = ω dL/dr; so the two rates of loss must stand in the ratio ω, and with the coefficients of {{ref:eq:quadrupole}} and {{ref:eq:ldot}} they do.

For the Kepler ellipse the antisymmetric product of {{ref:eq:third}} with the second derivative d²I_ij/dt² = μ(2v_i v_j − (2GM/r³) x_i x_j) is averaged over an orbit, as the power was. The trace parts of Q are multiples of δ_ij and drop out of an antisymmetric product, so I stands for Q. The average is

⟨dL/dt⟩ = −(32/5) (G^{7/2}μ²M^{5/2}/(c⁵a^{7/2})) (1 + (7/8)e²)/(1 − e²)².  {#eq:ldot-mean}

::: sim
`ch28.angular_momentum_loss` evaluates {{ref:eq:ldot}} along an exact Kepler orbit at the pulsar's eccentricity, at the middle of each of N equal intervals of time, in units with G = M = μ = a = c = 1, and sets the mean beside {{ref:eq:ldot-mean}}: the relative difference is {{eval:ch28.sci(abs(ch28.angular_momentum_check(steps=64)))}} with 64 intervals and {{eval:ch28.sci(abs(ch28.angular_momentum_check(steps=256)), 1)}} with 256. On a circular orbit the ratio of {{ref:eq:pm-mean}} to {{ref:eq:ldot-mean}} is {{eval:f"{ch28.circular_ratio():.12f}"}}, the orbit's angular speed in these units.
:::

The eccentricity follows from the energy and the angular momentum. For a Kepler orbit E = −GMμ/(2a) and L = μ√(GMa(1 − e²)), so

e² = 1 + 2EL²/(G²M²μ³),  {#eq:e-squared}

and differentiating, 2e de/dt = 2(L² dE/dt + 2EL dL/dt)/(G²M²μ³). With {{ref:eq:pm-mean}} and {{ref:eq:ldot-mean}} the factors of a and the masses collect into the rate Peters found,[@peters1964radiation]

de/dt = −(304/15) (G³μM²/(c⁵a⁴)) e (1 + (121/304)e²)/(1 − e²)^{5/2}.  {#eq:edot}

The rate is proportional to e: a circular orbit stays circular, and an eccentric one becomes rounder as it shrinks. The pulsar's eccentricity falls by {{eval:ch28.sci(-ch28.pulsar_edot_per_year())}} a year, far below what the timing resolves today, whose eccentricity carries a standard uncertainty of 4 × 10⁻⁷.[@weisberg2016relativistic, table 2]

Dividing {{ref:eq:adot}} by {{ref:eq:edot}} removes the time and gives da/de, an equation in a and e alone. It separates and integrates in closed form:

a(e) = c₀ e^{12/19} (1 + (121/304)e²)^{870/2299}/(1 − e²),  {#eq:a-of-e}

with c₀ fixed by the orbit today. As a falls toward zero, e falls as a^{19/12}: when the pulsar's orbit has shrunk a hundredfold, {{ref:eq:a-of-e}} puts its eccentricity at {{eval:ch28.sci(ch28.e_after_shrink(100))}}. Binaries that reach the frequencies of ground-based detectors have radiated away almost all their eccentricity on the way, which is why the circular orbit of the next section is the model for them.

The time left to coalescence is the integral of de/|de/dt| along {{ref:eq:a-of-e}} from e = 0 to the eccentricity today. The integrand vanishes at e = 0 as e^{29/19}, so a midpoint sum in e converges without trouble; with 4000 and 8000 intervals it gives {{eval:f"{ch28.merger_time() / 1e6:.2f}"}} and {{eval:f"{ch28.merger_time(8000) / 1e6:.2f}"}} million years. A circular orbit of the same a would last {{eval:f"{ch28.merger_time_circular() / 1e6:.0f}"}} million years, (5/256)c⁵a⁴/(G³μM²); the eccentric orbit, which comes to a(1 − e) = {{eval:f"{1 - ch28.ECCENTRICITY.value:.3f}"}} a at each periastron and radiates there in bursts, lasts {{eval:f"{ch28.merger_time_circular() / ch28.merger_time():.1f}"}} times less.

::: sim
`ch28.a_of_e_check` integrates da/de from the pulsar's e down to e = 0.1 by Runge-Kutta steps of order four and compares the result with {{ref:eq:a-of-e}}: {{eval:ch28.sci(abs(ch28.a_of_e_check(steps=200)))}} with 200 steps and {{eval:ch28.sci(abs(ch28.a_of_e_check(steps=400)))}} with 400, a sixteenth for half the step, the method's fourth order. The merger time is `ch28.merger_time`, a midpoint sum along the closed form.
:::

## The chirp of a circular inspiral {#sec:chirp}

On a circular orbit of radius r and angular speed ω the waves have twice the orbit's frequency, since the quadrupole returns to itself after half a turn: the gravitational-wave frequency is f = ω/π. Kepler's law r³ = GM/ω² and the orbit's energy E = −GMμ/(2r) give E = −½μ(GMω)^{2/3}, and {{ref:eq:pm-instant}} with ṙ = 0 and v = ωr gives P = (32/5)(G/c⁵)μ²r⁴ω⁶ = (32/5)(G/c⁵)μ²(GM)^{4/3}ω^{10/3}. Setting dE/dt = −P, with dE/dω = −(μ/3)(GM)^{2/3}ω^{−1/3}, and writing μM^{2/3} = 𝓜^{5/3}:

df/dt = (96/5) π^{8/3} (G𝓜/c³)^{5/3} f^{11/3}.  {#eq:chirp}

The frequency and its rate of change fix the chirp mass alone: a detector that measures f and df/dt measures 𝓜 = (c³/G)[(5/96)π^{−8/3} f^{−11/3} df/dt]^{3/5}. Integrating dt = df/(df/dt) from f to infinity, with ∫ f′^{−11/3} df′ = (3/8) f^{−8/3}, gives the time left to coalescence,

τ(f) = (5/256) (G𝓜/c³)^{−5/3} (πf)^{−8/3}.  {#eq:tau}

The rate rises as f^{11/3}: the signal sweeps upward in frequency, slowly at first and then faster, and its amplitude rises with it as f^{2/3}. That rising whistle is the chirp. The leading-order strain at a distance D, for a binary seen face-on, is h = (4/D)(G𝓜/c²)(πG𝓜f/c³)^{2/3} cos Φ, with dΦ/dt = 2πf; the factor 4 is the standard normalisation of this mode of the wave, quoted here without its derivation.

The leading order is the first term of a series in x = (π G M f/c³)^{2/3}, the square of the orbital speed over c. The next terms come from carrying the energy and the flux to higher post-Newtonian orders. Blanchet's review gives the flux of a circular binary as (32/5)(c⁵/G)η²x⁵[1 − (1247/336 + 35η/12)x + 4πx^{3/2} + ...], with η = μ/M the symmetric mass ratio and the term 4πx^{3/2} the tail, the waves scattered by the curvature of the binary's own field on their way out; and the orbit's energy as −½μc²x[1 − (3/4 + η/12)x + ...].[@blanchet2014gravitational] The ratio of the flux to dE/dx gives the sweep:

df/dt = (df/dt)_leading [1 − (743/336 + 11η/4)x + 4πx^{3/2} + ...],  {#eq:chirp-1pn}

where −743/336 = −1247/336 + 2 × 3/4 and −11/4 = −35/12 + 2 × 1/12, the factor 2 from dividing by dE/dx. The time to coalescence carries the same corrections, τ = τ_leading[1 + (743/252 + 11η/3)x − (32π/5)x^{3/2} + ...].

A truncated series is used here only while its first omitted term is at most a tenth of what it keeps, and it is refused where its terms stop decreasing; that rule, applied to the series for τ, sets where each order holds. The leading order holds while its omitted 1PN term is at most a tenth; the 1PN order while the omitted tail is at most a tenth of the 1PN sum; the 1.5PN order has the 2PN term as its first omitted one, whose coefficient this chapter has not derived, and is refused at least where the tail grows as large as the 1PN term.

## GW150914 {#sec:gw150914}

On 14 September 2015 at 09:50:45 UTC the two observatories of LIGO, at Hanford in Washington and Livingston in Louisiana, recorded a coincident signal, GW150914, the first gravitational waves to be detected.[@abbott2016observation, §II, p. 061102-2] Each instrument is a Michelson interferometer whose two arms, each L = 4 km long, are formed by pairs of mirrors that serve as test masses, 40 kg blocks of fused silica hung as the last stage of a quadruple pendulum. A wave lengthens one arm and shortens the other, ΔL = δL_x − δL_y = hL, and the phase difference of the two beams returning to the beam splitter follows h. A resonant cavity in each arm multiplies the wave's effect on the phase by 300, and recycling mirrors raise 20 W of laser input to 100 kW circulating in each arm. The output is calibrated in strain by pushing a test mass with the pressure of a modulated laser beam, to a standard uncertainty below 10 per cent in amplitude and 10 degrees in phase.[@abbott2016observation, §III, pp. 061102-3 to 061102-4] At the signal's peak strain, printed as 1.0 × 10⁻²¹ without an interval,[@abbott2016observation, abstract] the arms differed in length by ΔL = hL = {{eval:ch28.sci(ch28.gw_arm_change())}} m.

A search for generic transients flagged the event within three minutes of the data being taken; searches that filter the data with about 250 000 template waveforms of compact binaries then found it as the most significant event in each detector. It reached Livingston first and Hanford 6.9 (+0.5, −0.4) ms later, within the 10 ms light takes between the sites, and the two detectors together recorded it with a signal-to-noise ratio of 24.[@abbott2016observation, §II and Fig. 1, pp. 061102-2 to 061102-3] The chance that noise alone made it was measured from the data themselves. One detector's time stamps are shifted against the other's by offsets large compared with the light time between the sites, and the coincidences found in the shifted data are noise, for noise uncorrelated between the detectors. Repeated about 10⁷ times, the shifts built a background equivalent to 608 000 years of data; the event's ranking statistic, 23.6, exceeded every background event, so its false-alarm rate has only an upper bound, one in 203 000 years, a false-alarm probability below 2 × 10⁻⁷, which the paper states as 5.1σ.[@abbott2016observation, §V, pp. 061102-5 and 061102-7] With two detectors the direction rests mainly on the difference of arrival times, and the source was placed within about 600 square degrees of sky (90 per cent credible).[@abbott2016observation, §II, p. 061102-3]

"Over 0.2 s, the signal increases in frequency and amplitude in about 8 cycles from 35 to 150 Hz, where the amplitude reaches a maximum."[@abbott2016observation, §II, p. 061102-3] The abstract gives the sweep as 35 to 250 Hz, the whole signal through the merger; 150 Hz is where the amplitude peaks. The collaborations read f and df/dt from the data, inverted {{ref:eq:chirp}} for the chirp mass, and found 𝓜 ≃ 30 M⊙ in the detector frame, so that the total mass is at least about 70 M⊙ and the sum of the two Schwarzschild radii, 2GM/c², at least about 210 km. Equal point masses orbiting at 75 Hz, half the wave's frequency at the peak, would be about 350 km apart. Neutron stars have too little mass to make that chirp mass, and a black hole with a neutron star would have so large a total mass that it would merge at a much lower frequency; black holes remain the only known bodies compact enough to orbit at 75 Hz without touching. The full fit gives the two source masses as 36 (+5, −4) and 29 (+4, −4) solar masses at a redshift of 0.09 (+0.03, −0.04), each a median with its 90 per cent credible interval, and in the detector frame a chirp mass "M ≃ 30 M⊙", printed without an interval.[@abbott2016observation, §II, p. 061102-3, and table I]{{index:GW150914}} A wave that has crossed an expanding universe arrives stretched in time by 1 + z, so the masses a detector reads from the sweep are the source masses times 1 + z. Reading each 90 per cent half-width as 1.6449 standard uncertainties, the detector-frame chirp mass is {{eval:f"{ch28.gw_detector_chirp().value:.2f}"}} ± {{eval:f"{ch28.gw_detector_chirp().radius / 3:.2f}"}} solar masses, beside the printed 30, and the source-frame chirp mass from the medians is {{eval:f"{ch28.gw_source_chirp():.1f}"}}. The detector-frame masses are {{eval:f"{ch28.gw_masses()[0]:.2f}"}} and {{eval:f"{ch28.gw_masses()[1]:.2f}"}} solar masses, η = {{eval:f"{ch28.gw_eta():.4f}"}}, near the equal-mass ¼.

At 35 Hz the two bodies are {{eval:f"{ch28.gw_orbit_size():.0f}"}} km apart and move at v/c = {{eval:f"{ch28.gw_terms()[1]:.3f}"}}, x = {{eval:f"{ch28.gw_terms()[0]:.4f}"}}. The leading order {{ref:eq:tau}} gives {{eval:f"{ch28.gw_tau_partial_sums()[0]:.3f}"}} s from 35 Hz to coalescence. In {{ref:eq:chirp-1pn}} the 1PN term is {{eval:f"{ch28.gw_terms()[2]:+.2f}".replace("-", "−")}} of the leading sweep and the tail {{eval:f"{ch28.gw_terms()[3]:+.2f}".replace("-", "−")}}; in the series for τ the corrections are {{eval:f"{ch28.gw_tau_coefficients()[0] * ch28.gw_terms()[0]:+.2f}".replace("-", "−")}} and {{eval:f"{ch28.gw_tau_coefficients()[1] * ch28.gw_terms()[0] ** 1.5:+.2f}".replace("-", "−")}}, and the partial sums run {{eval:f"{ch28.gw_tau_partial_sums()[0]:.3f}"}}, {{eval:f"{ch28.gw_tau_partial_sums()[1]:.3f}"}} and {{eval:f"{ch28.gw_tau_partial_sums()[2]:.3f}"}} s. The series has not begun to settle. By the rule above the leading order holds for this binary up to {{eval:f"{ch28.gw_limits()[0]:.1f}"}} Hz, the 1PN order up to {{eval:f"{ch28.gw_limits()[1]:.1f}"}} Hz, and the 1.5PN order is refused from {{eval:f"{ch28.gw_limits()[2]:.1f}"}} Hz, where the tail outgrows the 1PN term.

Post-Newtonian theory, to the orders derived in this book, cannot describe GW150914's observed band. Every order is refused above {{eval:f"{ch28.gw_limits()[2]:.1f}"}} Hz, and the signal was seen from 35 to 150 Hz. The leading order's {{eval:f"{ch28.gw_tau_partial_sums()[0]:.3f}"}} s stands near the printed 0.2 s and sets the scale of the event, and the comparison decides nothing: the printed figure has no interval and spans 35 to 150 Hz where τ spans 35 Hz to coalescence, and the leading order's model error at 35 Hz is as large as the figure. Two more leading-order figures are scales of the same kind: integrating dN = f dt = f df/(df/dt) with {{ref:eq:chirp}} counts {{eval:f"{ch28.gw_cycles():.1f}"}} cycles from 35 to 150 Hz, beside the paper's "about 8", and Kepler's law puts the bodies {{eval:f"{ch28.gw_orbit_size(150):.0f}"}} km apart at 150 Hz, beside its "≃350 km" for equal masses. The masses of the paper come from full waveform models fitted to the data, which lie beyond this chapter.[@abbott2016observation] The black holes of GW150914 are a binary whose last orbits lie where the slow-motion expansion of {{ref:sec:linearised}} has run out.

::: sim
`physics/relativity/general/waveform.py` holds the sweep through 1.5PN, {{ref:eq:chirp-1pn}}, and refuses each order above its limit (A15d.4, by A15d.3's criterion of a tenth); `order_limit_frequency` gives {{eval:", ".join(f"{f:.2f}" for f in ch28.gw_limits())}} Hz for GW150914's detector-frame masses. [GW150914's frequency track: leading, 1PN and 1.5PN, and where each holds](preset:GW150914_TRACK) shows the three tracks and their bands. [GW150914's chirp: the signal from 35 Hz to coalescence](preset:GW150914_CHIRP) runs the binary's circular orbit at 35 Hz and sets the leading order's τ, {{eval:f"{ch28.gw_tau_range()[0]:.3f}"}} s with a range of ± {{eval:f"{ch28.gw_tau_range()[1]:.3f}"}} s from the masses and redshift alone, beside the printed rise; its verdict is undecided. The leading-order amplitude times the distance at 35 Hz is hD = {{eval:f"{ch28.gw_hd() / 1e3:.2f}"}} km.
:::

::: proof Exact circular inspiral chirp rate and time to coalescence
For two point masses m₁, m₂ (total mass M = m₁ + m₂, reduced mass μ = m₁ m₂ / M) in a circular orbit of separation r and angular frequency ω = √(G M / r³), the orbital energy is

E = −G M μ / (2 r) = −½ μ (G M ω)^{2/3}.

Differentiating with respect to ω gives dE/dω = −⅓ μ (G M)^{2/3} ω^{−1/3}. Meanwhile, the trace-free quadrupole components in the orbital plane oscillate as Q_{xx} = −Q_{yy} = ½ μ r² cos(2 ω t) and Q_{xy} = ½ μ r² sin(2 ω t) (plus a constant Q_{zz} = −⅓ μ r² whose derivatives vanish). Taking three time derivatives brings down a factor (2 ω)³ = 8 ω³ on each oscillating component:

d³Q_{xx}/dt³ = 4 μ r² ω³ sin(2 ω t),   d³Q_{yy}/dt³ = −4 μ r² ω³ sin(2 ω t),   d³Q_{xy}/dt³ = d³Q_{yx}/dt³ = −4 μ r² ω³ cos(2 ω t).

Summing squares gives ∑_{i,j} (d³Q_{ij}/dt³)² = (d³Q_{xx}/dt³)² + (d³Q_{yy}/dt³)² + 2 (d³Q_{xy}/dt³)² = 32 μ² r⁴ ω⁶ (constant at every instant of the circular orbit). Substituting into the quadrupole power formula P = (G / (5 c⁵)) ⟨∑_{i,j} (d³Q_{ij}/dt³)²⟩ and eliminating r⁴ = (G M / ω²)^{4/3} gives

P = (32 / 5) (G / c⁵) μ² (G M)^{4/3} ω^{10/3}.

Equating −dE/dt = P, dividing by −dE/dω, and substituting f = ω / π (dω/dt = π df/dt) together with the chirp mass 𝓜 = μ^{3/5} M^{2/5} (so μ M^{2/3} = 𝓜^{5/3}) yields

df/dt = (1/π) [P / (−dE/dω)] = (96 / 5) π^{8/3} (G 𝓜 / c³)^{5/3} f^{11/3}.

Separating variables dt = df / (df/dt) and integrating from f to ∞ with ∫_f^∞ u^{−11/3} du = (3/8) f^{−8/3} gives τ(f) = (5/256) (G 𝓜 / c³)^{−5/3} (π f)^{−8/3} identically.
:::

::: example ch29-gw150914-estimate Chirp mass and peak luminosity of GW150914
Read the frequency sweep of GW150914 directly from the waveform: between t = 0.25 s and t = 0.42 s the gravitational-wave frequency climbs from f₁ = 35 Hz to f₂ = 150 Hz in Δt ≈ 0.17 s. Using {{num:eq:tau}}, the difference τ(35 Hz) − τ(150 Hz) ≈ τ(35 Hz) [1 − (35/150)^{8/3}] = 0.979 τ(35 Hz) ≈ 0.17 s gives τ(35 Hz) ≈ 0.174 s. Solving {{num:eq:tau}} for the gravitational time scale G 𝓜 / c³:

(G 𝓜 / c³)^{5/3} = (5 / 256) (π × 35 s⁻¹)^{−8/3} (0.174 s)⁻¹ = 4.02 × 10⁻⁷ s^{5/3}   ⟹   G 𝓜 / c³ ≈ 1.48 × 10⁻⁴ s.

Dividing by G M_⊙ / c³ = 4.9255 × 10⁻⁶ s yields a detector-frame chirp mass 𝓜 ≈ 30.0 M_⊙ directly from a ruler measurement of two frequencies and one duration! At the 150 Hz amplitude peak (orbital velocity v/c ≈ (π G M f / c³)^{1/3} ≈ 0.55 for equal-mass M ≈ 70 M_⊙), the quadrupole luminosity P ≈ (32/5)(c⁵/G) η² (v/c)¹⁰ with Planck luminosity c⁵/G = 3.63 × 10⁵² W and η = 1/4 reaches P ≈ (32/5)(3.63 × 10⁵²)(1/16)(0.55)¹⁰ ≈ 3.7 × 10⁴⁹ W—briefly outshining the combined electromagnetic light of every star in the observable universe.
:::

## A field with its own equation {#sec:next-curvature}

The waves of this chapter travel at c, the speed {{ref:ch:25}} measured for them with GW170817 to a few parts in 10¹⁵, and they carry energy and angular momentum out of a binary at the rates the pulsar's orbit records. With them gravitation has its finite speed, the question the chapter on universal gravitation left open when it set Newton's pull to act at once: a binary's orbit decays at the rate of {{ref:eq:pdot}}, and a pull aimed at a retarded place without the waves' compensating terms would have widened the pulsar's orbit by a part in fifty each orbit.

The waves are also a field in their own right: h^TT_ij fills space between the binary and the Earth and obeys {{ref:eq:linear-field}}, a wave equation, in the empty space it crosses. Three steps of this chapter were taken on credit from a theory of that field. The energy flux {{ref:eq:isaacson}} and the angular momentum flux {{ref:eq:ldot}} are quadratic in the field and need the field equations to second order; the binary held together by its own gravity needs the field's own stresses in the conservation law; and the invariant description of a wave, the one Pirani brought to Chapel Hill, is the Riemann curvature tensor. Each is a statement about the curvature of spacetime, and {{ref:ch:IF}} builds it: the metric as a bilinear form, the geodesic equation from the principle of the longest proper time, the Christoffel symbols and the curvature they make.

## Problems

::: problem theta-averages derivation
Derive the two orbit averages {{ref:eq:theta-averages}} from the averages of cos² θ, cos⁴ θ and cos² θ sin² θ over a turn, and from them the polynomial 1 + (73/24)e² + (37/96)e⁴ of f(e).
::: shows
⟨cos²⟩ = ½, ⟨cos⁴⟩ = ⅜, ⟨cos² sin²⟩ = ⅛; the bracket's average 12 + 36.5e² + 4.625e⁴, divided by 12.
:::

::: problem sky-two-fifths derivation
Show that the average over directions of Λ_ij,kl Q_ij Q_kl is (2/5) Q_ij Q_ij for a traceless symmetric Q, and find the average when Q has a trace. Explain why the trace drops out of the radiated power.
::: shows
The expansion {{ref:eq:lambda}} and the isotropic averages of n_i n_j and n_i n_j n_k n_l; with a trace the projection of δ_ij is P_ij − ½ P_ij P_kk = 0, so the trace part is removed by Λ.
:::

::: problem decay-per-year estimate
From the predicted Ṗ_b of {{ref:sec:verdict}}, estimate how much earlier the pulsar reaches periastron after 30 years than an orbit of constant period would, and compare with the 59 ms between pulses.
::: shows
The shift ½ |Ṗ_b| t²/P_b, {{eval:f"{ch28.shift_after(30):.0f}"}} s after 30 years, some {{eval:f"{ch28.shift_after(30) / 0.059:.0f}"}} pulse periods: the decay is read from the timing accumulated over many years.
:::

::: problem e-of-energy derivation
From E = −GMμ/(2a) and L = μ√(GMa(1 − e²)), derive {{ref:eq:e-squared}}, and from it and the two mean rates {{ref:eq:pm-mean}} and {{ref:eq:ldot-mean}} derive Peters's rate {{ref:eq:edot}}.
::: shows
The algebra of 2e ė = 2(L²Ė + 2ELL̇)/(G²M²μ³) with the a-dependence of each rate; the polynomial 1 + (121/304)e² from 1 + (73/24)e² + (37/96)e⁴ and (1 + 7e²/8)(1 − e²).
:::

::: problem circular-stays-circular conceptual
Explain from {{ref:eq:edot}} why a circular binary stays circular, and from {{ref:eq:a-of-e}} why binaries seen by ground-based detectors are close to circular. Estimate the eccentricity the pulsar's orbit will have when its period has fallen to one second.
::: shows
ė ∝ e; e ∝ a^{19/12} for small e, with a ∝ P^{2/3}; the estimate from the pulsar's a and e through {{ref:eq:a-of-e}}.
:::

::: problem one-pn-coefficients derivation
Combine the flux series and the energy series quoted in {{ref:sec:chirp}} into the sweep {{ref:eq:chirp-1pn}} to first order in x, and integrate dt = df/(df/dt) to obtain the 1PN coefficient 743/252 + 11η/3 of τ.
::: shows
dx/dt = −F/(dE/dx); the coefficients −1247/336 + 3/2 and −35/12 + 1/6; ḟ/f = (3/2)ẋ/x; the integral of x^{−5}(1 + ax) giving the factor 4/3.
:::

::: problem gw-limits computational
With GW150914's detector-frame masses, compute x and the size of the 1PN term of τ at 10, 20 and 35 Hz, and find the frequency at which the 1PN term equals the leading one. Say what the comparison with the printed rise over 0.2 s can and cannot establish.
::: shows
x from (π G M f/c³)^{2/3}; the term (743/252 + 11η/3)x; the root near the frequency where x = 1/(743/252 + 11η/3); the absence of an interval on the printed figure and the band 35 to 150 Hz against 35 Hz to coalescence.
:::

::: problem gw-cycles derivation
Show from {{ref:eq:chirp}} that the number of wave cycles between f₁ and f₂ at leading order is N = (G𝓜/c³)^{−5/3}(f₁^{−5/3} − f₂^{−5/3})/(32π^{8/3}), and evaluate it for GW150914 from 35 to 150 Hz. Show that the cycles between f₁ and coalescence are dominated by the lowest frequencies, and explain why a detector that hears a binary from lower frequencies measures its chirp mass more precisely.
::: shows
N = ∫ f/(df/dt) df with ∫ f^{−8/3} df = (3/5)(f₁^{−5/3} − f₂^{−5/3}); {{eval:f"{ch28.gw_cycles():.1f}"}} cycles, against the paper's "about 8", the leading order refused across the band; N grows as f₁^{−5/3} as f₁ falls, and the phase over many cycles fixes 𝓜 through (G𝓜/c³)^{−5/3}.
:::

## Further reading

The history of the doubt over the waves' energy is told from the archives in [@kennefick1997controversies], and the session's own words are in the Chapel Hill report [@rickles2011chapelhill]. The discovery is told by its discoverer in [@hulse1993nobel]; the timing that tested the quadrupole formula is [@weisberg2016relativistic]. The post-Newtonian series of the inspiral, to the orders beyond this chapter, is [@blanchet2014gravitational].
