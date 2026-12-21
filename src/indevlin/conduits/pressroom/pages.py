"""Pages: Markdown files under content/, each with YAML front matter.

    content/_index.md            the home page
    content/news/_index.md       a section, and its own page
    content/news/hello.md        a page: /news/hello/
    content/news/kettle/index.md a page with its own files beside it: /news/kettle/

Front matter keys with meaning are in KEYS; every other key is the page's own, for its theme.
"""

from __future__ import annotations

from pathlib import Path

CONTENT = 'content'
#: A section's own page, and a page that keeps its files beside it.
SECTION, BUNDLE = '_index.md', 'index.md'
SUFFIXES = ('.md', '.markdown')
KEYS = (
    'title',
    'linkTitle',
    'description',
    'summary',
    'date',
    'weight',
    'draft',
    'slug',
    'url',
    'aliases',
    'layout',
    'build',
    'sitemap',
    'publish',
    'expire',
)
#: When a page goes live, and when it comes down: the first of each that it has.
PUBLISH = ('publish', 'publishDate', 'publishdate', 'date')
EXPIRE = ('expire', 'expiryDate')


def address(rel: Path, params: dict) -> tuple[str, str]:
    """(URL path, the file it is written to when the page names one) for a file at ``rel`` under content/."""
    rel = Path(rel)
    if params.get('url'):
        url = '/' + str(params['url']).lstrip('/')
        if not url.endswith('/') and '.' in url.rsplit('/', 1)[-1]:
            return url, url
        return (url if url.endswith('/') else url + '/'), ''
    parts = list(rel.parent.parts)
    if rel.stem == '_index':
        return ('/' + '/'.join(parts) + '/').replace('//', '/'), ''
    if rel.stem == 'index' and parts:
        parts[-1] = str(params.get('slug') or parts[-1])
        return '/' + '/'.join(parts) + '/', ''
    slug = str(params.get('slug') or rel.stem)
    return '/' + '/'.join([*parts, slug]) + '/', ''


def kind(rel: Path) -> str:
    """home, section or page."""
    rel = Path(rel)
    if rel.stem == '_index':
        return 'home' if rel.parent == Path('.') else 'section'
    return 'page'


__all__ = ['BUNDLE', 'CONTENT', 'EXPIRE', 'KEYS', 'PUBLISH', 'SECTION', 'SUFFIXES', 'address', 'kind']
