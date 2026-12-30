# Induction

::: sim
Every number from a run in this chapter is worked out as the book is built by the functions of `tools/book_figures/ch18.py`, which load the presets of Tier 11b and step each with the Scene's own step, reading the rings' EMF, current and flux after every step.

{{session}}
>>> import math
>>> from book_figures import ch18
>>> from book_figures.ch0_marks import number
{{/session}}
:::

On 29 August 1831 Michael Faraday{{index:Faraday, Michael!iron ring}} wound two coils of copper wire on the two halves of a ring of soft iron, joined one coil to a battery and the other to a galvanometer, and watched the needle as he closed the battery's circuit. It swung, and came back to rest while the battery's current still flowed; when he broke the circuit it swung the other way. A steady current in one coil drove nothing in the other. A current that was starting or stopping drove a current for an instant. {{ref:ch:18}} ended with fields that are fixed by their sources where they are now and act on charges that move through them. Faraday's needle moved when nothing in its own circuit moved and no charge was carried anywhere near it. This chapter asks what drove that current. It takes Faraday's experiments in the order he reported them to the Royal Society on 24 November 1831, reads from them the rule he gave for the direction of the current, writes the rule as the law of the modern text and derives that law, where it can be derived, from the force on a moving charge of {{ref:ch:18}}; then it finds the sign of the law fixed by the conservation of energy, in the form Emil Lenz{{index:Lenz, Emil}} gave it in 1834. The order is historical, because the experiments came before any law and the law was read from them.

## Ten years of looking {#sec:looking}

Ørsted's{{index:Ørsted, Hans Christian}} needle of 1820, turned by a current ({{ref:sec:18/currents}}), had shown that a current makes a magnetic effect. The converse was looked for through the 1820s, and Faraday's paper reports his own attempts that failed. His first apparatus was a block of helices: about twenty-six feet of copper wire one twentieth of an inch thick wound as a helix round a block of wood, and more helices of similar wire wound over it, twelve in all of twenty-seven feet each on average, joined alternately into two helices of 155 feet each, closely interposed. He joined one to a galvanometer and the other to a battery of ten pairs of plates four inches square, and "yet not the slightest sensible reflection of the galvanometer-needle could be observed".[@faraday1832experimental, ¶¶ 6–7] A version with iron wire did no better.[@faraday1832experimental, ¶¶ 8–9]

He then wound 203 feet of copper wire round a large block of wood, with another 203 feet laid as a spiral between its turns, and joined the second coil to a battery of a hundred pairs of plates:

> When the contact was made, there was a sudden and very slight effect at the galvanometer, and there was also a similar slight effect when the contact with the battery was broken. But whilst the voltaic current was continuing to pass through the one helix, no galvanometrical appearances nor any effect like induction upon the other helix could be perceived, although the active power of the battery was proved to be great, by its heating the whole of its own helix, and by the brilliancy of the discharge when made through charcoal.[@faraday1832experimental, ¶ 10]

The deflection at make was always in one direction and the deflection at break in the other.[@faraday1832experimental, ¶ 11] Faraday drew the conclusion that the induced current "continued for an instant only", like the discharge of a Leyden jar, and tested it with a detector that responds to an instant's current: a small helix wound round a glass tube with a steel needle inside, which a short pulse magnetises. Contact made, the needle taken out before contact was broken: it was magnetised. Contact made with the needle out, the needle put in, contact broken: it was magnetised with the opposite poles.[@faraday1832experimental, ¶¶ 12–14] A slow galvanometer needle, which turns little under a pulse much shorter than its own period, had been hiding most of the effect.

## The ring {#sec:ring}

Iron gave the effect its size. Faraday's paragraph 27 describes the ring:

> A welded ring was made of soft round bar-iron, the metal being seven-eighths of an inch in thickness, and the ring six inches in external diameter. Three helices were put round one part of this ring, each containing about twenty-four feet of copper wire one twentieth of an inch thick; they were insulated from the iron and each other, and superposed in the manner before described (6.), occupying about nine inches in length upon the ring. They could be used separately or conjointly; the group may be distinguished by the letter A (Pl. I. fig. 1.). On the other part of the ring about sixty feet of similar copper wire in two pieces were applied in the same manner, forming a helix B, which had the same common direction with the helices of A, but being separated from it at each extremity by about half an inch of the uncovered iron.[@faraday1832experimental, ¶ 27]

{{ref:fig:ring}} draws it to scale from these figures. B went to a galvanometer three feet from the ring, and A to a battery of ten pairs of plates, a tenth of the battery that had given the "very slight effect" without iron. The galvanometer was "immediately affected, and to a degree far beyond" that effect, and "though the contact was continued, the effect was not permanent, for the needle soon came to rest in its natural position"; at the break "the needle was again powerfully deflected, but in the contrary direction".[@faraday1832experimental, ¶ 28] With the battery of a hundred pairs the needle spun round "four or five times" at make and at break.[@faraday1832experimental, ¶ 31] Paragraph 30 gives the pattern that every later experiment of the paper repeats:

> The deflection on making a battery contact always indicated an induced current in the opposite direction to that from the battery; but on breaking the contact the deflection indicated an induced current in the same direction as that of the battery. No making or breaking of the contact at B side, or in any part of the galvanometer circuit, produced any effect at the galvanometer. No continuance of the battery current caused any deflection of the galvanometer-needle.[@faraday1832experimental, ¶ 30]

::: figure ring
{{svg:ch18.faraday_ring_drawing}}
Faraday's ring of 29 August 1831, drawn to scale from paragraph 27 of his First Series: a ring of soft iron six inches across, of round bar seven-eighths of an inch thick; helix A, three helices of about 24 feet each over nine inches of the ring, to the battery; helix B, about 60 feet in two pieces, with half an inch of bare iron between it and A at each end, to a galvanometer three feet away. The number of turns drawn is schematic; Faraday gives lengths of wire, and no count of turns.
:::

Faraday printed no figure for the size of any deflection, so the record of the ring is a pattern of signs and of times: a pulse at make, one way; nothing while the current is steady; a pulse at break, the other way. He recorded one asymmetry: the pulse at make was always the stronger, so a needle left in the indicating helix through many makes and breaks came out magnetised as if by the makes alone, and he put it down to the battery, which gives more current at first contact than later.[@faraday1832experimental, ¶ 16]

The pattern follows from a single relation between the two circuits, and the relation fixes the charge each pulse carries. Let the battery's coil carry the current $I_1$ and the galvanometer's coil the current $I_2$, with resistance $R_2$ and self-inductance $L_2$, and let the flux through the second coil due to the first be M $I_1$, with M the {{define:mutual inductance}} of the pair, a constant of their shapes and places. If the EMF round the second circuit is minus the rate of change of the flux through it (the law of {{ref:sec:law}}), then

L_2 dI_2/dt + R_2 I_2 = −M dI_1/dt.  {#eq:secondary}

Integrate over a time that begins and ends with $I_2$ = 0, before and after one pulse. The term in $L_2$ integrates to $L_2$ times the change of $I_2$, which is zero, and

R_2 Q = −M ΔI_1,  {#eq:pulse-charge}

with Q the charge carried round the second circuit and $ΔI_1$ the change of the battery's current across the pulse. At make $ΔI_1$ is the steady current and Q = −M $I_1$/$R_2$, against the battery's direction; at break $ΔI_1$ = −$I_1$ and Q = +M $I_1$/$R_2$, with it. The two pulses carry equal charges of opposite sign whatever the shape of the rise and fall of $I_1$, and nothing flows while $I_1$ is steady. A galvanometer whose needle swings slowly compared with the pulse receives an impulse proportional to Q, so its first swing measures Q; Faraday's stronger swing at make, set beside {{ref:eq:pulse-charge}}, says that his battery's current at make was larger than the current it had fallen to by the break, as he supposed.

::: figure faraday
{{svg:ch18.faraday_figure}}
Above: the current in the battery's coil of [Faraday's ring, 1831: a pulse at make and at break](preset:FARADAYS_RING_1831), switched on at 0 and off at 2 ms. Below: the current in the other coil, closed on itself as the galvanometer's circuit: a pulse against the battery's current at make, a pulse with it at break, and nothing between.
:::

::: sim
[Faraday's ring, 1831: a pulse at make and at break](preset:FARADAYS_RING_1831) models the ring as two coaxial copper rings of Faraday's radius, 3 in, one on a battery of 1 mV made at 0 and broken at 2 ms, the other closed on itself, {{eval:number(100 * 0.05, 2)}} cm apart with no iron (A11.30), the battery's EMF chosen since Faraday prints none. The run reads the first coil's steady current as {{eval:number(ch18.faraday_battery_steady(), 4)}} A. The second coil's current peaks at {{eval:number(1e3 * ch18.faraday_pulses()[0], 4)}} mA after make and {{eval:number(1e3 * ch18.faraday_pulses()[1], 4)}} mA after break, and in the last 0.1 ms before the break it is at most {{eval:number(1e6 * ch18.faraday_pulses()[2], 2)}} μA. The two pulses carry {{eval:number(1e6 * ch18.faraday_charge()[0], 4)}} μC and {{eval:number(1e6 * ch18.faraday_charge()[1], 4)}} μC, summed over the run's steps of 2 μs by the trapezium rule. With the second coil's resistance, {{eval:number(1e3 * ch18.faraday_mutual()[2], 4)}} mΩ, {{ref:eq:pulse-charge}} gives M = $R_2$ |Q|/$I_1$ = {{eval:number(1e9 * ch18.faraday_mutual()[0], 4)}} nH from the run, against {{eval:number(1e9 * ch18.faraday_mutual()[1], 4)}} nH from the engine's mutual inductance of two coaxial rings; the two differ by {{eval:number(abs(ch18.faraday_mutual()[0] / ch18.faraday_mutual()[1] - 1), 1)}} of themselves, the share of the make pulse's tail still flowing at the break. Without iron the coupling is small and the pulse feeble, as Faraday found with his helices on wood.
:::

## Magnets and moving wires {#sec:magnets}

The second section of Faraday's paper replaces the battery by magnets. He wound eight helices, 220 feet of wire in all, on a pasteboard tube, put a soft iron cylinder in it, and made the cylinder a magnet by touching its ends to the poles of two bar magnets set like a horseshoe: the galvanometer swung at the contact, settled, and swung back at the parting.[@faraday1832experimental, ¶¶ 34–37] Then he took the iron away, so that nothing was being magnetised:

> The soft iron cylinder (34.) was removed, and a cylindrical magnet, three quarters of an inch in diameter and eight inches and a half in length, used instead. One end of this magnet was introduced into the axis of the helix (fig. 4.), and then, the galvanometer-needle being stationary, the magnet was suddenly thrust in; immediately the needle was deflected in the same direction as if the magnet had been formed by either of the two preceding processes (34. 36.). Being left in, the needle resumed its first position, and then the magnet being withdrawn the needle was deflected in the opposite direction.[@faraday1832experimental, ¶ 39]

A magnet pushed right through the helix in one motion sent the needle one way, stopped it, and sent it the other way.[@faraday1832experimental, ¶ 40] Motion alone made the current, and the same was true of a wire carrying a current: two wires bent into the shape of a W on two boards, one on the battery and one on the galvanometer, gave a current "in the contrary direction to the inducing current" as they approached, one "in the same direction" as they receded, and none when they stood still.[@faraday1832experimental, ¶¶ 18–19]

## The cutting of magnetic curves {#sec:law}

By the end of the paper Faraday had made currents with batteries switched, magnets thrust, and wires moved past poles, and he stated one rule for the direction of all of them. He spoke of {{define:magnetic curves}}, which he defined in a footnote as "the lines of magnetic forces, however modified by the juxtaposition of poles, which would be depicted by iron filings; or those to which a very small magnetic needle would form a tangent", the field lines of {{ref:sec:18/currents}}.[@faraday1832experimental, ¶ 114] The rule is a rule of cutting. A wire moved past a pole so as to cut the curves in one sense carries a current one way along itself, and moved to cut them in the other sense carries it the other way, whatever the path of the motion; paragraph 116 puts it as a silver knife laid across a bar magnet and moved edge foremost, which carries a current from one end of its blade to the other "in whatever direction or position this knife be moved", provided the curves from the marked pole abut on the notched face.[@faraday1832experimental, ¶¶ 114–116] In 1831 Faraday gave the direction of the induced current and no measure of its amount.

The modern statement counts the curves. Take a closed circuit C bounding a surface S, and define the {{define:magnetic flux}} through it,

Φ = ∫_S B · dA,  {#eq:flux}

measured in webers, tesla square metres. Since div B = 0 ({{ref:ch:18}}), the flux is the same through every surface bounded by the same C. The EMF round C, the work done on a unit charge carried once round it, is

ℰ = −dΦ/dt,  {#eq:faraday-law}

{{define:Faraday's law}}, with the sense of going round C tied to the side of S counted positive by the right-hand rule. A wire that cuts curves changes the number that pass through the circuit it is part of, and the rate at which it cuts them is the rate at which Φ changes; Faraday's rule of cutting, read with the count in it, is the equation. Two kinds of change are covered by it: the circuit moves through a field that stays still, or the field changes through a circuit that stays still. The first can be derived from the force on a moving charge.

Let the circuit move, each element dl of C with the velocity v, through a field B that does not change in time. A charge q carried with the wire feels q v × B ({{ref:eq:18/lorentz}}), so the EMF round C is

ℰ = ∮_C (v × B) · dl.  {#eq:motional}

In a time dt the element dl sweeps a small parallelogram with sides v dt and dl, of vector area (v dt) × dl, and C sweeps a ribbon of such parallelograms joining the old surface S to the new one S′. The surfaces S′, the ribbon and S taken with its normal turned round close a volume; the flux of B out of a closed surface is zero, since div B = 0; so the flux through S′ exceeds that through S by the flux through the ribbon taken with the orientation of S′, and

dΦ = ∮_C B · ((v dt) × dl) = −dt ∮_C (v × B) · dl,  {#eq:ribbon}

using B · (a × b) = −(a × B) · b for the vector triple product. Dividing by dt and comparing with {{ref:eq:motional}}, ℰ = −dΦ/dt. For a circuit moving through a static field, Faraday's law is the Lorentz force of {{ref:ch:18}} summed round the circuit.

The second kind of change is the ring at rest with a magnet thrust toward it, Faraday's paragraph 39. No charge in the ring moves, v × B is zero on every one, and still the galvanometer swings, by the same amount as when the ring is moved toward the magnet at the same relative speed. The force on the ring's charges must be an electric field E, with ∮ E · dl = −dΦ/dt round the ring, though no charge anywhere is its source. That field, which the changing magnetic field makes, is taken up after the sign of the law.

::: figure through
{{svg:ch18.through_figure}}
A magnet of 1 A m² carried at 1 m/s along the axis of a copper ring 5 cm in radius, from 15 cm on one side to 15 cm on the other, in [A magnet through a ring: the EMF is −dΦ/dt](preset:MAGNET_THROUGH_A_RING). Above: the flux through the ring from the run, over the closed form of equation {{num:eq:dipole-flux}} drawn wide and pale. Below: the EMF and the ring's current, one way as the magnet comes and the other way as it goes, both zero as it passes the ring's plane, where the flux is largest.
:::

For a point magnet of moment m on the axis of a ring of radius a, at the distance x from its plane, the field's flux through the ring is

Φ(x) = μ₀ m a² / (2 (a² + x²)^{3/2}),  {#eq:dipole-flux}

and carried at the speed v the flux changes at v dΦ/dx, so ℰ = −v dΦ/dx up to the sign of v. Its size is largest where |dΦ/dx| = 3 μ₀ m a² x / (2 (a² + x²)⁵ᐟ²) is largest: setting the derivative of x (a² + x²)⁻⁵ᐟ² to zero gives (a² + x²) − 5x² = 0, x = a/2.

::: sim
In [A magnet through a ring: the EMF is −dΦ/dt](preset:MAGNET_THROUGH_A_RING) the flux at the moment the magnet crosses the ring's plane is {{eval:number(1e6 * ch18.through_at(0.15)[2], 6)}} μWb, against μ₀ m/(2a) = {{eval:number(1e6 * ch18.flux_closed(0.0), 6)}} μWb from {{ref:eq:dipole-flux}}. The largest EMF on the approach is {{eval:number(1e6 * ch18.through_peak()[0], 6)}} μV, at t = {{eval:number(ch18.through_peak()[1], 4)}} s, when the magnet is a/2 = 2.5 cm from the ring, against the closed form's {{eval:number(1e6 * ch18.emf_peak_closed(), 6)}} μV. The ring's current lags its EMF by the time constant L/R of the ring, 0.155 ms (A11.22), and at the peak it is {{eval:number(1e3 * ch18.through_peak()[2], 5)}} mA. At t = 0.175 s, the magnet 2.5 cm beyond the ring, the EMF is {{eval:number(1e6 * ch18.through_at(0.175)[0], 6)}} μV and the current {{eval:number(1e3 * ch18.through_at(0.175)[1], 5)}} mA, the same sizes with the other sign. The Scene computes the flux at both ends of each step of 20 μs and the EMF from their difference (A11.20).
:::

## Lenz's rule {#sec:lenz}

Faraday's paragraph 30 already holds the sign: the current induced at make runs against the battery's current, and the current at break runs with it. In both cases the induced current makes a flux through its own coil that opposes the change of the flux that drives it: at make it opposes the rise, at break it props up the fall. Emil Lenz, professor of physics at St Petersburg, read Faraday's paper and found its two rules, one for a wire moved near a current and one for a wire moved past a magnet, too many for one phenomenon and too hard to apply, singling out the knife of paragraph 116. He replaced them in 1834 by one rule that refers induction to the forces between currents, which Ampère had already measured. In W. F. Magie's translation:

> If a metallic conductor moves in the neighborhood of a galvanic current or of a magnet, a galvanic current will be produced in it which will have such a direction that it would have occasioned in the wire, if it were at rest, a motion which is exactly opposite to that here given to the wire, provided that the wire when at rest is movable only in the direction of the motion and in the opposite direction.[@lenz1834bestimmung; @magie1963source, 512–513]

Lenz's statement concerns a conductor in motion and the push on it. Its modern form covers every change of flux: the induced current flows in the sense whose own flux opposes the change of flux that drives it. In Faraday's law it is the minus sign of {{ref:eq:faraday-law}}.

The sign is fixed by the conservation of energy. Write the ring's current I, its resistance R and its self-inductance L, so that its own flux is L I, and let an outside source change the flux Φ_ext through it. With the EMF −dΦ/dt the ring obeys

L dI/dt + R I = −dΦ_ext/dt.  {#eq:ring}

With Φ_ext held still the right side is zero and I decays as $e^{−Rt/L}$: the current dies, its field energy ½ L I² turned into heat at the rate R I². Now reverse the sign of the law, ℰ = +dΦ/dt, in a world otherwise the same. The ring obeys R I = d(Φ_ext + L I)/dt, that is

L dI/dt − R I = −dΦ_ext/dt,  {#eq:ring-reversed}

and with Φ_ext held still I grows as $e^{Rt/L}$, from any start, however small. Its heat R I² and its field energy ½ L I² both grow without bound, and nothing supplies them. In the motional case the reversed current pulls the magnet in as it comes and pushes it on as it goes, speeding it, so kinetic energy is created as well. The minus sign is the only one of the two that is consistent with a ledger in which heat and field energy are paid for by the work of whatever moves the magnet.

::: sim
[A world with Lenz's law reversed: the current runs away](preset:LENZ_REVERSED) is the magnet and ring of the last run with the sign of Faraday's law turned over (A11.21). The ring's current is {{eval:number(ch18.lenz_reversed()[0][0], 4)}} A at 1 ms, {{eval:number(ch18.lenz_reversed()[0][1], 4)}} A at 2 ms and {{eval:number(ch18.lenz_reversed()[0][2], 4)}} A at 3 ms; the growth time read from the last two, 1 ms/ln(I₃/I₂), is {{eval:number(1e3 * ch18.lenz_reversed()[1], 4)}} ms, the ring's L/R of {{ref:eq:ring-reversed}}. At 3 ms the ledger holds a heat of {{eval:number(ch18.lenz_reversed()[2]["heat"].value, 3)}} J and a gain of field energy of {{eval:number(ch18.lenz_reversed()[2]["field gain"].value, 3)}} J, against {{eval:number(ch18.lenz_reversed()[2]["work by pushes"].value, 3)}} J of work by the pushes on the magnet's carrier: the account does not balance, and the Scene reports it unbalanced. In [the same magnet and ring with the law's own sign](preset:MAGNET_THROUGH_A_RING) the pushes take {{eval:number(-ch18.through_ledger()[1].value, 3)}} J from the carrier over the passage and the ring's heat is {{eval:number(ch18.through_ledger()[0].value, 3)}} J, its range wider than the work, so that run keeps the ledger to its range and tests it no more finely.
:::

## The field a changing field makes {#sec:field-made}

Hold the ring still and move the magnet. The charges of the ring are at rest, so the only force that can drive them round is q E, and the EMF round the ring is the circulation ∮ E · dl. Faraday's law, which paragraph 39 found to hold here as it holds for a moving ring, says that this circulation is −dΦ/dt. With the ring fixed, the time derivative passes inside the integral over a surface S that the ring bounds:

∮_C E · dl = −∫_S ∂B/∂t · dA.  {#eq:faraday-integral}

Stokes's theorem turns the left side into ∫_S (curl E) · dA. The two integrals agree for every surface S bounded by every circuit C, and a continuous function whose integral over every small patch vanishes is zero, so at each point

curl E = −∂B/∂t,  {#eq:faraday-curl}

Faraday's law in the form Maxwell{{index:Maxwell, James Clerk}} gave it, a statement about the field at each point and each instant with no wire in it. The ring only detects the field: it is there whether a conductor is present or not. Its curl is not zero, so it has no potential, since a field has one only where its curl is zero: the work done on a charge carried round a closed path is −dΦ/dt through that path, and a charge can gain energy round and round, which no static field allows. Its source is the changing magnetic field and no charge.

The simplest field of this kind is that of a long solenoid whose uniform field B inside, along its axis, changes at the rate Ḃ. By the symmetry about the axis the electric field circles it with a size E(r) at the distance r, and {{ref:eq:faraday-integral}} round a circle of radius r gives 2πr E = −πr² Ḃ inside the solenoid's radius R, and 2πr E = −πR² Ḃ outside it:

E(r) = −r Ḃ/2  (r < R),   E(r) = −R² Ḃ/(2r)  (r > R).  {#eq:solenoid-field}

Outside the solenoid B is zero, and E is not: the electric field at a point is fixed by how B changes elsewhere.

The two cases of {{ref:sec:law}} now have two explanations of one current. A ring moved toward a magnet at rest has its current from the force q v × B on charges carried through a static field; a magnet moved toward a ring at rest drives the ring's current by the electric field of {{ref:eq:faraday-curl}}. The current is the same when only the relative motion is the same. Einstein{{index:Einstein, Albert}} opened his paper of 1905 on the electrodynamics of moving bodies with this case, as an asymmetry in the theory that the phenomena do not show.[@einstein1905elektrodynamik, 891] For a magnet carried at a constant velocity v, the electric field in the frame where the ring rests is E = −v × B to first order in v/c, so the push q E on a charge at rest equals the push q (−v) × B that the same charge would feel if it moved at −v past the magnet at rest. The two explanations are one, seen from two frames; {{ref:ch:24}} takes up what this requires of space and time.

::: sim
`CarriedMagnet.electric_at` in `physics/electromagnetism/induction/induced_field.py` returns the field of a magnet carried at v as (v · ∇)A − ∇(v · A) = −v × B, with A the magnet's vector potential and the gradient taken by `calculus.gradient` (A11.25). The circulation round a ring is the same whether the term −∇(v · A) is kept or dropped, since the circulation of a gradient is zero, but the field at a place is not. The engine first omitted the term, and the re-opening of Tier 11b recorded in `docs/notes/tier_notes/tier11b.md` added it: at (0, 3, 2) cm from a magnet of 1 A m² along z, carried at 1 m/s along x, the field is (0, −1.64 × 10⁻⁴, −2.95 × 10⁻³) V/m. A solenoid ramped with `scene.ramp_solenoid` gives the field of {{ref:eq:solenoid-field}}.
:::

## Eddy currents and the copper pipe {#sec:pipe}

A conductor need not be a wire for a changing flux to drive currents in it. In a sheet or a block the currents close on themselves inside the metal, in loops round the changing flux, and they are named {{define:eddy currents}}. By Lenz's rule they oppose the motion that drives them, and their heat is paid for by that motion.

A magnet dropped down a vertical copper pipe shows the brake at its plainest. Yan Levin, Fernando Lang da Silveira and Felipe Rizzato timed one of three neodymium magnets, each 6 g, 6.35 mm in radius and 6.35 mm high, falling through a copper pipe 1.7 m long, of inner radius 7.85 mm and wall 1.9 mm, of resistivity 1.75 × 10⁻⁸ Ω m; it took {{eval:number(ch18.levin_times()[0], 3)}} s to pass through, against about 0.6 s for a free fall of 1.7 m. Two magnets stuck together took {{eval:number(ch18.levin_times()[1], 3)}} s, and three {{eval:number(ch18.levin_times()[2], 3)}} s, the times read from a stop watch. With a Phywe teslameter, its probe pressed against the centre of a flat face, they measured the field there: {{eval:number(1e3 * ch18.levin_fields()[0], 3)}} mT for one magnet, {{eval:number(1e3 * ch18.levin_fields()[1], 3)}} mT for two and {{eval:number(1e3 * ch18.levin_fields()[2], 3)}} mT for three.[@levin2006electromagnetic] The paper gives no uncertainty for any of these figures; each is printed to its last digit, 0.1 s for the times, 1 mT for the fields and 1 g for the mass.

The force follows from the ring of {{ref:eq:dipole-flux}}, applied to the wall cut into rings. Treat the magnet as a point dipole of moment p on the pipe's axis, falling at the speed v, and take a ring of the wall of radius a, height dz and thickness w, at the height z from the magnet. Its EMF is v dΦ/dz, its resistance 2πa/(σ w dz) with σ the conductivity, and in the resistive limit, where the ring's own inductance is negligible beside its resistance, it turns into heat the power ℰ²/R = v² (dΦ/dz)² σ w dz/(2πa). From {{ref:eq:dipole-flux}} with m = p,

(dΦ/dz)² = 9 μ₀² p² a⁴ z² / (4 (a² + z²)⁵).

The integral over the whole pipe, with z = a tan θ, is ∫ z²/(a² + z²)⁵ dz = a⁻⁷ ∫ sin² θ cos⁶ θ dθ from −π/2 to π/2, which Wallis's formula gives as 2 · (1 · 5 · 3 · 1)/(8 · 6 · 4 · 2) · π/2 = 5π/128, so the whole wall dissipates the power k v² with

k = (σ w/(2πa)) (9 μ₀² p² a⁴/4) (5π/(128 a⁷)) = 45 μ₀² p² σ w/(1024 a⁴).  {#eq:pipe-drag}

The power dissipated is the work done against the brake, F v = k v², so the brake is a drag F = −k v, proportional to the speed. A wall of finite thickness from the radius a₁ to a₂ is a stack of such thin walls, and w/a⁴ becomes ∫ da/a⁴ = (a₁⁻³ − a₂⁻³)/3. The magnet of mass M then falls by M dv/dt = M g − k v: it approaches the {{define:terminal speed}} v_t = M g/k with the time constant M/k, and passes the pipe in the time L/v_t, nearly all of it at v_t.

The resistive limit asks the field of the eddy currents to be small beside the magnet's own, which is the condition that the magnetic Reynolds number μ₀ σ w v be small. For Levin's pipe at the terminal speed of the run below it is {{eval:number(1.25663706127e-6 * ch18.pipe_constants()["sigma"] * (ch18.pipe_constants()["outer"] - ch18.pipe_constants()["inner"]) * ch18.pipe_run()[1], 2)}}.

::: sim
The moment comes from the measured field. Take the magnet as uniformly magnetized along its axis, with the magnetization M; inside there are no poles, and its two faces carry the pole densities +M and −M, two discs of radius r a height d apart. On the axis, at the centre of one face, the near disc gives the field μ₀M/2 and the far one −(μ₀M/2)(1 − d/√(d² + r²)), so the face field is B = (μ₀M/2) d/√(d² + r²), Levin's eq. (11). The moment is M times the volume πr²d:

p = 2π B r² √(d² + r²)/μ₀.  {#eq:levin-moment}

With d = r = 6.35 mm and B = {{eval:number(1e3 * ch18.levin_fields()[0], 3)}} mT it is {{eval:number(ch18.pipe_constants()["moment"], 4)}} A m², and μ₀M = 2B√(d² + r²)/d = {{eval:number(2 * ch18.levin_fields()[0] * math.sqrt(2), 3)}} T. [A magnet in a copper pipe falls slowly](preset:COPPER_PIPE_BRAKE) takes this moment. The wall of {{ref:eq:pipe-drag}}, integrated from 7.85 mm to 9.75 mm, gives k = {{eval:number(ch18.pipe_k(1), 4)}} kg/s, a brake time M/k of {{eval:number(1e3 * ch18.pipe_constants()["mass"] / ch18.pipe_k(1), 3)}} ms, and, with g near 9.8 m/s², a terminal speed near {{eval:number(ch18.pipe_constants()["mass"] * 9.8 / ch18.pipe_k(1), 3)}} m/s. The run drops the magnet from rest at the top in the Earth's own pull at its surface (`scene.set_planet("earth")`) and stops when it leaves the bottom: at {{eval:number(ch18.pipe_run()[0], 4)}} s, moving at {{eval:number(ch18.pipe_run()[1], 4)}} m/s, against Levin's {{eval:number(ch18.levin_times()[0], 3)}} s. The time is proportional to k and so to B²; a face field of {{eval:number(1e3 * ch18.levin_fields()[0] * math.sqrt(ch18.levin_times()[0] / ch18.pipe_run()[0]), 3)}} mT would bring it to Levin's. The time is also inversely proportional to the mass, printed as 6 g: half a gram either way moves it by a twelfth. The paper gives no σ for any of its figures, so the comparison gives no verdict (A0.40).
:::

The stacks test the model where the moment is known in proportion. Under a uniform magnetization a stack of n magnets keeps the pole strength q_m = πr²M of one and has n times its height, so n times the moment and n times the mass; by {{ref:eq:pipe-drag}} that is n² times the drag and a terminal speed n times smaller, and times of passage in the ratio 1 : 2 : 3. Levin's fields test the uniform magnetization: {{ref:eq:levin-moment}} with d replaced by the stack's height h = nd, divided by h, gives the pole strengths {{eval:number(ch18.levin_poles()[0], 4)}}, {{eval:number(ch18.levin_poles()[1], 4)}} and {{eval:number(ch18.levin_poles()[2], 4)}} A m for n = 1, 2 and 3, the same to within three per cent, which the paper calls invariant up to experimental error. Levin's three times change by less than a fifth with n, and not in one direction.

::: sim
[One, two and three magnets in the pipe](preset:COPPER_PIPE_STACKS) drops the three stacks side by side, each in its own pipe and each a point dipole of the moment its own measured field gives, and reads their speeds at 3 s: {{eval:number(ch18.stacks_run()[0][0], 5)}}, {{eval:number(ch18.stacks_run()[1][0], 5)}} and {{eval:number(ch18.stacks_run()[2][0], 5)}} m/s, so times of passage of {{eval:number(ch18.stacks_run()[0][1], 4)}}, {{eval:number(ch18.stacks_run()[1][1], 4)}} and {{eval:number(ch18.stacks_run()[2][1], 4)}} s, against Levin's {{eval:number(ch18.levin_times()[0], 3)}}, {{eval:number(ch18.levin_times()[1], 3)}} and {{eval:number(ch18.levin_times()[2], 3)}} s. The model's time nearly triples; the measured time rises and falls again.
:::

The failure is the point dipole's. One magnet is 6.35 mm high in a pipe of inner radius 7.85 mm, and a stack of three is 19 mm high, more than twice that radius. The field at the wall of so long a magnet is that of two poles far apart, and the flux through each ring of the wall changes in two separated bursts as the stack passes, each with its own pole's share of the moment. The drag of {{ref:eq:pipe-drag}} rests on the flux of a single point, and for a stack longer than the pipe is wide its prediction is out of its range.

Levin, da Silveira and Rizzato's paper is built on this failure. Its introduction states that the time of passage "varies non-monotonically with the number of magnets in the chain", contrary to the point dipole, and its model keeps the two poles apart. It keeps the uniform magnetization and replaces each charged face by a point pole of the same strength ±q_m on the axis, the two a height h apart. A point pole q_m sends its flux μ₀q_m out evenly over the full solid angle 4π; a ring of radius a at the distance z along the axis subtends the cap 2π(1 − z/√(z² + a²)), so the ring takes the share (μ₀q_m/2)(1 − z/√(z² + a²)). With z measured from the nearer pole, the pair gives

Φ(z) = (μ₀q_m/2) [(z + h)/√((z + h)² + a²) − z/√(z² + a²)],  {#eq:levin-flux}

the paper's eq. (2). Since d/dz [z/√(z² + a²)] = a²/(z² + a²)^{3/2}, the EMF of a ring passed at the speed v is (μ₀q_m a² v/2) [(z² + a²)^{−3/2} − ((z + h)² + a²)^{−3/2}]. Its heat in a ring of the wall of height dz and resistance 2πa/(σ w dz), summed over the whole axis with z = a y, is k v² with

k = μ₀² q_m² σ w f(h/a)/(8π a²),  f(x) = ∫ [(y² + 1)^{−3/2} − ((y + x)² + 1)^{−3/2}]² dy,  {#eq:levin-f}

the integral over all y; these are the paper's eqs. (5) to (7). For a short magnet the bracket is −x times the slope of (y² + 1)^{−3/2}, that is 3 x y (y² + 1)^{−5/2}, so f(x) ≈ 9x² ∫ y²(y² + 1)^{−5} dy = 9x² · 5π/128 = (45π/128)x², the paper's eq. (9), from the same Wallis integral as before. With q_m h = p, k becomes 45 μ₀² p² σ w/(1024 a⁴), which is {{ref:eq:pipe-drag}} for a thin wall: the point dipole is the two-pole model's limit for a magnet short beside the pipe's radius.

With q_m = p/h from {{ref:eq:levin-moment}} at the height h, the terminal speed M g/k of a stack of mass M is

v = 2 M g ρ a² h²/(π B² r⁴ w (h² + r²) f(h/a)),  {#eq:levin-speed}

the paper's eq. (13), with ρ = 1/σ the resistivity and B the stack's own measured field. The paper's Table I sets it beside the measurements:

| n | B (mT) | v measured (10⁻² m/s) | v of the model (10⁻² m/s) |
|---|---|---|---|
| 1 | 393 | 7.4 | 7.3 |
| 2 | 501 | 6.4 | 5.8 |
| 3 | 516 | 7.2 | 6.9 |

The model's speeds put the times of passage L/v at {{eval:number(ch18.pipe_constants()["length"] / ch18.levin_speeds()[1][0], 3)}}, {{eval:number(ch18.pipe_constants()["length"] / ch18.levin_speeds()[1][1], 3)}} and {{eval:number(ch18.pipe_constants()["length"] / ch18.levin_speeds()[1][2], 3)}} s, against the measured {{eval:number(ch18.levin_times()[0], 3)}}, {{eval:number(ch18.levin_times()[1], 3)}} and {{eval:number(ch18.levin_times()[2], 3)}} s. The function f lies far below its parabola at these lengths: {{eval:number(ch18.levin_f(6.35 / 7.85), 3)}}, {{eval:number(ch18.levin_f(12.7 / 7.85), 3)}} and {{eval:number(ch18.levin_f(19.05 / 7.85), 3)}} for n = 1, 2 and 3, against (45π/128)x² = {{eval:number(45 * math.pi / 128 * (6.35 / 7.85) ** 2, 3)}}, {{eval:number(45 * math.pi / 128 * (12.7 / 7.85) ** 2, 3)}} and {{eval:number(45 * math.pi / 128 * (19.05 / 7.85) ** 2, 3)}}. A longer stack carries more moment, but its two poles pass each ring of the wall apart, and f grows ever more slowly than h². The stack of two falls slowest, as measured. The model gives the order of the three times, which the point dipole cannot.

::: sim
{{ref:eq:levin-f}} evaluated by Simpson's rule after y = tan θ, with the record's figures and g = 9.8 m/s², gives the speeds {{eval:number(ch18.levin_model(1)[0], 3)}}, {{eval:number(ch18.levin_model(2)[0], 3)}} and {{eval:number(ch18.levin_model(3)[0], 3)}} m/s, and the times {{eval:number(ch18.levin_model(1)[1], 3)}}, {{eval:number(ch18.levin_model(2)[1], 3)}} and {{eval:number(ch18.levin_model(3)[1], 3)}} s, which round to the paper's Table I. At x = 0.01 the same sum gives f/x² = {{eval:number(ch18.levin_f(0.01) / 1e-4, 5)}}, against 45π/128 = {{eval:number(45 * math.pi / 128, 5)}}.

The model takes the wall as a thin sheet at the inner radius, with w/a = {{eval:number(1.9 / 7.85, 2)}}. The point dipole shows the size of that approximation: with the wall thin at a, {{ref:eq:pipe-drag}} gives one magnet {{eval:number(ch18.dipole_thin_time(), 3)}} s, against {{eval:number(ch18.pipe_run()[0], 4)}} s for the wall cut into thin shells from 7.85 to 9.75 mm. Cut the same way in the two-pole model, w f(h/a)/a² becomes the integral of f(h/a)/a² da across the wall, and the times fall to {{eval:number(ch18.levin_model(1, True)[1], 3)}}, {{eval:number(ch18.levin_model(2, True)[1], 3)}} and {{eval:number(ch18.levin_model(3, True)[1], 3)}} s. The order of the three, two magnets slowest, holds with either wall; the agreement in scale rests on the thin wall, and on point poles standing for discs of radius 6.35 mm a millimetre and a half from the wall. With no σ given for the times, the fields or the mass, the comparison is undecided (A0.40).
:::

## The bar on rails {#sec:bar}

The motional EMF of {{ref:eq:motional}} in its simplest circuit: a bar of mass m and length l slides without friction along two rails joined at one end, the whole in a uniform field B at right angles to the plane of the rails, the circuit's resistance R. With the bar moving at v the area of the circuit grows at the rate l v, so the flux changes at B l v and the EMF is B l v; the current is I = B l v/R, and the field pushes on it with the force B l I along the rails, against the motion by Lenz's rule. So

m dv/dt = −(B l)² v/R,  v(t) = v₀ e^{−t/τ},  τ = m R/(B l)².  {#eq:bar}

The heat is ∫ I² R dt = ((B l)²/R) ∫ v² dt = ((B l)²/R) v₀² (τ/2) (1 − $e^{−2t/τ}$) = ½ m v₀² (1 − $e^{−2t/τ}$), which is the kinetic energy lost by the time t. The bar comes to rest after travelling v₀ τ in all.

::: sim
[A bar on rails slows as its current heats the circuit](preset:BAR_ON_RAILS) starts a bar of 0.1 kg at 2 m/s on rails 20 cm apart in 0.5 T, the circuit of 0.01 Ω, so τ = {{eval:number(ch18.bar_run()["tau"], 3)}} s. At {{eval:number(ch18.bar_run()["t"], 2)}} s the run gives the speed {{eval:number(ch18.bar_run()["v"], 8)}} m/s, against v₀ $e^{−2}$ = {{eval:number(ch18.bar_run()["closed"], 8)}} m/s from {{ref:eq:bar}}. The heat the ledger records is {{eval:number(ch18.bar_run()["heat"].value, 6)}} J, and the kinetic energy lost {{eval:number(ch18.bar_run()["lost"], 6)}} J; they differ by {{eval:number(abs(ch18.bar_run()["heat"].value / ch18.bar_run()["lost"] - 1), 2)}} of themselves, near the share dt/(2τ) = 5 × 10⁻⁴ that a step of 0.1 ms leaves in a heat summed from the current at the start of each step, an estimate of the step's error, labelled as such, with no proven bound.
:::

## What induction establishes {#sec:induction-conclusion}

A current flows round a circuit while the magnetic flux through it changes, with the EMF −dΦ/dt. When the circuit moves through a static field the law is the force q v × B summed round it; when the field changes through a circuit at rest, the law says that a changing magnetic field is accompanied by an electric field whose curl is −∂B/∂t, a field with no charge for its source and no potential. The sign is fixed by the conservation of energy: the induced current opposes its cause, and the heat it makes is paid for by the work done against it, in Faraday's ring, in the magnet passing a ring, in the eddy currents of a copper pipe and in the bar on rails. A point dipole in a pipe explains the slow fall of one magnet and fails for a stack longer than the pipe is wide; two poles a stack's height apart give back the measured order of the three stacks.

Every field of the chapter is still set at once through all of space as its sources change, the field of a magnet where the magnet is now and the electric field of a changing B wherever B changes now (A11.26). The laws in field form now stand as four: div E = ρ/ε₀ and div B = 0 from {{ref:ch:18}}, curl E = −∂B/∂t from this chapter, and Ampère's curl B = μ₀ J for steady currents. The fourth cannot hold while a capacitor charges: the divergence of a curl is zero, so it requires div J = 0, while charge piling up on the capacitor's plates makes div J = −∂ρ/∂t, which is not zero. Repairing it, as Maxwell did, gives the field a life apart from its sources and a speed of its own, the subject of {{ref:ch:20}}.

## Problems

::: problem solenoid-field derivation
Derive equation {{num:eq:solenoid-field}} from equation {{num:eq:faraday-integral}} for a long solenoid of radius R whose field changes at the rate Ḃ, and find the EMF round a loop of radius 2R coaxial with it. Does the EMF depend on the loop's shape?
::: shows
2πr E = −πr² Ḃ inside and −πR² Ḃ outside; the EMF round the loop of radius 2R is −πR² Ḃ, the flux being confined to the solenoid; any loop that encircles the solenoid once has the same EMF, since only the flux through it counts.
:::

::: problem pipe-drag derivation
Carry out the integral that gives equation {{num:eq:pipe-drag}}: show that ∫ z²/(a² + z²)⁵ dz over the whole axis is 5π/(128 a⁷), and that a thick wall from a₁ to a₂ replaces w/a⁴ by (a₁⁻³ − a₂⁻³)/3. Why is the drag proportional to the square of the moment?
::: shows
The substitution z = a tan θ and Wallis's ∫ sin² θ cos⁶ θ dθ = 5π/256 from 0 to π/2; the walls as thin shells added in parallel, each with its own w → da; the EMF is proportional to p and the heat to the EMF squared.
:::

::: problem reynolds estimate
At what speed of fall would the magnetic Reynolds number μ₀ σ w v of Levin's pipe reach 1? Compare it with the run's terminal speed, and say what changes in the brake as the speed approaches it.
::: shows
v = 1/(μ₀ σ w) = {{eval:number(1 / (1.25663706127e-6 * ch18.pipe_constants()["sigma"] * (ch18.pipe_constants()["outer"] - ch18.pipe_constants()["inner"])), 2)}} m/s, about a hundred times the terminal speed; near it the eddy currents' own field is no longer small, the currents lag the changing flux, and the drag grows less than in proportion to the speed.
:::

::: problem levin-mass estimate
Levin printed the magnet's mass as 6 g. Let the true mass lie anywhere from 5.5 g to 6.5 g, and find the range of the time of passage of one magnet by {{num:eq:levin-speed}}, taking the paper's 23.3 s at 6 g. Does the range reach the measured 22.9 s?
::: shows
The speed is proportional to M and the time to 1/M, so the time runs from 23.3 × 6/6.5 = 21.5 s to 23.3 × 6/5.5 = 25.4 s, a range that holds 22.9 s; the mass's last printed digit alone allows the time 8 per cent below and 9 per cent above.
:::

::: problem superconducting-ring conceptual
In equation {{num:eq:secondary}}, let the galvanometer's circuit have no resistance. What does its current do at make, while the battery's current is steady, and at break? What would Faraday's needle have shown?
::: shows
With $R_2$ = 0, $L_2$ $I_2$ + M $I_1$ stays constant, so $I_2$ = −M $I_1$/$L_2$ from make to break, steady while $I_1$ is steady, and returns to zero at break: a deflection held for as long as the battery's current flows, and the flux through the second circuit kept at its value before the make.
:::

::: problem bar-distance computational
In [the bar on rails](preset:BAR_ON_RAILS), predict from equation {{num:eq:bar}} how far the bar travels before it comes to rest, then double the resistance in the sandbox and predict and read the new distance and the new τ.
::: shows
The distance v₀ τ = 0.2 m; with 0.02 Ω, τ = 0.2 s and the distance 0.4 m; the run's position at five time constants within e⁻⁵ of the limit.
:::

::: example ch19-energy-conservation Exact energy balance in a sliding conducting bar on rails
A conducting bar of mass m = 0.050 kg and length ℓ = 0.40 m slides frictionlessly along parallel horizontal rails connected across a resistor R = 0.25 Ω in a uniform vertical magnetic field B = 0.50 T. Released with initial speed v₀ = 2.0 m/s, its motional emf is 𝓔 = B ℓ v, driving current I = B ℓ v / R and braking force F = −I ℓ B = −(B² ℓ² / R) v. Solving m dv/dt = −(B² ℓ² / R) v gives v(t) = v₀ exp(−t / τ) with braking time constant

τ = m R / (B² ℓ²) = (0.050 × 0.25) / (0.25 × 0.16) s = 0.3125 s.

Integrate the total Joule heat dissipated in the resistor from t = 0 to ∞:

Q = ∫_0^∞ I(t)² R dt = (B² ℓ² v₀² / R) ∫_0^∞ e^{−2 t / τ} dt = (B² ℓ² v₀² / R) (τ / 2) = ½ m v₀² = 0.100 J.

Every joule of the bar's initial kinetic energy converts cleanly into ohmic heat in the resistor—illustrating why Lenz's minus sign is demanded directly by conservation of energy.
:::

## Further reading

- M. Faraday, *Experimental Researches in Electricity*, vol. 1 (London, 1839), the First Series, paragraphs 1 to 139: the ring, the magnets and the rule of the cutting of magnetic curves, as he wrote them.
- W. F. Magie, *A Source Book in Physics* (1935; Harvard, 1963), pp. 511–513: Lenz's rule in English.
- Y. Levin, F. L. da Silveira and F. B. Rizzato, "Electromagnetic Braking: A Simple Quantitative Model", *American Journal of Physics* 74 (2006), 815–817: the copper pipe, its drag and the three times.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. 2, chapters 16 and 17: induced currents, the flux rule and its exceptions.
- The engine's own account: Tier 11b's plan and notes, `docs/project/plans/archive/tier11b.md` and `docs/notes/tier_notes/tier11b.md`.
