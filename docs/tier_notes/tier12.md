# Tier 12: statistical mechanics and thermodynamics

Boyle halved the air in his tube in 1662 and read twice the push. Tier 11a's box of charged discs has trajectories and nothing else: no call says what its temperature is, and no call turns the kicks its walls receive into a pressure. Tier 12 reads the motion of many bodies statistically. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum the walls receive per unit time; entropy is the logarithm of a count of arrangements. The core of the tier, the gas of hard discs stepped from collision to collision, is derived in its own sections. This lesson begins where the gas's laws are put to work: in an engine.

## Engines

### The question

A steam engine burns coal, and some of the coal's heat leaves as work on a piston. In 1824 Sadi Carnot asked how much. His answer did not mention steam, coal, pistons or any mechanism: an engine between a source at T_h and a sink at T_c turns at most a share 1 − T_c/T_h of the heat it takes in into work. A coal plant whose steam reaches 565 °C and whose cooling water stands at 25 °C can convert at most 64 percent of its heat. West Thurrock, such a plant, converted 36 percent (Curzon and Ahlborn, 1975). Where do the other 28 percent go, and why can no engine pass 64?

### The first law along a leg

A gas of N molecules, each with f quadratic terms in its energy (f = 1 for a molecule moving along one axis, 3 for an atom in space, 5 for a molecule of air), holds U = (f/2) N k T and obeys P V = N k T. Here k = 1.380649 × 10⁻²³ J/K is Boltzmann's constant, exact since 2019, and V is a length, an area or a volume as the gas has 1, 2 or 3 axes. A leg of a cycle is quasi-static when it passes through equilibrium states, so that P and T are defined at every moment. Along such a leg the first law reads

    dU = dQ − P dV,

with dQ the heat taken in and P dV the work the gas does. Four legs follow from it (A12.71):

| Leg | Kept | Work done by the gas | Heat taken in | dS |
|---|---|---|---|---|
| isothermal | T | N k T ln(V₂/V₁) | the same | N k ln(V₂/V₁) |
| adiabatic | T V^(2/f) | (f/2) N k (T₁ − T₂) | 0 | 0 |
| isochoric | V | 0 | (f/2) N k (T₂ − T₁) | (f/2) N k ln(T₂/T₁) |
| isobaric | P | N k (T₂ − T₁) | (f/2 + 1) N k (T₂ − T₁) | (f/2 + 1) N k ln(T₂/T₁) |

The adiabat's rule comes from setting dQ = 0: (f/2) N k dT = −(N k T/V) dV, so (f/2) dT/T = −dV/V, and T V^(2/f) is constant. With γ = 1 + 2/f, the ratio of the heat capacities at fixed pressure and fixed volume, P V^γ is constant. A gas in one axis has γ = 3, argon in space 5/3, air 7/5.

The engine's functions `cycles.isothermal`, `adiabatic`, `isochoric` and `isobaric` return each leg's work, heat, dU and dS with proven ranges, and `Cycle` sums them (A12.72). The test `test_the_area_inside_each_cycle_is_its_net_work` integrates P dV around each cycle's path by the trapezoid rule over 16 000 points and finds the net work within a part in a million.

### Why Carnot's bound must be so

Suppose an engine E between the same two baths had an efficiency η_E above a reversible engine R's η_R. Run R backwards as a refrigerator: it takes work W from outside and delivers heat W/η_R to the hot bath. Let E take exactly that heat from the hot bath. E delivers η_E W/η_R > W of work, which pays for R and leaves η_E W/η_R − W over. The hot bath is unchanged; the cold bath has lost that much heat, all of it turned into work. Kelvin's statement of the second law forbids this: no cycle turns heat from one bath wholly into work. So no engine beats a reversible one, every reversible engine between two baths has the same efficiency, and it depends on the two temperatures alone.

The ideal gas finds its value. In Carnot's cycle the gas takes Q_h = N k T_h ln(V₂/V₁) on the hot isotherm and gives out Q_c = N k T_c ln(V₃/V₄) on the cold one. The two adiabats keep T V^(2/f), so V₃/V₂ = V₄/V₁ = (T_h/T_c)^(f/2), hence V₃/V₄ = V₂/V₁, and

    η = 1 − Q_c/Q_h = 1 − T_c/T_h.

The legs' entropy changes, N k ln(V₂/V₁) and −N k ln(V₃/V₄), cancel: Clausius's integral of dQ/T around a reversible cycle is zero. `Cycle.entropy_change()` proves it within its range for every f (the test `test_every_cycle_closes_and_its_efficiency_equals_its_closed_form`).

### An engine made of molecules

A quasi-static cycle is an idealization: its piston moves infinitely slowly. The scene's heat engine is a cylinder of argon atoms with a piston that moves at a finite speed (A12.73, A12.75). The atoms move along the cylinder's axis. At the piston, moving at u, an atom rebounds as from a moving mirror, v' = 2u − v, and does work ½ m (v² − v'²) on it. At the end wall it rebounds, or, if the wall is a bath, leaves with a velocity drawn at the bath's temperature. Each rebound's energy is booked as work or heat, so the first law is kept rebound by rebound: in [An engine made of molecules](preset:CARNOT_ENGINE) dU and Q − W both read 1.116090336 × 10⁻¹⁹ J after four turns and some 10⁶ rebounds, within a rounding bound of 1.1 × 10⁻²⁹ J.

Two equal atoms that meet on a line exchange velocities. The set of velocities after the meeting is the set before it, so a gas of point atoms on a line is the same with collisions and without, labels aside: the ideal gas with f = 1 (A12.74). On a slow stroke each atom keeps v L, an adiabatic invariant of a ball between two walls, so T L² is kept: the adiabat of γ = 3, from the molecules' own motion. The test `test_a_slow_stroke_keeps_t_l_squared_in_one_axis` halves the length at a thousandth of the thermal speed and reads the temperature multiplied by 4.00.

Between 600 K and 300 K, with the piston at 1.75 m/s, 0.7 percent of the atoms' thermal speed √(kT_c/m) = 250 m/s, the four turns average an efficiency of 0.477 ± 0.009, which agrees with Carnot's 0.5 at 2.55 standard errors. The atoms lag the bath: on the hot isotherm each atom loses 2mu v at every rebound from the receding piston, and the gas expands a little below 600 K; on the cold isotherm it is compressed a little above 300 K.

### Slow and fast

The lag grows with the piston's speed. [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) runs three engines of 400 atoms:

| Piston | Share of √(kT_c/m) | Turns | Efficiency | Power |
|---|---|---|---|---|
| 35 m/s | 14 percent | 75 | 0.276 ± 0.012 | 3.3 × 10⁻¹² W |
| 7 m/s | 2.8 percent | 15 | 0.437 ± 0.011 | 1.6 × 10⁻¹² W |
| 1.4 m/s | 0.56 percent | 3 | 0.497 ± 0.043 | 4.1 × 10⁻¹³ W |

Carnot's efficiency is reached in the limit of zero power. An engine that is paid for its power runs fast and wastes heat. Curzon and Ahlborn (1975) modelled an engine whose heat crosses finite conductances and found its efficiency at greatest power, 1 − √(T_c/T_h), 0.293 here.

### Engines against measured plants

[Three power stations and Carnot's bound](preset:POWER_STATIONS) sets Curzon and Ahlborn's Table I beside both formulas. The table prints no uncertainties; each efficiency's σ is estimated from the scatter about 1 − √(T_c/T_h), about 10 percent of the value, and labelled so (DATA.md, rule 3).

| Plant | T_c, T_h | Carnot | Observed | Separation from Carnot | Curzon–Ahlborn |
|---|---|---|---|---|---|
| West Thurrock, coal | 25 °C, 565 °C | 0.644 | 0.36 ± 0.036 | 7.86 σ, disagrees | 0.404 |
| CANDU, heavy-water reactor | 25 °C, 300 °C | 0.480 | 0.30 ± 0.030 | 5.97 σ, disagrees | 0.279 |
| Larderello, geothermal | 80 °C, 250 °C | 0.325 | 0.16 ± 0.016 | 10.26 σ, disagrees | 0.178 |

Carnot's figure is a ceiling: every plant lies below it, as the second law requires, and far below. The efficiency at greatest power describes all three within their scatter, with no parameter fitted; its σ is the scatter about it, so it cannot be tested by this table, and its residuals of −11, +8 and −10 percent show no trend with temperature.

### Stirling's regenerator and Otto's ratio

Carnot's argument says more: an engine reaches 1 − T_c/T_h only if every heat it takes in crosses at T_h and every heat it gives out crosses at T_c. [Stirling's engine without a regenerator](preset:STIRLING_ENGINE) joins its isotherms by heating and cooling at fixed volume. Its heating takes heat from the 600 K bath into gas at 300 K, and

    η = (T_h − T_c) ln r / (T_h ln r + (f/2)(T_h − T_c)) = 0.367

for r = 2 and f = 1. The molecules give 0.3665 ± 0.0049. Stirling's regenerator, a mesh that stores the heat of the cooling and gives it back in the heating, restores Carnot's 0.5: `cycles.stirling(..., regenerator=True)` counts that heat neither in nor out (A12.72).

[Otto's engine and its compression ratio](preset:OTTO_ENGINE) has no isotherm. Both adiabats multiply the temperatures by r^(γ−1), so η = 1 − r^(1−γ), whatever the temperatures. At r = 2 and γ = 3 that is 0.75, and the molecules give 0.74998 ± 0.0001, every turn within 0.0003 of it, although the heat each turn takes in varies by 13 percent: on a slow stroke every atom's energy is multiplied by r² and divided by r² again, whatever energy it carries. With air's γ = 1.4 the same ratio gives 0.24.

### A universe where molecules never meet

Collisions do more than scatter: they share energy among the axes. [A universe where molecules never meet](preset:ENGINE_WITHOUT_COLLISIONS) runs Carnot's cycle cut for argon in space, γ = 5/3, with atoms that pass through one another. The piston changes only the motion along its axis, so the adiabatic expansion by 2.83 cools that motion by a factor 8, to 75 K, and leaves the motion across the axis at 600 K. The baths then meet a gas far from their own temperatures. After its first turn the engine takes in about 8 × 10⁻¹⁸ J of work a turn and warms both baths: it has become a heater. In our universe a gas compressed along one axis shares the energy with the other axes within a few collision times; equipartition, and with it γ = 5/3 for argon and the closing of Carnot's cycle, is the collisions' work.

## Reference

### Assumptions

| Id | Statement |
|---|---|
| A12.71 | Quasi-static processes of an ideal gas: P V = N k T, U = (f/2) N k T, the first law along each leg |
| A12.72 | A cycle closes; its efficiency is its net work over the heat taken in; a regenerator's heat is counted neither in nor out |
| A12.73 | Molecules, a moving piston and a bath: v' = 2u − v at the piston, a velocity drawn at the bath, the books kept rebound by rebound |
| A12.74 | A gas of one axis is ideal; across the axis, molecules that never meet |
| A12.75 | A heat engine on the scene's clock: its legs, its baths, its piston's speed |
| A12.76 | An engine's efficiency is a statistic of its turns |

### Concept to code

| Concept | Code |
|---|---|
| a quasi-static leg | `engine/tier12_thermodynamics/cycles.py`: `isothermal`, `adiabatic`, `isochoric`, `isobaric` |
| a cycle, its efficiency | `cycles.Cycle`, `carnot`, `otto`, `stirling`, `diesel`, `carnot_efficiency`, `curzon_ahlborn` |
| molecules and a piston | `engine/tier12_thermodynamics/piston.py`: `PistonGas` |
| an engine in the scene | `simulation/engines.py`: `Scene.add_heat_engine` |
| its readings | `simulation/system_readings.py`: `heat_engine`, `velocity_histogram` |
| the plants | `simulation/datasets/engines.py`: `ENGINES` |

### Literature

- MIT 8.333 Statistical Mechanics I (Kardar), Lec. 1 to 2: the laws of thermodynamics, Carnot engines, Clausius's theorem.
- Stanford Statistical Mechanics (Susskind), Lec. 4: entropy and the second law.
- S. Carnot, *Réflexions sur la puissance motrice du feu* (1824); R. Clausius, *Annalen der Physik* 93, 481 (1854).
- F. L. Curzon and B. Ahlborn, *American Journal of Physics* 43, 22 (1975).
