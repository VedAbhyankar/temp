"""The simulation: the engine's bodies brought together in a scene, run on one
clock, asked questions, and checked against the calculator at every step.

Three layers run in one direction: engine/ (math and physics) -> simulation/
-> viz/ (the sandbox). The simulation computes no physics of its own: every
motion is the engine's Particle1D.step, every reference value the engine's
closed_form. viz/ reads everything it shows from here.

scene.py: the Scene, its bodies, watches, events and clock. readings.py: what
the scene reads as, for a person or a file. presets/: named scenes, each
built by the same calls the sandbox makes. assumptions.py: what this layer
assumes, and where it is enforced.
"""
