---
id: hydrodynamics-bernoulli-euler
title: Ideal-fluid hydrodynamics from Bernoulli's Hydrodynamica to Euler's equations of motion
lanes: [7, 2]
regions: [europe]
start: 1738
start_uncertainty: 0
end: 1822
end_uncertainty: 10
kind: research-programme
worldview: no
edges:
- builds-on: archimedes-floating-bodies
- builds-on: leibnizian-vis-viva
- builds-on: euler-mechanics
- transmitted-to: navier-stokes-viscous-flow
tiers: [tier13a]
chapters: []
status: survey
---
## The treatise and its title

Daniel Bernoulli's Hydrodynamica, sive de viribus et motibus fluidorum commentarii was printed at Strasbourg by Johann Reinhold Dülsecker in 1738. The archive scan of the title page reads "Argentorati, Johann Reinhold Dulsecker 1738", and another scan of the same work names its author as a member of the St Petersburg Academy of Sciences. The title promises forces and motions of fluids, and the book is organised in sections (Sectiones) of numbered paragraphs (§). Its first section states the principle that the rest of the work uses: the conservation of vis viva, which Bernoulli calls the equality between actual descent and potential ascent (§18). He uses the term potential ascent because it signifies the same as vis viva, and he expects it to meet a kinder reception among philosophers who respond only to the name vis viva. Section I §19 records Galileo's result that a body falling vertically or along a curved surface acquires the same speed for the same height of fall, and Huygens's generalisation of it.

In modern notation, not Bernoulli's, the principle for steady, frictionless flow along a streamline says that pressure, kinetic energy per unit volume and potential energy per unit volume sum to a constant. The step from Bernoulli's sentence to that sum is the node's first change of representation: his quantities are heights and velocities of a column, and the sum is taken over a column of water.

## The elastic fluid of Section X

Section X, "De affectionibus atque motibus fluidorum elasticorum, praecipue autem aeris", turns to elastic fluids and above all air. Its first paragraph names the two properties taken as the basis: a fluid of this kind has weight, and it is compressed further as the compressing force grows. Paragraph 2 sets up the model: a vertical cylinder closed by a movable lid carrying a weight P, the cavity filled with minute particles in rapid motion. The particles strike the lid and sustain it, so that the gas expands when the weight is removed or diminished and is condensed when it is increased. The pressure with which the weight holds the lid does not differ from the pressure of the atmosphere above it, and Bernoulli denotes that pressure by P in what follows. The particle picture is the kinetic model of a gas in its earliest form; the kinetic theory of gases in lane 5 takes it up.

## Euler's equations of fluid motion, 1757

Leonhard Euler's "Principes généraux du mouvement des fluides", numbered E226 in the Euler Archive, was published in the Memoirs of the Berlin Academy; the year 1757 is given by the archive record and is not checked against the printed volume (unverified). The text opened is the archive scan. It is organised in Articles numbered in Roman numerals. Article XXV takes the general differential relations of a fluid in motion and reduces them to three equations, by collecting the terms in dx, dy and dz and equating each set to zero, since the three coordinates vary independently. Article XXX gives an example of a real motion, and Article XXXV treats a fluid that is not compressible and is homogeneous. Article XXXVI treats an incompressible fluid whose density is not constant. The general result is the system that now carries Euler's name: velocity components u, v, w, a pressure p, a density, and the conditions of continuity and of force balance on each element.

In modern vector notation, for an inviscid fluid of constant density ρ under a body force g, the equations read ρ times the material derivative of the velocity equals minus the gradient of the pressure plus ρg, and the divergence of the velocity vanishes. Euler wrote them in components with partial derivatives in x, y, z and t; the vector form is the modern rewriting and makes the structure of the momentum balance visible: the acceleration of an element is the sum of a pressure gradient and a body force, with no term for friction.

## d'Alembert's paradox, 1752

Jean le Rond d'Alembert's Essai d'une nouvelle théorie de la résistance des fluides was printed in Paris; the year 1752 is the one the catalogue gives, and the title page was not checked for it (unverified). The text opened is the archive scan. In it d'Alembert shows that a hypothesis used by several writers on hydrodynamics would make the resistance of a fluid to a body nil, and he says this is contrary to all experiments. He also admits that the calculation gives very few real lights in the case he treats, and that it may be very difficult to submit that case to experiment. The statement is the paradox that bears his name: a body moving steadily through an ideal, non-viscous fluid meets no drag. The paradox is the node's limit as well as its best-known result. An ideal fluid has no friction, so the Euler equations cannot give a drag on a body that the experiments of the eighteenth century showed to exist.

## The limit of the node

The node's core is the inviscid fluid. Its equations are exact for a fluid with no internal friction, and they are the limit of the next node's equations when the viscosity is set to zero. The paradox marks the limit in one line: the inviscid model cannot yield the resistance that experiment measures. The node's own survey does not compute the size of the discrepancy, and no value is given here (unverified).

## Transmission and historiography

The survey does not trace the reception of the Hydrodynamica in France, Britain or Germany beyond the sources opened, so no claim about its transmission rests on a reading of those traditions (unverified). Olivier Darrigol's survey Worlds of Flow, a history of hydrodynamics from the Bernoullis to Prandtl, appears in the archive's listing; it was not opened for this node, so no claim here depends on it.

## Sources

- Bernoulli, Daniel, Hydrodynamica sive de viribus et motibus fluidorum commentarii, Argentorati, Dulsecker, 1738. Full text opened: [archive.org stream](https://archive.org/stream/bub_gb_3yRVAAAAcAAJ/bub_gb_3yRVAAAAcAAJ_djvu.txt); record: [archive.org](https://archive.org/details/bub_gb_3yRVAAAAcAAJ). Cited by section and paragraph: Section I §18 and §19; Section X §§1 and 2.
- Euler, Leonhard, Principes généraux du mouvement des fluides (E226). Full text opened: [archive.org stream](https://archive.org/stream/euler-e226/euler-e226_djvu.txt); record: [archive.org](https://archive.org/details/euler-e226). Cited by Article in Roman numerals: XXV, XXX, XXXV, XXXVI.
- d'Alembert, Jean le Rond, Essai d'une nouvelle théorie de la résistance des fluides, Paris. Full text opened: [archive.org stream](https://archive.org/stream/b30524271/b30524271_djvu.txt); record: [archive.org](https://archive.org/details/b30524271). The passages on the hypothesis and its consequence are cited by the scan's page, which was not numbered in the text opened.
