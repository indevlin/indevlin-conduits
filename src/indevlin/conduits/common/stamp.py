"""Format stamps: a number in each file saying which version of its format wrote it.

A program reads files of its own format number and older. It refuses to write over a file with a newer
number, since it would drop what it doesn't know. A file with no stamp is format 1.
"""

from __future__ import annotations

from pathlib import Path


class FormatError(ValueError):
    pass


def stamp_of(value) -> int:
    """The number in a stamp; 1 when there is none."""
    try:
        return int(value) if value not in (None, '') else 1
    except (TypeError, ValueError):
        return 1


def check_write(found: int, known: int, what: str, path: Path | str) -> None:
    """Stops a write over a file a newer program made."""
    if found > known:
        raise FormatError(f'{path} was written in {what} format {found}; this program knows up to format {known}: update it')


def check_read(found: int, known: int, what: str, path: Path | str) -> None:
    """Stops reading a file whose meaning a newer program changed, where reading it anyway would be wrong."""
    if found > known:
        raise FormatError(f'{path} is {what} format {found}, newer than this program reads ({known}): update it')


__all__ = ['FormatError', 'check_read', 'check_write', 'stamp_of']
