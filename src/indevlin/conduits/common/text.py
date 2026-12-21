"""Rules for text every format shares: names in addresses, front matter, truth and times."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from typing import Any

import yaml


def urlize(text: str) -> str:
    """Lower case, spaces to hyphens, punctuation dropped."""
    text = unicodedata.normalize('NFKC', str(text)).strip().lower()
    text = re.sub(r'\s+', '-', text)
    return re.sub(r'[^\w\-.~]', '', text)


def humanize(text: str) -> str:
    text = re.sub(r'[-_]+', ' ', str(text)).strip()
    return text[:1].upper() + text[1:]


def truthy(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in ('true', 'yes', '1', 'on')
    return bool(value)


def as_datetime(value: Any) -> dt.datetime | None:
    if value in (None, ''):
        return None
    if isinstance(value, dt.datetime):
        return value
    if isinstance(value, dt.date):
        return dt.datetime(value.year, value.month, value.day)
    text = str(value).strip()
    for fmt in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return dt.datetime.strptime(text[:25] if '%z' in fmt else text[:19], fmt)
        except ValueError:
            continue
    try:
        return dt.datetime.fromisoformat(text)
    except ValueError:
        return None


def split_front_matter(text: str) -> tuple[dict, str]:
    if text.startswith('﻿'):
        text = text[1:]
    if text.startswith('---'):
        m = re.match(r'^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)', text, re.S)
        if m:
            data = yaml.safe_load(m.group(1)) or {}
            return (data if isinstance(data, dict) else {}), text[m.end() :]
        if re.match(r'^---[ \t]*\r?\n---[ \t]*(\r?\n|$)', text):
            return {}, re.sub(r'^---[ \t]*\r?\n---[ \t]*\r?\n?', '', text)
    if text.startswith('+++'):
        import tomllib

        m = re.match(r'^\+\+\+\r?\n(.*?)\r?\n\+\+\+[ \t]*(?:\r?\n|$)', text, re.S)
        if m:
            return tomllib.loads(m.group(1)), text[m.end() :]
    return {}, text


__all__ = ['as_datetime', 'humanize', 'split_front_matter', 'truthy', 'urlize']
