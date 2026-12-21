# indevlin-conduits

The formats the Indevlin applications read and write, so that one can hand work to another through
files: Proprietor's catalog and brand that Pressroom shows on a website, the manifests Cutaway
publishes for Pressroom, a site Proprietor starts and Pressroom builds, a game's folder for Indevlin
Game Studio.

| Package | Owner | Formats |
|---|---|---|
| `indevlin.conduits.pressroom` | Pressroom | site.toml and the site's folders, pages and their addresses, the commands Pressroom takes |
| `indevlin.conduits.cutaway` | Cutaway | `cutaway.json` and a scene's manifest, the commands Cutaway takes |
| `indevlin.conduits.proprietor` | Proprietor | the catalog (`records/catalog.toml`, `records/catalog/`) and the brand (`brand/brand.toml`) |
| `indevlin.conduits.igs` | Indevlin Game Studio | a game's folder and `manifest.json`, `bundle.json`, the commands IGS takes |
| `indevlin.conduits.common` | | TOML, front matter, files written whole, format stamps |

Each format has one owner: the application that defines it. The others read it, and write it
only through the code here.

## The rules

- **Definitions only.** Dataclasses, reading, checking, writing, paths and format numbers. Nothing
  renders, and nothing imports a window toolkit; a test keeps it so.
- **Every file is stamped** with its format's number, and a file with none is format 1.
- **Older formats are read; newer ones are never written over.** A program refuses, saying which
  format the file is and that it needs updating.
- **No change that breaks an existing reader without a new format number.** The samples in
  `tests/samples/` are written back byte for byte by the tests, so a change to a writer shows.

[docs/formats.md](docs/formats.md) has each format and its stamp.

## Using it

An application carries it as a submodule in `vendor/indevlin-conduits`, as it carries
indevlin-appkit, and `grel` moves it to the newest release.

```toml
[tool.setuptools.packages.find]
where = ["src", "vendor/indevlin-appkit/src", "vendor/indevlin-conduits/src"]
```

## Building and testing

```sh
git clone https://github.com/indevlin/indevlin-conduits.git
cd indevlin-conduits
python3 -m pip install -e '.[dev]'
python3 -m pytest
```

## The wiki

`.github/workflows/wiki.yml` copies this README, the changelog and `docs/` to the
[wiki](https://github.com/indevlin/indevlin-conduits/wiki) when they change on `main`. Edit them here, not
there. GitHub makes a wiki's repository when its first page is saved, so that has to be done by
hand once: **Wiki > Create the first page**.

## License

[MIT](LICENSE).
