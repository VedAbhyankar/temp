"""The sandbox's panels, gathered under one name.

Each panel lives in a module of its own, by what it shows: bodies_panel (the list of bodies),
inspector and body_editors (the selected body), environment_panel, events_panel (watches and
events), readings_panels (the tables of readings), assumptions_panel, and guide_panels (the
Explainer and Compare). The small widgets they share are in widgets.
"""

from viz.controls.assumptions_panel import AssumptionsPanel
from viz.controls.bodies_panel import BodiesPanel
from viz.controls.events_panel import EventsPanel, WatchesPanel
from viz.controls.inspector import InspectorPanel
from viz.controls.readings_panels import (
    CollisionsPanel,
    ReadingsPanel,
    RelativePanel,
    system_text,
)
from viz.chrome.widgets import VERDICT_COLOURS, rows, set_headings, set_row, table

# the names the panels' helpers had when they lived here, for code written against them
_table, _set_row, _set_headings, _rows = table, set_row, set_headings, rows

__all__ = [
    "AssumptionsPanel", "BodiesPanel", "CollisionsPanel", "EventsPanel", "InspectorPanel",
    "ReadingsPanel", "RelativePanel", "VERDICT_COLOURS", "WatchesPanel", "system_text",
    "_rows", "_set_headings", "_set_row", "_table",
]  # fmt: skip
