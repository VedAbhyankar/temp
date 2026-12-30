"""`world.py ask PROMPT [--backend mlx|hf] [--out DIR] [--exec]` — generate, repair, and solve a .scene world."""

from __future__ import annotations

from tools.language.ask_model import main as run

__all__ = ["run"]
