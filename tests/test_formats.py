"""Every format: the samples read and write back unchanged, stamps are kept, and newer files are refused."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from indevlin.conduits.common import DocFile, FormatError
from indevlin.conduits.cutaway import manifest
from indevlin.conduits.igs import bundle, project
from indevlin.conduits.pressroom import Folders, SiteConfig, pages
from indevlin.conduits.proprietor import brand, catalog

SAMPLES = Path(__file__).resolve().parent / 'samples'


@pytest.fixture
def here(tmp_path):
    shutil.copytree(SAMPLES, tmp_path, dirs_exist_ok=True)
    return tmp_path


class Host:
    def __init__(self, root: Path):
        self.root = root
        self.records_dir = root

    def records(self, kind: str) -> Path:
        return self.root / kind


def test_site_toml_round_trips(here):
    cfg = SiteConfig.load(here / 'site.toml')
    assert (cfg.format, cfg.title, cfg.theme, [m.url for m in cfg.menu]) == (1, 'Larkfield', 'webcomic', ['/', '/comic/'])
    cfg.save()
    assert (here / 'site.toml').read_text() == (SAMPLES / 'site.toml').read_text()


def test_an_unstamped_site_toml_is_format_one_and_gets_a_stamp(tmp_path):
    (tmp_path / 'site.toml').write_text('title = "Old"\nbase_url = "https://old.example"\n')
    cfg = SiteConfig.load(tmp_path / 'site.toml')
    assert cfg.format == 1 and cfg.base_url == 'https://old.example/'
    cfg.save()
    assert 'format = 1' in (tmp_path / 'site.toml').read_text()


def test_a_newer_site_toml_is_read_and_not_written(here):
    path = here / 'site.toml'
    path.write_text(path.read_text().replace('format = 1', 'format = 9'))
    cfg = SiteConfig.load(path)
    assert cfg.title == 'Larkfield'
    with pytest.raises(FormatError, match='format 9'):
        cfg.save()


def test_folders_of_a_site(here):
    (here / 'w' / 'site').mkdir(parents=True)
    shutil.copy(here / 'site.toml', here / 'w' / 'site' / 'site.toml')
    f = Folders.of(here / 'w')
    assert (f.root, f.site_dir, f.content_dir, f.brand_dir) == (
        here / 'w',
        here / 'w' / 'site',
        here / 'w' / 'site' / 'content',
        here / 'w' / 'brand',
    )
    with pytest.raises(FileNotFoundError):
        Folders.of(here / 'nowhere')


def test_page_addresses():
    assert pages.address(Path('_index.md'), {}) == ('/', '')
    assert pages.address(Path('news/_index.md'), {}) == ('/news/', '')
    assert pages.address(Path('news/hello.md'), {}) == ('/news/hello/', '')
    assert pages.address(Path('news/kettle/index.md'), {'slug': 'tea'}) == ('/news/tea/', '')
    assert pages.address(Path('x.md'), {'url': '/404.html'}) == ('/404.html', '/404.html')
    assert (pages.kind(Path('_index.md')), pages.kind(Path('a/_index.md')), pages.kind(Path('a/b.md'))) == ('home', 'section', 'page')


def test_the_catalog_round_trips(here):
    cats = catalog.Categories.load(Host(here))
    assert [c.path for c in cats.all()] == ['Software', 'Software/Wear OS', 'Catalog']
    assert cats.url('Software/Wear OS') == '/software/wear-os/' and cats.kind_of('Software/Wear OS') == 'software'
    cats.save()
    assert (here / 'catalog.toml').read_text() == (SAMPLES / 'catalog.toml').read_text()
    (here / 'catalog.toml').write_text((here / 'catalog.toml').read_text().replace('format = 1', 'format = 2'))
    with pytest.raises(FormatError):
        catalog.Categories.load(Host(here)).save()


def test_items(here):
    (here / 'catalog' / 'software' / 'wear-os').mkdir(parents=True)
    shutil.copy(here / 'item.md', here / 'catalog' / 'software' / 'wear-os' / 'mindig.md')
    host = Host(here)
    found = catalog.items(host)
    cats = catalog.Categories.load(host)
    assert [(i.title, i.url(cats), i.kind(cats)) for i in found] == [('Mindig', '/software/wear-os/mindig/', 'software')]
    assert catalog.shown_materials(found[0].data) == ['Black walnut']
    assert catalog.to_number('$1,200') == 1200.0 and catalog.to_number('ask') is None
    fresh = DocFile(here / 'catalog' / 'new.md', {'kind': 'item', 'title': 'New'})
    catalog.save_item(fresh)
    assert DocFile.read(fresh.path).data['format'] == 1
    fresh.path.write_text(fresh.path.read_text().replace('format: 1', 'format: 3'))
    with pytest.raises(FormatError):
        catalog.save_item(DocFile.read(fresh.path))


def test_the_brand_round_trips(here):
    b = brand.load(here)
    assert b.name == 'Larkfield' and b.dark_enabled and b.faces[0].file == 'Lexend-400.woff2'
    b.save()
    assert (here / 'brand.toml').read_text() == (SAMPLES / 'brand.toml').read_text()
    assert '--accent: #4f8fc0;' in b.css() and '@media (prefers-color-scheme: dark)' in b.css()
    assert any('font file missing' in p for p in brand.problems(b))
    made = brand.start(here / 'new', 'New')
    assert (here / 'new' / 'brand.css').is_file() and made.name == 'New'


def test_cutaway_manifests(here):
    found = manifest.read(here)
    assert [s.key for s in found.scenes] == ['dockside/ds0001'] and found.scenes[0].title == 'The night shift'
    data = manifest.load(here / 'cutaway.json')
    manifest.write(here / 'cutaway.json', data)
    assert manifest.load(here / 'cutaway.json') == data
    data['version'] = 2
    (here / 'cutaway.json').write_text(__import__('json').dumps(data))
    with pytest.raises(manifest.ManifestError, match='newer'):
        manifest.read(here)
    with pytest.raises(manifest.ManifestError, match='format 2'):
        manifest.write(here / 'cutaway.json', manifest.stamp(manifest.PROJECT, 'test'))


def test_a_game(here):
    data = __import__('json').loads((here / 'manifest.json').read_text())
    assert project.is_game(here) and project.release(data['igs_version']) == 20261209 and project.release('v0.1.0') == 0
    assert project.write_manifest(here, data, '20261209') == (SAMPLES / 'manifest.json').read_text()
    with pytest.raises(FormatError, match='update it'):
        project.write_manifest(here, data, '20261201')
    assert project.content_dir(here, project.BY_KEY['loot_table']) == here / 'content' / 'loot-tables'
    assert bundle.make({}, {}, {})['format'] == bundle.FORMAT


def test_definitions_only():
    """Nothing here renders, opens a window, or uses the window kit."""
    src = Path(__file__).resolve().parent.parent / 'src'
    for path in src.rglob('*.py'):
        text = path.read_text()
        for word in ('PySide6', 'appkit', 'jinja2', 'markdown_it', 'textual'):
            assert word not in text, f'{path.name} uses {word}'
