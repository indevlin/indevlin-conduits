"""The catalog: a tree of categories and the items filed under them.

records/catalog.toml lists the categories, one table per path, in order:

    format = 1
    [categories."Software"]
    kind = "software"                 software | made-to-order | general (top level)
    description = "Apps and games."
    [categories."Software/Applications"]
    aliases = ["/categories/applications/"]

A category's URL is its path, each part urlized (or its own ``slug``):
"Software/Wear OS" is /software/wear-os/. Kinds are set at the top level
and inherited below it.

Items are records under records/catalog/ (any subfolders):

    format: 1
    kind: item
    title: "ED Live Dashboard"
    category: "Software/Applications"
    type: software                    optional: overrides the category's kind
    draft: true                       optional: kept off the website

and then the fields of their kind: ``software:``, ``platforms``, ``sale:``
for software; ``listing:``, ``materials``, ``lines`` for made-to-order and
general goods. An item's URL is its top-level category's URL plus its file
path below records/catalog/<top-level slug>/ (records/catalog/software/
wear-os/mindig.md is /software/wear-os/mindig/), or plus its file name
when it lives elsewhere.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from ..common.frontmatter import DocFile
from ..common.stamp import check_write, stamp_of
from ..common.text import urlize
from ..common.toml import dumps

KINDS = {'software': 'Software', 'made-to-order': 'Made to order', 'general': 'General'}
DEFAULT_KIND = 'general'
CATALOG_FILE = 'catalog.toml'
#: catalog.toml's format, and an item's (``format:`` in its front matter).
FORMAT = 1
ITEM_FORMAT = 1
#: Tags that mark an item as newly out, or not out yet.
NEW, DEV = 'New Releases', 'In Development'
#: Record kinds read as catalog items: new files, and the two older formats.
ITEM_KINDS = (None, 'item', 'software', 'product')


def split(path: str) -> list[str]:
    return [p.strip() for p in str(path or '').split('/') if p.strip()]


def join(parts) -> str:
    return '/'.join(parts)


@dataclass
class Category:
    path: str
    kind: str = ''
    slug: str = ''
    description: str = ''
    weight: int = 0
    aliases: list[str] = field(default_factory=list)
    image: str = ''

    @property
    def name(self) -> str:
        return split(self.path)[-1]

    @property
    def parts(self) -> list[str]:
        return split(self.path)

    @property
    def depth(self) -> int:
        return len(self.parts) - 1

    @property
    def parent(self) -> str:
        return join(self.parts[:-1])

    @property
    def top(self) -> str:
        return self.parts[0]

    def to_dict(self) -> dict:
        out: dict = {}
        if self.kind:
            out['kind'] = self.kind
        if self.slug:
            out['slug'] = self.slug
        if self.description:
            out['description'] = self.description
        if self.weight:
            out['weight'] = self.weight
        if self.aliases:
            out['aliases'] = list(self.aliases)
        if self.image:
            out['image'] = self.image
        return out


class Categories:
    """records/catalog.toml."""

    def __init__(self, path: Path, items: list[Category] | None = None):
        self.path = Path(path)
        self._by_path: dict[str, Category] = {}
        for c in items or []:
            self._by_path[c.path] = c

    @classmethod
    def load(cls, ws) -> Categories:
        path = ws.records_dir / CATALOG_FILE
        cats: list[Category] = []
        if path.is_file():
            data = tomllib.loads(path.read_text(encoding='utf-8'))
            for key, v in (data.get('categories') or {}).items():
                v = v if isinstance(v, dict) else {}
                cats.append(
                    Category(
                        path=join(split(key)),
                        kind=str(v.get('kind') or ''),
                        slug=str(v.get('slug') or ''),
                        description=str(v.get('description') or ''),
                        weight=int(v.get('weight') or 0),
                        aliases=[str(a) for a in v.get('aliases') or []],
                        image=str(v.get('image') or ''),
                    )
                )
        obj = cls(path, cats)
        for c in list(obj._by_path.values()):
            obj.ensure(c.path)
        return obj

    def save(self) -> Path:
        """Refuses to write over a catalog.toml a newer format wrote."""
        if self.path.is_file():
            check_write(stamp_of(tomllib.loads(self.path.read_text(encoding='utf-8')).get('format')), FORMAT, CATALOG_FILE, self.path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        body = {'format': FORMAT, 'categories': {c.path: c.to_dict() for c in self.all()}}
        self.path.write_text(
            '# Catalog categories, in order. Edited by the application; safe to edit by hand.\n'
            '# kind (top level): software | made-to-order | general\n\n' + dumps(body),
            encoding='utf-8',
        )
        return self.path

    # -- queries --------------------------------------------------------------

    def all(self) -> list[Category]:
        """Every category, depth-first, siblings in file order (weight first when set)."""
        out: list[Category] = []

        def walk(parent: str) -> None:
            for c in self.children(parent):
                out.append(c)
                walk(c.path)

        walk('')
        return out

    def children(self, path: str = '') -> list[Category]:
        depth = len(split(path))
        order = list(self._by_path)
        kids = [c for c in self._by_path.values() if c.parent == join(split(path)) and len(c.parts) == depth + 1]
        return sorted(kids, key=lambda c: (c.weight == 0, c.weight, order.index(c.path)))

    def tops(self) -> list[Category]:
        return self.children('')

    def get(self, path: str) -> Category | None:
        return self._by_path.get(join(split(path)))

    def __contains__(self, path: str) -> bool:
        return join(split(path)) in self._by_path

    def kind_of(self, path: str) -> str:
        parts = split(path)
        if not parts:
            return DEFAULT_KIND
        top = self._by_path.get(parts[0])
        return top.kind if top and top.kind in KINDS else DEFAULT_KIND

    def slug_parts(self, path: str) -> list[str]:
        parts = split(path)
        out = []
        for i in range(len(parts)):
            c = self._by_path.get(join(parts[: i + 1]))
            out.append(c.slug if c and c.slug else urlize(parts[i]))
        return out

    def url(self, path: str) -> str:
        return '/' + '/'.join(self.slug_parts(path)) + '/'

    def subtree(self, path: str) -> list[str]:
        base = join(split(path))
        return [c.path for c in self.all() if c.path == base or c.path.startswith(base + '/')]

    # -- changes --------------------------------------------------------------

    def ensure(self, path: str, kind: str = '') -> Category | None:
        """The category at path, adding it and any missing parents."""
        parts = split(path)
        if not parts:
            return None
        for i in range(len(parts)):
            p = join(parts[: i + 1])
            if p not in self._by_path:
                self._by_path[p] = Category(path=p, kind=(kind or DEFAULT_KIND) if i == 0 else '')
        return self._by_path[join(parts)]

    def keep_urls(self, before: dict[str, str]) -> None:
        """Alias each category's earlier URL (path -> URL, as it was) when it moved."""
        for path, url in before.items():
            c = self._by_path.get(path)
            if c is not None and self.url(path) != url and url not in c.aliases:
                c.aliases.append(url)

    def urls(self, path: str = '') -> dict[str, str]:
        return {p: self.url(p) for p in (self.subtree(path) if path else [c.path for c in self.all()])}

    def rename(self, old: str, new: str) -> None:
        old, new = join(split(old)), join(split(new))
        before = self.urls(old)
        rebuilt: dict[str, Category] = {}
        for key, c in self._by_path.items():
            if key == old or key.startswith(old + '/'):
                c.path = new + key[len(old) :]
            rebuilt[c.path] = c
        self._by_path = rebuilt
        self.ensure(new)
        self.keep_urls({new + p[len(old) :]: u for p, u in before.items()})

    def remove(self, path: str) -> None:
        base = join(split(path))
        for key in list(self._by_path):
            if key == base or key.startswith(base + '/'):
                del self._by_path[key]


# ---------------------------------------------------------------------------
# Items
# ---------------------------------------------------------------------------


class Item:
    """A catalog record, read and written as a DocFile so no key is lost."""

    def __init__(self, doc: DocFile, root: Path):
        self.doc = doc
        self.root = root

    @property
    def path(self) -> Path:
        return self.doc.path

    @property
    def data(self) -> dict:
        return self.doc.data

    @property
    def id(self) -> str:
        return str(self.data.get('id') or self.path.stem)

    @property
    def title(self) -> str:
        return str(self.data.get('title') or self.path.stem.replace('-', ' ').title())

    @property
    def short(self) -> str:
        return str(self.data.get('linkTitle') or self.title)

    @property
    def category(self) -> str:
        return join(split(self.data.get('category') or ''))

    @property
    def override(self) -> str:
        t = str(self.data.get('type') or '')
        return t if t in KINDS else ''

    def kind(self, cats: Categories) -> str:
        return self.override or cats.kind_of(self.category)

    @property
    def draft(self) -> bool:
        return bool(self.data.get('draft'))

    def url(self, cats: Categories) -> str:
        top = split(self.category)[:1]
        base = cats.url(top[0]) if top else '/catalog/'
        top_slug = base.strip('/')
        rel = self.path.relative_to(self.root)
        parts = list(rel.parent.parts)
        if parts and parts[0] == top_slug:
            parts = parts[1:]
        else:
            parts = []
        slug = str(self.data.get('slug') or rel.stem)
        return base + '/'.join([*parts, slug]) + '/'


def save_item(doc: DocFile) -> None:
    """Writes an item; refuses one a newer format wrote, and stamps the format on one that has none."""
    if doc.path.is_file():
        try:
            found = stamp_of(DocFile.read(doc.path).data.get('format'))
        except (OSError, ValueError):
            found = 1
        check_write(found, ITEM_FORMAT, 'catalog item', doc.path)
    doc.data.setdefault('format', ITEM_FORMAT)
    doc.write()


def to_number(value):
    """A listed price as a number: '$1,200' is 1200.0; None for nothing or words."""
    if value in (None, ''):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).replace('$', '').replace(',', '').strip()
    try:
        return float(text)
    except ValueError:
        return None


def shown_materials(data: dict) -> list[str]:
    """What an item's page names as its materials: the recipe's, by label, else its listing's."""
    mats = data.get('materials') or {}
    names = [str((m.get('label') if isinstance(m, dict) else None) or name) for name, m in mats.items()] if isinstance(mats, dict) else []
    if not names:
        listing = data.get('listing') if isinstance(data.get('listing'), dict) else {}
        names = [str(m) for m in listing.get('materials') or []]
    return names


def items(ws) -> list[Item]:
    root = ws.records('catalog')
    out: list[Item] = []
    if not root.is_dir():
        return out
    for path in sorted(root.rglob('*.md')):
        if any(part.startswith(('_', '.')) for part in path.relative_to(root).parts):
            continue
        try:
            doc = DocFile.read(path)
        except Exception:
            continue
        if doc.data.get('kind') in ITEM_KINDS:
            out.append(Item(doc, root))
    return out


__all__ = [
    'CATALOG_FILE',
    'DEFAULT_KIND',
    'DEV',
    'FORMAT',
    'ITEM_FORMAT',
    'ITEM_KINDS',
    'KINDS',
    'NEW',
    'Categories',
    'Category',
    'Item',
    'items',
    'join',
    'save_item',
    'shown_materials',
    'split',
    'to_number',
]
