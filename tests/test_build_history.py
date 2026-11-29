"""The road-tree builder, tools/build_history.py, held on the placeholder nodes of tests/fixtures/history/.

The parser reads each field of a node file; each validation error is raised for the case that causes it; the page
holds every node's id; boxes in one lane never overlap, checked on the rectangles the layout computes; and the
outputs checked into docs/book/history/ are current with the nodes.
"""

import functools
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "history" / "nodes"


@functools.lru_cache(maxsize=None)
def builder():
    """tools/build_history.py, loaded once by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location("build_history", ROOT / "tools" / "build_history.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def node(path="1-heavens/test.md", **changes):
    """A valid node with the given fields changed."""
    fields = dict(
        path=path, id="test", title="Test node", lanes=[1], regions=["greece"], start=-100, start_uncertainty=0,
        end=50, end_uncertainty=0, kind="theory", worldview=False, edges=[], tiers=[], chapters=[],
        status="survey", survey="A survey.\n\n## Sources\n\n- [A source](https://example.org/a)\n",
    )
    fields.update(changes)
    return builder().Node(**fields)


def node_file(**fields):
    """The text of a node file, from its front matter fields as the file writes them."""
    lines = ["---"]
    for key in ("id", "title", "lanes", "regions", "start", "start_uncertainty", "end", "end_uncertainty", "kind",
                "worldview", "edges", "tiers", "chapters", "status"):
        if key in fields:
            lines.append(f"{key}: {fields[key]}" if fields[key] != "EDGES" else f"{key}:")
    lines += ["---", "A survey.", ""]
    return "\n".join(lines)


GOOD = dict(id="t", title="A title", lanes="[1]", regions="[greece]", start=-100, start_uncertainty=0,
            end=50, end_uncertainty=0, kind="theory", worldview="no", edges="[]", tiers="[]", chapters="[]",
            status="skeleton")


def parse(text, path="1-heavens/t.md"):
    return builder().parse_node(path, text)


# ---------------------------------------------------------------- the parser


def test_the_parser_reads_every_field_of_a_node_file():
    b = builder()
    nodes, errors = b.load_nodes(FIXTURES)
    assert errors == []
    beta = next(n for n in nodes if n.id == "test-beta")
    assert beta.path == "1-heavens/test-beta.md"
    assert beta.title == "Placeholder beta, spanning two lanes"
    assert beta.lanes == [1, 13]
    assert beta.regions == ["greece"]
    assert (beta.start, beta.start_uncertainty, beta.end, beta.end_uncertainty) == (-600, 0, 200, 0)
    assert beta.kind == "method"
    assert beta.worldview is False
    assert beta.edges == [("builds-on", "test-alpha"), ("contains-as-limit", "test-gamma")]
    assert beta.tiers == [] and beta.chapters == []
    assert beta.status == "skeleton"
    assert beta.survey.startswith("A placeholder that starts")


def test_the_parser_reads_a_worldview_and_a_survey_with_sources():
    b = builder()
    nodes, _ = b.load_nodes(FIXTURES)
    worldview = next(n for n in nodes if n.id == "test-worldview")
    assert worldview.worldview is True
    assert worldview.lanes == [2, 1]
    delta = next(n for n in nodes if n.id == "test-delta")
    assert delta.start == 1900 and delta.start_uncertainty == 5
    assert "## Sources" in delta.survey
    assert delta.edges == [("parallel", "test-gamma"), ("generalises", "test-beta")]


def test_a_title_may_contain_a_colon_and_an_empty_edge_list_may_be_written_as_brackets():
    text = node_file(**{**GOOD, "title": "Note: the title keeps its colon"})
    parsed = parse(text)
    assert parsed.title == "Note: the title keeps its colon"
    assert parsed.edges == []


def test_an_edge_list_may_be_written_on_lines_under_edges():
    text = "\n".join([
        "---", "id: t", "title: A title", "lanes: [1]", "regions: [greece]", "start: -100", "start_uncertainty: 0",
        "end: 50", "end_uncertainty: 0", "kind: theory", "worldview: no", "edges:", "- builds-on: other",
        "- analogy: third", "tiers: []", "chapters: []", "status: skeleton", "---", "A survey.", "",
    ])
    parsed = parse(text)
    assert parsed.edges == [("builds-on", "other"), ("analogy", "third")]


@pytest.mark.parametrize(
    "text, message",
    [
        ("no front matter here\n", "must open with a --- line"),
        ("---\nid: t\n", "no closing --- line"),
        ("---\nid: t\nid: u\n---\n", "duplicate key 'id'"),
        ("---\nid: t\nflavour: x\n---\n", "unknown key or malformed line"),
        ("---\nid: t\n---\n", "missing key"),
        ("---\n" + node_file(**GOOD)[4:].replace("lanes: [1]", "lanes: 1") + "", "'lanes' must be a list in square brackets"),
        ("---\n" + node_file(**GOOD)[4:].replace("start: -100", "start: about 100") + "", "'start' must be a whole number"),
        ("---\n" + node_file(**GOOD)[4:].replace("worldview: no", "worldview: maybe") + "", "'worldview' is yes or no"),
        ("---\n" + node_file(**GOOD)[4:].replace("edges: []", "edges:\n- builds-on other") + "", "an edge is written"),
        ("---\n" + node_file(**GOOD)[4:].replace("edges: []", "- builds-on: other") + "", "a list item must follow"),
        ("---\n" + node_file(**GOOD)[4:].replace("lanes: [1]", "lanes: [1, ]") + "", "has an empty item"),
    ],
)
def test_the_parser_refuses_each_line_the_form_does_not_allow(text, message):
    with pytest.raises(builder().ParseError, match=message):
        parse(text)


# ---------------------------------------------------------------- validation


@pytest.mark.parametrize(
    "bad, message",
    [
        (dict(path="1-heavens/other.md"), "filename 'other.md' does not match id 'test'"),
        (dict(id="Bad_ID", path="1-heavens/Bad_ID.md"), "must be lower-case words joined by hyphens"),
        (dict(lanes=[15]), "lane 15 is outside 1 to 14"),
        (dict(lanes=[0]), "lane 0 is outside 1 to 14"),
        (dict(lanes=[1, 1]), "a lane is listed twice"),
        (dict(lanes=[]), "lanes must name at least one lane"),
        (dict(lanes=[2]), "folder '1-heavens' should be '2-motion'"),
        (dict(regions=["atlantis"]), "unknown region 'atlantis'"),
        (dict(regions=[]), "regions must name at least one region"),
        (dict(start=60, end=50), "start 60 is after end 50"),
        (dict(start=-3001, end=50), "date -3001 is outside the scale"),
        (dict(end=2031), "date 2031 is outside the scale"),
        (dict(start_uncertainty=-1), "an uncertainty is negative"),
        (dict(kind="gossip"), "unknown kind 'gossip'"),
        (dict(status="final"), "unknown status 'final'"),
        (dict(edges=[("befriends", "other")]), "unknown edge type 'befriends'"),
        (dict(edges=[("builds-on", "test")]), "edge builds-on names its own node"),
        (dict(edges=[("builds-on", "nowhere")]), "edge builds-on -> nowhere: no node has the id 'nowhere'"),
        (dict(survey="No sources here.\n"), "a survey needs a '## Sources' section"),
        (dict(survey="Text.\n\n## Sources\n\nNo link at all.\n"), "the '## Sources' section has no link"),
        (dict(survey="Text.\n\n## Sources\n\n- [A page](https://en.wikipedia.org/wiki/Physics)\n"),
         "links to en.wikipedia.org: no Wikipedia or wiki mirror"),
        (dict(survey="Text.\n\n## Sources\n\n- https://wikiwand.com/en/Physics\n"),
         "links to wikiwand.com"),
    ],
)
def test_validation_raises_each_error_for_the_case_that_causes_it(bad, message):
    errors = builder().validate([node(**bad)])
    assert any(message in error for error in errors), errors


def test_a_skeleton_needs_no_sources_section():
    assert builder().validate([node(status="skeleton", survey="Text only.\n")]) == []


def test_duplicate_ids_are_an_error_naming_both_files():
    b = builder()
    errors = b.validate([node(path="1-heavens/test.md"), node(path="1-heavens/test.md")])
    assert any("duplicate id 'test' (also in 1-heavens/test.md)" in error for error in errors), errors


def test_the_fixture_set_is_valid():
    nodes, errors = builder().load_nodes(FIXTURES)
    assert errors == []
    assert builder().validate(nodes) == []
    assert len(nodes) == 5


def test_a_file_outside_a_lane_folder_is_an_error(tmp_path):
    (tmp_path / "loose.md").write_text(node_file(**GOOD), encoding="utf-8")
    _, errors = builder().load_nodes(tmp_path)
    assert any("loose.md: a node belongs in a lane folder" in error for error in errors), errors


def test_the_build_writes_nothing_when_a_node_is_wrong(tmp_path):
    nodes_dir = tmp_path / "nodes"
    folder = nodes_dir / "1-heavens"
    folder.mkdir(parents=True)
    (folder / "t.md").write_text(node_file(**{**GOOD, "regions": "[atlantis]"}), encoding="utf-8")
    out = tmp_path / "out"
    assert builder().main(["--nodes", str(nodes_dir), "--out", str(out)]) == 1
    assert not out.exists()


# ---------------------------------------------------------------- the outputs


def test_the_page_contains_every_node_id():
    b = builder()
    nodes, _ = b.load_nodes(FIXTURES)
    outputs, errors = b.build(FIXTURES)
    assert errors == []
    for n in nodes:
        assert f'data-id="{n.id}"' in outputs["index.html"]
        assert f'"id": "{n.id}"' in outputs["index.html"]
        assert f'id="{n.id}"' in outputs["all.html"]
        assert f'"id": "{n.id}"' in outputs["roadtree.json"]


def test_the_graph_draws_a_box_for_each_node_and_a_band_for_each_worldview():
    b = builder()
    outputs, _ = b.build(FIXTURES)
    page = outputs["index.html"]
    assert page.count('class="node"') == 4
    assert page.count('class="band"') == 1
    assert page.count('class="edge"') == 8


def test_the_roadtree_json_holds_each_front_matter_field_and_survey():
    outputs, _ = builder().build(FIXTURES)
    data = json.loads(outputs["roadtree.json"])
    beta = next(n for n in data["nodes"] if n["id"] == "test-beta")
    assert beta["lanes"] == [1, 13] and beta["start"] == -600 and beta["status"] == "skeleton"
    assert beta["edges"] == [{"type": "builds-on", "to": "test-alpha"}, {"type": "contains-as-limit", "to": "test-gamma"}]
    assert beta["survey"].startswith("A placeholder that starts")
    assert [n["start"] for n in data["nodes"]] == sorted(n["start"] for n in data["nodes"])


def test_the_markdown_converter_renders_headings_lists_links_and_code():
    b = builder()
    html = b.render_markdown("# Title\n\nA para with [a link](https://example.org/x) and `code`.\n\n- one\n- two\n\n## Sources\n\n1. third\n")
    assert "<h1>Title</h1>" in html
    assert '<p>A para with <a href="https://example.org/x" rel="noopener">a link</a> and <code>code</code>.</p>' in html
    assert "<ul><li>one</li><li>two</li></ul>" in html
    assert "<h2>Sources</h2>" in html and "<ol><li>third</li></ol>" in html


def test_the_markdown_converter_escapes_markup_in_the_text():
    html = builder().render_markdown("A <script> tag & an entity.")
    assert "<script>" not in html and "&lt;script&gt;" in html and "&amp;" in html


# ---------------------------------------------------------------- the layout


def rectangles_overlap(a, b):
    return a.x0 < b.x1 and b.x0 < a.x1 and a.y0 < b.y1 and b.y0 < a.y1


def assert_no_overlap_in_any_lane(layout):
    for lane in range(1, 15):
        here = [box for box in layout.boxes if lane in box.lanes]
        for i, first in enumerate(here):
            for second in here[i + 1 :]:
                assert not rectangles_overlap(first, second), (lane, first.id, second.id)


def test_boxes_in_one_lane_never_overlap_on_the_fixtures():
    b = builder()
    nodes, _ = b.load_nodes(FIXTURES)
    layout = b.compute_layout(nodes)
    assert_no_overlap_in_any_lane(layout)
    alpha = next(box for box in layout.boxes if box.id == "test-alpha")
    beta = next(box for box in layout.boxes if box.id == "test-beta")
    assert alpha.y0 == beta.y0 and alpha.x1 <= beta.x0, "two boxes in one year stand side by side"


def test_boxes_in_one_lane_never_overlap_when_many_nodes_collide():
    b = builder()
    nodes = []
    for i in range(40):
        year = 1900 + (i % 3)
        nodes.append(node(path=f"4-light/n{i}.md", id=f"n{i}", title=f"Node number {i} with a longer title",
                          lanes=[4], start=year, end=year + 5, status="skeleton"))
    nodes.append(node(path="1-heavens/wide.md", id="wide", title="A node across lanes", lanes=[1, 4],
                      start=1902, end=1910, status="skeleton"))
    layout = b.compute_layout(nodes)
    assert_no_overlap_in_any_lane(layout)
    assert len({box.slot for box in layout.boxes if 4 in box.lanes}) > 1, "the boxes stack sideways"


def test_each_box_lies_inside_the_columns_of_its_lanes():
    b = builder()
    nodes, _ = b.load_nodes(FIXTURES)
    layout = b.compute_layout(nodes)
    for box in layout.boxes:
        lo, hi = min(box.lanes), max(box.lanes)
        assert box.x0 >= layout.colx[lo] and box.x1 <= layout.colx[hi] + layout.colw[hi]
        assert box.y0 < box.y1 <= layout.height


def test_a_lane_is_as_wide_as_the_most_boxes_it_stacks_side_by_side_in_one_era():
    b = builder()
    nodes, _ = b.load_nodes(FIXTURES)
    layout = b.compute_layout(nodes)
    assert layout.colw[2] == b.SLOT + 2 * b.PAD, "a lane with no boxes is one slot wide"
    assert layout.colw[1] == 2 * b.SLOT + 2 * b.PAD, "lane 1 stacks alpha and beta side by side in E1"


def test_forty_crowded_nodes_in_e11_never_overlap_and_stay_in_their_band():
    b = builder()
    lanes = (3, 9, 12)
    nodes = []
    for i in range(40):
        lane = lanes[i % 3]
        year = 1960 + (i * 7) % 30
        nodes.append(node(
            path=f"{lane}-{b.LANES[lane][1]}/e{i}.md", id=f"e{i}",
            title=f"Crowded node {i}, a title of some length to wrap", lanes=[lane],
            start=year, end=year, status="skeleton",
        ))
    layout = b.compute_layout(nodes)
    assert len(layout.boxes) == 40
    for i, first in enumerate(layout.boxes):
        for second in layout.boxes[i + 1 :]:
            assert not rectangles_overlap(first, second), (first.id, second.id)
    era_index = b.era_of(1960)
    assert era_index == 11
    era = layout.scale.eras[era_index]
    assert era.scale > b.ERAS[era_index][3], "a crowded era grows past its minimum height"
    for box in layout.boxes:
        assert box.era == era_index
        assert era.top <= box.y0 and box.y1 <= era.bottom, box.id


# ---------------------------------------------------------------- --check and the checked-in outputs


def test_check_reports_missing_then_current_then_stale_outputs(tmp_path):
    b = builder()
    out = tmp_path / "out"
    args = ["--check", "--nodes", str(FIXTURES), "--out", str(out)]
    assert b.main(args) == 1
    assert b.main(["--nodes", str(FIXTURES), "--out", str(out)]) == 0
    assert b.main(args) == 0
    (out / "all.html").write_text("changed\n", encoding="utf-8")
    assert b.main(args) == 1
    assert b.main(["--nodes", str(FIXTURES), "--out", str(out)]) == 0
    assert b.main(args) == 0


def test_the_checked_in_outputs_are_current_with_the_nodes():
    assert builder().main(["--check"]) == 0
