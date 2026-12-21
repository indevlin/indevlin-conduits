"""Proprietor's formats: the catalog (records/catalog.toml and records/catalog/) and the brand (brand/brand.toml).

Proprietor keeps them; Pressroom shows them on a website.
"""

from . import brand, catalog

__all__ = ['brand', 'catalog']
