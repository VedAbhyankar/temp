# Spacetime views

The coordinating session wrote this plan on 2026-10-15 from the owner's note of that day (item 103). It gives spacetime
diagrams with light cones, events and world lines for each number of space axes.

## 1. What exists

`viz/spacetime_view.py` draws one diagram, ct up and x along, from `readings.spacetime(scene, frame)`. It draws the
world line of each body in the frame that a slider sets (a boost along x only, −0.99 c to 0.99 c). Light goes at 45°,
and ticks mark the clock of each body. It draws nominal values (A13.23), with no ranges. It has no light cone at an
event, no axes of the boosted frame, and no diagram for two or three space axes.

## 2. The views, by the scene's axes

- One space axis (1+1): the ct–x plane, as now. Add each world line as the band of its ranges, and each event as its
  box. The light cone of any event the reader picks (two lines). The ct′ and x′ axes of the boosted frame and its lines
  of simultaneity. Each pair of events marked timelike, spacelike or lightlike as the interval's range decides it, or
  undecided where the range holds zero (item 76).
- Two space axes (2+1): a three-dimensional view, ct up over the x–y plane, the cones as surfaces, the world lines as
  tubes, turned by dragging. A boost in any direction of the plane.
- Three space axes (3+1): no single picture is faithful. Linked panels on one time slider:
  1. space at the time of the slider, with the bodies and the light front of each chosen event. The
     front is a sphere of radius c(t − t_e), the section of the cone at that time;
  2. three projections, ct–x, ct–y and ct–z;
  3. the projection the transformation acts in: ct against the place along the boost's direction n. A pure boost
     leaves the places across n unchanged, so this one plane holds the whole of the Lorentz transformation;
  4. ct against the distance from a chosen event. The cone of that event is two lines, r = ±c(t − t_e).

  The projections need one statement drawn on them: the projection of the cone onto ct–x is the whole wedge
  |x| ≤ c|t|, its inside included, since a ray of light with a part across x crosses x more slowly than c. A light ray's
  projection may look slower than light; no world line's projection can look faster than light.

## 3. Where the work lies

- `simulation/readings.py` (a re-opening of Tier 13b): the boost in any direction n with its ranges. It transforms each
  world line and event as `FourVector`s. It gives the projections, the distances from an event, the sections of the cone
  and the kinds of separation as plain data with ranges. The view computes no physics (CLAUDE.md, rule 1).
- `viz/`: the 1+1 view upgraded; a 2+1 view. The 3+1 panels, with a control choosing the panels and the boost's
  direction, every choice also a Scene or readings call.
- Presets as worlds (item 69): relativity of simultaneity in 2+1. The twins with the turn made across the line of
  flight. The barn and pole seen in all panels. Aberration as the tilt of a cone's section. The light clock at an angle
  (exists) in 3+1.
- The lesson and the book: say and draw each change of representation (the owner's directive). Examples are a path in
  space against a world line, and a projection against a section. Tell why the plane of the boost holds the
  transformation.
- Later tiers: in 15a to 15c the same panels in Schwarzschild coordinates, beside a conformal (Kruskal or Penrose)
  diagram in which every cone keeps 45°. In 16 and 17 the 1+1 plane carries a wave packet's amplitude.

## 4. When

The stop of Tier 13b takes this plan as its sprints: the readings first, then the views and the presets. The panels for
15a to 15c follow when the window reaches them.
