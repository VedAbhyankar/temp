"""What a program's header asks the views to show (docs/language/specification.md, rule 6.7.2): the bodies a view is
fitted to (`zoom A B`), over the whole run previewed, and the lines drawn between bodies (`link A B C D`, in pairs: a
line of sight, a beam, a thread). Presentation only: it reads recorded places and computes no physics."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPen

from simulation.observables import readings
from viz.chrome.formatting import values_of
from viz.chrome import theme

MOST_FOCUS = 600  # samples of each zoomed body's run that the fit holds


def names_to_ids(scene, names):
    by_name = {body.name: body.id for body in scene.objects()}
    return [by_name[name] for name in names if name in by_name]


def link_pairs(scene, links):
    """[(id, id)] of the header's `link` names, taken two at a time; a name that is no body of the Scene is left out."""
    by_name = {body.name: body.id for body in scene.objects()}
    return [(by_name[a], by_name[b]) for a, b in zip(links[::2], links[1::2]) if a in by_name and b in by_name]


def run_points(scene, ids, framed):
    """Every place the bodies `ids` took in the run `scene` holds, thinned, as tuples: read from the scene's frame
    where `framed` (simulation.readings.frame_path)."""
    points = []
    for object_id in ids:
        trace = scene.trace(object_id)
        count = len(trace.time)
        if not count:
            continue
        kept = list(range(0, count, max(1, count // MOST_FOCUS))) + [count - 1]
        if framed:
            points += readings.frame_path(scene, object_id, kept)
        else:
            columns = [trace.column("x", axis) for axis in range(min(trace.axes, 3))]
            points += [tuple(column[i] for column in columns) for i in kept]
    return points


def draw_links(painter, links, bodies, screen):
    """A dashed line between the two bodies of each pair, as `screen(body's place)` puts them."""
    if not links:
        return
    places = {body["id"]: values_of(body["x"]) for body in bodies}
    painter.setPen(QPen(theme.colour(theme.INK_3, 190), 1.6, Qt.PenStyle.DashLine))
    for a, b in links:
        if a in places and b in places:
            painter.drawLine(QPointF(screen(places[a])), QPointF(screen(places[b])))
