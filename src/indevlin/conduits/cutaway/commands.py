"""What another program runs to have Cutaway work on a project: the arguments, after the program's path."""

from __future__ import annotations

from pathlib import Path

PROGRAM = 'cutaway'
TITLE = 'Cutaway'


def window(scene: Path | str = '') -> list[str]:
    return ['gui', *([str(scene)] if scene else [])]


def export(what: Path | str) -> list[str]:
    """Writes the manifests and the website files of a scene or a project."""
    return ['export', str(what)]


def to_pressroom(what: Path | str, site: Path | str, program: str = '', film: bool = False, refresh: bool = False) -> list[str]:
    """Exports, then has Pressroom make or update the pages in a site."""
    more = [*(['--program', program] if program else []), *(['--film'] if film else []), *(['--refresh'] if refresh else [])]
    return ['pressroom', str(what), '--site', str(site), *more]


__all__ = ['PROGRAM', 'TITLE', 'export', 'to_pressroom', 'window']
