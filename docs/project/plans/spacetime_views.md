# Spacetime views

Written 2026-10-15 by the coordinating session from the owner's note of that day (item 103): spacetime diagrams with
light cones, events and world lines for every number of space axes a scene can have.

## 1. What exists

`viz/spacetime_view.py` draws one diagram, ct up and x along, from `readings.spacetime(scene, frame)`: each body's
world line carried to the frame a slider sets (a boost along x only, −0.99 c to 0.99 c), light at 45°, ticks of each
body's own clock. It draws nominal values (A13.23), with no ranges, and has no light cone at an event, no axes of the
boosted frame, and nothing for a scene of two or three space axes.

## 2. The views, by the scene's axes

- One space axis (1+1): the ct–x plane, as now, with what it lacks: each world line drawn as the band its ranges
  allow and each event as its box; the light cone of any event the reader picks (two lines); the ct′ and x′ axes of
  the boosted frame and its lines of simultaneity; each pair of events marked timelike, spacelike or lightlike as
  the interval's range decides it, or undecided where the range holds zero (item 76).
- Two space axes (2+1): a three-dimensional view, ct up over the x–y plane, the cones as surfaces, the world lines
  as tubes, turned by dragging; a boost in any direction of the plane.
- Three space axes (3+1): no single picture is faithful. Linked panels on one time slider:
  1. the three-dimensional space at the slider's time, the bodies at their places and each chosen event's light
     front as a sphere of radius c(t − t_e), the cone's section at that time;
  2. three projections, ct–x, ct–y and ct–z;
  3. the projection the transformation acts in: ct against the place along the boost's direction n. A pure boost
     leaves the places across n unchanged, so this one plane holds the whole of the Lorentz transformation;
  4. ct against the distance from a chosen event, in which that event's cone is exactly two lines, r = ±c(t − t_e).

  The projections need one statement drawn on them: the projection of the cone onto ct–x is the whole wedge
  |x| ≤ c|t|, its inside included, since a ray of light with a part across x crosses x more slowly than c. A light ray's
  projection may look slower than light; no world line's projection can look faster than light.

## 3. Where the work lies

- `simulation/readings.py` (Tier 13b's re-opening): the boost in any direction n with its ranges, each world line
  and event transformed as `FourVector`s, the projections, the distances from an event, the cone sections and the
  separation kinds, as plain data with ranges. The view computes no physics (CLAUDE.md, rule 1).
- `viz/`: the 1+1 view upgraded; a 2+1 view; the 3+1 panels, with a control choosing the panels and the boost's
  direction, every choice also a Scene or readings call.
- Presets as worlds (item 69): relativity of simultaneity in 2+1; the twins with the turn made across the line of
  flight; the barn and pole seen in all panels; aberration as the tilt of a cone's section; the light clock at an
  angle (exists) in 3+1.
- The lesson and the book: each change of representation said and drawn (the owner's directive): a path in space
  against a world line, a projection against a section, why the boost's plane holds the transformation.
- Later tiers: in 15a to 15c the same panels in Schwarzschild coordinates, beside a conformal (Kruskal or Penrose)
  diagram in which every cone keeps 45°; in 16 and 17 the 1+1 plane carries a wave packet's amplitude.

## 4. When

In the sliding window (`archive/window.md`), as Tier 13b's group: the pass for 13b takes this plan as its sprints, the readings
first, then the views and the presets. The panels for 15a to 15c follow when the window reaches them.
