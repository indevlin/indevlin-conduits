"""What Cutaway publishes about a project, for other programs: two JSON files.

    PROJECT/cutaway.json                              cast, channels, and the scenes
    PROJECT/scenes/SCENE/render/SCENE.cutaway.json    one scene: films, addresses, poster, transcript

Each has ``format`` (which of the two it is) and ``version`` (the format's number). Paths in either are
relative to the file they are in.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..common.files import write_text
from ..common.stamp import FormatError, check_write

VERSION = 1
PROJECT, SCENE = 'cutaway-project', 'cutaway-scene'
#: The project's file, in its folder.
PROJECT_FILE = 'cutaway.json'
#: host: service, for a film's address
SERVICES = {
    'youtube.com': 'youtube',
    'youtu.be': 'youtube',
    'twitch.tv': 'twitch',
    'clips.twitch.tv': 'twitch',
    'tiktok.com': 'tiktok',
    'instagram.com': 'instagram',
    'vimeo.com': 'vimeo',
}


class ManifestError(ValueError):
    pass


def scene_file(finished: Path, scene_id: str) -> Path:
    """A scene's manifest, in its render folder."""
    return Path(finished) / f'{scene_id}.cutaway.json'


def stamp(kind: str, made_by: str) -> dict:
    """The keys every manifest starts with."""
    return {'format': kind, 'version': VERSION, 'made_by': made_by}


def write(path: Path, data: dict) -> Path:
    """Writes a manifest whole; refuses to write over one a newer version made."""
    path = Path(path)
    if path.is_file():
        try:
            found = int(json.loads(path.read_text(encoding='utf-8')).get('version', 0))
        except (OSError, ValueError, AttributeError, TypeError):
            found = 0
        try:
            check_write(found, VERSION, 'Cutaway manifest', path)
        except FormatError as exc:
            raise ManifestError(str(exc)) from exc
    return write_text(path, json.dumps(data, indent=1, ensure_ascii=False) + '\n')


def load(path: Path) -> dict:
    """A manifest as it is, or {} when it can't be read."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def read_json(path: Path, kind: str) -> dict:
    """A manifest of ``kind``; an error for any other file, or one newer than this reads."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ManifestError(f'{path}: {exc}') from exc
    if not isinstance(data, dict) or data.get('format') != kind:
        raise ManifestError(f'{path} is not a {kind} file')
    if int(data.get('version', 0)) > VERSION:
        raise ManifestError(f'{path} is version {data["version"]}, newer than this program reads ({VERSION}): update it')
    return data


@dataclass
class Scene:
    path: Path
    data: dict

    def __getattr__(self, key):
        if key.startswith('_'):
            raise AttributeError(key)
        return self.data.get(key)

    @property
    def id(self) -> str:
        return str(self.data['scene']['id'])

    @property
    def key(self) -> str:
        """What a page keeps, to be found again."""
        return f'{self.data["project"]["id"]}/{self.id}'

    @property
    def title(self) -> str:
        return str(self.data['scene'].get('title') or self.id)

    @property
    def number(self) -> int:
        return int(self.data['scene'].get('number') or 0)

    def file(self, name) -> Path | None:
        """A file the manifest names, if it is there and inside the scene's project."""
        if not name:
            return None
        p = (self.path.parent / str(name)).resolve()
        return p if p.is_file() and p.is_relative_to(self.path.resolve().parents[3] if len(self.path.parents) > 3 else self.path.parent) else None

    @property
    def transcript(self) -> str:
        p = self.file((self.data.get('transcript') or {}).get('file'))
        return p.read_text(encoding='utf-8').strip() if p else ''


@dataclass
class Found:
    scenes: list[Scene] = field(default_factory=list)
    project: dict = field(default_factory=dict)
    folder: Path | None = None


def scene(path: Path) -> Scene:
    data = read_json(path, SCENE)
    if not (data.get('scene') or {}).get('id') or not (data.get('project') or {}).get('id'):
        raise ManifestError(f'{path} does not say which scene it is')
    return Scene(Path(path), data)


def read(where: Path) -> Found:
    """A project's folder, a scene's, or either JSON file."""
    where = Path(where).expanduser()
    if where.is_file() and where.name != PROJECT_FILE:
        return Found([scene(where)])
    folder = where.parent if where.is_file() else where
    if (folder / PROJECT_FILE).is_file():
        data = read_json(folder / PROJECT_FILE, PROJECT)
        scenes = [scene(p) for p in (folder / str(s) for s in data.get('scenes') or []) if p.is_file()]
        return Found(sorted(scenes, key=lambda s: (s.number, s.id)), data, folder)
    files = sorted([*folder.glob('*.cutaway.json'), *folder.glob('render/*.cutaway.json')])
    if not files:
        raise ManifestError(f'nothing published from Cutaway in {folder}: run cutaway export there first')
    return Found([scene(p) for p in files])


__all__ = [
    'PROJECT',
    'PROJECT_FILE',
    'SCENE',
    'SERVICES',
    'VERSION',
    'Found',
    'ManifestError',
    'Scene',
    'load',
    'read',
    'read_json',
    'scene',
    'scene_file',
    'stamp',
    'write',
]
