"""What every format uses: TOML and front matter, text rules, files written whole, format stamps."""

from .files import write_text
from .frontmatter import DocFile, put_key
from .text import split_front_matter
from .stamp import FormatError, check_write, stamp_of
from .text import as_datetime, humanize, truthy, urlize
from .toml import dumps, loads, read

__all__ = [
    'DocFile',
    'FormatError',
    'as_datetime',
    'check_write',
    'dumps',
    'humanize',
    'loads',
    'put_key',
    'read',
    'split_front_matter',
    'stamp_of',
    'truthy',
    'urlize',
    'write_text',
]
