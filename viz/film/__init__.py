"""Films: a scene run on its own clock and drawn frame by frame from the scene's readings.

recorder.py runs the scene and pipes the frames to ffmpeg; layouts.py names the layouts a
shot may use; theme.py holds the colours, faces and glow every film is drawn with; heat_engine.py
draws the heat engine's views. Drawing only: nothing here computes physics, and nothing here is
imported by engine/ or simulation/. tools/figures_cli/film.py is the command that runs a film script.
"""
