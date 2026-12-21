"""Writing a file whole: to a part file beside it, then into its place."""

from __future__ import annotations

from pathlib import Path


def write_text(path: Path, text: str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f'part-{path.name}')
    part.write_text(text, encoding='utf-8')
    part.replace(path)
    return path


__all__ = ['write_text']
