"""Tier 12: liquid and vapour, by van der Waals's equation and Maxwell's construction.

The reduced equation has its critical point at (1, 1, 1) with Z_c = 3/8 for every substance;
Maxwell's line at t = 0.9 has equal areas and the vapour pressure tables give; a fluid on the
Scene's clock condenses where the line begins and is all liquid where it ends; carbon dioxide
measured disagrees with van der Waals's critical density. Every explainer's code builds its
preset's scene.
"""

import math
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier12_thermodynamics import van_der_waals as vdw
from simulation import presets, readings, system_readings
from simulation.presets.tier12_fluids import TIER12_FLUID_PRESETS
from simulation.scene import Scene


def test_van_der_waals_holds_its_critical_point_and_corresponding_states():
    assert vdw.pressure(1.0, 1.0) == pytest.approx(1.0, abs=1e-15)
    h = 1e-4
    slope = (vdw.pressure(1.0, 1.0 + h) - vdw.pressure(1.0, 1.0 - h)) / (2 * h)
    curve = (vdw.pressure(1.0, 1.0 + h) - 2 * vdw.pressure(1.0, 1.0) + vdw.pressure(1.0, 1.0 - h))
    assert abs(slope) < 1e-7 and abs(curve / h**2) < 1e-4
    a, b = vdw.constants(304.1282, 7.3773e6, 1.380649e-23)
    critical_volume, k_t = 3 * b, 1.380649e-23 * 304.1282
    assert 7.3773e6 * critical_volume / k_t == pytest.approx(vdw.CRITICAL_RATIO)
    assert a / (27 * b * b) == pytest.approx(7.3773e6)
    with pytest.raises(ValueError, match="above 1/3"):
        vdw.pressure(0.9, 0.3)


def test_maxwells_line_has_equal_areas_and_the_tables_vapour_pressure():
    p, liquid, vapour = vdw.coexistence(0.9)
    assert (p, liquid, vapour) == pytest.approx((0.647, 0.6034, 2.3488), abs=5e-4)
    steps = 200_000
    width = (vapour - liquid) / steps
    area = math.fsum(
        (vdw.pressure(0.9, liquid + (k + 0.5) * width) - p) * width for k in range(steps)
    )
    assert abs(area) < 1e-9
    first, second = vdw.spinodal(0.9)
    assert liquid < first < second < vapour
    assert vdw.liquid_share(0.9, liquid) == 1.0 and vdw.liquid_share(0.9, vapour) == 0.0
    with pytest.raises(ValueError):
        vdw.spinodal(1.0)


def test_a_fluid_runs_its_path_and_condenses_where_maxwell_says():
    scene = Scene()
    scene.set_step_size(decimal("1", SECOND))
    scene.add_van_der_waals("Fluid", 0.9, 4.0, [(100.0, 0.9, 0.5)])
    for _ in range(50):
        scene.step()
    row = system_readings.fluid(scene, "Fluid")
    assert row["v"] == pytest.approx(2.25) and row["p"] == pytest.approx(0.64699835, abs=1e-8)
    assert row["liquid share"] == pytest.approx((2.3488424 - 2.25) / (2.3488424 - 0.6034019))
    scene.reset()
    assert scene.system("Fluid").record["v"] == [4.0]
    with pytest.raises(ValueError, match="above 1/3"):
        scene.add_van_der_waals("Bad", 0.9, 0.2, [])


def test_carbon_dioxide_disagrees_with_van_der_waalss_critical_density():
    rows = readings.evidence(Scene(), presets.find_preset("ANDREWS_CARBON_DIOXIDE"))
    verdicts = {row["theory"]: row["verdict"] for row in rows if "Z_c" in row["theory"]}
    assert verdicts == {"van der Waals: Z_c = 3/8": "disagrees", "Dieterici: Z_c = 2/e^2": "disagrees"}


SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**What it shows.**", "**Try.**", "**Build it yourself.**", "**Sources.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_FLUID_PRESETS, ids=lambda p: p.key)
def test_each_fluid_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}})
    built = presets.load(preset)

    def settings(scene):
        return [(s.name, s.start, s.legs, s.critical) for s in scene.systems()]

    assert settings(built) == settings(by_hand)
    assert readings.stop_label(built) == readings.stop_label(by_hand)
