# Tier 11d: optics, the field in matter

Tier 11a's charges make fields in vacuum, and a field in vacuum crosses the world at one speed, c. Shine sunlight on a prism of N-BK7 glass and it leaves bent, and bent by different amounts for violet and for red: violet is turned 39.85 degrees and red 38.28, so white light spreads into a spectrum 1.57 degrees wide. Tier 11a has no matter to bend it, and no way for a colour to matter.

This tier gives light a medium. A medium has an index of refraction n, the factor by which a wave's crests advance more slowly than c, v = c / n, and the index depends on the wavelength. From the index follow Snell's law at a boundary, n₁ sin θ₁ = n₂ sin θ₂, the critical angle sin θ_c = n₂ / n₁ beyond which light is reflected wholly, the angle tan θ_B = n₂ / n₁ at which p-light is not reflected at all, and the paths of rays through glass lenses and air of changing density.

This lesson is the tier's first: each preset below with the law it shows and the numbers its run gives. The derivations, the register of measured data and the models beside it are set out in `docs/plans/tier11d.md`, sections "The trigger, against what was measured", "The physics, and why each law must be so" and "Numerical methods and their declared error".

The question this tier answers: what does a ray do in glass, water and air, and why does each colour take its own path?

## Scope

**In.** An optical table holding rays, prisms, mirrors, lenses, slabs and drops (`rays.py`, `paraxial.py`, `layers.py`). The index of a medium as a function of wavelength, SCHOTT's Sellmeier formula for N-BK7 and measured tables for air and water (`indices.py`). Snell's law and Fresnel's equations (`fresnel.py`). The least deviation of a ray through a drop (`deviation.py`). Rays through air whose index changes with height (`graded.py`). Guided rays (`guides.py`) and the fringes of two arms (`interference.py`).

**Trigger to leave.** The trigger is set out in `docs/plans/tier11d.md`, section "The trigger to leave".

## The lesson

**A prism spreads white light.** Each wavelength has its own index, so each is turned by its own angle at the two faces of a prism. [Newton's prism](preset:NEWTONS_PRISM) sends sunlight through an equilateral prism of N-BK7 near its least deviation: violet leaves turned 39.85 degrees, red 38.28, a spectrum 1.57 degrees wide, each colour turned by the index SCHOTT's formula gives it.

**The rainbow.** A ray that enters a water drop, is reflected once inside and leaves, is turned by an angle that has a smallest value, and rays near it leave bunched together: that bunch is the bow. [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) sends rays through a drop. The primary bow stands at 42.08 degrees from the point opposite the Sun for yellow light, red outside violet; the secondary, with two reflections, stands at 50.89 degrees with its colours reversed. With Descartes's own index, 250/187, the least deviation gives his 41 degrees 30 minutes. The bow's colours come from the index's dependence on wavelength, and [A universe where light has no colours](preset:COLOURLESS_RAINBOW) holds every index at its value for 589.3 nm: every wavelength is turned alike, the bow is a white ring at 42.08 degrees, and Newton's prism would show no spectrum.

**A road that looks wet.** Air at 50 degrees C over a road, under air at 30 degrees C, has an index that rises with height: by 1.64e-5 across the lowest 10 cm. A ray in air of changing index bends toward the larger index, so rays that head down at a shallow angle turn back before they reach the road. In [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) rays from an eye 1.5 m up that head down at less than 0.328 degrees turn back, and the sky is seen on the road from about 260 m ahead.

**Two lenses.** A lens of focal length f turns parallel rays to a point at distance f. [Kepler's telescope](preset:KEPLERS_TELESCOPE) sets an objective of 0.5 m focal length and an eyepiece of 0.05 m with their focal points together: parallel starlight at half a degree leaves at 4.94 to 4.97 degrees, turned over, magnified 9.9 times, close to the ratio of the focal lengths. [The compound microscope](preset:COMPOUND_MICROSCOPE) puts a specimen 12.5 mm before an objective of 10.7 mm focal length, which makes a real image six times larger, and looks at that image through an eyepiece of 26 mm; rays from one point of the specimen leave the eyepiece within half a degree of parallel.

**Trapped light.** Light inside glass meets a wall at an angle, and beyond the critical angle sin θ_c = n₂ / n₁ the wall reflects all of it. In [Light trapped in a glass rod](preset:OPTICAL_FIBRE) rays enter a glass rod at 20 and 50 degrees. In air the glass's critical angle is 41.26 degrees and both rays are trapped, reflected wholly from wall to wall. In water the critical angle is 61.5 degrees, and the steeper ray leaks out at its first wall.

**Light that is not reflected.** At one angle of incidence the reflected and refracted rays stand at right angles, and p-light, polarized in the plane of incidence, is not reflected at all: tan θ_B = n. [Brewster's angle at water](preset:BREWSTERS_ANGLE) lets light fall on water at 40, 53.12 and 70 degrees. At 53.12 degrees the reflected p-light vanishes. Brewster measured 52 degrees 45 minutes in 1815.

**A table of refraction, tested.** [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL) enters eight rays into water at 10 to 80 degrees, beside the table Ptolemy gave in the second century, read to his translator's half degree. Snell's law agrees with his entries to 70 degrees and misses his 50 at 80 by 2.4 degrees: his table is a smooth rule, its second differences exactly half a degree.

**Laws bent.** Snell's law written with a negative index bends a ray to the same side of the normal as the incident ray, and the engine takes such an index as a flagged what-if. [A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) sets two slabs 2 m thick in vacuum, one of N-BK7 and one of index −1. Rays from a point 1 m before each spread on through the glass; the slab of index −1 bends each ray back across the normal, to a focus at its middle and again 1 m beyond it.

**Light slower in water.** The wave theory says light is slower in water than in air; Newton's corpuscles needed it faster. In [Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) light crosses 3 m of water beside 3 m of air, and its front in water falls behind by (n_water − n_air) × 3 m / c = 3.33 ns, the wave theory's prediction, which Foucault confirmed in 1850.

**The trigger.** Two arms of 11 m stand at right angles. A still ether blowing past at 1e-4 c would make light along one arm lag the light along the other, and turning the arms through a right angle should move the fringes by 0.4 of a fringe. [Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) runs the arms with the lag a still ether predicts. Michelson and Morley saw less than 0.02 of a fringe. This is the trigger to Tier 13b.

## Literature

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 28, index of refraction; Lecture 29, Snell's law, refraction and total reflection; Lecture 31, rainbows.
- MIT 8.03 Fall 2004 (W. Lewin): Lecture 18, boundary conditions, Snell, Fresnel, Brewster; Lecture 22, rainbows.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. I, ch. 26 and 27 (optics, geometrical optics), ch. 31 (the origin of the refractive index).
- M. Born and E. Wolf, *Principles of Optics*, 7th ed. (1999), ch. 1 and 3 (geometrical optics).
- The history: Ptolemy (Smith's translation, 1996); R. Descartes, *Les Météores* (1637); I. Newton, *Opticks* (1704); D. Brewster (1815); L. Foucault (1850); A. A. Michelson and E. W. Morley, *Am. J. Sci.* 34, 333 (1887). The register D11d.1 to D11d.11 in `docs/plans/tier11d.md`.
