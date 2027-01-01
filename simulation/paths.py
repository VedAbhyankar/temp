"""Unified runtime path resolution for repo checkouts, Docker, and standalone wheel installs."""

from __future__ import annotations

import os
from pathlib import Path


def _bundled_root() -> Path | None:
    """Locate `physics_engine_data/` shipped inside a self-contained wheel."""
    candidate = Path(__file__).resolve().parents[1] / "physics_engine_data"
    if candidate.is_dir():
        return candidate
    return None


def repo_root() -> Path:
    """Return the active root containing `worlds/` and `web/`."""
    env_root = os.environ.get("PHYSICS_ENGINE_ROOT", "").strip()
    if env_root:
        p = Path(env_root)
        if p.is_dir():
            return p
    checkout = Path(__file__).resolve().parents[1]
    if (checkout / "worlds").is_dir() or (checkout / "web").is_dir():
        return checkout
    bundled = _bundled_root()
    if bundled is not None:
        return bundled
    return checkout


def worlds_dir() -> Path:
    """Return the directory holding `.scene` world files (`worlds/`)."""
    env_worlds = os.environ.get("PHYSICS_ENGINE_WORLDS_DIR", "").strip()
    if env_worlds:
        return Path(env_worlds)
    root = repo_root()
    if (root / "worlds").is_dir():
        return root / "worlds"
    bundled = _bundled_root()
    if bundled is not None and (bundled / "worlds").is_dir():
        return bundled / "worlds"
    return root / "worlds"


def parts_dir() -> Path:
    """Return `worlds/parts/` for `.scene` include resolution."""
    return worlds_dir() / "parts"


def scene_lock_path() -> Path:
    """Return `worlds/scene.lock` for SHA-256 part pinning."""
    return worlds_dir() / "scene.lock"


def workbench_html() -> Path:
    """Return the path to `web/workbench/index.html`."""
    root = repo_root()
    direct = root / "web" / "workbench" / "index.html"
    if direct.is_file():
        return direct
    bundled = _bundled_root()
    if bundled is not None:
        alt = bundled / "web" / "workbench" / "index.html"
        if alt.is_file():
            return alt
    return direct
