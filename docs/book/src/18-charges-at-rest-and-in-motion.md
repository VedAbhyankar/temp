# Charges at rest and in motion

In the volume of the Paris Academy for 1785 Charles-Augustin Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} printed three readings. He had hung a light needle from a silver wire 28 pouces long, so fine that a foot of it weighed 1/16 of a grain, with a ball of elder pith at one end of the needle, and set a second pith ball beside the first. He touched both with a charged pin and watched them fly apart. With the wire untwisted the balls stood 36 degrees apart. He turned the top of the wire through 126 degrees, pushing them together, and they stopped 18 degrees apart. He turned it through 567 degrees, and they stopped 8½ degrees apart.[@coulomb1785, 573–574] {{experiment:coulomb1785-trials}}{{chronology:coulomb1785}} The twist of the wire at each reading is the micrometer's turn plus the separation: 36, 144 and 575½ degrees. At half the distance the push was four times as great; at half again, four times again, within a degree or so. From these three numbers Coulomb concluded that "the repulsive action that the two balls electrified with the same kind of electricity exert on each other follows the inverse ratio of the square of the distances".[@coulomb1785, 574]

The law he stated is the electric twin of Newton's{{index:Newton, Isaac}} gravitation, and it opens the last arc of classical physics. This chapter asks what Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} three numbers can establish and what established the law in their place; what it means to say that a charge makes a *field* at every place around it; and what happens when the charges move. A moving charge feels a force that depends on its velocity, at right angles to it, which does no work and has no potential of the places alone. Its simplest consequence is a circle traced at a frequency that does not depend on the speed, the principle of the cyclotron, and following that circle on a computer asks for an integrator built for it, with an error the engine can prove.

The argument moves from Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} torsion balance to the null experiments of Cavendish{{index:Cavendish, Henry!electrical null experiment}} and Maxwell{{index:Maxwell, James Clerk}} that tested his inverse-square law a hundred thousand times more finely, and onward to Thomson's{{index:Thomson, J. J.}} and Millikan's{{index:Millikan, Robert A.}} measurements of the electron. Throughout this chapter, every field is still computed from where its sources stand at the present instant—an instantaneous interaction dressed in field notation—until {{ref:ch:19}} and {{ref:ch:20}} reveal that changing fields propagate at finite speed and carry momentum of their own.

## Coulomb's balance and his three trials {#sec:balance}

A {{define:torsion balance}} measures a force by the twist it puts into a wire. In a memoir of 1784 Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} had found that the torque a twisted metal wire exerts is proportional to the angle of twist, to the fourth power of its diameter and to the inverse of its length.[@coulomb1785, 569] Hang a horizontal needle from such a wire, push its end sideways with a force F at the arm ℓ, and it turns until the wire's torque balances F ℓ. With κ the wire's torque per radian of twist,

κ ψ = F ℓ,  {#eq:torsion}

where ψ is the total twist, the turn of the micrometer at the top plus the angle the needle has turned at the bottom. The force is read as an angle. Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} calibrated his wire by the same formulas: to twist it through 360 degrees took a force of 1/340 of a grain acting at the needle's ball, 4 pouces from the wire, so the 36 degrees of the first trial meant a force of 1/3400 of a grain.[@coulomb1785, 573]

The balls do not stand on a straight scale. Each sits at the arm ℓ from the wire, and when the needle has turned through θ the distance between their centres is the chord 2ℓ sin(θ/2). The push between them acts along that chord, and its part at right angles to the needle is F cos(θ/2). For a force that falls as the n-th power of the distance, F = C/r^n with C fixed while the charges are, equation {{num:eq:torsion}} becomes

κ ψ = ℓ cos(θ/2) C / (2ℓ sin(θ/2))^n,  {#eq:balance}

and for two trials a and b with the charges unchanged the constants cancel,

ψ_a / ψ_b = (cos(θ_a/2) / cos(θ_b/2)) (sin(θ_b/2) / sin(θ_a/2))^n.  {#eq:balance-ratio}

Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} read the separation angle itself as the distance and the arm as ℓ, which turns equation {{num:eq:balance-ratio}} into ψ_a/ψ_b = (θ_b/θ_a)^n. He knew the difference. His third remark says that the distance is the chord of the arc and the arm is ℓ cos(θ/2); the first is shorter than the arc and the second shorter than ℓ, the two "compensate in some fashion", and below 25 to 30 degrees of separation the simple reading is "without sensible error".[@coulomb1785, 575–576] We can check the claim. With x = θ/2, the shape of equation {{num:eq:balance}} at n = 2 is cos x / sin² x. Expanding, cos x ≈ 1 − x²/2 and 1/sin² x ≈ (1 + x²/3)/x², so

cos x / sin² x ≈ (1 − x²/6) / x²,  {#eq:compensation}

the angle-as-distance law times 1 − x²/6. At 30 degrees of separation, x = 0.2618 rad and the factor is 0.9886: the two corrections leave 1.1 per cent between the readings, and at 18 degrees 0.4 per cent. Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} "without sensible error" holds to about a per cent below 30 degrees. His first trial, at 36 degrees, lies past his own limit, and that is where the two readings part most.

{{ref:fig:trials}} sets the three trials beside both readings of the inverse square, each scaled to pass through the first trial. Read through the angles, the law gives 144 degrees at 18 degrees, exactly Coulomb's second reading, and 645.76 degrees at 8½; read through the chord and the arm, 145.89 and 656.34. The third trial falls 10.9 per cent below the first reading and 12.3 per cent below the second. Coulomb printed the third total as 576 degrees, four times the second, and noted that the distance was only half a degree short of halving: under the angle reading, 576 degrees belongs at 9 degrees, and he had 8½.[@coulomb1785, 574] The sum of his own readings, 567 and 8½, is 575½; he printed 576. {{ref:ex:coulomb-force}} turns the first trial into newtons.

::: figure trials
{{svg:ch17.coulomb_trials}}
Coulomb's three trials lie close to the inverse square, the third below it by about a tenth. Left: the twist of the wire against the separation of the balls, on logarithmic scales, from the memoir's readings (dots: 36, 144 and 575½ degrees at 36, 18 and 8½ degrees); the pink line is the inverse square through the balance's chord and arm, equation {{num:eq:balance}}, the dashed line the inverse square with the angles read as distances, each through the first trial. The bars are the dataset's σ estimated from the trials' own scatter about the chord-and-arm law, 7.24 per cent; the memoir prints no uncertainty. Right: each torsion over each law's prediction; the third trial reads 0.891 of the angle law and 0.877 of the chord-and-arm law.
:::

Three readings and a law with one free scale leave two numbers to test the exponent. Solving equation {{num:eq:balance-ratio}} for n,

n = ln[(ψ_a/ψ_b)(cos(θ_b/2)/cos(θ_a/2))] / ln[sin(θ_b/2)/sin(θ_a/2)],  {#eq:exponent}

the first and second trials give n = 1.981 and the second and third n = 1.841, as Alberto Martínez{{index:Martínez, Alberto A.}} computed them in 2006.[@martinez2006, 525] Under the angle reading the first pair gives exactly 2, which is how Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} chose to present it, and the second 1.846. The memoir states no uncertainty for any reading. Its first remark gives one: in the calmest air the needle's position at zero twist can be fixed only to "2 or 3 degrees", which is why Coulomb began each series with 30 to 40 degrees of twist on the wire.[@coulomb1785, 574] An uncertainty of 2 or 3 degrees on a twist of 36 degrees is 6 to 8 per cent, and on the twist of the third trial half a per cent.

Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} second remark measures the leak. On the day of the trials the balls, 30 degrees apart under 50 degrees of twist, closed by a degree in three minutes, and he took two minutes over the three trials.[@coulomb1785, 575] Through equation {{num:eq:balance}} at n = 2 the square of the charge is proportional to ψ sin²(θ/2)/cos(θ/2); from 80 degrees at 30 to 79 degrees at 29 it falls by the factor 0.9220 in three minutes, 0.9733 a minute, and 0.947 over two. The leak Coulomb measured accounts for about 5 of the 12 per cent by which the third trial falls short. The rest, about 7 per cent, is the size of the trials' scatter, and three readings do not say what it is.

## A contested experiment {#sec:contested}

Whether Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} obtained his three readings as he described them is disputed, and the dispute turns on what his balance can do. {{ref:fig:dispute}} maps it.

In 1992 Peter Heering{{index:Heering, Peter}}, at the University of Oldenburg, built a balance to Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} description, every dimension within 10 per cent, and after six months of calibration could obtain no series that fitted the inverse square. His needle, charged, wandered by 2 or 3 degrees every ten seconds or so; his exponents ran from 1 to 3 and changed within a series. Only when he surrounded the balance with a wire-mesh cage, which shields it from the charge on the experimenter's body, did his series approach the inverse square, with exponents of 1.6 to 1.7 as Martínez{{index:Martínez, Alberto A.}} works them from Heering's readings. He argued that Coulomb's own remarks, the needle uncertain by 2 or 3 degrees and a thicker wire that must never be twisted past 300 degrees, showed that "Coulomb did not get the data he published in his memoir by measurement".[@martinez2006, 529–532; Heering (1992), 991, as quoted in @martinez2006, 532–533] {{experiment:heering1992-replica}}{{chronology:heering1992}} John Heilbron{{index:Heilbron, John}} judged that Coulomb "either faked his numbers altogether or obtained them under experimental conditions materially different from those he reported".[as quoted in @martinez2006, 533]

In 2006 Martínez{{index:Martínez, Alberto A.}} reported a replica at the California Institute of Technology with a clamped silver wire and bare, polished pith balls. Over eighteen runs in four days, every run of that arrangement reported, the mean exponent was 2.055, and 1.948 after setting aside the runs that followed the largest twists. His needle did not wander, his body did not disturb it at 10 cm, an initial separation of 36 degrees came up in three runs of eighteen, the micrometer at 126 degrees gave 19.5, 19.3 and 18.3 degrees, and one run produced Coulomb's{{index:Coulomb, Charles-Augustin de!torsion balance}} pair, 567 and 8½, exactly. He concluded that Coulomb "obtained his reported numbers from experiment" and probably chose a typical set that displayed the quadrupling well.[@martinez2006, 546–547] {{experiment:martinez2006-replica}}{{chronology:martinez2006}} The memoir itself bears on one point of Heering's{{index:Heering, Peter}} case: the limit of 300 degrees is stated for the thicker wire Coulomb adopted later, and the trials were made with the fine one, which breaks "at the slightest shock".[@coulomb1785, 574–575]

::: figure dispute
{{svg:ch17.contested_map}}
The dispute over Coulomb's three trials runs from the claim to an objection from one replica and a reply from another, and ends on what three trials can decide. The exponents 1.981 and 1.841 are worked from the memoir's readings by equation {{num:eq:exponent}}; the replicas' numbers are as Martínez reports them, his own and Heering's.
:::

The book takes a position, with its reasons. The numbers are obtainable: a replica built to the memoir has produced them. They are also few, they carry no stated uncertainty, and the leak Coulomb{{index:Coulomb, Charles-Augustin de!torsion balance}} measured shifts the third by about 5 per cent. Three trials of this quality place the exponent near 2, within about a tenth; they cannot test it to a per cent. The verdict the engine draws reflects this: the dataset holds each trial as printed, a statement with no verdict, and once more with a σ estimated from the three trials' scatter about the chord-and-arm law, its scale fitted to all three, which puts the third trial 1.15σ below the fitted law. That σ says how well three readings share one scale, and the dataset draws no verdict on the law from it (`docs/guides/data.md`, rule 3). The inverse square was established by another kind of experiment, one that measures nothing at all.

## The null test: nothing inside a shell {#sec:shell}

Charge a hollow conducting sphere and look for charge inside it. If the force falls exactly as 1/r², a uniformly charged shell pulls nothing inside it at all, and the inner surface stays bare; under any other power it does not. Henry Cavendish{{index:Cavendish, Henry!electrical null experiment}} made the test in 1772–73, with a globe enclosed in two hemispheres that he charged and removed, and concluded that the exponent could not differ from 2 by more than about 1/50. He never published it. James Clerk Maxwell{{index:Maxwell, James Clerk}} found the papers in 1874, and with his student Donald MacAlister{{index:MacAlister, Donald}} repeated the experiment with a sensitivity of 1/21600, printing both in his edition of Cavendish's researches in 1879.[@falconer2017, 2, 16] {{experiment:cavendish1773-shell}}{{chronology:cavendish1773}} Maxwell called such a null result "a far more accurate verification of the law of force" than Coulomb's{{index:Coulomb, Charles-Augustin de}}.[as quoted in @falconer2017, 2]

We can see why the inverse square leaves nothing inside, and how large a field another power would leave. Let the force fall as 1/r^(2+δ), so that a point charge's potential is k q r^(−(1+δ))/(1 + δ), with k = 1/(4π ε₀) the constant of {{ref:sec:field}}. Cut a shell of charge Q and radius R into rings about the line through the centre and a point at the distance r < R from it; the ring at the polar angle α holds the charge Q sin α dα/2 and lies at the distance s, s² = R² + r² − 2Rr cos α, so that s ds = Rr sin α dα. Summing the rings,

φ(r) = k Q [(R + r)^(1−δ) − (R − r)^(1−δ)] / (2Rr (1 + δ)(1 − δ)).  {#eq:shell-potential}

At δ = 0 the bracket is 2r and φ = k Q/R everywhere inside: the potential is flat and the field zero. For a small δ, expand (R ± r)^(1−δ) = (R ± r)(1 − δ ln(R ± r)) to first order. With x = r/R and g(x) = (1 + x) ln(1 + x) − (1 − x) ln(1 − x), the part of φ that changes with r is −(kQ/R) δ g(x)/(2x), and the field is

E_r = −dφ/dr = (k Q/R²) δ f′(x),  f(x) = g(x)/(2x),  f′(x) = (x g′(x) − g(x))/(2x²),  {#eq:shell-field}

with g′(x) = 2 + ln(1 − x²). At x = ½, g = 0.954771, g′ = 1.712318 and f′(½) = −0.197225: the field at R/2 points inward for δ > 0, of size 0.197225 δ k Q/R². Each bound on δ is a bound on that field.

| Experiment | Bound on the exponent's departure δ | Field at R/2, in k Q/R² |
|---|---|---|
| Cavendish, 1772–73 | 1/50 | 3.956 × 10⁻³ |
| Maxwell and MacAlister, 1877 | 1/21600 | 9.131 × 10⁻⁶ |
| Plimpton and Lawton, 1936 | 2 × 10⁻⁹ | 3.94 × 10⁻¹⁰ |
| Williams{{index:Williams, E. R.}}, Faller{{index:Faller, J. E.}} and Hill{{index:Hill, H. A.}}, 1971 | δ = (2.7 ± 3.1) × 10⁻¹⁶ | agrees with δ = 0 at 0.87σ |

The later rows come from concentric shells, the outer driven by an alternating voltage and the inner watched by a detector for any voltage between them.[@plimpton1936; @williams1971] {{experiment:williams1971-shell}} {{ref:fig:shell}} draws the field inside for two departures and the bounds by year.

::: figure shell
{{svg:ch17.shell_null}}
A charged shell holds a field inside it only if the force departs from the inverse square, and the bound on the departure has fallen by fourteen orders of magnitude since Cavendish. Left: the field inside a shell of +1 μC and radius 0.1 m against r/R, per unit δ, from the engine's Shell under the law 1/r^(2+δ), its closed form {{ref:eq:shell-potential}} differentiated by dual numbers; at δ = 1/21600 (pink) and δ = 1/50 (blue, dashed) the shapes nearly coincide, −0.1972 at R/2. Right: the bound on |δ| by year, from the dataset INVERSE_SQUARE; the open dot is Williams, Faller and Hill's value plus one standard uncertainty.
:::

[No field inside a charged shell](preset:CAVENDISHS_SHELL) sets a test charge of +1 nC at R/2 inside a shell of +1 μC and radius 0.1 m. It reads a force of (0, 0) N and stays at (0.05, 0) m for the whole second of the run, and its evidence rows set δ = 0 beside the three bounds, each "allowed". [A universe where the force falls as 1/r^2.02](preset:COULOMB_EXPONENT_BENT) bends the exponent to Cavendish's{{index:Cavendish, Henry!electrical null experiment}} bound (A11.18). The scene's law is k q (r₀/r)^δ/r² with r₀ = 1 m, so the field at R/2 is 3.956 × 10⁻³ k Q/R² (r₀/R)^δ = 3722.9 V/m, and the probe is pushed inward by 3.72295 μN; at 1 s it has moved from 5 cm to 4.81544 ± 1.5 × 10⁻⁷ cm from the centre. Its evidence rows read "allowed" by Cavendish's bound, which it sits on, and "excluded" by Maxwell{{index:Maxwell, James Clerk}} and MacAlister's{{index:MacAlister, Donald}}, 432 times past it, and by Plimpton{{index:Plimpton, S. J.}} and Lawton's{{index:Lawton, W. E.}}, 10⁷ times. In that universe Cavendish's inner globe would have come away charged.

## The field {#sec:field}

Coulomb's law for two point charges q₁ at x₁ and q₂ at x₂, in the vector form the engine uses (A11.3), is

F₁₂ = k q₁ q₂ (x₁ − x₂)/|x₁ − x₂|³,  k = 1/(4π ε₀),  {#eq:coulomb}

the force on the first, equal and opposite to the force on the second and along the line between them. A {{define:electric charge|charge}} is a property of a body like its mass, a number of coulombs of either sign (A11.1); two pieces of rubbed amber repel, a piece of amber and a piece of rubbed glass attract, and so like charges repel. The coulomb is an ampere second, the ampere a base unit beside the metre, the second and the kilogram. The constants are fixed once (A11.2): since 2019 the speed of light c and the elementary charge e are exact, and the magnetic constant μ₀ = 1.25663706212(19) × 10⁻⁶ N/A² is measured.[@tiesinga2021codata] The engine derives k = (μ₀/4π) c² = 8.98755 × 10⁹ N m²/C², with a range of 4.1 N m²/C² from μ₀'s, and ε₀ = 1/(μ₀ c²).

Equation {{num:eq:coulomb}} is {{define:Coulomb's law}}, and it has the form of Newton's{{index:Newton, Isaac}} gravitation with two changes: charges come in two signs, and like charges repel. Gauss's law for gravitation applies to it unchanged: the flux of the field through a closed surface is the charge inside over ε₀, and the inverse square is what makes the flux through a sphere the same at every radius. Between two protons the electric force is k e²/(G m_p²) = 1.2356 × 10³⁶ times the gravitational one; matter holds together electrically, and gravitation rules the heavens only because matter in bulk is neutral.

The {{define:electric field}} at a place is the force a small test charge at rest there would feel, per coulomb,

E(x) = F/q₀ = Σ_i k q_i (x − x_i)/|x − x_i|³,  {#eq:field}

in newtons per coulomb, equal to volts per metre. Once E is known everywhere, the force on any charge q anywhere is q E, and the sources need not be named again. The field is to charge what Tier 5's g is to mass. It is a function of place, and in this chapter only that: it is the field of the sources where they are now, and when a source moves its field changes everywhere at the same instant (A11.8). A field so defined is a bookkeeping of action at a distance. It earns a state of its own when it changes, makes other fields, carries energy and momentum and arrives late: {{ref:ch:19}} and {{ref:ch:20}}.

[Like charges push apart](preset:LIKE_AND_UNLIKE) holds two bodies of 1 kg and +1 μC each, 1 m apart. Each feels k q²/r² = 8.98755 mN, with a range of 4.1 × 10⁻¹² N from μ₀'s, the two pushes opposite. Released, they part: at 10 s they are 1.728492 m apart, each moving at 6.1546 cm/s, and the pair's momentum is (0 ± 1.3 × 10⁻⁸) kg m/s, kept. Their kinetic energy, 3.7879 mJ, and their Coulomb energy at that distance, k q²/r = 5.19965 mJ, sum to the 8.98755 mJ they began with. The sandbox counts the pair's Coulomb energy in the system's energy, k q₁ q₂/r for each pair once (A11.3, A11.17): it reads (8.98755 ± 1.3 × 10⁻⁶) mJ at 10 s against 8.98755 mJ at the start, and the energy kept. [A universe where like charges attract](preset:LIKE_CHARGES_ATTRACT) turns the sign (A11.18): the same pair falls together, and with the reduced mass ½ kg the time to meet is (π/2) √(m r₀³/(4 k q²)) = 8.2846 s from r₀ = 1 m. At 6 s the run has them 0.629278 m apart, each moving at 7.27652 cm/s, and the system's energy reads (−8.98754 ± 2.2 × 10⁻⁵) mJ against −8.98755 mJ at the start, kept. In such a universe charge would clump without limit, as mass does in ours.

::: example coulomb-force The force in Coulomb's{{index:Coulomb, Charles-Augustin de}} first trial
Coulomb's{{index:Coulomb, Charles-Augustin de}} first trial held the balls 36 degrees apart with no twist at the micrometer, a force he gave as 1/3400 of a grain. The question is the force in newtons and the charge on each ball.

The strategy is to convert the grain, then undo the balance's geometry with equation {{num:eq:balance}}, then solve Coulomb's law for equal charges. A Paris grain is 53.115 mg,[@martinez2006, 535] so 1/3400 of one is 15.622 μg, whose weight at the pull of 9.81 m/s² at Paris is 1.532 × 10⁻⁷ N; three figures are all Coulomb's{{index:Coulomb, Charles-Augustin de}} fraction carries. This is the force at right angles to the needle, at the arm ℓ = 4 pouces = 10.83 cm (a Paris pouce is 2.707 cm).[@martinez2006, 519]

The push along the chord is 1.532 × 10⁻⁷ N / cos 18° = 1.611 × 10⁻⁷ N, and the chord is 2 × 10.83 cm × sin 18° = 6.692 cm. For two equal point charges at that distance, q = d √(F/k) = 0.06692 m × √(1.611 × 10⁻⁷/8.988 × 10⁹) = 2.83 × 10⁻¹⁰ C, a little under 0.3 nC each, or 1.8 × 10⁹ elementary charges.

The result signifies how delicate the balance is. The push that held the balls apart was the weight of 16 micrograms, and Coulomb's{{index:Coulomb, Charles-Augustin de}} first remark puts the needle's rest uncertain by 2 or 3 degrees of a wire that takes 1/24000 of a grain to twist by 5 degrees,[@coulomb1785, 574] 4.3 × 10⁻⁹ N per degree, as the first trial's 1.532 × 10⁻⁷ N over 36 degrees also gives: a stray charge of a few picocoulombs on a sleeve a few centimetres away pushes as hard. Heering's{{index:Heering, Peter}} cage answers to exactly that.
:::

## Superposition and the potential {#sec:superposition}

The sum in equation {{num:eq:field}} states a law: the field of several charges is the vector sum of their fields, each computed as if the others were absent (A11.4). This is {{define:superposition}}. It holds because the equations of the field in empty space are linear, and it has a domain. Near the field m_e² c³/(e ħ) = 1.32 × 10¹⁸ V/m quantum electrodynamics makes the vacuum respond, and fields stop adding; the strongest laboratory fields are far below it.

A static E has no curl. Its circulation round a closed loop is the work done carrying a unit charge round the loop, and a fixed arrangement of charges cannot supply energy for nothing. So E is the negative gradient of a potential, as Tier 5's g was:

E = −∇φ,  φ(x) = Σ_i k q_i / |x − x_i|,  {#eq:potential}

the {{define:electric potential}} φ in volts, joules per coulomb. The engine takes the gradient by dual numbers, exactly within its range (A11.5). [Lines that leave + and end on −](preset:DIPOLE_FIELD_LINES) sets +1 nC and −1 nC 0.2 m apart. At the midpoint the two fields point the same way, from + toward −, and add: 2 k q/(0.1 m)² = 1797.51 V/m. {{ref:fig:dipole}} draws the lines of E and the curves of equal φ.

::: figure dipole
{{svg:ch17.dipole_map}}
The lines of the field leave the positive charge and end on the negative one, and cross the curves of equal potential at right angles. Charges of +1 nC (blue) and −1 nC (pink) 0.2 m apart, from DIPOLE_FIELD_LINES; the lines are traced from the + charge by fixed steps along E, the midpoint rule, and the equipotentials at ±10, ±20, ±40 and ±80 V by marching squares across the engine's φ on a 36-cell grid. Both are drawing (A11.16); the number is the engine's: E at the midpoint, 1797.51 ± 8.2 × 10⁻⁷ V/m along +x.
:::

In empty space the divergence of E is zero, so the potential there obeys Laplace's equation,

∇²φ = φ_xx + φ_yy + φ_zz = 0.  {#eq:laplace}

A function whose Laplacian is zero has no minimum in empty space: if the potential curved upward along every axis, the three second derivatives would all be positive and could not sum to zero. So a charge among fixed charges has no place of stable rest. This is Earnshaw's{{index:Earnshaw, Samuel}} theorem of 1842.[@earnshaw1842] At the centre of a square of four equal charges the square's symmetry makes φ_xx = φ_yy, and then equation {{num:eq:laplace}} gives φ_zz = −2φ_xx: a positive probe is held in the plane, equally in every direction of it to second order, and pushed out across the plane twice as hard.

[No stable trap of charges](preset:EARNSHAWS_SADDLE) puts four fixed charges of +1 μC at (±0.1, ±0.1, 0) m and two probes of 1 g and +1 nC near the centre. The probe moved 1 mm along x feels 6.35413 μN back toward the centre; the probe moved 1 mm along z feels 12.7094 μN away from the plane, twice as much. At 0.6 s the first has swung back to 0.0583 mm, against the calculator's 1 mm × cos(2.5207 s⁻¹ × 0.6 s) = 0.0583 mm, and the second has left to 4.304 mm, against 1 mm × cosh(3.5650 s⁻¹ × 0.6 s) = 4.304 mm. The system's energy, the probes' kinetic energy with their Coulomb energy among the corners and between themselves, reads 0.50841 mJ at the start and (0.50841 ± 6.8 × 10⁻⁹) mJ at 0.6 s: kept, as it must be for charges moving among fixed ones. {{ref:fig:saddle}} draws the probe's energy along three lines through the centre. Matter is stable for reasons this chapter lacks: charges in motion and quantum mechanics.

::: figure saddle
{{svg:ch17.earnshaw_saddle}}
A charge at the centre of a square of like charges sits at a saddle: held in the plane, pushed out across it. The probe's potential energy q φ, less its value at the centre, along x (blue), along the diagonal (green, dashed) and along z (pink), for +1 nC among four +1 μC charges at (±0.1, ±0.1, 0) m, from the engine's potentials summed (A11.4). In the plane the curves along x and along the diagonal nearly coincide near the centre, as the square's symmetry requires; at 1 cm the energy has risen 0.315 μJ in the plane and fallen 0.633 μJ across it.
:::

### The electrostatic multipole expansion {#sec:multipole}

Viewed from a distance r much larger than the physical extent R of a localized charge distribution ρ(𝐫') (r ≫ R), the detailed geometry of the charges organizes cleanly into a descending hierarchy of inverse powers of r—monopole (1/r), dipole (1/r²), quadrupole (1/r³), and beyond.

::: proof Derivation of the monopole, dipole, and traceless quadrupole potential
Start from Coulomb's integral φ(𝐫) = (4π ε₀)⁻¹ ∫ [ρ(𝐫') / |𝐫 − 𝐫'|] d³r' and write r̂ = 𝐫 / r, u = r' / r ≪ 1, and cos γ = 𝐫̂ · 𝐫̂'. Factor out r from the denominator:

1 / |𝐫 − 𝐫'| = (1 / r) (1 − 2 u cos γ + u²)^{−1/2}.

Expand (1 + ε)^{−1/2} = 1 − ½ ε + ⅜ ε² + O(ε³) with ε = −2 u cos γ + u², collecting terms systematically through order u²:

(1 − 2 u cos γ + u²)^{−1/2} = 1 + u cos γ + ½ u² (3 cos² γ − 1) + O(u³) = ∑_{ℓ=0}^∞ u^ℓ P_ℓ(cos γ),

where P₀(x) = 1, P₁(x) = x, and P₂(x) = ½ (3 x² − 1) are the Legendre polynomials. Rewriting r' cos γ = 𝐫̂ · 𝐫' and r'² (3 cos² γ − 1) = ∑_{i,j} r̂_i r̂_j (3 x'_i x'_j − r'² δ_{ij}) and integrating term by term yields the *electrostatic multipole expansion*:

φ(𝐫) = (1 / (4π ε₀)) [Q / r + (𝐩 · 𝐫̂) / r² + ½ ∑_{i,j} (Q_{ij} r̂_i r̂_j) / r³ + O(R³/r⁴)],  {#eq:multipole}

where the total charge (monopole), electric dipole moment, and symmetric traceless quadrupole tensor are

Q = ∫ ρ(𝐫') d³r',   𝐩 = ∫ 𝐫' ρ(𝐫') d³r',   Q_{ij} = ∫ (3 x'_i x'_j − r'² δ_{ij}) ρ(𝐫') d³r'.

For an electrically neutral molecule (Q = 0, such as H₂O), the leading long-range potential is dipolar (φ ∝ 1/r², E ∝ 1/r³); for a symmetric linear molecule like CO₂ (Q = 0 and 𝐩 = 0), the leading interaction is quadrupolar (φ ∝ 1/r³, E ∝ 1/r⁴). Notice too that shifting the origin by 𝐚 shifts 𝐩 → 𝐩 − Q 𝐚, so the dipole moment is independent of origin if and only if the net charge Q vanishes.
:::

## Currents and the magnetic field {#sec:currents}

Hans Christian Ørsted's{{index:Ørsted, Hans Christian}} report of the effect is dated at Copenhagen on 21 July 1820. A wire joining the two ends of a battery, held straight and parallel above a compass needle, turned it: "If the distance of the uniting wire does not exceed three-quarters of an inch from the needle, the declination of the needle makes an angle of about 45°. If the distance is increased, the angle diminishes proportionally."[@oersted1820experiments, 274, 276] Within months the effect had numbers. André-Marie Ampère{{index:Ampère, André-Marie}} made two wires carrying currents act on each other in September 1820, and Jean-Baptiste Biot{{index:Biot, Jean-Baptiste}}, who had made the first measurements with Félix Savart{{index:Savart, Félix}}, laid a memoir on them before the Academy of Sciences on 30 October and 18 December 1820.[@ampere1826theorie, 84, 88, 141] Biot's textbook gave the result: the push of a long straight wire on a pole of the needle is "reciprocal to the distance", and Pierre-Simon Laplace{{index:Laplace, Pierre-Simon}} deduced from it that each slice of the wire acts as the inverse square of its distance.[Biot, Précis élémentaire de physique, 2nd ed., vol. 2, 122–123, as quoted in @ampere1826theorie, 84–85] Their history is {{ref:ch:19}}'s; this chapter needs only their result, in modern form, the {{define:Biot–Savart law}}: a short piece dl of a wire carrying the current I makes, at the offset r̂ r from it, the field

dB = (μ₀/4π) I dl × r̂ / r²,  {#eq:biot-savart}

an inverse square again, at right angles to both the wire and the line to the place. The {{define:magnetic field}} B is measured in teslas. Summed along a straight wire of length 2L, at the distance d from its middle, the pieces give B = (μ₀ I/(2π d)) L/√(L² + d²), which tends to μ₀ I/(2π d) when the wire is long beside d: the field circles the wire and falls as 1/d. Ørsted's 45° follows from it. The needle settles along the sum of the Earth's horizontal field B_h and the wire's field B_w at right angles to it, so that tan δ = B_w/B_h. [Ørsted's needle under a wire](preset:OERSTEDS_NEEDLE) puts a wire of 1.619 A three quarters of an inch, 0.01905 m, above a needle in a horizontal field of 17 μT; the field is chosen for the scene, since the field at Copenhagen in 1820 is still to be read in a source. The wire gives 2 × 10⁻⁷ T m/A × 1.619 A/0.01905 m = 1.69974 × 10⁻⁵ T, so tan δ = 0.99985 and δ = 44.996°, and at twice and four times the distance 26.56° and 14.03°. The tangent falls as 1/d and the angle more slowly: Ørsted's "diminishes proportionally" describes the tangent, and the angle only where it is small. His report gives no uncertainty for its "about 45°", so the comparison draws no verdict. The engine holds a straight segment in this closed form, a circular loop by elliptic integrals computed with proven ranges, and a magnet as a point dipole (A11.9 to A11.11). {{ref:fig:wire}} sets a 2 m wire beside the long wire's law. [Biot and Savart's 1/d](preset:WIRE_FIELD_FALLS_AS_ONE_OVER_R) sets seven probes from 1 cm to 0.64 m from a wire of 200 m and 10 A: B d reads 2.00000 × 10⁻⁶ T m at 1 cm and 1.99996 × 10⁻⁶ T m at 0.64 m, short of μ₀ I/(2π) by (d/L)²/2 = 2.0 × 10⁻⁵ with L = 100 m the wire's half length.

::: figure wire
{{svg:ch17.wire_field}}
The field of a straight wire falls as 1/d near it and as 1/d² far from it, where the wire looks like a short element. A 2 m wire carrying 1 A, from the engine's WireSegment by Biot and Savart's law (blue), beside μ₀ I/(2π d) (pink, dashed), against the distance from the wire's middle; at 1 cm the wire gives 1.9999 × 10⁻⁵ T against 2.0000 × 10⁻⁵ T, and at 10 m 0.0995 of the long wire's value.
:::

The lines of B round a current element are circles, and circles close. So the flux of B through any closed surface is zero, div B = 0, and B is the curl of a vector potential A, as E is the gradient of φ. [A universe with a magnetic pole](preset:MONOPOLE_CONE) adds what ours lacks, a point source of B, g = 1000 A m, giving 1 T at 1 cm (A11.18). A proton started across the line to the pole runs on a cone with its apex at the pole, its distance growing as r² = r₀² + v² t²: at 104.397 ns it is 1.4456 cm from the pole, the calculator's √(1 + 1.04397²) cm. No vector potential gives this field everywhere, and the sandbox refuses to draw A. No pole has been found.

## The Lorentz force {#sec:lorentz}

Two protons leave one place at the same moment, one moving right at 10⁶ m/s, the other left, across a magnetic field of 1 T. Every law of Lagrange's form L = T − U(q), gives both the same force at that place, −∇U, so their paths bend the same way. In [Tier 10's trigger: opposite curves](preset:OPPOSITE_CURVES) they bend to opposite sides. {{ref:fig:opposite}} draws the run.

::: figure opposite
{{svg:ch17.opposite_curves}}
Two protons that leave one place with opposite velocities across one magnetic field bend to opposite sides: the force depends on the velocity. OPPOSITE_CURVES at Ω dt = 0.01, 315 steps of 0.104397 ns, from the scene's traces; after half a turn the proton going right is at y = −2.08793 cm and the one going left at +2.08793 cm, each ± 2.6 × 10⁻⁵ cm, a diameter 2 m v/(q B) = 2.08794 cm from where they began.
:::

A charge q moving at v through the fields E and B feels the {{define:Lorentz force}} (A11.6),

F = q (E + v × B).  {#eq:lorentz}

The magnetic part is at right angles to the velocity, so its power is

P = q (v × B) · v = 0  {#eq:no-work}

for every v, since a triple product with a repeated vector is zero. A magnetic field turns a charge and leaves its speed as it was. Tier 5's promise of energy, kept where every force is the negative gradient of an energy, extends to a force at right angles to the velocity (A11.17).

The identity holds at every place, and so it holds where B turns from place to place as well as in a uniform field. [A twisted field turns a proton and keeps its speed](preset:MAGNETIC_FORCE_DOES_NO_WORK) sets a proton among the circles of a long wire of 2000 A along z, with a uniform 10 mT along x across them. At (0.1, 0, 0) m the wire adds μ₀ I/(2π d) = 4 mT along y, so B = (0.01, 0.004, 0) T, and the proton, moving at v = (0, 2, 3) × 10⁴ m/s, has v × B = (−120, 300, −200) m T/s and feels q v × B = (−1.92261, 4.80653, −3.20435) × 10⁻¹⁷ N. Its power is q (2 × 10⁴ × 300 − 3 × 10⁴ × 200) = 0. After 1000 steps, 50 μs, the run has it at (0.28036, 0.10655, −0.03892) m moving at (−1041, 20032, −29961) m/s, its path turned through every direction. Its speed's nominal value, 36055.5128 m/s, differs from the start by 6 parts in 10¹⁶, and the system's energy reads (1.0872 ± 0.018) × 10⁻¹⁸ J against 1.0872 × 10⁻¹⁸ J, kept. The range has grown to 1.7 per cent: that is the proven error of a thousand steps at Ω dt between 0.05 and 0.07, and the nominal speed shows how much tighter the step keeps it.

[A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK) bends that rule (A11.18): a proton at 10⁶ m/s across 1 T is given 1 per cent of its magnetic force along its velocity, so that dv/dt = 0.01 Ω v and the speed grows as e^(0.01 Ω t). After two turns it moves at 1.13404 × 10⁶ m/s, the calculator's e^0.125799 = 1.13405 times its start, and its energy has grown from 8.36311 × 10⁻¹⁶ J to 1.07554 × 10⁻¹⁵ J, made from nothing.

A force that depends on the velocity has no potential U(q) of the places alone. It has one that depends on the velocity as well. With A the vector potential, B = ∇ × A, take

L = ½ m v · v − q φ + q v · A.  {#eq:lagrangian}

The momentum conjugate to x is ∂L/∂v = m v + q A. For a static A, its time derivative along the path is m a + q (v · ∇)A, and ∂L/∂x = −q ∇φ + q ∇(v · A). The Euler–Lagrange equation sets the two equal, and with the identity ∇(v · A) − (v · ∇)A = v × (∇ × A),

m a = q (−∇φ + v × (∇ × A)) = q (E + v × B),  {#eq:euler-lagrange}

the Lorentz force. Tier 10's trigger failed for want of A; the engine's lagrangian module puts q v · A into the kinetic function and q φ into U, and Tier 10's equations, each derivative by nested dual numbers, return equation {{num:eq:lorentz}} within its range. Why nature should have a force of this shape is relativity's question: what one observer calls a magnetic force, another moving past calls electric ({{ref:ch:24}}).

A force on a wire is the force on the charges moving in it. [Ampère: parallel currents attract](preset:PARALLEL_CURRENTS_ATTRACT) sets a proton moving at 1000 m/s along the current of a long wire of 1000 A, 0.1 m from it, and another moving against the current on the other side. The wire's field there is μ₀ I/(2π d) = 2 mT, and each feels q v B = 3.20435 × 10⁻¹⁹ N, the first toward the wire and the second away from it. In 50 ns the run gives each a velocity of 9.5787 m/s along −x, which is toward the wire for the first and away for the second, against the calculator's q v B t/m = 9.5788 m/s while the turn of the velocity is still small. A stream of n protons a metre moving at v is a current I₂ = n q v, so the force on a metre of it is I₂ B, and two long parallel wires pull each other with μ₀ I₁ I₂/(2π d) per metre: Ampère's attraction of parallel currents, read off charges in motion.

Two moving charges push each other in a way that breaks the third law. Let q₂ = 1 μC sit at the origin moving along y at 10⁶ m/s, and q₁ = 1 μC at (−1, 0) m moving along x at 10⁶ m/s, toward q₂. A slowly moving charge makes the field (μ₀/4π) q v × r̂/r² (A11.9). At q₂, q₁'s field is zero, since v₁ points along the line between them; at q₁, q₂'s field crosses the plane, and q₁ feels k q₁ q₂ β₁ β₂/d² = 8.98755 × 10⁻³ N × 1.11265 × 10⁻⁵ = 1.00000 × 10⁻⁷ N along −y, with β = v/c. The two magnetic forces are neither equal, nor opposite, nor along the line, and the pair's momentum changes with no outside force on it (A11.13). [Two moving charges and Newton's third law](preset:THIRD_LAW_FAILS) sets this pair, each charge on a body of 10⁶ kg so that the forces barely change the motion and can be read at one arrangement. At the start the sandbox reads electric forces of (8.98755 ± 4.1 × 10⁻⁹) mN along −x on q₁ and along +x on q₂, an equal and opposite pair, and a magnetic force of (0, −1 × 10⁻⁷ ± 4.5 × 10⁻¹⁷, 0) N on q₁ and (0, 0, 0) N on q₂. Its Laws table keeps its promise of energy and withholds the promises of momentum and angular momentum, naming the cause: magnetic forces between moving charges are no equal and opposite pair. The same run flags the quasi-static retardation assumption: light crosses the 1 m between the charges in 3.336 ns, 0.00472 of the 0.707 μs in which they move, past the tolerance 0.001 that A11.8 allows (A11.52). The missing momentum is in the field, which {{ref:ch:20}} finds.

## Cyclotron motion and Boris's step {#sec:cyclotron}

A charge moving at right angles to a uniform B feels a force of constant size q v B, always at right angles to its velocity. That is the force of uniform circular motion, m v²/r, so the charge runs a circle with

r = m v/(q B),  Ω = v/r = q B/m,  T = 2π m/(q B),  {#eq:cyclotron}

the {{define:cyclotron frequency}} Ω and its period T. The radius grows with the speed and the period does not depend on it: a faster charge runs a larger circle in the same time. Ernest Lawrence{{index:Lawrence, Ernest O.}} and Stanley Livingston{{index:Livingston, M. Stanley}} built an accelerator on that fact, kicking ions across a gap between two hollow electrodes at a fixed frequency, each kick on a larger circle, in step at every speed.[@lawrence1932] {{chronology:lawrence1932}} A velocity with a part along B keeps that part, so the general path is a helix.

[A proton turned by one tesla](preset:CYCLOTRON_ORBIT) runs a proton at 10⁶ m/s across 1 T: r = 1.04397 cm, Ω = 9.57883 × 10⁷ rad/s and T = 65.5945 ns. {{ref:ex:cyclotron}} works the run.

The scene cannot be stepped by velocity Verlet. Verlet's second half-kick needs the force at the new place and the new velocity, and the magnetic force at the new velocity is unknown until the new velocity is. In 1970 Jay Boris{{index:Boris, Jay P.}} split the step into a half kick by E, a pure turn by B and a second half kick by E (A11.12).[@boris1970] {{chronology:boris1970}} With t = (q B/m)(dt/2), a vector along B,

v⁻ = v_(n−½) + (q E/m)(dt/2),  v′ = v⁻ + v⁻ × t,  v⁺ = v⁻ + v′ × 2t/(1 + t²),  v_(n+½) = v⁺ + (q E/m)(dt/2),  {#eq:boris}

and x_(n+1) = x_n + v_(n+½) dt. This is the {{define:Boris step}}. The map from v⁻ to v⁺ is a rotation about B: in exact arithmetic it keeps the speed, and it turns the velocity through the angle φ with tan(φ/2) = |t| = Ω dt/2,

φ = 2 atan(Ω dt/2),  {#eq:boris-angle}

where the exact motion turns through Ω dt. In a uniform B with no E the places form a regular polygon, and we can find its circle. Each step moves the charge by the chord v dt, and consecutive chords turn by φ, so the vertices lie on a circle of radius ρ with v dt = 2ρ sin(φ/2). Since sin(atan u) = u/√(1 + u²),

ρ = v dt/(2 sin(φ/2)) = (v/Ω) √(1 + (Ω dt/2)²),  {#eq:boris-radius}

larger than the true radius by the factor √(1 + (Ω dt/2)²). The phase falls behind by Ω dt − 2 atan(Ω dt/2) ≈ (Ω dt)³/12 a step, and by about (Ω dt)²π/6 a turn. Both errors are known in closed form, so the engine proves them (lorentz.boris_orbit), and the speed is kept within its range at every step.

| Ω dt | Radius too large by | Phase lag a step | Phase lag a turn |
|---|---|---|---|
| 0.01 | 1.2500 × 10⁻⁵ | 8.3332 × 10⁻⁸ rad | 5.2359 × 10⁻⁵ rad |
| 0.1 | 1.2492 × 10⁻³ | 8.3209 × 10⁻⁵ rad | 5.228 × 10⁻³ rad |
| 0.5 | 3.078 × 10⁻² | 1.0043 × 10⁻² rad | 0.1262 rad |
| 1 | 0.1180 | 7.270 × 10⁻² rad | 0.4568 rad |

::: figure boris
{{svg:ch17.boris_polygon}}
Boris's step draws a regular polygon on a circle a little larger than the true one, and falls behind it in phase; both errors fall as the square of the step. Left: nine steps at Ω dt = 0.8 (blue) against the exact circle (pink), and the circle through Boris's vertices (blue, dashed), 1.0770 times the true radius, equation {{num:eq:boris-radius}}. Right: the lag a turn (blue) and the radius excess (pink) against Ω dt, from the engine's closed forms; the dots mark Ω dt = 0.01, the step of CYCLOTRON_ORBIT, and the dashed amber line is the phase Newton's mechanics itself leaves out at 10⁶ m/s, 2π(1 − 1/γ) = 3.50 × 10⁻⁵ rad a turn.
:::

{{ref:fig:boris-applet}} steps the charge in the browser on the port of the engine's step.

::: figure boris-applet
{{applet:ch17.boris}}
Boris's polygon grows toward the true circle as the step shrinks, and with an electric field across B it drifts at E/B; choose the step Ω dt, the electric field as E/(v₀ B), and the number of turns. The run is drawn in the units of the motion: lengths in r = m v₀/(q B), speeds in v₀, times in 1/Ω. The readout gives Boris's turn a step, its lag a step and a turn, the radius factor of equation {{num:eq:boris-radius}}, the speed after the steps and the distance from the exact place, each with its range. Try Ω dt = 2.5: each step turns the velocity by 2 atan(1.25) = 102.7 degrees, so the places hop round a circle 1.60 times too large in about three and a half steps a turn, and the speed is still 1 within its range; set E/(v₀ B) = 1 and the charge moves straight at the drift.
:::

::: example cyclotron A proton for one turn
[A proton turned by one tesla](preset:CYCLOTRON_ORBIT) steps a proton at 10⁶ m/s across 1 T at dt = 0.104397 ns, Ω dt = 0.0100000, for 629 steps, a little more than one turn. The question is where Boris's velocity ends, where the exact circle's ends, and whether the run's declared error holds the difference.

The strategy is to count the turns each makes. Boris turns 2 atan(0.005) a step, and 629 steps turn it 6.28996 rad, so its velocity ends at 10⁶ m/s × (cos 6.28996, −sin 6.28996) = (999977, −6771.3) m/s: the run reads (999977 ± 0.36, −6771.31 ± 52) m/s, its value Boris's closed form to the last figure. The exact motion turns Ω t = 629 × 0.0100000 = 6.29001 rad, which leaves v_y = −10⁶ m/s × sin(6.29001 − 2π) = −6823.7 m/s.

The two differ by 52.4 m/s, the lag of 629 × 8.333 × 10⁻⁸ rad = 5.24 × 10⁻⁵ rad times the speed. The run's range on v_y, ±52 m/s, is its declared error, estimated by a shadow run at half the step (A5.6); it is the size of the lag, and the exact value lies at its edge. Through the turn the energy stays 8.36311 × 10⁻¹⁶ J within its range, as equation {{num:eq:no-work}} requires.

The result signifies how the step is chosen. The proton moves at β = 0.00333564, where Newton's mechanics leaves out 2π(1 − 1/γ) = 3.4955 × 10⁻⁵ rad a turn, since relativity lengthens the period by γ (A11.14). At Ω dt = 0.01 Boris's lag, 5.24 × 10⁻⁵ rad a turn, is 1.5 times what the model itself leaves out; halving the step brings it to 0.37 of it. A step is small enough when the integrator's error sits below the model's.
:::

### Mirrors: a field that grows holds a charge

A uniform B holds a charge in a circle across it and leaves it free along it. A field that grows along its lines holds it along them as well. Let B point along z and change slowly with z, slowly meaning that across one gyroradius r = m v⊥/(|q| B) it changes by a small part of itself, and let a charge gyrate about the axis with the speed v⊥ across B and v∥ along it. Since div B = 0, a field whose z part grows along z must spread: near the axis, at the distance ρ from it, the field has the radial part

B_ρ = −(ρ/2) ∂B/∂z,  {#eq:radial-field}

to first order in ρ. On its circle the charge moves at right angles to that radial part, so q v × B has a part along z of size q v⊥ B_ρ at ρ = r. The sense of gyration turns over with the sign of q, and so does q, so for either sign the push points toward the weaker field,

F_z = −(m v⊥²/(2B)) ∂B/∂z = −μ ∂B/∂z,  μ = m v⊥²/(2B),  {#eq:mirror-force}

where μ is the *magnetic moment*{{index:magnetic moment}} of the gyrating charge, the current of its circle times the area it encloses.

We can now show that μ stays the same as the charge moves. The push along z changes the energy of the motion along B: d(½ m v∥²)/dt = F_z v∥ = −μ v∥ ∂B/∂z = −μ dB/dt, where dB/dt is the change of the field at the charge as it moves along. The magnetic force does no work, equation {{num:eq:no-work}}, so the energy across B, ½ m v⊥² = μ B, changes by the opposite amount: d(μ B)/dt = μ dB/dt. Expanding the left side leaves B dμ/dt = 0. The derivation averaged over a turn and kept the first term of B_ρ, so it holds while the ratio of the gyroradius to the length over which B changes is small, and μ departs from its value only at higher order in that ratio: μ is an *adiabatic invariant*{{index:adiabatic invariant}}, kept the better the slower the field changes along the path.

With the speed kept, and μ, the pitch angle α between v and B follows the field. Where the field is B₀ the pitch angle is α₀, and elsewhere sin² α = v⊥²/v² = (B/B₀) sin² α₀. The charge turns back where sin² α reaches 1:

B_turn = B₀/sin² α₀.  {#eq:mirror-turn}

A line whose field rises from B_min to a greatest value B_max holds every charge with sin² α₀ > B_min/B_max, α₀ taken where the field is weakest, and lets out the rest, those inside the *loss cone*{{index:loss cone}} of half angle θ_loss about the line:

sin² θ_loss = B_min/B_max.  {#eq:loss-cone}

The loss cone is a number of the field's shape alone. The charge, its mass and its speed cancel, so a proton and an electron at any speed below the scene's Newtonian limit (A11.14) share it.

::: example bottle A magnetic bottle
[A magnetic bottle: one proton held, one let out](preset:MAGNETIC_BOTTLE) sets two coils of radius a = 0.5 m carrying 150 kA on the z axis, at z = ±d with d = 0.8577 m, and launches two protons at 10⁵ m/s from the middle, one at a pitch angle of 45° and one at 25°. The question is which the field holds, where the held one turns, and how well μ is kept.

The strategy is to find the field on the axis, its mirror ratio and its loss cone by equation {{num:eq:loss-cone}}, and then to set the run beside them. A coil on the axis gives μ₀ I a²/(2 (a² + (z ∓ d)²)^(3/2)), so at the middle the two give B_min = μ₀ I a²/(a² + d²)^(3/2) = 1.25664 × 10⁻⁶ × 1.5 × 10⁵ × 0.25/0.98565^(3/2) T = 0.0481568 T. In a coil's plane the field is 0.192626 T, and its greatest value on the axis, 0.192636 T, lies 3 mm inside that plane, at z = ±0.85474 m, where the far coil's field still falls as z grows. The mirror ratio is B_max/B_min = 4.00018, and the loss cone asin √(1/4.00018) = 29.99925°: the ratio's excess over 4, 1.8 × 10⁻⁴, moves the cone in from 30° by 1.8 × 10⁻⁴/(2R√(R − 1)) = 1.30 × 10⁻⁵ rad, 7.5 × 10⁻⁴ degrees, with R = 4. The preset's 29.9993° is this value to four decimals. The proton at 45° has sin² α₀ = 0.5 > 0.25 and is held; it turns where B = 2 B_min = 0.0963136 T, at z = 0.44992 m on the axis. The proton at 25° has sin² α₀ = 0.17861 < 0.24999 and leaves.

The run steps both at 10 ns, Ω dt = 0.0461 at the middle. The held proton turns at z = 0.44987 m after 968 steps, 9.68 μs, its velocity there almost all across B, and at 19 μs it is back at z = 0.02545 m moving at −70615 m/s along z. Its μ, 8.68745 × 10⁻¹⁷ J/T at the start where the field at its place is 0.048134 T, stays within 2.4 × 10⁻⁴ of that value through the 1900 steps. The other passes the coil's plane near 11.5 μs, where the run has it at z = 0.85793 m, and at 19 μs it is at z = 1.36898 m moving out at 86809 m/s. The system's energy reads (1.67262 ± 0.14) × 10⁻¹⁷ J at the end against 1.67262 × 10⁻¹⁷ J at the start, kept.

The result signifies that a bottle needs only a field's shape and a slow change. The gyroradius at the middle, m v⊥/(q B_min) = 1.5329 cm, is 3.1 per cent of the coil's radius, and μ is kept to 2.4 × 10⁻⁴. The turning point lies 0.05 mm short of the axis value. The proton circles 1.5 cm off the axis, and across that distance the field departs from its axis value by (ρ²/4) ∂²B/∂z², a few parts in 10⁴, which moves a turning point by a tenth of a millimetre or so. A proton launched at 30° would sit 7.5 × 10⁻⁴ degrees outside the cone, closer than the first-order theory can settle, and the run alone can say whether it leaves.
:::

The Earth's field is a mirror of the same kind on a larger scale. Its lines run from one hemisphere to the other and the field grows toward each pole, so a charge caught on a line circles it, bounces between two mirror points, and, because the field falls outward and its lines curve, drifts round the Earth. [A proton in a dipole's field: gyration, bounce and drift](preset:AURORA) runs the three motions at scaled-down numbers, chosen for the scene, since the Earth's moment and the distances of its belts are not in the register. A dipole of 2.2 × 10⁵ A m² along +z gives B₀ = (μ₀/4π) m/r³ = 0.022 T on its equator at 1 m, and a proton there at 5 × 10⁴ m/s and a pitch angle of 40° gyrates on a circle of 1.5251 cm in 2.9816 μs. On the line r = L cos² λ through the equator at L = 1 m the field is B₀ √(1 + 3 sin² λ)/cos⁶ λ at the latitude λ, and equation {{num:eq:mirror-turn}} puts the mirror where it reaches B₀/sin² 40° = 2.4203 B₀: at λ = 26.249°, z = L cos² λ sin λ = 0.35576 m. The time from mirror to mirror is twice ∫ ds/v∥ along the line from the equator to a mirror, with v∥ = v √(1 − sin² α₀ B/B₀), 36.84 μs. The run, 2567 steps of 30 ns, crosses the equator moving south at 37.845 μs and moving north again at 75.664 μs: a half bounce 2.72 per cent longer than the calculator's, and a bounce 2.69 per cent longer than its 73.683 μs. The calculator wants the pitch angle of the guiding centre, and the scene sets the pitch angle of the proton, at the outermost point of its circle. There the proton moves eastward, with the curvature drift, v_c = m v∥²/(q B R_c) = 3 (ρ/L) v∥²/v⊥ = 2088.5 m/s, since the line's radius of curvature at the equator is L/3. In the frame that moves with this drift the centrifugal force is balanced and the gyration is a circle of speed v⊥ − v_c, so the guiding centre's pitch angle is arcsin(30050.9/50000) = 36.94°, and the same integral gives a bounce of 75.491 μs. Since sin α falls by the fraction v_c/v⊥ = 3 cot² 40° ρ/L, the bounce lengthens to first order by −(d ln T/d ln sin α) v_c/v⊥ = 0.37492 × 3 cot² 40° ρ/L = 1.597 ρ/L, 2.44 per cent, where d ln T/d ln sin α = −0.37492 is read from the integral at 40°. The run's bounce lies 0.23 per cent above 75.491 μs; that rest is of second order in ρ/L, measured here and not derived. Halving the step moves the crossing by 0.006 μs, so the integrator is no part of it; in a field sixteen times stronger, ρ/L = 0.095 per cent, the gap is 0.153 per cent; and a proton started on the far side of the same circle, moving against the drift, bounces 2.37 per cent faster. The proton's z reaches ±0.3760 m, 0.0202 m beyond the calculator's mirror: 0.0115 m of that is the guiding centre's higher mirror, 0.36730 m, and 8.3 mm the reach of the circle itself above its centre. Its longitude, averaged over a gyration, rises from 0.60° to 6.30° in 72 μs, about 3° east each half bounce, and its energy reads kept. The calculator is first order in the gyroradius over the scale of B, here 1.5 per cent, and the run measures the term it carries in the pitch angle. A charge whose pitch angle at the equator lies inside the loss cone reaches the atmosphere before it can turn and is lost from the belt in collisions with the gas; the light of the aurora comes from such collisions.

## Fields that sort and weigh {#sec:balances}

Three experiments that found the electron and weighed its charge rest on the motions of this chapter.

In crossed fields, E across B, a frame moving at u = E × B/B² sees the electric field E + u × B = 0, as Galileo's{{index:Galilei, Galileo}} change of frame gives it while u ≪ c, and in that frame every charge circles. So every charge drifts with the frame, whatever its sign and mass. [E across B: a drift blind to charge and mass](preset:DRIFT_IN_CROSSED_FIELDS) releases an electron from rest in 1000 V/m across 0.01 T. It runs cycloids 2 m E/(|q| B²) = 0.1137 mm high, 3.5724 ns apart, and after three it is at 1.07194 mm, at rest within its range at the cusp, against u t = 10⁵ m/s × 10.7174 ns = 1.07174 mm; the 0.2 μm between them is Boris's phase lag at Ω dt = 0.05.

The balance of the two forces measures a speed. With E and B across the beam and q E = q v B, a charge goes straight only at v = E/B. [Thomson's{{index:Thomson, J. J.}} balance of E and B](preset:THOMSONS_TUBE) sets plates of 10⁴ V/m and coils of 1 mT across an electron at 10⁷ m/s: the two forces read 1.60218 × 10⁻¹⁵ N each way, and the electron runs 5 cm straight. J. J. Thomson used the balance in 1897 to find the speed of the cathode rays, and the deflection by E alone to find their e/m, the same for every gas and every metal of the cathode;[@thomson1897] his tables are to be read in the source, and the scene sets CODATA's e/m_e = 1.75882001076 × 10¹¹ C/kg in their place. The sandbox flags the electron: at β = 0.0334 it is past the scene's Newtonian limit of 0.01, and the bound 1 − 1/γ = 5.56 × 10⁻⁴ is printed beside it (A11.14).

The radius of equation {{num:eq:cyclotron}} measures a mass. [Neon's two isotopes, sorted by a magnet](preset:MASS_SPECTROMETER) sends ions of 20 u and 22 u at 10⁵ m/s into 0.1 T. They run half circles of 20.729 cm and 22.802 cm, and neon 22 lands at 45.6031 cm from where it entered, a diameter away.

A balance of the electric force against the weight weighs a charge. [Millikan's{{index:Millikan, Robert A.}} drop held still](preset:MILLIKANS_DROP) holds an oil drop of 3.7699 × 10⁻¹⁵ kg carrying three elementary charges in the Earth's pull, 9.82022 m/s² at the origin, by plates of m g/(3e) = 7.70226 × 10⁴ V/m. The electric force reads 3.70213 × 10⁻¹⁴ N and the drop stays at the origin, its velocity (0 ± 5.3 × 10⁻⁹) m/s. Robert Millikan's value of 1913, (4.774 ± 0.009) × 10⁻¹⁰ esu, printed on page 140 of his paper,[@millikan1913] {{experiment:millikan1913-drops}}{{chronology:millikan1913}} converted at 1 C = 2 997 924 580 esu, is (1.592435 ± 0.003002) × 10⁻¹⁹ C. He calls that ± an estimated limit of uncertainty, four constants each bounded at 0.1 per cent and added in quadrature, and says the probable errors would be much smaller. Read as a bound a, its standard uncertainty is a/√3 = 0.001733 × 10⁻¹⁹ C. Against the SI's exact e his value lies 0.61 per cent low, 5.621σ: a disagreement ({{ref:fig:millikan}}). His drops fell at Stokes's terminal speed, and the viscosity of air he used was too low; the X-ray measurements of the 1930s raised e. The viscosity he took is to be read in the source.

::: figure millikan
{{svg:ch17.millikan_verdict}}
Millikan's e of 1913 lies 5.621 standard uncertainties below the SI's exact value: a disagreement, past 5σ. His 1.592435 × 10⁻¹⁹ C, its limit of ± 0.003002 × 10⁻¹⁹ C read as σ = 0.001733 × 10⁻¹⁹ C, with its one-σ bar, the 3σ band in blue and the 5σ band in amber, beside e = 1.602176634 × 10⁻¹⁹ C (pink), by simulation.epistemic.data.compare on the dataset ELECTRON.
:::

## What charges establish {#sec:charges-conclusion}

Two charges push along the line between them with a force that falls as the inverse square, like charges apart and unlike together. Coulomb's{{index:Coulomb, Charles-Augustin de}} balance placed the exponent near 2 with three readings whose standing is disputed; the null test of the shell, from Cavendish's{{index:Cavendish, Henry!electrical null experiment}} 1/50 to a departure below 10⁻¹⁵, established it. The force on a charge can be written as the charge times a field at its place, the fields of many sources add, and a static field is the gradient of a potential that obeys Laplace's equation, so no arrangement of fixed charges traps a charge. Currents make a magnetic field whose lines close. A charge moving through it feels q v × B, at right angles to its velocity, which turns it without changing its speed and has a potential only with the velocity in it; across a uniform field it circles at q B/m whatever its speed. Where the field grows along its lines the charge keeps its magnetic moment m v⊥²/(2B) and turns back, unless its pitch angle lies inside a loss cone set by the field's shape alone. Boris's step follows that circle with a radius and a phase lag known in closed form, so the error of the run is proven, and at a hundredth of a radian a step it lies at the size of what Newton's mechanics leaves out at 10⁶ m/s.

Every field of the chapter is the field of its sources where they are now. Push a magnet into a ring of wire, and the engine of this chapter predicts nothing in the ring: its fields are static, and no charge in the ring moves. Michael Faraday{{index:Faraday, Michael}} found in 1831 that a current flows. What drives it, and what a field that changes in time does to the charges it meets, is the question of {{ref:ch:19}}.

## Problems

::: problem chord-arm conceptual
Explain why reading the separation angle as the distance and the arm as ℓ makes a smaller error than either reading alone, and say in which direction each correction moves the predicted twist.
::: shows
The chord 2ℓ sin(θ/2) is shorter than the arc ℓθ, which raises the force; the arm ℓ cos(θ/2) is shorter than ℓ, which lowers the torque; the product cos x/sin² x against 1/x² is 1 − x²/6, a smaller departure than either factor's x²/3 or x²/2.
:::

::: problem shell-why conceptual
A test charge sits at R/2 inside a uniformly charged shell. Explain, without integrating, why the near side of the shell and the far side pull it equally when the force falls as the inverse square, and why a force falling faster leaves a net push toward the near side.
::: shows
The cone from the charge through a small patch of the shell cuts patches whose areas grow as the square of their distance and whose pull falls as the square, so opposite patches cancel; with 1/r^(2+δ), δ > 0, the nearer patch wins by the factor (r_far/r_near)^δ.
:::

::: problem lorentz-work conceptual
A proton circles in a uniform B. An electric field along B is switched on. Say what happens to the speed, the radius and the period, and why the magnetic field still does no work.
::: shows
E along B accelerates the motion along B, so the speed grows while the speed across B, the radius and the period q B/m stay; the magnetic force stays at right angles to the velocity, so q (v × B) · v = 0 at every moment.
:::

::: problem exponent-derive derivation
Derive equation {{num:eq:exponent}} from the balance of torques, and compute n from Coulomb's first and third trials directly. Explain why it differs from the mean of the two pairs.
::: shows
κ(θ_m + θ) = ℓ cos(θ/2) C/(2ℓ sin(θ/2))^n for each trial, the ratio and the logarithm; trials 1 and 3 give n = 1.908, a weighted mean of 1.981 and 1.841 with weights the logarithms of the sine ratios.
:::

::: problem shell-derive derivation
Derive equation {{num:eq:shell-potential}} by summing rings, and from it the field {{ref:eq:shell-field}}. Check that f′(x) is zero at x = 0 and find its value at x = 0.9.
::: shows
The ring's charge Q sin α dα/2, the substitution s ds = R r sin α dα, the integral of s^(−(1+δ)) s ds; g′(x) = 2 + ln(1 − x²) and the limit of (x g′ − g)/(2x²) as x → 0; f′(0.9) from g(0.9) = 1.9 ln 1.9 − 0.1 ln 0.1 and g′(0.9) = 2 + ln 0.19.
:::

::: problem boris-radius derivation
Show that Boris's turn keeps the speed, |v⁺| = |v⁻|, and that it turns by 2 atan(|t|). Then derive equation {{num:eq:boris-radius}}, and show that forward Euler, v_(n+1) = v_n + (q/m) v_n × B dt, multiplies the speed by √(1 + (Ω dt)²) a step.
::: shows
v′ · v⁻ components, the identity v⁺ = v⁻ + 2(v⁻ × t + (v⁻ × t) × t)/(1 + t²) for v⁻ ⊥ t, its length and its angle with tan(φ/2) = t; the chord v dt = 2ρ sin(φ/2); for Euler, v × B ⊥ v adds a part of size Ω dt |v| at right angles.
:::

::: problem coulomb-charge estimate
Estimate the charge on each ball in Coulomb's third trial, assuming no charge was lost, and compare it with the first trial's 0.28 nC. What does the comparison say about the leak?
::: shows
F cos(θ/2) = 1.532 × 10⁻⁷ N × 575.5/36 at the arm, the chord 2 × 10.83 cm × sin 4.25°, q = d √(F/k), about 0.26 nC; the ratio to 0.283 nC, about 0.94, is the square root of the shortfall: a loss of 6 per cent of the charge, more than twice the 2.7 per cent the measured leak gives over two minutes.
:::

::: problem cyclotron-estimate estimate
A cyclotron of radius 0.5 m with a field of 1.5 T accelerates protons. Estimate the final kinetic energy, the frequency of the kicks, and the factor 1 − 1/γ at the edge. At what radius would the period have grown by 1 per cent?
::: shows
The speed at the edge, q B r/m = 7.2 × 10⁷ m/s, and its energy, about 27 MeV; the frequency q B/(2π m) = 22.9 MHz; at the edge β = 0.24 and 1 − 1/γ = 0.029; the period is 1 per cent longer where γ = 1.01, at β = 0.14 and a radius of 0.29 m.
:::

::: problem saddle-run computational
Load [No stable trap of charges](preset:EARNSHAWS_SADDLE) and read the two probes at 0.6 s with `python tools/run_preset.py EARNSHAWS_SADDLE --at 0.6`. Derive the two rates 2.5207 s⁻¹ and 3.5650 s⁻¹ from the curvature of the potential at the centre, and check that their squares stand as 1 : 2.
::: shows
Places 5.82886 × 10⁻⁵ m and 4.30376 × 10⁻³ m against 1 mm × cos(2.5207 × 0.6) and 1 mm × cosh(3.5650 × 0.6); q φ_xx/m and −q φ_zz/m from the four charges, 6.3541 and 12.709 s⁻², ratio 2 from Laplace's equation.
:::

::: problem boris-run computational
Run [A proton turned by one tesla](preset:CYCLOTRON_ORBIT) at half its step, and check that the run's v_y after the same time moves toward the exact circle's −6823.7 m/s by three quarters of the gap, and that its declared error shrinks with it.
::: shows
The lag a turn scales as (Ω dt)², so at Ω dt = 0.005 it is 1.31 × 10⁻⁵ rad a turn and v_y lies 13 m/s from −6823.7 m/s; the range estimated by the shadow run shrinks by about four.
:::

::: problem mirror-derive derivation
Derive equation {{num:eq:radial-field}} from div B = 0 for a field symmetric about the z axis, and from it equation {{num:eq:mirror-force}} for a charge of either sign. Show that μ is proportional to the magnetic flux through the circle the charge runs, and find the loss cone of a field whose mirror ratio is 5, and of one whose ratio is 2.
::: shows
(1/ρ) ∂(ρ B_ρ)/∂ρ = −∂B_z/∂z integrated from the axis; the push q v⊥ B_ρ at ρ = r = m v⊥/(|q| B), pointing toward the weaker field for both directions of gyration; the flux π r² B = 2π m μ/q²; asin √(1/5) = 26.57° and asin √(1/2) = 45°.
:::

::: problem bottle-run computational
In [A magnetic bottle: one proton held, one let out](preset:MAGNETIC_BOTTLE), give the leaking proton a pitch angle of 35°: the velocity (0, 57357.6, 81915.2) m/s from (−1.24343, 0, 0) cm, one gyroradius from the axis. Predict from equation {{num:eq:mirror-turn}} whether it is held and where it turns on the axis, then run it and read μ and the turning point.
::: shows
sin² 35° = 0.329 > 1/4.00018, so it is held; it turns where B = B₀/sin² 35° = 3.0396 B₀, at z = 0.6242 m on the axis; run at the preset's step of 10 ns, it turns at z = 0.6241 m after 11.8 μs, with μ kept to 2.0 × 10⁻⁴.
:::

::: problem aurora-mirror estimate
For the dipole of [A proton in a dipole's field: gyration, bounce and drift](preset:AURORA), find the latitude of the mirror for pitch angles of 20° and 10° at the equator, and say why a smaller pitch angle carries the charge nearer the pole. Explain why a charge launched along the line never turns.
::: shows
B/B₀ = √(1 + 3 sin² λ)/cos⁶ λ set equal to 1/sin² α₀: λ = 41.41° and 52.45°; the turning field grows as 1/sin² α₀, and the field grows toward the pole; at α₀ = 0 the turning field is infinite, and the charge reaches the dipole, or in the Earth's field the atmosphere.
:::

## Further reading

- C.-A. Coulomb, "Premier mémoire sur l'électricité et le magnétisme", *Mémoires de l'Académie Royale des Sciences*, année 1785 (Paris, 1788), pp. 569–577: the balance, the three trials and the four remarks, in six pages.
- A. A. Martínez, "Replication of Coulomb's Torsion Balance Experiment", *Archive for History of Exact Sciences* 60 (2006): the replica, the exponents and the history of the dispute; and P. Heering, "On Coulomb's Inverse Square Law", *American Journal of Physics* 60 (1992), the replica that began it.
- I. Falconer, "No actual measurement … was required: Maxwell and Cavendish's null method for the inverse square law of electrostatics", *Studies in History and Philosophy of Science* (2017): why a null result tests a law better than a measurement.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. 2, chapters 4 and 5 (electrostatics, no stable equilibrium), 13 and 14 (magnetostatics), 26 (the forces between moving charges) and 29 (charges in fields).
- D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), chapters 2 and 5; J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), chapter 1 and §12.1, the Lagrangian of a charge, and §12.4–12.5, the drifts of a guiding centre and the adiabatic invariance of the flux through its orbit.
- H. Qin, S. Zhang, J. Xiao, J. Liu, Y. Sun and W. M. Tang, "Why Is Boris Algorithm So Good?", *Physics of Plasmas* 20 (2013): Boris's step keeps volume in phase space.
- MIT 8.02 *Electricity and Magnetism*, Spring 2002, Walter Lewin, Lecture 1 (charge, Coulomb's law), Lecture 3 (Gauss's law), Lecture 11 (the Lorentz force) and Lecture 13 (cyclotrons and mass spectrometers).
- The engine's own account: Tier 11a's notes, `docs/notes/tier_notes/tier11a.md`.
