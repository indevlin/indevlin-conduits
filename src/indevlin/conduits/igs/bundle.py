"""bundle.json: a game as one document, what the runtime and the web player load.

    {"format": 1, "manifest": {...}, "content": {"<kind>": [{...}, ...]}, "text": {"<locale>": {"<key>": "..."}}}

Its shape matches ``RawBundle`` in the runtime's packages/content/src/bundle.ts.
"""

from __future__ import annotations

FILE = 'bundle.json'
FORMAT = 1


def make(manifest: dict, content: dict[str, list[dict]], text: dict[str, dict[str, str]]) -> dict:
    return {'format': FORMAT, 'manifest': manifest, 'content': content, 'text': text}


__all__ = ['FILE', 'FORMAT', 'make']
