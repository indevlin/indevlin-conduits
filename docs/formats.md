# The formats

| File | Owner | Stamp | Module |
|---|---|---|---|
| `site/site.toml` | Pressroom | `format = 1` | `pressroom.site` |
| `site/content/**.md` | Pressroom | site.toml's | `pressroom.pages`, `common.frontmatter` |
| `PROJECT/cutaway.json` | Cutaway | `"version": 1` | `cutaway.manifest` |
| `PROJECT/scenes/SCENE/render/SCENE.cutaway.json` | Cutaway | `"version": 1` | `cutaway.manifest` |
| `records/catalog.toml` | Proprietor | `format = 1` | `proprietor.catalog` |
| `records/catalog/**.md` | Proprietor | `format: 1` | `proprietor.catalog` |
| `brand/brand.toml` | Proprietor | `format = 1` | `proprietor.brand` |
| `brand/brand.css` | Proprietor | brand.toml's | `proprietor.brand` |
| `manifest.json` | IGS | `"igs_version": "YYYYMMDD"` | `igs.project` |
| `content/<kind>/<id>.json`, `text/<locale>.json` | IGS | the manifest's | `igs.project`; the shapes are IGS's JSON Schemas |
| `bundle.json` | IGS | `"format": 1` | `igs.bundle` |

## Handing work over

Each application's `commands` module gives the arguments another program passes to it:

```python
from indevlin.appkit import programs
from indevlin.conduits.pressroom import commands

pressroom = programs.find(commands.PROGRAM, settings_dir)
programs.run(pressroom, commands.build(site_folder), say=print)
```

`indevlin.appkit.programs` finds the program and remembers where it is; the arguments are here,
beside the formats they carry.

## Changing a format

1. Change the reader so it still reads the old format.
2. Raise the format's number when an older reader would misread or drop what the new one writes.
3. Update the sample in `tests/samples/` and say what changed in the changelog, under the release.
