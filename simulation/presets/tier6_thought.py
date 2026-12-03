"""Tier 6's thought experiments: torque, rotational mass, and the spin no one can make alone.

A satellite turns itself a quarter turn with nothing to push against: a motor
inside spins a wheel one way and the satellite turns the other, so that their
angular momenta, equal and opposite, still sum to zero. Two thrusters on a plank,
pointed opposite ways, spin it in place with its centre fixed; the same thrusters
pointed the same way move it without turning it. A light dumbbell turns as slowly
as a disc eight times as heavy, and twice as slowly as one half as long: what
resists a torque is where the mass is. Each build function calls the Scene's
public methods and nothing else, written out in full so its explainer can show
the very same code.

The presets the language states are built from their programs, worlds/tier6/KEY.scene (language_spec.md 11.4); the others
still have a build function, each waiting on a mechanism of the compiler (docs/lab/language_cutover.md).
"""

from simulation.presets.programs import from_programs


TIER6_THOUGHT_PRESETS = from_programs(6, ("REACTION_WHEEL", "COUPLE_AND_PUSH", "WHERE_THE_MASS_IS"))
