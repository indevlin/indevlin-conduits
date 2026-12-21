"""site.toml: a website's settings, and where the site's folders are.

    site/            site.toml, content/, static/, templates/, themes/
    build/  dist/    written by the builder, beside site/

site.toml may also sit at the top of the folder, with content/ and the rest beside it.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from ..common.stamp import check_write, stamp_of
from ..common.toml import dumps

SITE_FILE = 'site.toml'
#: site.toml's format; ``format = N`` at its top.
FORMAT = 1


@dataclass
class MenuItem:
    name: str
    url: str


@dataclass
class SiteConfig:
    format: int = FORMAT
    title: str = ''
    base_url: str = '/'
    theme: str = 'standard'
    language: str = 'en-us'
    description: str = ''
    tagline: str = ''
    author: str = ''
    footer: str = ''
    notice: str = ''
    #: A last line in the footer that names Pressroom.
    credit: bool = True
    #: The brand's logo with name in the header, in place of the site's name.
    header_logo: bool = False
    #: A search page at /search/ over every page's words, transcripts included.
    search: bool = False
    robots: bool = True
    analytics_id: str = ''
    #: Home page blocks, top to bottom. Empty: the theme's default for the
    #: plugins that are on.
    home: list[str] = field(default_factory=list)
    menu: list[MenuItem] = field(default_factory=list)
    taxonomies: dict[str, str] = field(default_factory=lambda: {'category': 'categories', 'tag': 'tags'})
    #: Taxonomies whose terms can hold others, written 'Projects/Garden'.
    nested: list[str] = field(default_factory=lambda: ['categories'])
    params: dict = field(default_factory=dict)
    #: Files from outside the site, by the name templates and shortcodes use.
    mounts: dict[str, str] = field(default_factory=dict)
    deploy: dict = field(default_factory=dict)
    markdown: dict = field(default_factory=dict)
    #: IANA zone for publish times; empty uses this computer's.
    timezone: str = ''
    #: Plugins that are on: brand and catalog, and add-ons by entry point name.
    plugins: list[str] = field(default_factory=list)
    #: Per-section settings: sequence (front matter key) and cadence.
    sections: dict = field(default_factory=dict)
    #: Content types, added to and overriding the theme's.
    types: dict = field(default_factory=dict)
    owner: dict = field(default_factory=dict)
    #: The brand folder, shared with whatever else uses it. Empty: brand/ beside site/.
    brand: str = ''
    #: How imported Cutaway scenes become pages.
    cutaway: dict = field(default_factory=dict)
    path: Path | None = None

    @classmethod
    def load(cls, path: Path) -> SiteConfig:
        data = tomllib.loads(Path(path).read_text(encoding='utf-8'))
        known = {f for f in cls.__dataclass_fields__ if f not in ('menu', 'path')}
        cfg = cls(**{k: v for k, v in data.items() if k in known and k != 'format'})
        cfg.format = stamp_of(data.get('format'))
        cfg.menu = [MenuItem(str(m.get('name', '')), str(m.get('url', '/'))) for m in data.get('menu', [])]
        cfg.path = Path(path)
        if not cfg.base_url.endswith('/'):
            cfg.base_url += '/'
        return cfg

    def to_dict(self) -> dict:
        out = {}
        for name in self.__dataclass_fields__:
            if name in ('path', 'menu', 'format'):
                continue
            value = getattr(self, name)
            if value in ('', [], {}, None) and name not in ('title', 'base_url', 'theme'):
                continue
            if name == 'credit' and value or name == 'nested' and value == ['categories'] or name in ('header_logo', 'search') and not value:
                continue
            out[name] = value
        if self.menu:
            out['menu'] = [{'name': m.name, 'url': m.url} for m in self.menu]
        # tables last, so scalars stay at the top of the file
        out['format'] = max(self.format, FORMAT)
        order = [
            'format',
            'title',
            'base_url',
            'theme',
            'language',
            'description',
            'tagline',
            'author',
            'footer',
            'notice',
            'credit',
            'header_logo',
            'search',
            'robots',
            'analytics_id',
            'timezone',
            'plugins',
            'home',
        ]
        return {k: out[k] for k in order if k in out} | {k: v for k, v in out.items() if k not in order}

    def save(self, path: Path | None = None) -> Path:
        """Refuses to write over a site.toml a newer format wrote."""
        target = Path(path or self.path)
        if target.is_file():
            check_write(stamp_of(tomllib.loads(target.read_text(encoding='utf-8')).get('format')), FORMAT, 'site.toml', target)
        target.write_text('# Website settings. Edited by the application; safe to edit by hand.\n\n' + dumps(self.to_dict()), encoding='utf-8')
        self.path = target
        return target


@dataclass
class Owner:
    """site.toml [owner]: who the site belongs to, for the business shortcode."""

    name: str = ''
    legal_name: str = ''
    email: str = ''
    phone: str = ''
    address: str = ''
    hours: str = ''
    social: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict) -> Owner:
        return cls(**{k: v for k, v in (data or {}).items() if k in cls.__dataclass_fields__})

    def to_dict(self) -> dict:
        return {k: v for k, v in vars(self).items() if v not in ('', {}, None)}


def locate(folder: Path) -> Path | None:
    """The site.toml of the site in ``folder``: folder/site/site.toml, else folder/site.toml."""
    for path in (Path(folder) / 'site' / SITE_FILE, Path(folder) / SITE_FILE):
        if path.is_file():
            return path
    return None


@dataclass
class Folders:
    """Where a site's parts are, from the folder it is in (its root)."""

    root: Path
    site_dir: Path
    brand: str = ''

    @classmethod
    def of(cls, folder: Path) -> Folders:
        """The site in ``folder``; ``root`` is the folder above site/ when site.toml is in site/."""
        root = Path(folder).expanduser().resolve()
        path = locate(root)
        if path is None:
            raise FileNotFoundError(f'{root} has no site/{SITE_FILE} or {SITE_FILE}')
        if path.parent.name == 'site' and root == path.parent:
            root = root.parent
        brand = str(tomllib.loads(path.read_text(encoding='utf-8')).get('brand') or '')
        return cls(root, path.parent, brand)

    @property
    def config_path(self) -> Path:
        return self.site_dir / SITE_FILE

    @property
    def content_dir(self) -> Path:
        return self.site_dir / 'content'

    @property
    def static_dir(self) -> Path:
        return self.site_dir / 'static'

    @property
    def build_dir(self) -> Path:
        return self.root / 'build'

    @property
    def dist_dir(self) -> Path:
        return self.root / 'dist'

    @property
    def records_dir(self) -> Path:
        """Catalog items and categories."""
        return self.root / 'records'

    @property
    def brand_dir(self) -> Path:
        """site.toml brand, from the site's folder; else brand/."""
        return (self.root / Path(self.brand or 'brand').expanduser()).resolve()

    def records(self, kind: str) -> Path:
        return self.records_dir / kind


__all__ = ['FORMAT', 'SITE_FILE', 'Folders', 'MenuItem', 'Owner', 'SiteConfig', 'locate']
