"""The physics engine: one package per tier, each opened by a scenario the tier
before it could not handle (docs/tier_notes/).

Pure Python. The math module is the entire numeric substrate; no tier imports a
later tier, and nothing here imports simulation/ or viz/.
"""
