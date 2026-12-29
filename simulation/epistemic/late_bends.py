"""Late-tier bends (Tiers 10, 13b, 14a, 15a, 18a), all switchable at any moment (A0.43).

Extends `universe.BENDS` beyond Tiers 0 to 13a into analytical mechanics (`A10.1` Lagrangian sign
L = T - U vs T + U), special relativity (`A13b.1` effective speed of light scale c'/c), quantum
mechanics (`A14a.1` effective Planck constant scale hbar'/hbar), post-Newtonian gravity (`A15a.1`
1/c^2 corrections switch), and cosmology (`A18a.1` cosmological constant scale Lambda'/Lambda).

All five register with `when = universe.AT_ANY_MOMENT` so they support seamless mid-simulation
transitions. Standard library, `mathematics/`, and `simulation/` only.
"""

from __future__ import annotations

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from simulation.epistemic import universe

_ONE = Quantity(1.0, DIMENSIONLESS)


def _positive_scale(value):
    q = value if isinstance(value, Quantity) else Quantity(float(value), DIMENSIONLESS)
    if q.dimension != DIMENSIONLESS:
        raise ValueError(f"a scale factor is dimensionless, not {q.dimension}")
    if q.lower <= 0.0:
        raise ValueError(f"a scale factor must be strictly positive, not {q.value:g}")
    return q


def _signed_scale(value):
    q = value if isinstance(value, Quantity) else Quantity(float(value), DIMENSIONLESS)
    if q.dimension != DIMENSIONLESS:
        raise ValueError(f"a scale factor is dimensionless, not {q.dimension}")
    if q.lower < -10.0 or q.upper > 10.0:
        raise ValueError(f"cosmological scale lies in [-10, 10], not {q.value:g}")
    return q


def _switch(value):
    if not isinstance(value, bool):
        raise ValueError(f"expected on (True) or off (False), not {value!r}")
    return value


def _lagrangian_sign_checked(value):
    text = str(value).strip().lower()
    if text not in ("t - u", "t + u"):
        raise ValueError(f"Lagrangian sign is 'T - U' or 'T + U', not {value!r}")
    return "T - U" if text == "t - u" else "T + U"


def _lagrangian_sign_changed(scene):
    sign = 1 if scene.rule("A10.1") == "T - U" else -1
    lagr = getattr(scene, "_lagrangian", None)
    records = getattr(lagr, "records", {}) if lagr is not None else {}
    if records and not scene._at_start():
        # Mid-run sign flip: mutate system.sign in place so (q, p, t) and history remain continuous!
        for rec in records.values():
            rec.system.sign = sign
        return
    if hasattr(scene, "set_lagrangian_sign"):
        try:
            for name in list(scene.lagrangian_systems()):
                scene.set_lagrangian_sign(name, sign)
        except Exception:  # noqa: BLE001
            pass


def _lagrangian_withholds(scene, value):
    _ = scene
    if value == "T + U":
        return {"energy": "L = T + U reverses the sign of -grad U, inverting stable equilibria into repellers (A10.1)"}
    return {}


universe.register_bend(
    "A10.1",
    "Lagrangian form L = T - U",
    tier=10,
    ours="L = T - U: Euler-Lagrange yields M q_ddot = -grad U",
    parameter="Lagrangian sign",
    kind="choice",
    choices=("T - U", "T + U"),
    ours_value="T - U",
    allowed="'T - U' (ours) or 'T + U' (inverted potential force)",
    meaning="Choosing L = T + U flips the sign of every conservative force derived from U, turning potential "
    "wells into hills and allowing mid-run inversion of stability.",
    when=universe.AT_ANY_MOMENT,
    checked=_lagrangian_sign_checked,
    rule=lambda v: "L = T - U (ours)" if v == "T - U" else "L = T + U: conservative potential forces invert sign",
    withholds=_lagrangian_withholds,
    changed=_lagrangian_sign_changed,
)

universe.register_bend(
    "A13.1",
    "Effective speed of light scale c'/c",
    tier="13b",
    ours="c'/c = 1 (c = 299 792 458 m/s)",
    parameter="c'/c",
    kind="number",
    ours_value=_ONE,
    allowed="a strictly positive dimensionless scale factor",
    meaning="Scales the relativistic invariant speed c' = (c'/c) * c; lowering c'/c brings time dilation, "
    "length contraction, and Lorentz force relativity down to everyday laboratory speeds.",
    when=universe.AT_ANY_MOMENT,
    checked=_positive_scale,
    rule=lambda q: "c' = c (ours)" if q.value == 1.0 else f"invariant speed scaled to c' = {q.value:g} c",
)

universe.register_bend(
    "A14a.1",
    "Effective Planck constant scale hbar'/hbar",
    tier="14a",
    ours="hbar'/hbar = 1 (hbar = 1.054 571 817e-34 J s)",
    parameter="hbar'/hbar",
    kind="number",
    ours_value=_ONE,
    allowed="a strictly positive dimensionless scale factor",
    meaning="Scales the quantum of action hbar', controlling de Broglie wavelength, tunneling transmission, "
    "and wavepacket dispersion continuously toward or away from the classical hbar -> 0 limit.",
    when=universe.AT_ANY_MOMENT,
    checked=_positive_scale,
    rule=lambda q: "hbar' = hbar (ours)" if q.value == 1.0 else f"quantum of action scaled to hbar' = {q.value:g} hbar",
)

universe.register_bend(
    "A15a.1",
    "Post-Newtonian 1/c^2 gravitation corrections",
    tier="15a",
    ours="on: 1PN Einstein-Infeld-Hoffmann corrections active",
    parameter="1PN corrections",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Switches post-Newtonian 1/c^2 orbital precession and gravitomagnetic terms on or off dynamically "
    "to isolate relativistic perihelion advance against Newtonian orbits.",
    when=universe.AT_ANY_MOMENT,
    checked=_switch,
    rule=lambda on: "1PN corrections active (ours)" if on else "1PN corrections switched off (pure Newtonian gravity)",
)

universe.register_bend(
    "A18.1",
    "Cosmological constant scale Lambda'/Lambda",
    tier="18a",
    ours="Lambda'/Lambda = 1 (Planck 2018 dark energy density)",
    parameter="Lambda'/Lambda",
    kind="number",
    ours_value=_ONE,
    allowed="dimensionless scale factor in [-10, 10]",
    meaning="Scales the vacuum energy density Lambda' in Friedmann expansion: 0 removes dark energy, positive "
    "values accelerate expansion, and negative values drive recollapse (Big Crunch).",
    when=universe.AT_ANY_MOMENT,
    checked=_signed_scale,
    rule=lambda q: "Lambda' = Lambda (ours)" if q.value == 1.0 else f"cosmological constant scaled to {q.value:g} Lambda",
)
