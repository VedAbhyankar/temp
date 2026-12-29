"""Tier 8's history presets: Leonardo's quarter on his table, Euler's slowly tilted plane.

Each test runs the first steps only; the explainers' numbers at 0.6 s and 0.9 s are
tools/run_preset.py's.
"""

import math

from PySide6.QtCore import QPointF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication

from simulation import presets
from simulation.observables import readings
from viz.views.constraint_views import draw_forces

G_HERE = 9.82022  # m/s^2: the planet's pull at the table, from the runs


def _run(key, steps):
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    for _ in range(steps):
        scene.step()
    return preset, scene


def _pairs(scene):
    return {p["bodies"][1]: p for p in readings.friction(scene)["pairs"]}


def test_leonardos_quarter_holds_below_a_quarter_and_drags_above_it_whatever_the_face():
    _, scene = _run("LEONARDOS_QUARTER", 50)
    named = {o.name: o for o in scene.objects()}
    held = named["Flat, 0.50 kg"].particle.v
    assert held.magnitude().upper < 1e-9
    a = (0.60 - 0.25 * 2.075) * G_HERE / 2.075  # the constant pull's acceleration
    for name in ("Flat, 0.60 kg", "On end, 0.60 kg"):
        v = named[name].particle.v[0]
        assert v.lower <= a * 0.05 <= v.upper and v.lower > 0.0
    pairs = _pairs(scene)
    assert abs(pairs["Flat, 0.50 kg"]["friction_force"]["value"] + 0.50 * G_HERE) < 1e-3
    for name in ("Flat, 0.60 kg", "On end, 0.60 kg"):
        assert abs(pairs[name]["friction_force"]["value"] + 0.25 * 2.075 * G_HERE) < 1e-3


def test_leonardos_quarter_against_the_rebuilt_table():
    preset, scene = _run("LEONARDOS_QUARTER", 0)
    verdicts = [(row["label"], row["verdict"]) for row in readings.evidence(scene, preset)]
    assert verdicts[0][1] == "disagrees" and verdicts[2][1] == "disagrees"  # clean padauk
    assert verdicts[3][1] == "in tension"  # sawdust between
    assert verdicts[4][1] == "agrees"  # rough, sullied by hand
    assert verdicts[5][1] == "agrees"  # 3 sigma exactly: the edge, no run enters (A0.40)
    assert verdicts[-1][1] == "agrees"  # greased with tallow


def test_euler_steel_runs_while_one_coefficient_creeps():
    preset, scene = _run("EULERS_SLOWLY_TILTED_PLANE", 50)
    named = {o.name: o for o in scene.objects()}
    tilt = math.radians(37)
    for name, mu in (("Steel block", 0.57), ("Euler's no block", 0.74)):
        a = G_HERE * (math.sin(tilt) - mu * math.cos(tilt))
        speed = named[name].particle.v.magnitude()
        assert speed.lower - 1e-4 <= a * 0.05 <= speed.upper + 1e-4
    rows = readings.evidence(scene, preset)
    assert [row["verdict"] for row in rows] == ["undecided"]


def test_the_force_arrows_draw_over_the_plane():
    app = QApplication.instance() or QApplication([])
    _, scene = _run("EULERS_SLOWLY_TILTED_PLANE", 3)
    points = readings.friction(scene)["points"]
    image = QImage(200, 200, QImage.Format.Format_RGB32)
    painter = QPainter(image)
    draw_forces(painter, lambda v: QPointF(100 + 50 * v[0], 100 - 50 * v[1]), points)
    painter.end()
    assert points and app is not None
