# The toolchain: from a program to a world

A program is a text. The toolchain turns it into a file that runs on its own, in the manner of a C++ toolchain: a source,
an object file, a linked executable, and three ways to execute that. Each step writes a file, so each file can be read,
kept and compared.

```text
                 compile                link
  FILE.scene ------------> FILE.form.json ------------> FILE.world
  (program)                (object file)               (artifact, "the exe")
      |                         |                            |
      |   check, expand,        |   externals by name:       |   the form + the linked records
      |   lower                 |   parts, records,          |   + the engine's stamp
      |                         |   functions                |
      |                         |                            +--- run    --> answers (text, --json)
      +---------- build --------+---- (compile + link) ------+--- open   --> the sandbox, scene installed
                                                              +--- render --> film.mp4 and stills/
```

`build FILE.scene` is the usual command: compile and link in one, as `cc -o` is. `compile` and `link` are there to stop
between the two and read the object file.

## 1. Compile

```text
python tools/world.py compile worlds/tier0/BALL_DROP.scene -o BALL_DROP.form.json
```

Compile runs the checks that `check` runs and lowers the program to its form (the intermediate form, `lower` prints it).
The object file holds that form and its externals, the names the form uses and cannot resolve alone:

| External | What it names | Resolved by |
|---|---|---|
| parts | each part the program includes: its path and the SHA-256 hash it was compiled at | `worlds/scene.lock` |
| records | each `dataset KEY "label"` the program reads, with the span of the line | `simulation/datasets` |
| functions | each function of the function table the program calls, with its span | the function table |

A program with an error writes no file. Its errors print as `check` prints them, and the exit status is 1. A program that
does not lower yet (a sweep) gives its reason and exits 2.

The object file, format 1, is one JSON object with its keys in this order:

```text
{ "format": 1, "kind": "object",
  "form":      { ... the form of simulation/language/form.py, as `lower` prints it ... },
  "externals": { "parts":     [ {"path", "sha256"} ],
                 "records":   [ {"key", "label", "span"} ],
                 "functions": [ {"name", "span"} ] } }
```

The form keeps the path the program was compiled under (`source.path`) and the hash of its text. Compile the same text
under another path and the bytes differ in that one field.

## 2. Link

```text
python tools/world.py link BALL_DROP.form.json -o BALL_DROP.world
python tools/world.py link HUYGENS_SECOND.form.json --root DIR      # DIR holds worlds/scene.lock
```

Link resolves every external:

- each part is checked against the hash `worlds/scene.lock` pins for it; a part that was compiled at another hash is E706;
- each dataset record is looked up and copied in whole, with its value and range, its standard uncertainty (or none), its
  kind (a measurement or an upper limit), its basis, its source (citation, place in it, URL) and its note; a dataset or a
  label that does not exist is E715;
- each function is looked up in the function table; a function the table does not hold is E707.

Any unresolved external is an error with its own code, printed as `check` prints errors, with exit status 1, and no file is
written. The three codes have a reference page each ([E706](../reference/errors/E706.md), [E707](../reference/errors/E707.md),
[E715](../reference/errors/E715.md)), with a golden object file and the link's output under `tests/language/golden_link/`.

Link then stamps the artifact with the engine's identity: the git commit, and `engine_sha256`, a hash of the files of
`mathematics/`, `physics/` and `simulation/`, leaving out `simulation/language/`, which is the toolchain. Each file
enters the hash with its path and its length.

## 3. Build

```text
python tools/world.py build worlds/tier0/BALL_DROP.scene -o BALL_DROP.world
python tools/world.py build worlds/tier0/BALL_DROP.scene --keep-object      # also BALL_DROP.form.json
```

Build compiles in memory and links. Without `-o` the artifact is written beside the program, with the suffix `.world`.

## 4. The artifact

`FILE.world` is one JSON file, format 1, with its keys in this order:

```text
{ "format": 1, "kind": "artifact",
  "engine":    { "commit", "engine_sha256" },
  "form":      { ... as in the object file ... },
  "externals": { ... as in the object file ... },
  "parts":     [ {"path", "sha256"} ],            the parts, as checked at link
  "records":   [ { "key", "label", "title", "kind", "value", "sigma", "basis",
                   "confidence", "source": {"citation", "where", "url"}, "note" } ] }
```

Every number is written as Python's `repr` writes a binary64, in the form's own way, so it reads back to the same bits.
The file holds no time, no host name and no path of the machine. The same source text under the same path and the same
engine give the same bytes: build twice and compare with `cmp`.

The artifact is self-contained. Running it needs no source file, no `worlds/` tree and no read of `simulation/datasets`:
the records it answers an `evidence` from are its own. The size of an artifact is the size of its form and its records
(7.5 kB for the dropped ball, 13.6 kB for the Huygens fall with its one record).

## 5. Executing the artifact

```text
python tools/world.py run FILE.world [--json OUT] [--strict]
python tools/world.py open FILE.world [--run] [--screenshot PATH]
python tools/world.py render FILE.world --out DIR [--seconds 10] [--fps 30] [--size 1920x1080]
```

- `run` runs the form to its stop and prints the watches and the answers. The lines are those of `run FILE.scene`, bit for
  bit; `--json OUT` writes them to OUT too. The exit status is that of `run`.
- `open` opens the sandbox with the scene installed, as `open FILE.scene` does, from the artifact. The guide pane names the
  program the artifact was built from and lists its calls. `QT_QPA_PLATFORM=offscreen` with `--screenshot PATH` works
  headless.
- `render` films the run through `tools/film.py`'s recorder. Until the language has film statements, the shot is one:
  the `plane` layout (every body in the plane of its first two axes, with its trail, at one scale; a line scene draws its
  axis upward) over the run's whole clock, 10 s of film at 30 fps. DIR gets `film.mp4`, `stills/` (one at the middle, one
  at the end), `run.log`, the artifact and a `README.md`.

`run FILE.scene` and `open FILE.scene` keep working: they check and lower the source in memory, the same steps that
`build` takes up to the form.

### The engine's stamp

When the artifact's `engine_sha256` differs from the running engine's, the engine is not the one that linked it. `run`,
`open` and `render` print a warning on the standard error, naming both hashes and both commits, and go on. With
`--strict`, `run` and `render` refuse, exit 2. A commit that differs with the same hash is the same engine: a commit of
the documents, the tests or the toolchain changes the commit and not the hash.

## A worked pass

```text
$ cp worlds/examples/HUYGENS_SECOND.scene HUYGENS_SECOND.scene
$ python tools/world.py build HUYGENS_SECOND.scene
$ python tools/world.py run HUYGENS_SECOND.scene > from_source.txt
$ rm HUYGENS_SECOND.scene                              # the artifact needs no source
$ python tools/world.py run HUYGENS_SECOND.world > from_world.txt
$ cmp from_source.txt from_world.txt                   # no output: the same bytes
$ python tools/world.py render HUYGENS_SECOND.world --out film/
```

The reference for each subcommand, with its options and a real invocation, is [the command line](../reference/tools.md).
