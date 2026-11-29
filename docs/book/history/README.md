# The road-tree of physics: the schema

The road-tree is a map of the history of physics, worldwide, from its reliable beginning to today. Each node is a body
of physical thought that has a coherent core, survives in primary sources, has an established scholarly literature, and
served a community for some time as its way of describing a domain: a paradigm, a research programme, a school, a
worldview, a theory, a method or a tradition. The plan is `docs/project/plans/history_roadtree.md`.

The builder is `tools/build_history.py`. It validates every node and writes the three outputs in this folder:
`index.html` (the graph), `all.html` (every survey in time order, printable) and `roadtree.json` (every node's front
matter and survey text). `python3 tools/build_history.py --check` validates and reports whether the outputs are current.

## Where a node lives

Each node is one file, `nodes/<lane-number>-<lane-slug>/<id>.md`. The folder is named for the node's first lane, so the
node `kerala-school` with lanes `[13, 1]` lives in `nodes/13-mathematics/kerala-school.md`. The file name is the id
and the id is lower-case words joined by hyphens.

| Lane | Name on the page | Folder slug |
|---|---|---|
| 1 | the heavens | heavens |
| 2 | motion | motion |
| 3 | matter | matter |
| 4 | light | light |
| 5 | heat | heat |
| 6 | electricity and magnetism | electromagnetism |
| 7 | continua | continua |
| 8 | spacetime | spacetime |
| 9 | quanta | quanta |
| 10 | fields and particles | fields-particles |
| 11 | condensed matter | condensed-matter |
| 12 | stars | stars |
| 13 | mathematics | mathematics |
| 14 | method and measurement | method |

## The front matter

A node file opens with a front matter block between two `---` lines. Every key is written, in this order, one key to a
line. A list is in square brackets. The edges are the one key that takes lines of its own, each `- <type>: <id>`
under `edges:`; an empty list is written `edges: []`.

```
---
id: kerala-school
title: The Kerala school of astronomy and mathematics
lanes: [13, 1]
regions: [india]
start: 1380
start_uncertainty: 20
end: 1650
end_uncertainty: 25
kind: school
worldview: no
edges:
- builds-on: aryabhatiya
- parallel: newton-leibniz-calculus
tiers: []
chapters: []
status: skeleton
---
```

The survey follows the closing `---` as Markdown.

| Key | Form |
|---|---|
| `id` | the file name without `.md`; lower-case words joined by hyphens |
| `title` | the node's name in English, as a line of text |
| `lanes` | a list of lane numbers, 1 to 14; the first is the node's home lane and names its folder |
| `regions` | a list of region ids (below) |
| `start`, `end` | whole years; negative for BCE (`-600` is 600 BCE; the year 0 is not used, so `-1` is 1 BCE and `1` is 1 CE); `start` is not after `end` |
| `start_uncertainty`, `end_uncertainty` | whole years, zero or more, the uncertainty of each date |
| `kind` | one of `paradigm`, `school`, `research-programme`, `worldview`, `theory`, `method`, `tradition` |
| `worldview` | `yes` or `no`; a worldview is drawn as a band across its lanes, from its start to its end, and has no box |
| `edges` | typed edges to other nodes (below) |
| `tiers` | a list of the engine's tiers that realise the node, such as `tier5` |
| `chapters` | a list of the book's chapters that tell the node |
| `status` | one of `skeleton`, `survey`, `verified`, `reviewed` |

## Edges

An edge runs from the node to the node it names: `builds-on: aryabhatiya` in the Kerala school's file draws an arrow
from the Kerala school to Āryabhaṭa's treatise. An edge's type is one of these, and the graph draws each in its own
style.

| Type | Meaning | Style on the graph |
|---|---|---|
| `builds-on` | the node takes its concepts or methods from the target | solid |
| `generalises` | the node is a wider theory of which the target is a case | long dash, dot |
| `contains-as-limit` | the target is a limit of the node | double line |
| `refutes` | the node displaced the target by argument or evidence | thin solid, red |
| `transmitted-to` | the node's content passed to the target's community | dashed |
| `analogy` | the node reasons by analogy with the target | dotted |
| `parallel` | the two developed side by side, without one leaning on the other | dotted, grey |

## Regions

A node has one or more regions. Its box takes the colour of its first region. The regions and their colours:

| Id | Name | Colour |
|---|---|---|
| mesopotamia | Mesopotamia | `#eeb5b5` |
| egypt | Egypt | `#b5eec8` |
| greece | Greece and the Hellenistic world | `#dbb5ee` |
| rome | Rome | `#eeeeb5` |
| india | India | `#b5dbee` |
| china | China | `#eeb5c8` |
| korea | Korea | `#b5eeb5` |
| japan | Japan | `#c8b5ee` |
| islamic | The Islamic world | `#eedbb5` |
| byzantium | Byzantium | `#b5eeee` |
| latin-europe | Latin Europe | `#eeb5db` |
| europe | Europe | `#c8eeb5` |
| mesoamerica | Mesoamerica | `#b5b5ee` |
| andes | The Andes | `#eec8b5` |
| africa | Sub-Saharan Africa | `#b5eedb` |
| russia | Russia and the USSR | `#eeb5ee` |
| americas | The Americas | `#dbeeb5` |
| international | International collaborations | `#b5c8ee` |

## Eras

The page's time scale runs down the graph in eras. Each era's years take a minimum height from a table at the top
of `tools/build_history.py`: the ancient eras are compressed and the modern ones expanded. An era grows past its
minimum while a lane would stack more than two boxes side by side in it, and every era keeps a tail below its years
for boxes that start late in it, so each box lies inside its era. Dates run from -3000 to 2030.

| Era | Span |
|---|---|
| E0 | before 600 BCE |
| E1 | 600 BCE to 200 CE |
| E2 | 200 to 750 |
| E3 | 750 to 1450 |
| E4 | 1450 to 1600 |
| E5 | 1600 to 1700 |
| E6 | 1700 to 1800 |
| E7 | 1800 to 1860 |
| E8 | 1860 to 1900 |
| E9 | 1900 to 1930 |
| E10 | 1930 to 1960 |
| E11 | 1960 to 1990 |
| E12 | 1990 to today |

## The survey and the sources

A survey is Markdown: headings, paragraphs, lists, code spans and links. Emphasis is not used. Its sources are listed
under a `## Sources` heading, each with a link. A node whose status is `survey`, `verified` or `reviewed` needs that
section with at least one link; a `skeleton` may leave it out.

The sources are the primary editions, translations and scans, and the secondary monographs and articles, each reached in
one click by its DOI, archive or publisher. No link may go to Wikipedia or to a wiki mirror: the builder refuses any
link whose host contains `wiki`.

## The checks

The builder reports every error and writes nothing when one is found. It checks that the ids are unique and that each
file name is its id; that the folder is the first lane's; that the lanes are 1 to 14 and the regions and kinds known;
that the dates lie on the scale and start is not after end, with no negative uncertainty; that every edge's type is known
and its target exists; that a survey with a status past `skeleton` has its Sources links; and that no link goes to a
wiki.
