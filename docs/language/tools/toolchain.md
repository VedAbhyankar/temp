# The toolchain: FILE.world

`world.py build FILE.scene` runs the stages lex, parse, link, check and lower (`docs/language/stages.md`). It then
resolves the externals of the form and writes `FILE.world`, a JSON file that runs without its source.

```text
FILE.scene --build--> FILE.world --run----> watches and answers
                                 --open---> the sandbox
                                 --render-> film.mp4 and stills/
```

## 1. Externals

The form names three kinds of external. Build resolves each one. An external that does not resolve is an error, and
no file is written.

| External | Resolved against | Error |
|---|---|---|
| a part: its path and SHA-256 hash | `worlds/scene.lock` | E706 |
| a dataset record: `dataset KEY "label"` | `simulation/datasets` | E715 |
| a function of the function table | `simulation/language/tables/functions.toml` | E707 |

## 2. The file

`FILE.world` is one JSON object. Its keys are in this order:

```text
{ "kind": "artifact",
  "engine":    { "commit", "engine_sha256" },
  "form":      { the form: source, header, tier, axes, params, calls, watches, questions, defaults, film },
  "externals": { "parts": [...], "records": [...], "functions": [...] },
  "parts":     [ {"path", "sha256"} ],
  "records":   [ { "key", "label", "title", "kind", "value", "sigma", "basis", "confidence", "source", "note" } ] }
```

Each number is written as Python's `repr` writes a binary64, so it reads back to the same bits. The file holds no
time, no host name and no machine path. The same source under the same path and the same engine give the same bytes.

`engine_sha256` is a hash of the files of `mathematics/`, `physics/` and `simulation/`, without
`simulation/language/`. Each file enters the hash with its path and its length.

## 3. Commands on FILE.world

```text
python tools/world.py run FILE.world [--json OUT] [--strict]
python tools/world.py open FILE.world [--run] [--screenshot PATH]
python tools/world.py render FILE.world --out DIR
```

- `run` gives the same lines as `run FILE.scene`. It answers each `evidence` from the records in the file.
- A file built by another engine (a different `engine_sha256`) gives a warning on the standard error. With
  `--strict`, `run` refuses it (exit 2).
- A file that is not valid JSON or has no `"kind": "artifact"` gives exit 2.
