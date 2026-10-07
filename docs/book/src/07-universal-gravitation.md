# Universal gravitation

In the third book of the *Principia* Newton{{index:Newton, Isaac!Moon test}} asks whether the force that holds the Moon in its orbit is the force that makes a stone fall. He answers with a calculation that takes half a page. The Moon lies 60 Earth radii from the Earth's centre, it goes round once in 27 days 7 hours 43 minutes, and the French survey of Jean Picard{{index:Picard, Jean}} gives the Earth a circumference of 123 249 600 Paris feet. If the Moon were stopped in its orbit and let go, Newton computes, it would fall 15 1/12 Paris feet in the first minute. A force that weakens as the square of the distance is 60 × 60 = 3600 times stronger at the Earth's surface, and a body falls in one second 1/3600 of what it falls in a minute under the same force; so a stone at the surface, pulled by the Moon's force brought down to the ground, should fall 15 1/12 feet in the first second. Huygens{{index:Huygens, Christiaan}} had measured that fall with a pendulum, and found 15 feet 1 inch 1 7/9 lines.[@newton1726principia, bk. 3, prop. 4] The two numbers agree to a third of a line in more than two thousand. Newton concludes that the Moon is held in its orbit by gravity.

This chapter follows that calculation to its consequences. It asks what a single law of attraction between every pair of bodies predicts, how the predictions were tested, and what the law leaves out. It treats its matter in logical order, with the history where the history carries the argument. It works the Moon test with Newton's{{index:Newton, Isaac!Moon test}} numbers and with today's ({{ref:sec:moon}}), states the law for any two bodies ({{ref:sec:law}}), derives Kepler's{{index:Kepler, Johannes}} three laws of the planets from it ({{ref:sec:kepler}}), follows Cavendish{{index:Cavendish, Henry}} as he weighs the Earth ({{ref:sec:cavendish}}), and derives the uniform field of {{ref:part:II}} as the law's limit near the ground, with a bound on what that limit leaves out ({{ref:sec:ground}}). It closes on what the law assumes about time ({{ref:sec:at-once}}). Chapter 8 then asks how a computer can follow an orbit for a long time, and Chapter 9 rewrites the law as a field.

## The Moon falls toward the Earth {#sec:moon}

A body moving uniformly on a circle of radius r with period T is accelerated toward the centre by

a = 4π² r / T².  {#eq:centripetal}

Newton{{index:Newton, Isaac!Moon test}} did not write it so. He asked how far the Moon falls away from the straight line it would follow if released, in a short time t. In that time it moves through the angle θ = 2π t / T, and the gap between the tangent and the circle, the *versed sine* of the arc, is

s = r (1 − cos θ) = r θ²/2 − r θ⁴/24 + …,  {#eq:versed-sine}

which is ½ a t² with a from equation {{ref:eq:centripetal}} to the first term. The fall is the distance a body starting from rest covers in time t under the acceleration a, so the versed sine and the centripetal acceleration say the same thing. {{index:Moon test}}{{experiment:newton-moon-test}}

We can now redo Newton's{{index:Newton, Isaac!Moon test}} arithmetic. The Earth's radius is 123 249 600 / 2π = 19 615 783 Paris feet (Newton rounds it to 19 615 800), the Moon's distance 60 times that, 1.1769 × 10⁹ feet, and its period 39 343 minutes. One minute's arc is θ = 2π / 39 343, and equation {{ref:eq:versed-sine}} gives a fall of 15.009 feet in the first minute. Newton prints 15 1/12, which is 15.083 feet, and "more accurately 15 feet, 1 inch and 1 4/9 lines", 15.0934 feet. The difference has a source in the proposition before. In the corollary to Proposition III, Newton estimates that the Sun's pull on the Moon, which tends to draw it away from the Earth, is to the Moon's centripetal force as 2 to 357.45, and he increases the mean force in the ratio of 178 29/40 to 177 29/40 to remove it.[@newton1726principia, bk. 3, prop. 3, cor.] Multiplied by that ratio, 15.009 feet becomes 15.0934 feet, Newton's figure to the last line he prints ({{ref:fig:moon-test}}).

::: figure moon-test
{{svg:ch07.moon_test}}
The fall in the first second at the Earth's surface, inferred from the Moon's orbit by the inverse square, for each distance of the Moon Newton lists in Proposition IV. Each blue dot is the versed sine of a minute's arc at that distance, scaled to the surface by (distance / radius)² and to one second by 1/60², worked by the engine's arithmetic from the period of 27 d 7 h 43 min and the circumference of 123 249 600 Paris feet. The pink dot adds Newton's correction for the Sun, 178 29/40 to 177 29/40, at 60 radii: 15.0934 feet, his 15 feet 1 inch 1 4/9 lines. The green line is Huygens's fall from the seconds pendulum, 15 feet 1 inch 1 7/9 lines. The spread of the blue dots, from Tycho's 56½ radii to Street's 60 2/5, is more than a thousand times the gap between the pink dot and the green line.
:::

On the other side of the comparison stands Huygens's{{index:Huygens, Christiaan}} measurement. A pendulum beating seconds at the latitude of Paris is 3 feet 8½ lines long, and Huygens had shown that the fall in one second is to half that length as the square of the circumference of a circle to the square of its diameter, s = π² ℓ/2. With ℓ = 440.5 lines this gives 2173.78 lines, 15 feet 1 inch 1 7/9 lines, as Newton{{index:Newton, Isaac!Moon test}} states. The Moon's fall, corrected for the Sun, gives 2173.44 lines. The two agree to one part in 6400.

That agreement is closer than Newton's{{index:Newton, Isaac!Moon test}} inputs allow. In the same proposition Newton lists the distances of the Moon given by the astronomers he trusts: 59 Earth radii by Ptolemy{{index:Ptolemy (Claudius Ptolemaeus)}}, 60 by Vendelin{{index:Wendelin, Godefroy}} and Huygens{{index:Huygens, Christiaan}}, 60⅓ by Copernicus{{index:Copernicus, Nicolaus}}, 60⅖ by Street{{index:Streete, Thomas}}, and 56½ by Tycho{{index:Brahe, Tycho}}, which Newton corrects for refraction to about 60½. The inferred fall is proportional to the cube of the distance assumed (the fall at the Moon goes as r, and the scaling to the ground as r²), so a choice between 60 and 60½ radii moves it by 2.5 %, and the list as printed spans 22 %. Newton chose 60, the round number, and noted at the end of the proposition that a calculation which lets the Earth move about the common centre of the Earth and the Moon would put the Moon at "around 60½" radii.[@newton1726principia, bk. 3, prop. 4] Richard Westfall{{index:Westfall, Richard S.}} argued in 1973 that the precision of the Moon test in the second and third editions was manufactured to persuade, and that Newton adjusted his corrections until the agreement was exact.[@westfall1973fudge, 754–755][^westfall] The argument of the proposition does not need the sixth digit. It needs the agreement to within the spread of the distances, and that agreement holds.

[^westfall]: Westfall's{{index:Westfall, Richard S.}} paper treats the Moon test beside Newton's{{index:Newton, Isaac!Moon test}} figures for the velocity of sound and the precession of the equinoxes. His argument on the Moon test is the section "Doctoring the Correlation", pages 754 and 755.

With today's numbers the test can be made to the precision the data allow, and stated in SI units. The Moon's semi-major axis is 384 400 km and its sidereal period 27.3217 days,[@williams2025factsheets, Moon] so equation {{ref:eq:centripetal}} gives the Moon's acceleration toward the Earth as 0.00272333 m/s². The law of the next section, with the geocentric constant G M of the Earth and the Moon's own, predicts G (M + m) / r² = 0.00273074 m/s² for the relative orbit (the Moon's mass enters because the Earth is pulled too: see {{ref:sec:kepler}}). The 0.27 % between them is the Sun. Averaged round a synodic month, the Sun's pull on the Earth–Moon pair, less its pull on the Earth's centre, has a component along the Earth–Moon line of ½ n′² r outward, n′ = 2π / (365.256 days) the Earth's mean motion round the Sun ({{ref:prob:solar-tide}}). That is 7.62 × 10⁻⁶ m/s², and

G (M + m) / r² − ½ n′² r = 0.00272312 m/s²,  {#eq:moon-modern}

against 0.00272333 m/s² from the Moon's period: an agreement to 8 parts in 10⁵, limited by what "mean distance" means for an orbit the Sun distorts. Newton's{{index:Newton, Isaac!Moon test}} ratio of 2 to 357.45 is the square of the ratio of the month to the year, (27.3217 / 365.256)² = 0.0055953, to four digits.

## One law for every pair of bodies {#sec:law}

The Moon test shows that one force acts at the ground and at the Moon, weakening as the inverse square of the distance from the Earth's centre. Newton's{{index:Newton, Isaac!Moon test}} step from there to every pair of bodies is the content of the *law of universal gravitation*:{{define:law of universal gravitation}} every body attracts every other, along the line between them, with a force proportional to each mass and inversely proportional to the square of their distance.[@newton1726principia, bk. 3, props. 6–7] For bodies of mass m₁ and m₂ at the places x₁ and x₂ the force on the first is

F₁₂ = −G m₁ m₂ (x₁ − x₂) / |x₁ − x₂|³,  {#eq:newton-law}

and the force on the second is its negative, −F₁₂, as the third law of {{ref:ch:6}} requires. The vector x₁ − x₂ divided by |x₁ − x₂| is the unit vector from the second body to the first, and the minus sign turns the force toward the second body; the remaining factor |x₁ − x₂|⁻² is the inverse square. The constant G is *Newton's constant*,{{define:Newton's constant}} a measured number. Its value in the CODATA 2018 adjustment is

G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻²,  {#eq:codata-g}

the digits in parentheses giving one standard uncertainty in the last two places, 22 parts per million.[@tiesinga2021codata] The engine holds G with three standard uncertainties as its range, so every gravitational force it computes carries a relative radius of 67 parts per million beside its rounding (A5.2).

The acceleration equation {{ref:eq:newton-law}} gives the first body, F₁₂ / m₁ = −G m₂ (x₁ − x₂) / |x₁ − x₂|³, does not contain m₁. That is Galileo's{{index:Galilei, Galileo}} observation that bodies of different weight fall alike, and in the language of {{ref:ch:4}} it is the equality of the inertial mass that resists acceleration and the gravitational mass that the pull is proportional to. The engine computes the acceleration, `gravity.acceleration`, from the source's mass and the two places; the body's own mass never enters it.

Two features of equation {{ref:eq:newton-law}} carry the rest of this part. The forces from several bodies add as vectors: a body among many feels the sum of the pulls each would exert alone, the *superposition*{{index:superposition}} the engine applies when every body pulls every other ([Figure eight](preset:FIGURE_EIGHT)). And a sphere whose density depends only on the distance from its centre pulls a body outside it as a point of the same mass at its centre would. Newton{{index:Newton, Isaac}} proved this in Book I, Propositions 70, 71, 74 and 76, with a construction of thin shells; {{ref:ch:9}} proves it again in two lines with Gauss's law. It is the reason the Earth can be replaced by a point at its centre in the Moon test, and the reason the engine can give a planet by its G M and its radius alone (A5.27).

The geocentric constant G M of the Earth is known far better than either factor. It is measured from the orbits of satellites as 3.986 004 418 × 10¹⁴ m³/s² with a standard uncertainty of 8 × 10⁵ m³/s², two parts in a billion.[@petit2010iers, table 1.1] The Earth's mass is that number divided by G, and is uncertain by G's 22 parts per million. {{define:geocentric gravitational constant}}

## Kepler's laws, derived from Newton's {#sec:kepler}

Johannes Kepler{{index:Kepler, Johannes}} found three regularities in Tycho Brahe's{{index:Brahe, Tycho}} observations of the planets. The first two he published in 1609 in the *Astronomia nova*: each planet moves on an ellipse with the Sun at one focus, and the line from the Sun to the planet sweeps equal areas in equal times. The third, in the *Harmonices mundi* of 1619, relates the planets to one another: the squares of their periods are as the cubes of their mean distances from the Sun.{{chronology:kepler1609}}{{chronology:kepler1619}} *Kepler's laws*{{define:Kepler's laws}} were found in data; Newton{{index:Newton, Isaac}} showed that each follows from equation {{ref:eq:newton-law}} and the laws of motion. We derive them here for a body of mass m pulled by a fixed mass M at the origin, and correct for the motion of M at the end.

The body's acceleration is

d²x/dt² = −G M x / r³,  r = |x|.  {#eq:kepler-problem}

The second law comes first. The *angular momentum* per unit mass h = x × v changes at the rate dh/dt = v × v + x × a, and both terms vanish: a vector crossed with itself is zero, and the acceleration of equation {{ref:eq:kepler-problem}} is parallel to x. So h is constant. Its direction is fixed, so the orbit lies in the plane through the origin perpendicular to h. Its size is twice the rate at which the line from the origin sweeps area: in a time dt the body moves by v dt and the triangle it sweeps with the origin has area ½ |x × v dt| = ½ h dt. Hence

dA/dt = ½ h,  {#eq:areal-velocity}

a constant: equal areas in equal times. The argument used only that the force points along x, so the second law holds for any central force, whatever its dependence on r. This is Newton's{{index:Newton, Isaac}} Proposition 1 of Book I.

The first law needs the inverse square. In the plane of the orbit, write the place in polar coordinates, x = r (cos ϑ, sin ϑ), so that h = r² dϑ/dt. We form the vector

e = (v × h) / (G M) − x / r.  {#eq:eccentricity-vector}

Its derivative is (a × h)/(G M) − d(x/r)/dt. With a = −G M x / r³ and h = x × v, the identity x × (x × v) = x (x · v) − v (x · x) gives

a × h = −(G M / r³) x × (x × v) = (G M / r³) (r² v − (x · v) x),

and since dr/dt = (x · v)/r, the derivative of the unit vector is d(x/r)/dt = v/r − x (x · v)/r³. The two are equal, and de/dt = 0. The vector e is constant: the *eccentricity vector*, called after Laplace, Runge and Lenz.{{define:eccentricity vector}} Dotting it with x, and using x · (v × h) = h · (x × v) = h², gives

e r cos ϑ = h² / (G M) − r,

where ϑ is now the angle from e to x. Solved for r,

r = p / (1 + e cos ϑ),  p = h² / (G M),  e = |e|.  {#eq:conic}

This is the polar equation of a conic with a focus at the origin. For e < 1 it is an ellipse, nearest the focus at r = p/(1 + e) where ϑ = 0 and farthest at r = p/(1 − e) where ϑ = π: Kepler's{{index:Kepler, Johannes}} first law. For e = 1 it is a parabola and for e > 1 a hyperbola, the paths of bodies that escape. Its semi-major axis a is half the sum of the nearest and farthest distances, a = p/(1 − e²), and its semi-minor axis b = a √(1 − e²).

The third law follows from the second. In one period T the line from the focus sweeps the whole ellipse, of area π a b, at the rate ½ h of equation {{ref:eq:areal-velocity}}. So T = 2π a b / h, and with h² = G M p = G M a (1 − e²) = G M b²/a,

T² = 4π² a³ / (G M).  {#eq:third-law}

The period depends on the semi-major axis alone. For a circle of radius r the same equation gives the speed √(G M / r). A satellite 765 km above the Earth, at r = 7136.57 km, moves at 7473.4 m/s and goes round in 6000 s; [Satellite under velocity Verlet](preset:SATELLITE_VERLET) keeps it on that circle for three turns.

The energy closes the account. The kinetic energy per unit mass ½ v² and the potential energy per unit mass −G M / r sum to a constant, and evaluated at the nearest point, where v = h / r, it comes out

E = ½ v² − G M / r = −G M / (2a).  {#eq:orbit-energy}

A bound orbit has negative energy; a body with E ≥ 0 does not return. At the Earth's surface the least speed for escape is √(2 G M / R) = 11 186 m/s ([Escape speed](preset:ESCAPE_SPEED), where a probe launched below it turns back at 31 720 km, against 31 726 km from equation {{ref:eq:orbit-energy}}). {{define:escape speed}}

The Sun is moved by the planet as the planet is moved by the Sun. For two bodies of masses M and m, subtracting their accelerations gives equation {{ref:eq:kepler-problem}} for their separation with G M replaced by G (M + m), and both bodies circle their common centre of mass (Book I, Proposition 59). The third law becomes T² = 4π² a³ / (G (M + m)), and so it differs from planet to planet by the factor (1 + m/M). For Jupiter, a thousandth of the Sun's mass, that moves the distance a period implies by one part in 3000. [Earth and Moon](preset:EARTH_AND_MOON) shows the Earth swinging round a point 4670 km from its centre while the pair drifts on at 12.44 m/s.

Newton{{index:Newton, Isaac}} set the third law against the data in Phenomenon IV of Book III. He gives the periods of the six planets then known, in days and decimals, and three columns of mean distances, the Earth's being 100 000: the distances Kepler{{index:Kepler, Johannes}} found, those Ismaël Boulliau{{index:Boulliau, Ismaël}} found, and the distances that follow from the periods by the 3/2 power.[@newton1726principia, bk. 3, phen. 4] {{ref:fig:kepler-third}} sets Kepler's and Boulliau's distances against the third column. The two astronomers' distances lie on both sides of the law, from 3.2 parts per thousand below it (Boulliau's Mercury) to 4.6 above (Boulliau's Jupiter); Newton notes that the law's distances are "intermediate mainly" between theirs. {{experiment:newton-phenomenon-4}} Today's values sharpen the test by two orders of magnitude. With NASA's semi-major axes and sidereal periods, the four inner planets meet T ∝ a^{3/2} to 7 parts in 10⁵ of the distance.[@williams2025factsheets]

::: figure kepler-third
{{svg:ch07.kepler_third}}
Kepler's and Boulliau's distances of the six planets, as parts per thousand off the distance Kepler's third law gives each planet from its period, the Earth's distance and period being the units. All numbers are from Newton's table in Book III, Phenomenon IV; the line at zero is his third column, the distances "following the periodic times". The two astronomers' distances lie on either side of it, within five parts per thousand. The law's distances were computed for the figure from the periods; they reproduce Newton's column to the five digits he prints.
:::

The engine checks each of these predictions against the run. [Mercury's ellipse](preset:MERCURY_ELLIPSE) starts Mercury at 46.0 million km from the Sun at 58.98 km/s, the perihelion distance and speed of NASA's fact sheet, and steps it every two hours by velocity Verlet, the integrator of {{ref:ch:8}}. {{ref:fig:mercury}} draws the run. It reaches 69.782 million km at 38.880 km/s, so r v at the two ends is 2.713 × 10¹⁵ m²/s at both, as equation {{ref:eq:areal-velocity}} requires; the fact sheet's aphelion is 69.8 million km. The run returns to its starting line after 87.914 days, and equation {{ref:eq:third-law}} with a from the run's two ends gives 87.915 days.[^mercury-period]

[^mercury-period]: The preset gives the Sun the rounded mass 1.989 × 10³⁰ kg and Mercury the rounded perihelion distance and speed, and the period comes out 87.91 days; Mercury's measured sidereal period is 87.969 days.[@williams2025factsheets, Mercury] The preset's figures are kept for their round numbers, and the comparison that tests the engine is the run against equation {{ref:eq:third-law}} with the same inputs.

::: figure mercury
{{svg:ch07.mercury_ellipse}}
Mercury's orbit as the engine steps it from perihelion by velocity Verlet with a step of 2 h, with every other sector it sweeps in 8 days shaded. Near the Sun the sectors are short and wide-angled, far from it long and narrow; each has the same area, as Kepler's second law states. The labels give the run's perihelion and aphelion distances and speeds; the period is the run's return to the line through the Sun and the start.
:::

::: figure areas-applet
{{applet:ch07.areas}}
Interactive. A planet starts 46.0 × 10⁹ m from the Sun at the chosen speed and is stepped by velocity Verlet, with the engine's arithmetic ported. Move the speed below 53.72 km/s, the circular speed there, and the start becomes the farthest point; past 75.97 km/s the orbit opens and has no period. For every bound orbit the sectors of equal time have equal areas, and r v is the same at both ends. Lengthen the step to 48 h on a wide orbit and compare the run's period with equation {{ref:eq:third-law}}: the difference is the step's truncation, the subject of {{ref:ch:8}}.
:::

## Weighing the Earth {#sec:cavendish}

The Moon test and Kepler's{{index:Kepler, Johannes}} laws fix the product G M of each attracting body. They cannot separate G from M. A planet's G M can be measured to nine digits from its satellites, and its mass is unknown until G is known. The value of G requires the attraction between two bodies whose masses are weighed on a balance, and that attraction is small: two lead balls of a tonne each, a metre apart, pull on each other with 6.7 × 10⁻⁵ N, the weight of 7 mg.

Henry Cavendish{{index:Cavendish, Henry}} measured it in 1798 with a torsion balance designed by John Michell{{index:Michell, John}}, who died before he could use it.[@cavendish1798, 469] A light rod hangs from a thin wire, with a small lead ball at each end. Two large lead balls are brought near the small ones, on opposite sides, so that their pulls turn the rod the same way, and the wire twists until its restoring torque balances them. {{experiment:cavendish1798-density}}{{chronology:cavendish1798}}

We can derive what the balance measures. Let the small balls each have mass m, at a distance L from the wire, and let each large ball of mass M sit at a distance d from the small ball beside it. Each pull is G M m / d², and the pair turns the rod with the torque 2 L G M m / d². A wire twisted through the angle θ resists with the torque κθ, where κ is the wire's torsion constant, so at rest

κθ = 2 L G M m / d².  {#eq:torsion-balance}

The constant κ is measured from the rod's free swing. The rod has moment of inertia I = 2 m L², the rod's own mass aside, and it oscillates with period T = 2π √(I / κ) ({{ref:ch:13}}), so κ = 8π² m L² / T². Substituting,

G M = 4π² L d² θ / T².  {#eq:cavendish-gm}

The small mass m has dropped out: the balance measures the acceleration G M / d² that a large ball gives a body beside it, from a length, an angle and a time. Cavendish{{index:Cavendish, Henry}} compared that acceleration with the acceleration g that the whole Earth gives the same body, and stated his result as the Earth's mean density ρ. From g = G (4/3) π R³ ρ / R²,

ρ = 3g / (4π G R),  {#eq:mean-density}

so a measured G M for the lead ball, divided by its weighed mass, gives G, and G gives ρ, or the reverse.

Cavendish{{index:Cavendish, Henry}} tabulated 29 determinations[@cavendish1798, 520] and gave 5.48 times the density of water as the mean of the six made with his first wire, and again as the mean of the 23 made with a stiffer one.[@cavendish1798, 521] The third determination, 4.88, entered his first mean as if it were 5.88, as Stigler{{index:Stigler, Stephen M.}} records in reproducing the table: the six values average 5.312 as printed and 5.478 with 5.88. The mean of all 29 values as printed is 5.448.[@stigler1977robust][^baily] Cavendish changed the wire after the sixth determination for a stiffer one. The 29 values scatter with a standard deviation of 0.221, so their mean has a standard uncertainty of 0.221 / √29 = 0.041, a figure Cavendish did not state; it is the standard deviation of repeated readings, the second basis `docs/DATA.md` admits for a σ the source omits.

[^baily]: Stigler's{{index:Stigler, Stephen M.}} paper uses the 29 values to test robust estimators on historical data. The values here are those of the HistData package, which cites it, checked against Cavendish's{{index:Cavendish, Henry}} printed table on page 520; Stigler's paper itself is listed in `docs/sources/TO_READ.md`.

The same density follows from today's constants. The Earth's G M, divided by G and by the volume of a sphere of its mean radius, 6371.0088 km, gives the engine's

ρ = 3 G M / (4π G R³) = 5.5134 ± 0.0004 g/cm³,  {#eq:density-modern}

its range G's three standard uncertainties. Cavendish's{{index:Cavendish, Henry}} 5.448 ± 0.041 lies 1.6 σ below it, and the statistical verdict of `simulation.data.compare` is that the two agree ({{ref:fig:cavendish}}). Read the other way, with today's G M of the Earth and Cavendish's density in equation {{ref:eq:density-modern}}, his experiment gives G = 6.75 × 10⁻¹¹ m³ kg⁻¹ s⁻², 1.2 % above CODATA's value. Cavendish never wrote G; his paper is about the density of the Earth.

::: figure cavendish
{{svg:ch07.cavendish_density}}
Cavendish's 29 determinations of the Earth's mean density, in the order of his table, as Stigler reproduces them. The blue band is the mean of the values as printed, 5.448, with its standard uncertainty of 0.041 from their scatter; the dashed line is Cavendish's published 5.48, the mean with the third value read as 5.88. The pink line is 3 G M / (4π G R³) from CODATA's G and the IERS's G M, 5.5134, whose range of ± 0.0004 is thinner than the line. The two agree at 1.6 σ.
:::

Today's G is still known to only 22 parts per million, among the most poorly known of the fundamental constants. The torsion balance remains the instrument, and the measurements disagree with one another by more than their stated uncertainties, which is why CODATA multiplies the uncertainties of the measurements it combines by an expansion factor of 3.9.[@tiesinga2021codata, §XIX] [Balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL) shows the size of the effect: two 1000 kg balls dropped side by side 1 m apart draw together by a seventh of a micrometre in 2 s.

## The pull at the ground, and the uniform field as its limit {#sec:ground}

{{ref:part:II}} worked with a *uniform field*:{{define:uniform field}} one acceleration g at every place, the potential energy m g h at a height h. Equation {{ref:eq:newton-law}} contains no such field. Near a planet the uniform field is an approximation to Newton's law, and the approximation can be derived with a bound on its error.

A spherical planet of mass M and radius R has, outside it, the potential energy per unit mass φ(r) = −G M / r (Chapter 9 derives it as the potential of the field). The rise in φ from the surface to a height h is

φ(R + h) − φ(R) = G M h / (R (R + h)).  {#eq:potential-rise}

We expand it in h/R. With g = G M / R², the surface pull,

G M h / (R (R + h)) = g h (1 + h/R)⁻¹ = g h − g h²/R + g h³/R² − …,  {#eq:rise-series}

a geometric series that converges for h < R. The first term is the uniform field's g h. The terms after it alternate in sign and decrease in size while h < R, so their sum lies between −g h²/R and 0: the uniform field overstates the rise in potential energy by at most

0 ≤ g h − (φ(R + h) − φ(R)) ≤ g h²/R.  {#eq:uniform-bound}

The remainder is in fact g h²/(R + h), which follows by subtracting equation {{ref:eq:potential-rise}} from g h. The bound in equation {{ref:eq:uniform-bound}} is the declared error of the uniform field, and the engine adds it to m g h when it compares that energy with Newton's{{index:Newton, Isaac}} (A5.21).

For a 1 kg ball 490 m above the ground, the engine computes the uniform field's energy as m g h = 4811.7870 ± 0.108 J and Newton's{{index:Newton, Isaac}} rise as 4811.4169 ± 0.108 J, both with the 9.819973 m/s² that G M / R² gives for 5.972 × 10²⁴ kg and 6371 km. The two ranges are each G's 22 parts per million and do not overlap. The bound g h²/R adds 0.37008 J to the uniform field's range, and with it they agree; the remainder itself is 0.37005 J ({{ref:fig:uniform}}). The uniform field is thus Newton's law to first order in h/R, the older model recovered as the limit of the newer, with its error stated.

::: figure uniform
{{svg:ch07.uniform_limit}}
What the uniform field's potential g h leaves out of Newton's rise in potential, per kilogram, against the height above the Earth, on log scales. The grey line is g h itself; the blue line is the bound g h²/R of equation {{ref:eq:uniform-bound}}; the dashed pink line is the difference between g h and Newton's rise, each worked by the engine. The difference runs just under the bound at every height, 0.370 J/kg at 490 m, and the two part only as h approaches R, where the series stops converging.
:::

The same argument bounds the force. Over a fall from a height H the pull runs from G M / (R + H)² at the top to G M / R² at the ground, 9.818463 to 9.819973 m/s² over 490 m, a spread of 154 parts per million. A body whose acceleration stays within an interval falls between the falls at its two ends, so a uniform field with that interval as its range holds the Newtonian motion: `gravity.surface_field` returns it. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) drops two balls from 490 m, one in that field and one pulled by an Earth body 6371 km below, and the uniform ball's calculator lands it at 9.99021 ± 0.0029 s, with the Newtonian ball landing at 9.990465 s inside the range.

One further number connects this to the weights of {{ref:ch:4}}. The 9.80665 m/s² the presets type is the standard acceleration of gravity, a convention fixed by the third General Conference on Weights and Measures in 1901. The Newtonian 9.820 m/s² is the pull of a sphere at rest. The Earth turns, and at the latitude 45° the centripetal acceleration of the turning ground, ω² R cos²(45°), takes 0.017 m/s² from the measured fall; the Earth is flattened, which changes R with latitude. Both are departures from the model of a sphere at rest, and the engine states its model, a sphere of the Earth's G M and mean radius, with the scene's `set_planet("earth")` (A5.27).

## A pull that arrives at once {#sec:at-once}

Equation {{ref:eq:newton-law}} gives the force on the first body from where the second body is at the same instant. A body that moves here changes the pull on the Moon at that moment, with no delay: the force acts at a distance at once (spec A5). Newton{{index:Newton, Isaac}} did not believe that this was the mechanism. To Richard Bentley he wrote that "one body may act upon another at a distance through a vacuum without the mediation of any thing else by & through which their action or force may be conveyed from one to another is to me so great an absurdity that I beleive no man who has in philosophical matters any competent faculty of thinking can ever fall into it."[@newton1693bentley, f. 7r–7v] He left the agent of gravity "to the consideration of my readers", and the *Principia* states the law and its consequences without a cause.

The engine follows the *Principia*. Every pull in this part is computed from the places at the same instant (A5.1), and the book names the idealization where it stands. {{ref:part:VII}} relaxes it for electricity and magnetism, whose influence travels at the speed of light, and the Epilogue takes up gravity at the speed of light and the 43 arcseconds a century by which Mercury's perihelion advances beyond what equation {{ref:eq:newton-law}} predicts for the planets' pulls together.

## Conclusion {-}

One law, the inverse square between every pair of bodies, accounts for the fall of a stone, the Moon's month, the planets' ellipses and their periods, and the density of the Earth. Newton's{{index:Newton, Isaac}} Moon test agrees with Huygens's{{index:Huygens, Christiaan}} pendulum within the uncertainty of the Moon's distance; with today's numbers, and the Sun's mean pull removed, it agrees to 8 parts in 10⁵. Kepler's{{index:Kepler, Johannes}} laws follow from the law exactly for two bodies, by the constancy of the angular momentum and of the eccentricity vector. Cavendish's{{index:Cavendish, Henry}} 29 determinations give the Earth's density within 1.6 standard uncertainties of today's value. The uniform field of {{ref:part:II}} is the law to first order in h/R, with a bound of g h²/R on what it leaves out.

Kepler's{{index:Kepler, Johannes}} laws are a closed form for two bodies. Three bodies have none, and even two bodies stepped by a computer drift from the ellipse at every step. {{ref:ch:8}} asks how an orbit can be followed for a long time, and how a simulation can state how far it may have strayed.

## Problems

::: problem moon-cube conceptual
The fall of the Moon inferred at the Earth's surface in {{ref:fig:moon-test}} is proportional to the cube of the distance assumed for the Moon. Explain why, and say what this implies for the precision with which the Moon's distance must be known for the test to decide between an inverse-square and an inverse-cube law.
::: shows
The fall at the Moon in a fixed time is proportional to r (equation 7.2 at fixed θ), and scaling to the surface multiplies by (r/R)²; an inverse-cube law would scale by (r/R)³, a factor of 60, so the test decides between them even with Tycho's distance, while a 1 % agreement needs the distance to a third of a per cent.
:::

::: problem solar-tide derivation
The Sun, at distance D from the Earth, pulls the Moon with G M_S / |D − x|² and the Earth with G M_S / D², x being the Moon's place relative to the Earth. Show that to first order in |x|/D the difference, the tidal acceleration, is G M_S (3 (x · u) u − x) / D³, u the unit vector toward the Sun, and that its component along x, averaged over the angle between x and u, is ½ n′² r outward, with n′² = G M_S / D³.
::: shows
The expansion of |D − x|⁻³ (D − x) to first order; the radial component G M_S r (3 cos²α − 1)/D³; its average over α, (3/2 − 1) = ½; and Kepler's third law for the Earth, n′² = G M_S / D³ to the Earth's mass.
:::

::: problem lrl-energy derivation
From equation {{ref:eq:eccentricity-vector}}, show that e² = 1 + 2 E h² / (G M)², with E the energy per unit mass of equation {{ref:eq:orbit-energy}}, and hence that e < 1 if and only if E < 0.
::: shows
The square of e expanded with |v × h| = v h for v perpendicular to h, x · (v × h) = h², and ½ v² − G M/r = E; the conclusion that the sign of E decides whether the conic closes.
:::

::: problem cavendish-period derivation
Derive equation {{ref:eq:cavendish-gm}} from equation {{ref:eq:torsion-balance}} and the period of the free rod. Then show that equation {{ref:eq:mean-density}} with G M from the balance gives ρ in terms of the large ball's mass, its distance d, the rod's arm L, the period T, the deflection θ, g and R only.
::: shows
κ eliminated by κ = 4π² I / T² with I = 2 m L², m cancelling; ρ = 3 g T² M / (16 π³ R L d² θ).
:::

::: problem jupiter-mass estimate
The third law with the planet's mass, T² = 4π² a³ / (G (M + m)), changes the distance a period implies by the factor (1 + m/M)^{1/3}. Estimate that factor for Jupiter (m/M ≈ 1/1047) and compare it with the scatter of Kepler's and Boulliau's distances in {{ref:fig:kepler-third}}. Could Newton have detected Jupiter's mass this way?
::: shows
A shift of 3.2 parts in 10⁴; the astronomers' distances scatter by up to 5 parts in 10³, fifteen times more; so the mass was below the resolution of the data, as Newton's Phenomenon IV shows.
:::

::: problem g-latitude estimate
Estimate the centripetal acceleration of the ground at the equator, at 45° and at the poles, with the Earth's sidereal day of 86 164 s and R = 6371 km, and compare with the difference between 9.820 m/s² and the standard 9.80665 m/s².
::: shows
ω² R = 0.0337 m/s² at the equator, 0.0169 at 45° along the radius (ω² R cos² 45°), zero at the poles; the residue of the difference at 45° (about 0.004 m/s²) attributed to the Earth's flattening.
:::

::: problem satellite-circle computational
Load [Satellite under velocity Verlet](preset:SATELLITE_VERLET) and read the satellite's distance from the Earth's centre after each of its three turns. Compute the circular speed and the period of equation {{ref:eq:third-law}} with `gravity.circular_speed` and `gravity.period` for 5.972 × 10²⁴ kg and 7136.57 km, and explain why the preset's start speed of 7473.4 m/s gives a period of 6000 s.
::: shows
The distance staying within 7136.6 to 7150.7 km; √(G M / r) = 7473.4 m/s and 2π √(r³/G M) = 6000 s with their ranges; and the observation that the run's small departure is the integrator's, the subject of {{ref:ch:8}}.
:::

::: problem uniform-490 computational
With `gravity.potential_rise`, `gravity.surface_gravity` and `gravity.surface_truncation`, reproduce the energies of {{ref:sec:ground}} for 1 kg at 490 m, and then at 49 km and 4900 km. At what height does the remainder g h²/(R + h) reach 1 % of g h?
::: shows
4811.7870 and 4811.4169 J at 490 m with the 0.370 J bound; the remainders at the greater heights; and h/(R + h) = 0.01 at h = R/99, about 64 km.
:::

## Further reading

- Isaac Newton, *Philosophiae Naturalis Principia Mathematica*, 3rd ed. (1726), Book III, Phenomena I–VI and Propositions I–VIII, in Ian Bruce's annotated translation: the Moon test and the third law set against the astronomers' tables.
- I. Bernard Cohen, "A Guide to Newton's Principia", in I. Newton, *The Principia*, translated by I. B. Cohen and A. Whitman (1999): the argument of Book III proposition by proposition.
- Henry Cavendish, "Experiments to Determine the Density of the Earth", *Philosophical Transactions* 88 (1798), and Stephen Stigler, "Do Robust Estimators Work with Real Data?" (1977): the 29 determinations and what statistics makes of them.
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lecture 11, which ends with "Newton's Law of Universal Gravitation", and Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits".
- Herbert Goldstein, Charles Poole and John Safko, *Classical Mechanics*, 3rd ed. (2002), Chapter 3: the central-force problem, the Kepler orbit and the Laplace–Runge–Lenz vector.
- The engine's reference: Tier 5's notes, `docs/tier_notes/tier5.md`, "Kepler's laws, from Newton's" and "Where the uniform field comes from".
