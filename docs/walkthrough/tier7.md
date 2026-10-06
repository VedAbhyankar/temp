# Tier 7 in the sandbox: shapes that touch

Up to Tier 6 a rigid body had a shape, but nothing found where two shapes touch: a ball fell through the ground, and two boxes passed through each other. Tier 7 finds the point where two shapes touch and pushes them apart there, with an impulse that changes linear and angular velocity together. This walkthrough takes the four acceptance scenarios in order, then four scenes that bend the world, then builds a contact scene by hand, and ends with what Tier 7 cannot do: a stack that will not rest. At each moment it sets the number the sandbox prints beside the number worked by hand.

**Terms.** The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there. Tier 7 adds these. *A static body* is a floor or a wall: a shape with a place and an angle that never moves, and stands outside the system. *Contact mode* is the way shapes meet: at their contact points. *A contact point* is where two outlines touch, with *its normal* n, the unit vector from the first body toward the second along which the push acts, and *its impulse* j, in newton seconds, the push's size. *The coefficient of restitution* e is the ratio of the closing speed after a contact to the one before, u' = −e u. *An island* is a set of bodies touching one another, solved together.

**Where the contacts are shown.** The toolbar's collision choice reads `Meet at contact points`, and beside it the field `restitution e` gives the scene's e, typed before a run. The plane draws a static body grey and hatched at its true size. With View > `Contacts: points, normals and pushes` (on by default) each contact's points are black dots, its normal a grey dashed line, and the impulse on each moving body a red arrow labelled with j, fading over a quarter of a second of the clock. The Readings dock gains a **Contacts** tab: one row per island, with its time, its bodies, each point's place, normal and impulse, whether its ranges are proven, and the momentum, angular momentum and kinetic energy before and after, each `kept` or `changed`, with `as it must` where the contact had to keep it.

**The path.**

1. A bounce that gives back every bit of speed: [A ball bounces back to its height](preset:BALL_BOUNCES_BACK)
2. Restitution below 1: [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER)
3. Where the blow lands: [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER)
4. What a contact keeps: [Two discs meet off centre](preset:DISCS_MEET_OFF_CENTRE)
5. Four scenes that bend the world
6. A contact scene built by hand
7. The limit: [Three stacked boxes drift](preset:THREE_BOX_STACK)

## 1. A bounce that gives back every bit of speed: [A ball bounces back to its height](preset:BALL_BOUNCES_BACK)

Load **Tier 7: A ball bounces back to its height**. The title reads `Physics engine sandbox: Tier 7, collision detection and contacts: A ball bounces back to its height`, and the toolbar's `restitution e` reads `1`. The **Floor**, a static box 4 m wide and 1 m deep with its top at y = 0, lies under the **Ball**, a 0.5 kg disc of radius 0.1 m whose centre starts at 1.1 m, on the Earth. By hand: it falls h = 1 m in T = √(2h/g) = √(2 / 9.82022) = 0.4513 s and meets the floor at √(2gh) = 4.4317 m/s.

*t = 0.4514.* The first contact, in the step that ends at 0.4514 s. The plane draws the dot at the ball's lowest point, the dashed normal straight up, and the red arrow `j = 4.433 N s`. The Contacts tab's row: `0.4514 ± 3.2e-17 s | Ball and Floor | (0, -2.5201e-5 ± 0.00066) m | (0, 1) | 4.43285 kg m/s | estimated: whether the outlines touch`. By hand, with K = 1/m = 2 per kg and u = −4.43285 m/s, j = −(1 + e) u / K = 2 × 4.43285 / 2 = 4.43285 N s. The momentum reads `(0, -2.21642 ± 1.6e-8) kg m/s to (0, 2.21642 ± 0.002) kg m/s: changed`, since the floor stands outside the system; the kinetic energy `4.91253 ± 7.1e-8 J to 4.91253 ± 0.0087 J: kept, as it must`. The contact is *estimated*: the ball's height carries forward Euler's declared ±0.44 mm, more than the 0.05 mm it went into the floor, so the ranges cannot say it touched within this step.

*t = 0.9028.* The first top, in the Events panel, validated. The ball's centre reads 1.10089 ± 0.0044 m, which holds 1.1 m: at e = 1 the 1/r potential gives the height back exactly.

*t = 2.3.* Three contacts in the tab, at 0.4514, 1.3544 and 2.2578 s, each `kept, as it must` for energy. The Laws table reads energy `kept`; momentum `changes, as the environment allows`. The planet's turning, which A5.27 leaves out, would add the centrifugal pull Ω²r and the Coriolis pull 2Ω|v| to the ball's acceleration: `python tools/run_preset.py BALL_BOUNCES_BACK` reads that sum as at most 0.0338778 m/s² at the start of the run and 0.0344679 m/s² at the end.

## 2. Restitution below 1: [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER)

Load **Tier 7: Each bounce a quarter as high**: the same ball and floor with `restitution e` `0.5`. By hand: it leaves at e u and rises to e² h, 0.25 m, then 0.0625 m, then 0.015625 m.

*t = 0.4514.* The row: `3.32464 kg m/s`, by hand 1.5 × 4.43285 / 2 = 3.32464 N s; the kinetic energy `4.91253 ± 7.1e-8 J to 1.22813 ± 0.0033 J: changed`, e² of it. The Laws table's energy row turns to `changes, as the environment allows`, its reason `Floor and Ball meet with e = 0.5, below 1: each contact loses kinetic energy`.

*t = 0.6772, 1.016, 1.186.* The three tops, each validated. The ball's centre reads 0.350295 ± 0.0027 m, 0.162702 ± 0.0048 m and 0.115638 ± 0.0061 m: its lowest point 0.2503, 0.0627 and 0.0156 m up, each range holding e² of the height before. The notes derive the rise in the Earth's 1/r potential, e² h / (1 + (1 − e²) h / R), which differs from e² h by 0.03 µm on the first bounce.

**Try.** Reset, type `0.8` in `restitution e` and run: the first top comes at 0.8125 s, 0.6406 m up.

## 3. Where the blow lands: [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER)

Load **Tier 7: A box lands on its corner**. A 2 kg box, 0.4 m by 0.2 m, tilted 30°, falls onto the floor with e = 0.5. Its lowest corner is 0.1232 m left of its centre.

*t = 0.2528.* The row: `0.2528 ± 3e-17 s | Box and Floor | (-0.12321 ± 1e-16, -7.4436e-5 ± 0.00037) m | (0, 1) | 3.89773 ± 9.7e-13 kg m/s`. By hand: I = m (w² + h²)/12 = 0.0333 kg m², K = 1/m + (r × n)² / I = 0.5 + 0.123205² / 0.0333 = 0.95538 per kg, and j = 1.5 × 2.48255 / 0.95538 = 3.8977 N s. The angular momentum reads `0 kg m^2/s to -0.48022 ± 0.00038 kg m^2/s: changed`: the box now turns clockwise at −14.4066 rad/s, by hand j (r × n) / I = 3.8977 × (−0.123205) / 0.0333 = −14.41 rad/s. The Inspector's `spin ω` gives the same.

**Try.** Reset, select the Box and type an angle of 0 in the Inspector: it lands flat at 0.2856 s on two corners, two dots and two red arrows of 4.20698 N s each, and leaves without turning.

## 4. What a contact keeps: [Two discs meet off centre](preset:DISCS_MEET_OFF_CENTRE)

Load **Tier 7: Two discs meet off centre**, seen from above with no field. The **Spinning disc**, 1 kg and radius 0.1 m, slides at 2 m/s and turns at 5 rad/s toward the **Disc at rest**, 0.1 m to one side.

*t = 0.4134.* The row: `0.4134 ± 5.3e-17 s | Spinning disc and Disc at rest | (-0.0866 ± 1.2e-13, 0 ± 1.8e-14) m | (0.866 ± 7.4e-13, -0.5 ± 1.8e-13) | 1.73204 ± 1.5e-13 kg m/s | proven`. The normal makes 30° with the motion, and the contact is *proven*: the pair was surely apart a step before. Each law reads `kept, as it must`: momentum `(2, 0) kg m/s to (2 ± 0.014, 0 ± 0.011) kg m/s`, angular momentum `-0.075 ± 9e-18 kg m^2/s to -0.075 ± 0.0016 kg m^2/s`, energy `2.0625 ± 2.9e-17 J to 2.0625 ± 0.023 J`.

*t = 1.* The Bodies tab: the Disc at rest moves at `(1.499978 ± 0.0069, -0.866038106 ± 0.0055) m/s`, speed `1.73203811 ± 0.018 m/s`, by hand 2 cos 30° = 1.7321 m/s; the Spinning disc at speed `1.000022 ± 0.016 m/s`, by hand 2 sin 30° = 1 m/s. Each spin is unchanged: a frictionless push passes through a disc's centre.

**Try.** Reset and type `0.5` in `restitution e`: momentum and angular momentum stay `kept, as it must`, and the energy falls to 1.50001 ± 0.016 J, by hand 2.0625 − ¾ × 3 / 4 = 1.5 J.

## 5. Four scenes that bend the world

Each of these takes one law of the tier and shows a world shaped by it; their explainers give every number.

- **[A Newton's cradle of discs](preset:NEWTONS_CRADLE).** Five equal discs, the first at 1 m/s. The Contacts tab fills with four rows at 0.1001, 0.1021, 0.1042 and 0.1063 s, each an impulse of `1 kg m/s`, each `kept, as it must` for all three laws; Disc 5 leaves at 1 m/s and the rest stand. Only one disc can carry away both the momentum and the energy.
- **[A superball in a closed box](preset:SUPERBALL_IN_A_BOX).** Watch the red arrows: on the walls they are level and change v_x alone, on the floor and the ceiling upright and change v_y alone. After nine contacts the mechanical energy reads 2.09583 ± 0.2 J against 2.09101 J at the start.
- **[Dominoes on ice skate](preset:DOMINOES_ON_ICE).** Each strike's row shows two points on the dominoes' facing sides, one above the centre and one below; their pushes turn nothing, and the struck domino skates off upright at 1 m/s. On a table, friction at the foot would tip it: Tier 8.
- **[The same bounce on the Moon](preset:BALL_BOUNCES_ON_THE_MOON).** The Events panel gives the tops at 1.665, 2.498 and 2.916 s, at the heights the Earth's ball reached at 0.6772, 1.016 and 1.186 s: the times are 2.459 times as long, the heights the same.
- **[A ball off a wall](preset:BALL_OFF_A_WALL).** At 0.5197 s the Contacts tab shows both balls striking the wall. The elastic ball's velocity turns from (1.73205, 1) to (−1.73205, 1) m/s and the soft ball's to (−0.866025, 1) m/s: each keeps its 1 m/s along the wall, and the soft one leaves at 49.1° from the normal, its energy 0.175 J of 0.4 J.
- **[A rod struck at its centre and off it](preset:ROD_STRUCK_OFF_CENTRE).** At 0.3001 s the centred puck stops and its rod slides at 1 m/s; the off-centre impulse reads 0.452086 N s, and its rod slides at 0.452086 m/s and turns at −2.43517 rad/s while its puck goes on at 0.547914 m/s. Both rows keep momentum, angular momentum and the 0.5 J of energy.
- **[A corner sends a ball back](preset:CORNER_SENDS_IT_BACK).** The floor's row at 0.9001 s turns (2, −1) into (2, 1) m/s, the wall's at 0.9501 s turns that into (−2, 1) m/s. At 1.6 s the ball is at (−0.3996 ± 0.0004, 0.7998 ± 0.0002) m, on a path 9 cm beside the one it came in on.

## 6. A contact scene built by hand

File > New scene > `A plane, 2 axes`. Type a step of 0.0002 s in the time bar; in the toolbar choose the Earth's pull and `Meet at contact points`, and type `0.7` in `restitution e`. In the Objects panel's form type the name `Floor`, position (0, −0.5), shape `box` with width 4 and height 1, and press **Add static body**: the plane draws it grey and hatched, and the title turns to Tier 7. Then add a body with a mass: name `Ball`, mass 0.5, position (0, 1.1), shape `disc` of radius 0.1, and press **Add body with mass**. Run to 1.2 s: after its first bounce the ball's lowest point rises to 0.4905 m, by hand e² × 1 m = 0.49 m, the extra half millimetre forward Euler's drift, inside the ball's range. At the default step of 0.01 s the same scene runs, and its ranges grow fifty times as wide. A restitution of `1.5` typed in the field is refused, its status message naming A7.6: a coefficient above 1 would make energy at every bounce.

## 7. The limit: [Three stacked boxes drift](preset:THREE_BOX_STACK)

Load **Tier 7: Three stacked boxes drift**. Three 1 kg boxes, 0.4 m by 0.2 m, stand one on another on the floor, with e = 0, stepped every 1 ms. They should rest for good.

*t = 0.001.* One row for the whole stack, `Box 1 and Box 2 and Box 3 and Floor`, six points, estimated: `several points, solved one after another`. The impulses read `0.0115102`, `0.0129706`, `0.00725613`, `0.00843912`, `0.00355012`, `0.00418746` kg m/s: the second corner of each pair takes more, since the first was solved first, and every one falls short of the weight's impulse for the step, m g dt = 0.00982 N s a box carried.

*t = 0.2.* The Bodies tab: Box 3's position `(-9.42073943e-5 ± 0.0024, 0.499493655 ± 0.0098) m`: it has sunk 0.506 mm, and its range has grown to ±9.8 mm. Run on past the stop: at step 232, t = 0.232 s, the step refuses, `Box 2's ranges have grown too wide to place its outline`, naming A7.19. Solving each step's contacts afresh, with no memory of the step before, cannot hold a stack at rest: `tests/test_tier7_stacking.py` records it, and Tier 8's warm starting and friction answer it.

Next: Tier 8, constraints, joints and friction.
