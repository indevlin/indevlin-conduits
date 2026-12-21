"""What another program runs to have Pressroom work on a site: the arguments, after the program's path.

programs.run(pressroom, commands.build(folder))
"""

from __future__ import annotations

from pathlib import Path

PROGRAM = 'pressroom'
TITLE = 'Pressroom'


def _on(folder: Path | str) -> list[str]:
    return ['-s', str(folder)]


def window(folder: Path | str) -> list[str]:
    """The window, on this site."""
    return ['gui', str(folder)]


def terminal(folder: Path | str) -> list[str]:
    """The full-screen terminal interface, on this site."""
    return [*_on(folder), 'tui']


def check(folder: Path | str) -> list[str]:
    """Missing fields, files and links, one to a line; exits 1 when there are any."""
    return [*_on(folder), 'check']


def build(folder: Path | str, local: bool = False) -> list[str]:
    """The site into dist/site, or dist/site-local to open from disk."""
    return [*_on(folder), 'build', *(['--local'] if local else [])]


def preview(folder: Path | str, port: int = 0, theme: str = '') -> list[str]:
    """A preview that rebuilds as files change, opened in the browser."""
    return [*_on(folder), 'preview', *(['--port', str(port)] if port else []), *(['--theme', theme] if theme else [])]


def publish(folder: Path | str) -> list[str]:
    """Publishes, scheduled pages included, without asking."""
    return [*_on(folder), 'push', '--yes']


def listing(folder: Path | str) -> list[str]:
    """The pages, with their state and publish time."""
    return [*_on(folder), 'list']


def command(folder: Path | str, words: list[str]) -> list[str]:
    """Any other command, on this site."""
    return [*_on(folder), *words]


def from_cutaway(folder: Path | str, path: Path | str, url: str = '', film: bool = False, refresh: bool = False, offline: bool = False) -> list[str]:
    """Pages from a Cutaway project, scene, or manifest."""
    more = [*(['--url', url] if url else []), *(['--film'] if film else []), *(['--refresh'] if refresh else []), *(['--offline'] if offline else [])]
    return [*_on(folder), 'cutaway', str(path), *more]


__all__ = ['PROGRAM', 'TITLE', 'build', 'check', 'command', 'from_cutaway', 'listing', 'preview', 'publish', 'terminal', 'window']
