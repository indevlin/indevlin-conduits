"""A game's folder for the Indevlin Game System, and its manifest.

    manifest.json              the game: id, title, version, igs_version, modules, tuning
    content/<kind>/<id>.json   one document per thing, by kind (KINDS)
    text/<locale>.json         the words, by key
    assets/<type>/...          media; content/assets/<id>.json describes each
    .igs/                      the editor's own state, never part of the game

``igs_version`` is the stamp: the IGS release (YYYYMMDD) the game was last saved with. An IGS older than
that refuses to write the manifest.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from ..common.files import write_text
from ..common.stamp import FormatError

MANIFEST = 'manifest.json'
CONTENT, TEXT, ASSETS, STATE = 'content', 'text', 'assets', '.igs'
SCHEMA_DIR = 'schemas'


@dataclass(frozen=True)
class Kind:
    """One content kind."""

    key: str  #: internal name, also the schema stem
    label: str  #: singular, for dialogs
    plural: str  #: for tree headings
    directory: str  #: path under content/
    schema: str  #: filename in schemas/
    #: Fields the list view shows as columns, in order.
    columns: tuple[str, ...] = ('id',)
    #: True when a project is expected to have at least one.
    required: bool = False


KINDS: tuple[Kind, ...] = (
    Kind('skill', 'Skill', 'Skills', 'skills', 'skill.schema.json', ('id', 'category', 'cap', 'complementary'), required=True),
    Kind('attribute', 'Attribute', 'Attributes', 'attributes', 'attribute.schema.json', ('id', 'floor', 'cap', 'starting_value'), required=True),
    Kind('item', 'Item', 'Items', 'items', 'item.schema.json', ('id', 'category', 'base_value', 'quality_cap', 'disciplines'), required=True),
    Kind('recipe', 'Recipe', 'Recipes', 'recipes', 'recipe.schema.json', ('id', 'discipline_id', 'output_item_id', 'base_difficulty', 'slots')),
    Kind(
        'upgrade_track',
        'Upgrade track',
        'Upgrade tracks',
        'upgrade-tracks',
        'upgrade-track.schema.json',
        ('id', 'skill_id', 'max_level', 'base_cost'),
    ),
    Kind('entity', 'Entity', 'Entities', 'entities', 'entity.schema.json', ('id', 'kind', 'tier', 'family', 'loot')),
    Kind('loot_table', 'Loot table', 'Loot tables', 'loot-tables', 'loot-table.schema.json', ('id', 'parent_id', 'entries')),
    Kind('currency', 'Currency', 'Currencies', 'currencies', 'currency.schema.json', ('id', 'hard', 'starting_amount', 'cap')),
    Kind('asset', 'Asset', 'Assets', 'assets', 'asset.schema.json', ('id', 'type', 'file', 'license')),
)
BY_KEY: dict[str, Kind] = {k.key: k for k in KINDS}
BY_DIR: dict[str, Kind] = {k.directory: k for k in KINDS}


def is_game(folder: Path) -> bool:
    return (Path(folder) / MANIFEST).is_file()


def content_dir(root: Path, kind: Kind) -> Path:
    return Path(root) / CONTENT / kind.directory


def text_file(root: Path, locale: str) -> Path:
    return Path(root) / TEXT / f'{locale}.json'


def release(value) -> int:
    """An IGS release as a number: 20261209 for '20261209'; 0 for anything else, such as an early 'v0.1.0'."""
    text = str(value or '')
    return int(text) if re.fullmatch(r'\d{8}', text) else 0


def write_json(path: Path, data: dict) -> str:
    """A content, text or manifest document, whole, with two-space indents. Returns the text written."""
    text = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    write_text(path, text)
    return text


def write_manifest(root: Path, manifest: dict, known: str) -> str:
    """Writes manifest.json; ``known`` is this IGS's release. Refuses a manifest a newer IGS saved."""
    path = Path(root) / MANIFEST
    if path.is_file():
        try:
            found = release(json.loads(path.read_text(encoding='utf-8')).get('igs_version'))
        except (OSError, ValueError, AttributeError):
            found = 0
        if found and release(known) and found > release(known):
            raise FormatError(f'{path} was saved by IGS {found}; this is IGS {known}: update it')
    return write_json(path, manifest)


__all__ = [
    'ASSETS',
    'BY_DIR',
    'BY_KEY',
    'CONTENT',
    'KINDS',
    'MANIFEST',
    'SCHEMA_DIR',
    'STATE',
    'TEXT',
    'Kind',
    'content_dir',
    'is_game',
    'release',
    'text_file',
    'write_json',
    'write_manifest',
]
