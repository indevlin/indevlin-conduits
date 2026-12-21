# indevlin-conduits CHANGELOG

Last updated: 20261221

---

## Unreleased

### Changed: the Sponsor button
- It comes from the indevlin organisation's defaults; this repository's `.github/FUNDING.yml` is gone.

### Changed: workflows
- Tests run on Linux and Windows, no longer on macOS.

## Released in 20261221

### Changed: workflows
- Tests run on every push to dev, and no longer again on main, which only ever gets what dev has.
- `.github/workflows/wiki.yml` copies the README, the changelog and `docs/` to the wiki.

### Added
- `common`: TOML reading and writing, front matter (`DocFile`), files written whole, text rules, and format stamps (`FormatError`, `check_write`).
- `pressroom`: site.toml (`SiteConfig`, now stamped `format = 1`), the site's folders (`Folders`), page addresses, and the commands Pressroom takes.
- `cutaway`: `cutaway.json` and a scene's manifest, read and written; the commands Cutaway takes.
- `proprietor`: the catalog and the brand, from Pressroom, with `catalog.toml` and `brand.toml` stamped `format = 1`; moving older records into the catalog.
- `igs`: a game's folder and content kinds, `manifest.json` (refused when a newer IGS saved it), `bundle.json`, and the commands IGS takes.
- Samples of every format, written back byte for byte by the tests.
