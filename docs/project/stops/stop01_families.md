# Stop 1: the families of Tiers 0 and 1

Each topic's six members (`docs/project/depth.md`, "A topic's worlds"): the preset that is each member, or "missing" with its reason. A cell may name more than one preset, or a preset of a later tier that shows the member. Written 2026-11-30 from `docs/notes/tier_notes/tier0.md` and `tier1.md` and the registry.

| Tier | Topic | Base case | Historical apparatus | Sweep | Coupled effect | Breakdown | Alternate universe |
|---|---|---|---|---|---|---|---|
| T0 | Constant speed on a line | `CRUISING` | missing | missing | `ADDED_ACCELERATION` | missing | `ARISTOTLES_WORLD` (Tier 2, bends A2.3) |
| T0 | Constant acceleration (fall, throw, braking) | `BALL_DROP` | `GALILEOS_FOLIO_107V`, `GALILEOS_INCLINED_PLANE` | `TIMES_SQUARED`, `ODD_NUMBERS`, `ONE_MEETING_ON_THREE_WORLDS` | `ADDED_ACCELERATION` | `LEDGE_THROW` (the quadratic's other root) | `SPEED_PROPORTIONAL_TO_DISTANCE` |
| T0 | The chase and Zeno | `CHASE` | `ACHILLES_AND_THE_TORTOISE` | missing | missing | missing | missing |
| T0 | Measurement and its least count | `HALVING_THE_STEP` | `PATRIOT_CLOCK` | `EULER_ERROR_GROWS` | missing | `PATRIOT_CLOCK` | missing |
| T0 | The arithmetic of ranges in motion | missing | missing | missing | missing | missing | missing |
| T0 | Relative motion on a line | `HEAD_ON` | missing | missing | `CHASE_ON_A_MOVING_DECK` | missing | missing |
| T1 | Vectors and their components | `PROJECTILE_IN_COMPONENTS` | `SEMI_PARABOLA` | `SAME_UPWARD_SPEED` | `KICK_TO_THE_SIDE` | missing | `MANHATTAN_SPEEDS` (Tier 5) |
| T1 | Projectiles | `LAUNCH_45` | `SEMI_PARABOLA`, `GALILEOS_FOLIO_116V_FLIGHTS` | `COMPLEMENTARY_ANGLES` | missing: the air (CANNON_RANGE_TABLE), Tier 9's drag | `THROWN_AT_A_WALL` | missing |
| T1 | Relative velocity and frames (Galileo's ship) | `RAIN_AND_CAR` | `STONE_FROM_THE_MAST`, `PASSING_SHIPS` | `CROSSING_STRAIGHT_OVER` | `CLIMB_IN_A_CROSSWIND` | `FIRED_BACKWARDS_FROM_A_TRAIN` | missing |
| T1 | The metric and taxicab space | `EUCLIDEAN_ORBIT` (Tier 5) | missing | missing | missing | missing | `MANHATTAN_SPEEDS`, `TAXICAB_ORBIT_BY_FORCE` (Tier 5) |
| T1 | Curvilinear motion, the tangent and the normal | `UNIFORM_CIRCLE` | `MOON_CENTRIPETAL_AS_NEWTON` | `NEWTONS_POLYGON`, `WHEEL_SPUN_UP` | `MOON_CENTRIPETAL` (the pull is Tier 5's) | `CYCLOID_CUSP` | missing |
| T1 | Uniform circular motion and v²/r | `UNIFORM_CIRCLE` | `HUYGENS_CENTRIFUGA` | missing | `MOON_CENTRIPETAL` | missing | missing |
| T1 | Curvature and evolutes | `S_BEND` | missing | `CAR_THROUGH_A_BEND` | missing | `CYCLOID_CUSP` | missing |
| T1 | Handedness | `RIGHT_HAND_WHEEL` | missing | missing | `MIRROR_HELIX` | `FLAT_CROSS_PRODUCT` | `LEFT_HANDED_WORLD` |

Cells filled: 48 of 84 (14 topics of six). Before this sprint, with the plank not yet built, the same 48 cells held a preset (the plank joined folio 107v in one cell); the new preset is GALILEOS_INCLINED_PLANE.

## What is missing, and why

- Alternate universes of Tier 0 (constant speed, the chase, measurement, ranges, relative motion on a line): each needs an assumption of Tier 0 registered as bendable (`simulation/universe.register_bend`); Tier 0 registers none, so every candidate (time that steps backward, A0.17; a clock register that rounds another way, A0.46; speeds that do not add, A1.13) first needs its bend written where its check stands, in a logged re-opening. None is built.
- Projectile: coupled effect (the air, CANNON_RANGE_TABLE) and breakdown (LONG_SHOT, the range past the field's turning) are Tier 9's drag and Tier 5's planet; named in `tier1.md`, no preset built.
- The arithmetic of ranges has no preset of its own: every run's readings carry their ranges, and HALVING_THE_STEP shows the step's.
- Historical apparatus not built in these tiers: Galileo's two pendulums (First Day, pp. 84 to 85) and Huygens's seconds pendulum need a restoring force (Tier 9 and Stop 5); Newton's St Paul's drops (Book II, Prop. 40, Exp. 13) need drag (NEWTONS_DROPS_FROM_ST_PAULS is Tier 2's); Galileo's folio 116v exists as GALILEOS_FOLIO_116V_FLIGHTS and its source is not read in the original (Ms. Gal. 72 at the Museo Galileo is to be tried or listed for the owner); Kater's pendulum is Tier 6's.
- The sweeps, couples and breakdowns of the metric, evolutes and handedness topics are named missing in the table.
