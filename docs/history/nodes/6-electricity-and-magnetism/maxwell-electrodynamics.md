---
id: maxwell-electrodynamics
title: Maxwell's electrodynamics and the electromagnetic theory of light
lanes: [6, 4]
regions: [europe]
start: 1855
start_uncertainty: 1
end: 1890
end_uncertainty: 2
kind: paradigm
worldview: no
edges:
- builds-on: faraday-field-lines
- builds-on: weber-electrodynamics
- refutes: action-at-a-distance-electrodynamics
- transmitted-to: maxwellians
- transmitted-to: hertz-electromagnetic-waves
- transmitted-to: special-relativity
tiers: [11a, 11b, 11c, 11d]
chapters: [19-the-field]
status: survey
---

# Maxwell's electrodynamics and the electromagnetic theory of light

## From Faraday's lines to the field

Michael Faraday drew the space around a magnet as filled with lines of force, and in 1852 he argued in the
*Philosophical Magazine* that these lines have a physical character of their own, apart from the bodies that end
them (Faraday 1852, pp. 401–428) [unverified: the paper's text was not re-opened; its title, venue and pages were
checked through Crossref]. The rival account, held in Germany by Wilhelm Weber, put the whole of electrodynamics in
forces between charges at a distance, depending on their separation, relative speed and acceleration. Weber's law
fixed a constant with the dimensions of a speed, and in 1856 Weber and Rudolf Kohlrausch measured it by charging a
condenser of known capacity, reading its electromotive force, and discharging it through a galvanometer. Maxwell
describes the procedure in those terms: "The only use made of light in the experiment was to see the instruments"
(Maxwell 1865, §97; *Scientific Papers* vol. 1, p. 580).

James Clerk Maxwell took Faraday's lines as the object of a mathematical theory. The node runs from his first paper
on them (1855–56) through *On Physical Lines of Force* (1861–62), *A Dynamical Theory of the Electromagnetic Field*
(1865) and the *Treatise on Electricity and Magnetism* (1873), to Heinrich Hertz's waves of 1888 and the
reformulation by Oliver Heaviside and the group Bruce Hunt calls the Maxwellians.

## The vortex model and the displacement current

*On Physical Lines of Force* builds a mechanism. Each tube of magnetic force is a vortex in a medium, spinning about
the line of force. Neighbouring vortices turn the same way, which two touching wheels cannot do, and Maxwell borrows
a device from machinery: "a layer of particles, acting as idle wheels, is interposed between each vortex and the
next" (Maxwell 1861–62, Part II; *Scientific Papers* vol. 1, p. 468). The motion of the idle-wheel particles is the
electric current.

Part III (1862) gives the medium elasticity. An electromotive force strains the particles out of place, an electric
displacement, and Proposition XIV draws the consequence: "a variation of displacement is equivalent to a current,
and this current must be taken into account in equations (9)" (Maxwell 1861–62, Prop. XIV; *Scientific Papers*
vol. 1, p. 496). Equations (9) are Ampère's law in differential form, curl H proportional to the conduction current.
That law requires the current to have zero divergence; with charge accumulating on a condenser plate it fails. The
added term, the rate of change of displacement, restores the equation of continuity.

The displacement current is a quantity given physical standing on theoretical grounds. No experiment of 1862 had
detected a magnetic effect of a changing displacement in a vacuum or a dielectric; the term came from the
consistency of the equations and from the model's elastic medium. Two consequences followed from it: the field
equations admit transverse waves, and their speed is fixed by electrical measurements alone. The evidence came a
generation later. Hertz's waves of 1888 propagate in air at a finite speed through the space between conductors,
and they exist only if the term is there.

The mechanism did not survive the paper. In 1865 Maxwell kept the equations and dropped the vortices: the field is a
dynamical system with energy and momentum, and the equations follow from its Lagrangian structure without a picture
of the parts. Siegel's study traces how much of the 1865 theory the 1861–62 model generated, the displacement
current included (Siegel 1991, chapter "Mechanical image and reality in Maxwell's electromagnetic theory",
pp. 29–55).

## The equations in Maxwell's own form

The 1865 paper ends its Part III with a count. "In these equations of the electromagnetic field we have assumed
twenty variable quantities": the components of the electromagnetic momentum F, G, H (today the vector potential),
the magnetic intensity α, β, γ, the electromotive force P, Q, R, the conduction current p, q, r, the electric
displacement f, g, h, the total current p′, q′, r′ "including variation of displacement", the free electricity e
and the electric potential Ψ. "Between these twenty quantities we have found twenty equations": three each of
magnetic force (B), electric currents (C), electromotive force (D), electric elasticity (E), electric resistance (F)
and total currents (A), and one each of free electricity (G) and continuity (H) (Maxwell 1865, §70; *Scientific
Papers* vol. 1, pp. 561–562).

In the *Treatise* of 1873 Maxwell restates them with Hamilton's quaternions. The operator ∇ = i d/dx + j d/dy +
k d/dz acts on the vector potential 𝔄, and the equation of magnetic induction becomes 𝔅 = V∇𝔄, "where V
indicates that the vector part of the result of this operation is to be taken" (Maxwell 1873, vol. 2, art. 619,
pp. 237–238). The electromotive force reads 𝔈 = V𝔊𝔅 − 𝔄̇ − ∇Ψ, the motional term, the change of the vector
potential, and the gradient of the potential.

The map to the modern form, in SI units, groups the twenty component equations by what they say:

| Maxwell (1865) | Content | Modern vector form |
| --- | --- | --- |
| (A) total currents | conduction plus displacement | J_tot = J + ∂D/∂t |
| (B) magnetic force | field from the vector potential | B = ∇ × A |
| (C) electric currents | Ampère's law with the total current | ∇ × H = J + ∂D/∂t |
| (D) electromotive force | field from potentials, with motion | E = v × B − ∂A/∂t − ∇φ |
| (E) electric elasticity | constitutive law of the dielectric | D = εE |
| (F) electric resistance | Ohm's law | J = σE |
| (G) free electricity | Gauss's law | ∇ · D = ρ |
| (H) continuity | conservation of charge | ∂ρ/∂t + ∇ · J = 0 |

Heaviside eliminated the potentials and wrote the field quantities alone. Taking the curl of (D) for a body at rest
gives ∇ × E = −∂B/∂t, and (B) gives ∇ · B = 0. With (C) and (G), these are the four equations taught today. The
change of representation is from twenty scalar equations in components and potentials, through quaternion forms in
the potentials, to four vector equations in the fields; the physical content of (A) to (H) is unchanged, except that
the potentials pass from primary quantities to auxiliary ones.

## Light as an electromagnetic wave

The 1862 paper derives the speed of transverse waves in the elastic medium as the ratio of the electrostatic to the
electromagnetic unit of charge. Weber and Kohlrausch's measurement gives V = 310,740,000,000 mm per second, and
Fizeau's speed of light in air "70,843 leagues per second (25 leagues to a degree)" gives 314,858,000,000 mm per
second. Maxwell wrote: "we can scarcely avoid the inference that light consists in the transverse undulations of
the same medium which is the cause of electric and magnetic phenomena" (Maxwell 1861–62, Part III, eqs. 136–137;
*Scientific Papers* vol. 1, pp. 499–500).

The 1865 paper sets three optical values beside the electrical ratio: Fizeau 314,858,000 m/s, Foucault "according to
the more accurate experiments" 298,000,000 m/s, and 308,000,000 m/s from the coefficient of aberration and the
received radius of the Earth's orbit (Maxwell 1865, §96; *Scientific Papers* vol. 1, pp. 579–580). The *Treatise*
table adds two more ratios of the units, Maxwell's own 288,000,000 m/s and Thomson's 282,000,000 m/s, and concludes
that neither quantity is "determined as yet with such a degree of accuracy as to enable us to assert that the one is
greater or less than the other" (Maxwell 1873, vol. 2, art. 787, pp. 387–388).

Set against today's exact c = 299,792,458 m/s, the values stand as follows. Weber and Kohlrausch's 3.107 × 10⁸ m/s
lies 3.6 % high, Fizeau's 3.149 × 10⁸ m/s 5.0 % high, Foucault's 2.98 × 10⁸ m/s 0.6 % low, Maxwell's
2.88 × 10⁸ m/s 3.9 % low and Thomson's 2.82 × 10⁸ m/s 5.9 % low. None of the sources states an uncertainty, so no
comparison in standard uncertainties can be made from them; the spread of the five, about ± 5 %, is the
uncertainty Maxwell's own sentence implies. Within that spread the electrical ratio and the optical speed agree, and
the agreement is the evidence the 1860s had.

The *Treatise* also derives a pressure of radiation equal to the energy per unit volume. In strong sunlight carrying
83.4 foot-pounds per second on a square foot, Maxwell finds a mean pressure of 0.0000000882 pound-weight per square
foot, about 4.2 × 10⁻⁶ Pa, and suggests that a thin metallic disk suspended in a vacuum might show it (Maxwell 1873,
vol. 2, art. 793, pp. 391–392).

## Hertz, 1888

At Karlsruhe Hertz excited a spark gap and detected, with a resonant loop, the interference between the wave in air
and a wave guided along a wire. The sign of the interference changed every 7.5 m; the wave in the wire covered
4.7 m in that interval, so the speeds stand as 75 to 47, and with the half wave-length 2.8 m in the wire traversed
in 1.4 × 10⁻⁸ s Hertz found "the absolute velocity of propagation in air is 320,000 km. per second". He gave the
range himself: "the actual value can scarcely be greater than half as much again, and can scarcely be less than
two-thirds of the value stated" (Hertz 1893, chapter VII, §4, p. 121; Hertz 1888). The range is 213,000 to
480,000 km/s, and c lies inside it. The paper's claim is of a finite speed of electromagnetic action of the order
of the speed of light; its precision rests on the speed in the wire, which Hertz names as the limit.

## The Maxwellians and the reception

Maxwell died in 1879. Hunt's study follows George Francis FitzGerald in Dublin, Oliver Lodge in Liverpool and
Heaviside, and their correspondence with Hertz, through the 1880s: they turned the *Treatise*'s theory, built on
potentials and a medium, into a theory of fields and energy flow, and it is in their form that the theory was
taught (Hunt 1991). In Germany Hermann von Helmholtz set the question of a test of the displacement current [unverified: no source on the Berlin prize question was opened]; Hertz's
1884 paper on the relations between Maxwell's equations and the rival electrodynamics prepared his experiments
(Hertz 1884). French physicists kept the action-at-a-distance theories longer, and Henri Poincaré's lectures of the
1890s presented Maxwell's theory with reservations about its mechanical basis [unverified: no source on the French
reception was opened]. The node's region field is Europe alone; the theory reached the rest of the world through
the textbooks of the 1890s, a transmission this survey has not traced.

## Historiography

Two debates organise the literature. The first is the role of the model: whether the vortices and idle wheels were a
heuristic Maxwell discarded or the source of the displacement current; Siegel argues the second (Siegel 1991,
"The origin of the electromagnetic theory of light", pp. 120–143). The second is the name: the four equations taught
as Maxwell's are Heaviside's and Hertz's reduction, and Hunt's account of the Maxwellians makes the case that the
theory as received is a collective work of the 1880s. The literature is written mostly from British and German
archives, and the reception elsewhere is thinly covered.

## In the engine and the book

Tiers 11a to 11d realise the node: 11a the static field and Gauss's law, 11b the magnetic field and Ampère's law,
11c induction, 11d the full equations with the displacement current and the electromagnetic wave. The simulations it
calls for are three: a charging condenser with the field around its gap, which needs the displacement term to close
Ampère's law; a plane wave whose speed the run reads from ε₀ and μ₀ alone, set beside the historical values above;
and Hertz's interference between a free wave and a wave on a wire, with the 7.5 m period recovered. The book's
Chapter 19 tells the field.

## Sources

### Primary sources (editions, translations, scans)

- J. C. Maxwell, "On Physical Lines of Force", *Philosophical Magazine*, 4th ser., 21 (1861): 161–175 and following
  parts to 23 (1862), <https://doi.org/10.1080/14786446108643033>
- J. C. Maxwell, "A Dynamical Theory of the Electromagnetic Field", *Philosophical Transactions of the Royal Society
  of London* 155 (1865): 459–512, <https://doi.org/10.1098/rstl.1865.0008>
- J. C. Maxwell, *The Scientific Papers of James Clerk Maxwell*, ed. W. D. Niven, vol. 1 (Cambridge: Cambridge
  University Press, 1890), pp. 468, 496, 499–500, 561–562, 579–580. Scan:
  <https://archive.org/details/scientificpapers01maxw>
- J. C. Maxwell, *A Treatise on Electricity and Magnetism*, vol. 2 (Oxford: Clarendon Press, 1873), arts. 619, 787,
  793. Scan: <https://archive.org/details/electricandmag02maxwrich>
- M. Faraday, "On the Physical Character of the Lines of Magnetic Force", *Philosophical Magazine*, 4th ser., 3
  (1852): 401–428, <https://doi.org/10.1080/14786445208647033>
- H. Hertz, "Ueber die Ausbreitungsgeschwindigkeit der electrodynamischen Wirkungen", *Annalen der Physik* 270
  (1888): 551–569, <https://doi.org/10.1002/andp.18882700708>
- H. Hertz, "Ueber die Beziehungen zwischen den Maxwell'schen electrodynamischen Grundgleichungen und den
  Grundgleichungen der gegnerischen Electrodynamik", *Annalen der Physik* 259 (1884): 84–103,
  <https://doi.org/10.1002/andp.18842590904>
- H. Hertz, *Electric Waves*, translated by D. E. Jones (London: Macmillan, 1893), chapter VII. Scan:
  <https://archive.org/details/electricwavesbe00hertgoog>

### Secondary scholarship

- B. J. Hunt, *The Maxwellians* (Ithaca: Cornell University Press, 1991), <https://doi.org/10.7591/9781501703270>
- D. M. Siegel, *Innovation in Maxwell's Electromagnetic Theory: Molecular Vortices, Displacement Current, and
  Light* (Cambridge: Cambridge University Press, 1991), <https://doi.org/10.1017/CBO9780511529290>
