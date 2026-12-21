"""What another program runs to have Indevlin Game Studio work on a game: the arguments, after the program's path."""

from __future__ import annotations

from pathlib import Path

PROGRAM = 'igs'
TITLE = 'Indevlin Game Studio'


def check(game: Path | str, as_json: bool = False) -> list[str]:
    """Checks every document; exits 1 when there is an error."""
    return ['check', str(game), *(['--json'] if as_json else [])]


def play(game: Path | str, port: int = 0, browser: bool = True) -> list[str]:
    """Serves the game to the web player, reloading as files change."""
    return ['run', str(game), *(['-p', str(port)] if port else []), *([] if browser else ['--no-browser'])]


def export(game: Path | str, targets: tuple[str, ...] = ('web',), out: Path | str = '', build: bool = False) -> list[str]:
    """Packages the game for each target: web, desktop, android, ios, or all."""
    return ['export', str(game), *(a for t in targets for a in ('-t', t)), *(['-o', str(out)] if out else []), *(['--build'] if build else [])]


def vectors(game: Path | str, out: Path | str = '') -> list[str]:
    """Writes the conformance vectors."""
    return ['vectors', str(game), *(['-o', str(out)] if out else [])]


__all__ = ['PROGRAM', 'TITLE', 'check', 'export', 'play', 'vectors']
