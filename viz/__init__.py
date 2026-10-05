"""The sandbox: the scene on screen, every control a call to the simulation.

viz/ draws and edits; it computes no physics. Everything it shows comes from
simulation.readings (each value with its unit and its error range), and every
change it makes is one of the Scene's own public calls, the same calls a
preset makes and code can make directly. It never imports the engine.

Run it with: python3 -m viz [--preset KEY]; the lessons, each tier's notes
beside a live scene, with: python3 -m viz.lessons [--lesson N] [--preset KEY]
"""
