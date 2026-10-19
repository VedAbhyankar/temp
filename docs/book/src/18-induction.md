# Induction

::: sim
Every number from a run in this chapter is worked out as the book is built by the functions of `tools/book_figures/ch18.py`, which load the presets of Tier 11b and step each with the Scene's own step, reading the rings' EMF, current and flux after every step.

{{session}}
>>> import math
>>> from book_figures import ch18
>>> from book_figures.ch0_marks import number
{{/session}}
:::

On 29 August 1831 Michael Faraday{{index:Faraday, Michael!iron ring}} wound two coils of copper wire on the two halves of a ring of soft iron, joined one coil to a battery and the other to a galvanometer, and watched the needle as he closed the battery's circuit. It swung, and came back to rest while the battery's current still flowed; when he broke the circuit it swung the other way. A steady current in one coil drove nothing in the other. A current that was starting or stopping drove a current for an instant. {{ref:ch:17}} ended with fields that are fixed by their sources where they are now and act on charges that move through them. Faraday's needle moved when nothing in its own circuit moved and no charge was carried anywhere near it. This chapter asks what drove that current. It takes Faraday's experiments in the order he reported them to the Royal Society on 24 November 1831, reads from them the rule he gave for the direction of the current, writes the rule as the law of the modern text and derives that law, where it can be derived, from the force on a moving charge of {{ref:ch:17}}; then it finds the sign of the law fixed by the conservation of energy, in the form Emil Lenz{{index:Lenz, Emil}} gave it in 1834. The order is historical, because the experiments came before any law and the law was read from them.

## Ten years of looking {#sec:looking}

Ørsted's{{index:Ørsted, Hans Christian}} needle of 1820, turned by a current ({{ref:sec:17/currents}}), had shown that a current makes a magnetic effect. The converse was looked for through the 1820s, and Faraday's paper reports his own attempts that failed. His first apparatus was a block of helices: about twenty-six feet of copper wire one twentieth of an inch thick wound as a helix round a block of wood, and more helices of similar wire wound over it, twelve in all of twenty-seven feet each on average, joined alternately into two helices of 155 feet each, closely interposed. He joined one to a galvanometer and the other to a battery of ten pairs of plates four inches square, and "yet not the slightest sensible reflection of the galvanometer-needle could be observed".[@faraday1832experimental, ¶¶ 6–7] A version with iron wire did no better.[@faraday1832experimental, ¶¶ 8–9]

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

with Q the charge carried round the second circuit and Δ$I_1$ the change of the battery's current across the pulse. At make Δ$I_1$ is the steady current and Q = −M $I_1$/$R_2$, against the battery's direction; at break Δ$I_1$ = −$I_1$ and Q = +M $I_1$/$R_2$, with it. The two pulses carry equal charges of opposite sign whatever the shape of the rise and fall of $I_1$, and nothing flows while $I_1$ is steady. A galvanometer whose needle swings slowly compared with the pulse receives an impulse proportional to Q, so its first swing measures Q; Faraday's stronger swing at make, set beside {{ref:eq:pulse-charge}}, says that his battery's current at make was larger than the current it had fallen to by the break, as he supposed.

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

By the end of the paper Faraday had made currents with batteries switched, magnets thrust, and wires moved past poles, and he stated one rule for the direction of all of them. He spoke of {{define:magnetic curves}}, which he defined in a footnote as "the lines of magnetic forces, however modified by the juxtaposition of poles, which would be depicted by iron filings; or those to which a very small magnetic needle would form a tangent", the field lines of {{ref:sec:17/currents}}.[@faraday1832experimental, ¶ 114] The rule is a rule of cutting. A wire moved past a pole so as to cut the curves in one sense carries a current one way along itself, and moved to cut them in the other sense carries it the other way, whatever the path of the motion; paragraph 116 puts it as a silver knife laid across a bar magnet and moved edge foremost, which carries a current from one end of its blade to the other "in whatever direction or position this knife be moved", provided the curves from the marked pole abut on the notched face.[@faraday1832experimental, ¶¶ 114–116] In 1831 Faraday gave the direction of the induced current and no measure of its amount.

The modern statement counts the curves. Take a closed circuit C bounding a surface S, and define the {{define:magnetic flux}} through it,

Φ = ∫_S B · dA,  {#eq:flux}

measured in webers, tesla square metres. Since div B = 0 ({{ref:ch:17}}), the flux is the same through every surface bounded by the same C. The EMF round C, the work done on a unit charge carried once round it, is

ℰ = −dΦ/dt,  {#eq:faraday-law}

{{define:Faraday's law}}, with the sense of going round C tied to the side of S counted positive by the right-hand rule. A wire that cuts curves changes the number that pass through the circuit it is part of, and the rate at which it cuts them is the rate at which Φ changes; Faraday's rule of cutting, read with the count in it, is the equation. Two kinds of change are covered by it: the circuit moves through a field that stays still, or the field changes through a circuit that stays still. The first can be derived from the force on a moving charge.

Let the circuit move, each element dl of C with the velocity v, through a field B that does not change in time. A charge q carried with the wire feels q v × B ({{ref:eq:17/lorentz}}), so the EMF round C is

ℰ = ∮_C (v × B) · dl.  {#eq:motional}

In a time dt the element dl sweeps a small parallelogram with sides v dt and dl, of vector area (v dt) × dl, and C sweeps a ribbon of such parallelograms joining the old surface S to the new one S′. The surfaces S′, the ribbon and S taken with its normal turned round close a volume; the flux of B out of a closed surface is zero, since div B = 0; so the flux through S′ exceeds that through S by the flux through the ribbon taken with the orientation of S′, and

dΦ = ∮_C B · ((v dt) × dl) = −dt ∮_C (v × B) · dl,  {#eq:ribbon}

using B · (a × b) = −(a × B) · b for the vector triple product. Dividing by dt and comparing with {{ref:eq:motional}}, ℰ = −dΦ/dt. For a circuit moving through a static field, Faraday's law is the Lorentz force of {{ref:ch:17}} summed round the circuit.

The second kind of change is the ring at rest with a magnet thrust toward it, Faraday's paragraph 39. No charge in the ring moves, v × B is zero on every one, and still the galvanometer swings, by the same amount as when the ring is moved toward the magnet at the same relative speed. The force on the ring's charges must be an electric field E, with ∮ E · dl = −dΦ/dt round the ring, though no charge anywhere is its source. That field, which the changing magnetic field makes, is taken up after the sign of the law.

::: figure through
{{svg:ch18.through_figure}}
A magnet of 1 A m² carried at 1 m/s along the axis of a copper ring 5 cm in radius, from 15 cm on one side to 15 cm on the other, in [A magnet through a ring: the EMF is −dΦ/dt](preset:MAGNET_THROUGH_A_RING). Above: the flux through the ring from the run, over the closed form of equation {{num:eq:dipole-flux}} drawn wide and pale. Below: the EMF and the ring's current, one way as the magnet comes and the other way as it goes, both zero as it passes the ring's plane, where the flux is largest.
:::

For a point magnet of moment m on the axis of a ring of radius a, at the distance x from its plane, the field's flux through the ring is

Φ(x) = μ₀ m a² / (2 (a² + x²)^{3/2}),  {#eq:dipole-flux}

and carried at the speed v the flux changes at v dΦ/dx, so ℰ = −v dΦ/dx up to the sign of v. Its size is largest where |dΦ/dx| = 3 μ₀ m a² x / (2 (a² + x²)^{5/2}) is largest: setting the derivative of x (a² + x²)^{−5/2} to zero gives (a² + x²) − 5x² = 0, x = a/2.

::: sim
In [A magnet through a ring: the EMF is −dΦ/dt](preset:MAGNET_THROUGH_A_RING) the flux at the moment the magnet crosses the ring's plane is {{eval:number(1e6 * ch18.through_at(0.15)[2], 6)}} μWb, against μ₀ m/(2a) = {{eval:number(1e6 * ch18.flux_closed(0.0), 6)}} μWb from {{ref:eq:dipole-flux}}. The largest EMF on the approach is {{eval:number(1e6 * ch18.through_peak()[0], 6)}} μV, at t = {{eval:number(ch18.through_peak()[1], 4)}} s, when the magnet is a/2 = 2.5 cm from the ring, against the closed form's {{eval:number(1e6 * ch18.emf_peak_closed(), 6)}} μV. The ring's current lags its EMF by the time constant L/R of the ring, 0.155 ms (A11.22), and at the peak it is {{eval:number(1e3 * ch18.through_peak()[2], 5)}} mA. At t = 0.175 s, the magnet 2.5 cm beyond the ring, the EMF is {{eval:number(1e6 * ch18.through_at(0.175)[0], 6)}} μV and the current {{eval:number(1e3 * ch18.through_at(0.175)[1], 5)}} mA, the same sizes with the other sign. The Scene computes the flux at both ends of each step of 20 μs and the EMF from their difference (A11.20).
:::

## Lenz's rule {#sec:lenz}

Faraday's paragraph 30 already holds the sign: the current induced at make runs against the battery's current, and the current at break runs with it. In both cases the induced current makes a flux through its own coil that opposes the change of the flux that drives it: at make it opposes the rise, at break it props up the fall. Emil Lenz, at St Petersburg, gave the rule in this general form in 1834 for currents made by motion: the induced current flows in the sense whose electrodynamic push would oppose the motion that induces it.[@lenz1834bestimmung] In Faraday's law it is the minus sign of {{ref:eq:faraday-law}}.

The sign is fixed by the conservation of energy. Write the ring's current I, its resistance R and its self-inductance L, so that its own flux is L I, and let an outside source change the flux Φ_ext through it. With the EMF −dΦ/dt the ring obeys

L dI/dt + R I = −dΦ_ext/dt.  {#eq:ring}

With Φ_ext held still the right side is zero and I decays as e^{−Rt/L}: the current dies, its field energy ½ L I² turned into heat at the rate R I². Now reverse the sign of the law, ℰ = +dΦ/dt, in a world otherwise the same. The ring obeys R I = d(Φ_ext + L I)/dt, that is

L dI/dt − R I = −dΦ_ext/dt,  {#eq:ring-reversed}

and with Φ_ext held still I grows as e^{Rt/L}, from any start, however small. Its heat R I² and its field energy ½ L I² both grow without bound, and nothing supplies them. In the motional case the reversed current pulls the magnet in as it comes and pushes it on as it goes, speeding it, so kinetic energy is created as well. The minus sign is the only one of the two that is consistent with a ledger in which heat and field energy are paid for by the work of whatever moves the magnet.

::: sim
[A world with Lenz's law reversed: the current runs away](preset:LENZ_REVERSED) is the magnet and ring of the last run with the sign of Faraday's law turned over (A11.21). The ring's current is {{eval:number(ch18.lenz_reversed()[0][0], 4)}} A at 1 ms, {{eval:number(ch18.lenz_reversed()[0][1], 4)}} A at 2 ms and {{eval:number(ch18.lenz_reversed()[0][2], 4)}} A at 3 ms; the growth time read from the last two, 1 ms/ln(I₃/I₂), is {{eval:number(1e3 * ch18.lenz_reversed()[1], 4)}} ms, the ring's L/R of {{ref:eq:ring-reversed}}. At 3 ms the ledger holds a heat of {{eval:number(ch18.lenz_reversed()[2]["heat"].value, 3)}} J and a gain of field energy of {{eval:number(ch18.lenz_reversed()[2]["field gain"].value, 3)}} J, against {{eval:number(ch18.lenz_reversed()[2]["work by pushes"].value, 3)}} J of work by the pushes on the magnet's carrier: the account does not balance, and the Scene reports it unbalanced. In [the same magnet and ring with the law's own sign](preset:MAGNET_THROUGH_A_RING) the pushes take {{eval:number(-ch18.through_ledger()[1].value, 3)}} J from the carrier over the passage and the ring's heat is {{eval:number(ch18.through_ledger()[0].value, 3)}} J, its range wider than the work, so that run keeps the ledger to its range and tests it no more finely.
:::
