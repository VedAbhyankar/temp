"""The film of a program (sections 3.9 and 6.1 of docs/project/plans/language_spec.md, rules S60 to S64, note 153).

A film is presentation: the program's `film`, `shot`, `caption` and `still` statements say how a run is shown, and they
change no Scene call. This module holds what the checker, the lowering and the renderers share, in the standard
library only:

- LAYOUTS: the words a shot's `layout` takes, each one identifier (viz/film/layouts.py names them in prose, with
  spaces; tests/test_language_film.py keeps the two lists one);
- DEFAULTS: the frame rate and the size of a film that states none;
- film_dict(form, end_clock): the dict viz/film/recorder.py takes, from a form's `film` section, or the default film
  where the form has none: one `plane` shot over the whole run, 10 s of film.
"""

from __future__ import annotations

LAYOUTS = ("plane", "clock", "heat_engine", "gas_blast", "light", "reversed_gas", "slinky", "slinky_weight")
DEFAULTS = {"fps": 60, "size": (1920, 1080)}
DEFAULT_SECONDS = 10.0


def layout_name(word: str) -> str:
    """The layout's name in viz/film/layouts.py: a word of LAYOUTS with its underscores as spaces."""
    return word.replace("_", " ")


def film_length(film) -> float:
    """The film's length in seconds (S63): the sum of its shots' seconds, or the default film's where it has no shot."""
    return sum(float(shot.seconds) for shot in film.shots) if film.shots else DEFAULT_SECONDS


def film_dict(form, end_clock: float) -> dict:
    """The film the recorder takes. `end_clock` is the scene's clock at the end of the run, in seconds, which the
    default shot runs to; a form with shots has its own clocks."""
    film = form.film
    fps, size = DEFAULTS["fps"], DEFAULTS["size"]
    captions, stills = [], []
    if film is not None:
        fps = film.fps if film.fps is not None else fps
        size = film.size if film.size is not None else size
        captions = [(c.at.value, c.text) for c in film.captions]
        stills = [s.at.value for s in film.stills]
    if film is None or not film.shots:
        shots = [{"layout": "plane", "clock": (0.0, float(end_clock)), "seconds": DEFAULT_SECONDS}]
    else:
        shots = [{"layout": layout_name(s.layout), "clock": (s.start.value, s.end.value), "seconds": float(s.seconds)}
                 for s in film.shots]
    return {"fps": fps, "size": tuple(size), "shots": shots, "captions": captions, "stills": stills}
